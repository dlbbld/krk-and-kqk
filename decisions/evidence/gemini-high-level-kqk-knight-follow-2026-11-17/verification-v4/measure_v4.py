"""
measure_v4.py - Authoritative Unified Exhaustive Measurement Engine v4 for KQK Knight Follow.

Incorporates all coordinator v4 specifications:
1. Memoization memory bounding:
   - Configurable capacity cap (default 20,000 entries) on memoized subtree results.
   - Safe eviction/clearing of state_cache at completed-root boundaries when cap is reached.
   - Permanent retention of the global reached-board union (self.reached_boards), all
     states-observed set (self.states_reached), start results, and audit totals.
   - Eviction causes recomputation upon re-encounter, never pruning or dropping observations.
2. Exact diagnostic consistency fixes:
   - Relative prefix storage: Audit events and failure witnesses store prefixes relative to the
     cached node in state_cache, and are cleanly re-rooted upon cache hit/return.
   - Correct Black transition timing in replay_and_verify_line: resolve_black_transition is called
     AFTER b.push(m) on the post-reply board, matching Rule 1.2 timing and the measured engine.
   - Explicit White chess legality verification prior to permitted-move matching.
   - Strict longest-line replay enforcement: A failed longest-line replay immediately invalidates
     measurement (marking max/mean undefined and run incomplete/failed) rather than merely printing an error.
3. Exception safety and status preservation:
   - Explicit "INTERRUPTED" status, summary.json, and measurement.md written on any exception,
     preserving flushed partial per-start outputs.
4. Output directory separation:
   - Full run output defaults to /work/output/full-v4, leaving /work/output/full-v3 untouched.
5. Resource forecasts marked as empirical estimates, not mathematical bounds, acknowledging
   that with 144,508 legal starting positions alone, total state space exceeds 144,508.
"""

import sys
import os
import time
import json
import resource
import argparse
import shutil
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Set, Tuple
import chess

from kqk_knight_follow import (
    get_permitted_moves,
    resolve_black_transition,
    get_quarter_cage,
    is_target_cage,
    chebyshev_dist,
    is_knight_dist,
    LOCK_SQUARES,
    FINISHING_TABLE,
    ONE_MOVE_RULES,
    RULES_REQUIRING_REPLY,
    CORNERS,
)

# 100% Verbatim, unabridged quotations of each rule from /work/method.md (lines 157-230)
VERBATIM_RULE_QUOTATIONS: Dict[str, str] = {
    '1.1': "If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it - Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two.",
    '1.2': "If the queen is neither in a corner nor on a king-free edge line, move it to any king-free edge line, to a square not attacked by Black's king, including a corner - Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1.",
    '1.3': "Move the queen to any free corner not attacked by Black's king - Then after any Black move, continue with 1.1.",
    '2.1': "Move the queen along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black's king to make the smallest valid quarter cage available with the same quarter cage corner - Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase three.",
    '3.1': "If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1.",
    '3.2': "If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1.",
    '3.3': "If the queen stands on an edge file and the queen is at knight distance, move the queen along its rank to knight distance from Black's king - Then after any Black move, continue with 3.1.",
    '3.4': "If the queen is not at knight distance and you can move it to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1.",
    '3.5': "If the queen is at knight distance and you can move it to another square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1.",
    '3.6': "Move our king to any square outside the valid quarter cage - Then after any Black move, continue with 3.1.",
    '4.1': "If our king is not on the support mating square, move it one square, staying outside the valid quarter cage.\n\n  - If our king shares the support mating square's rank or file, step along that line towards it.\n  - Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage.\n\n  Then after any Black move, continue with 4.1.",
    '4.2': "Move the queen to the mating square. This is mate.",
}


@dataclass(frozen=True)
class AuditEvent:
    category: str          # e.g. 'GAP', 'ONE_MOVE_ANOMALY', 'CONTINUATION_CHECKMATE', 'CONTINUATION_STALEMATE'
    rule: str              # e.g. '3.5', '1.2'
    finding_fen: str       # exact FEN where event occurred
    finding_memory: str    # remembered state at finding position
    finding_move: str      # move UCI
    rule_quote: str        # exact verbatim instruction quotation
    detail: str            # human-readable finding description
    prefix_moves: Tuple[str, ...] = ()  # moves from root/node to finding position
    suffix_moves: Tuple[str, ...] = ()  # moves from finding position to end of line


@dataclass
class Witness:
    root_fen: str
    root_memory: str
    prefix: List[str]
    finding_fen: str
    finding_memory: str
    finding_rule: str
    rule_quote: str
    category: str
    detail: str
    suffix: List[str]

    def replayable_line(self) -> List[str]:
        return self.prefix + self.suffix

    def format_report(self) -> str:
        s = f"- **Category:** `{self.category}`\n"
        s += f"  - **Root Position:** `{self.root_fen}` (Memory: `{self.root_memory}`)\n"
        s += f"  - **Prefix to Finding:** `{' '.join(self.prefix) if self.prefix else '[none]'}`\n"
        s += f"  - **Finding Position:** `{self.finding_fen}` (Memory: `{self.finding_memory}`)\n"
        s += f"  - **Rule:** `{self.finding_rule}`\n"
        s += f"  - **Exact Verbatim Instruction:**\n    > \"{self.rule_quote}\"\n"
        s += f"  - **Detail:** {self.detail}\n"
        s += f"  - **Needed Suffix:** `{' '.join(self.suffix) if self.suffix else '[none]'}`\n"
        s += f"  - **Complete Replayable Line:** `{' '.join(self.replayable_line())}`\n"
        return s


@dataclass
class IntrinsicStateResult:
    success: bool
    intrinsic_l: int
    longest_line_suffix: Tuple[str, ...]
    reached_boards: Dict[str, Set[str]]
    white_boards_in_subtree: Set[str]
    black_boards_in_subtree: Set[str]
    audit_events: Set[AuditEvent]       # prefixes relative to this node!
    failure_categories: Set[str]
    failure_witnesses: List[Witness]    # prefixes relative to this node!


def get_peak_rss_mb() -> float:
    """Returns the process peak RSS in MiB."""
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_maxrss / 1024.0


def generate_all_legal_starts() -> List[chess.Board]:
    """Generates all 144,508 legal KQK starting positions with White to move."""
    starts = []
    squares = list(chess.SQUARES)
    for kw in squares:
        for qw in squares:
            if qw == kw:
                continue
            for kb in squares:
                if kb == kw or kb == qw:
                    continue
                # Kings not adjacent
                dx = abs(chess.square_file(kw) - chess.square_file(kb))
                dy = abs(chess.square_rank(kw) - chess.square_rank(kb))
                if max(dx, dy) <= 1:
                    continue
                # Black king not in check
                b = chess.Board(None)
                b.set_piece_at(kw, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(qw, chess.Piece(chess.QUEEN, chess.WHITE))
                b.set_piece_at(kb, chess.Piece(chess.KING, chess.BLACK))
                b.turn = chess.WHITE
                if not b.is_attacked_by(chess.WHITE, kb):
                    starts.append(b)
    return starts


class UnifiedMeasurementEngine:
    """
    Authoritative Unified Exhaustive Measurement Engine v4 for KQK Knight Follow.
    Provides bounded memoization cache, exact relative prefix handling, sound graph/history checks,
    and pluggable move selector hooks for synthetic controls.
    """

    def __init__(
        self,
        use_cache: bool = True,
        max_cache_size: int = 20000,
        move_selector: Optional[Callable[[chess.Board, str], Tuple[str, List[Tuple[chess.Move, str]]]]] = None
    ):
        self.use_cache = use_cache
        self.max_cache_size = max_cache_size
        self.move_selector = move_selector if move_selector is not None else get_permitted_moves

        # State cache: (board_fen, rem_state) -> IntrinsicStateResult
        self.state_cache: Dict[Tuple[str, str], IntrinsicStateResult] = {}
        # Global states reached across entire run: set of (board_fen, rem_state)
        self.states_reached: Set[Tuple[str, str]] = set()
        # Global reached boards union: board_fen -> set of "move:rule"
        self.reached_boards: Dict[str, Set[str]] = {}

        # Aggregate metrics
        self.total_nodes_explored = 0
        self.cache_hits = 0
        self.cache_evictions_count = 0

    def clear_cache(self):
        """Clears all caches and global metrics."""
        self.state_cache.clear()
        self.states_reached.clear()
        self.reached_boards.clear()
        self.total_nodes_explored = 0
        self.cache_hits = 0
        self.cache_evictions_count = 0

    def check_and_evict_cache(self):
        """
        Called at completed-root boundaries.
        If state_cache has reached or exceeded max_cache_size, evicts/clears
        the subtree cache to bound address-space memory.
        Retains states_reached, reached_boards, and all global start/audit metrics.
        Eviction causes recomputation on re-encounter, never pruning or dropping observations.
        """
        if self.use_cache and self.max_cache_size > 0 and len(self.state_cache) >= self.max_cache_size:
            self.state_cache.clear()
            self.cache_evictions_count += 1

    def evaluate_start(
        self,
        board: chess.Board,
        start_state: str = 'START',
        max_white_moves: int = 50
    ) -> Tuple[bool, int, Tuple[str, ...], Dict[str, Set[str]], Set[AuditEvent], Set[str], List[Witness]]:
        """
        Evaluates a starting position from move count 0.
        Retains every permitted White move and every legal Black reply across all branches.
        Returns:
            (success, longest_line_L, complete_longest_suffix, local_reached, audits, failure_categories, failure_witnesses)
        """
        root_fen = board.fen()
        b_fen = board.board_fen()
        state_stack: Set[Tuple[str, str]] = set()

        succ, max_l, suffix, local_reached, w_boards, b_boards, audits, fail_cats, fail_wits = self._evaluate_node(
            board=board,
            state=start_state,
            white_moves_made=0,
            max_white_moves=max_white_moves,
            history_white=[b_fen],
            history_black=[],
            state_stack=state_stack,
            root_fen=root_fen,
            root_memory=start_state
        )

        # Merge local reached boards into global map
        for fen, moves in local_reached.items():
            if fen not in self.reached_boards:
                self.reached_boards[fen] = set()
            self.reached_boards[fen].update(moves)

        # Ensure all failure witnesses have correct root_fen and root_memory
        for w in fail_wits:
            w.root_fen = root_fen
            w.root_memory = start_state

        return succ, max_l, suffix, local_reached, audits, fail_cats, fail_wits

    def _evaluate_node(
        self,
        board: chess.Board,
        state: str,
        white_moves_made: int,
        max_white_moves: int,
        history_white: List[str],
        history_black: List[str],
        state_stack: Set[Tuple[str, str]],
        root_fen: str,
        root_memory: str
    ) -> Tuple[bool, int, Tuple[str, ...], Dict[str, Set[str]], Set[str], Set[str], Set[AuditEvent], Set[str], List[Witness]]:
        """
        Recursive DAG evaluator.
        Returns audit events and witnesses with prefixes RELATIVE TO THIS NODE.
        The caller prepends its transition moves to reroot cleanly.
        """
        self.total_nodes_explored += 1
        b_fen = board.board_fen()
        s_key = (b_fen, state)
        self.states_reached.add(s_key)

        # 1. Threefold repetition check on White's turn (3rd occurrence)
        if history_white.count(b_fen) >= 3:
            wit = Witness(
                root_fen=root_fen,
                root_memory=root_memory,
                prefix=[],  # relative to this node
                finding_fen=b_fen,
                finding_memory=state,
                finding_rule='REPETITION_WHITE',
                rule_quote="Check actual board repetition on BOTH turns, across remembered states",
                category='THREEFOLD_WHITE',
                detail=f"Board {b_fen} occurred for the 3rd time on White's turn along path.",
                suffix=[]
            )
            return False, 0, (), {b_fen: set()}, {b_fen}, set(), set(), {'THREEFOLD_WHITE'}, [wit]

        # 2. Fifty-move limit check before White's move
        if white_moves_made >= max_white_moves:
            wit = Witness(
                root_fen=root_fen,
                root_memory=root_memory,
                prefix=[],  # relative to this node
                finding_fen=b_fen,
                finding_memory=state,
                finding_rule='50_MOVE_LIMIT',
                rule_quote="Following the instructions leads to checkmate within 50 White moves",
                category='FIFTY_MOVE_LIMIT',
                detail=f"White moves made {white_moves_made} >= {max_white_moves}; 51st White move not permitted.",
                suffix=[]
            )
            return False, 0, (), {b_fen: set()}, {b_fen}, set(), set(), {'FIFTY_MOVE_LIMIT'}, [wit]

        # 3. State graph cycle check along current path
        if s_key in state_stack:
            wit = Witness(
                root_fen=root_fen,
                root_memory=root_memory,
                prefix=[],  # relative to this node
                finding_fen=b_fen,
                finding_memory=state,
                finding_rule='CYCLE',
                rule_quote="Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it.",
                category='CYCLE',
                detail=f"State ({b_fen}, {state}) re-entered along path; infinite cycle in state graph.",
                suffix=[]
            )
            return False, 0, (), {b_fen: set()}, {b_fen}, set(), set(), {'CYCLE'}, [wit]

        # 4. Check intrinsic cache if enabled
        if self.use_cache and s_key in self.state_cache:
            res = self.state_cache[s_key]

            # Sound history verification:
            # Check accumulated depth
            if white_moves_made + res.intrinsic_l > max_white_moves:
                wit = Witness(
                    root_fen=root_fen,
                    root_memory=root_memory,
                    prefix=[],  # relative to this node
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_rule='50_MOVE_LIMIT',
                    rule_quote="Following the instructions leads to checkmate within 50 White moves",
                    category='FIFTY_MOVE_LIMIT',
                    detail=f"Path length {white_moves_made} + intrinsic subtree length {res.intrinsic_l} = {white_moves_made + res.intrinsic_l} > {max_white_moves}.",
                    suffix=list(res.longest_line_suffix)
                )
                return False, 0, (), res.reached_boards, res.white_boards_in_subtree, res.black_boards_in_subtree, res.audit_events, {'FIFTY_MOVE_LIMIT'}, [wit]

            # Check if any prior board in path history overlaps with subtree boards
            prior_white = set(history_white[:-1])
            prior_black = set(history_black)
            has_white_overlap = bool(res.white_boards_in_subtree.intersection(prior_white))
            has_black_overlap = bool(res.black_boards_in_subtree.intersection(prior_black))

            if not has_white_overlap and not has_black_overlap:
                self.cache_hits += 1
                # Cached events/witnesses are stored relative to this node! Return as is!
                return (
                    res.success,
                    res.intrinsic_l,
                    res.longest_line_suffix,
                    res.reached_boards,
                    res.white_boards_in_subtree,
                    res.black_boards_in_subtree,
                    res.audit_events,
                    res.failure_categories,
                    res.failure_witnesses
                )
            # If overlap exists, fall through to full path exploration to check exact repetitions

        # 5. Generate permitted moves under the method selector
        rule_label, permitted = self.move_selector(board, state)
        quoted_rule = VERBATIM_RULE_QUOTATIONS.get(rule_label, "Verbatim instruction text")

        local_audits: Set[AuditEvent] = set()
        local_reached: Dict[str, Set[str]] = {b_fen: set(f"{m.uci()}:{rule_label}" for m, _ in permitted)}
        all_w_boards: Set[str] = {b_fen}
        all_b_boards: Set[str] = set()
        failure_categories: Set[str] = set()
        failure_witnesses: List[Witness] = []

        # Audit: Rule marked with (*) giving != 1 move
        if rule_label in ONE_MOVE_RULES:
            if len(permitted) != 1:
                event = AuditEvent(
                    category='ONE_MOVE_ANOMALY',
                    rule=rule_label,
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_move=permitted[0][0].uci() if permitted else '',
                    rule_quote=quoted_rule,
                    detail=f"Rule {rule_label} is marked as a one-move rule (*) but supplied {len(permitted)} moves.",
                    prefix_moves=(),  # relative to this node
                    suffix_moves=()
                )
                local_audits.add(event)

        # Audit: Empty choice (instruction gap / undetermined)
        if not permitted:
            event = AuditEvent(
                category='GAP',
                rule=rule_label,
                finding_fen=b_fen,
                finding_memory=state,
                finding_move='',
                rule_quote=quoted_rule,
                detail=f"Rule {rule_label} supplied no moves in position {b_fen} with remembered state {state}.",
                prefix_moves=(),  # relative to this node
                suffix_moves=()
            )
            local_audits.add(event)
            wit = Witness(
                root_fen=root_fen,
                root_memory=root_memory,
                prefix=[],  # relative to this node
                finding_fen=b_fen,
                finding_memory=state,
                finding_rule=rule_label,
                rule_quote=quoted_rule,
                category='GAP',
                detail=f"Instruction gap under rule {rule_label}: no permitted moves.",
                suffix=[]
            )
            failure_categories.add('GAP')
            failure_witnesses.append(wit)
            return False, 0, (), local_reached, all_w_boards, all_b_boards, local_audits, failure_categories, failure_witnesses

        state_stack.add(s_key)

        overall_success = True
        branch_max_l = 0
        best_suffix: Tuple[str, ...] = ()

        # Verify legality of permitted moves before push
        legal_white_moves = set(board.legal_moves)

        for move, next_state in permitted:
            move_uci = move.uci()

            # Check legality explicitly
            if move not in legal_white_moves:
                event = AuditEvent(
                    category='ILLEGAL_MOVE',
                    rule=rule_label,
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_move=move_uci,
                    rule_quote=quoted_rule,
                    detail=f"Move {move_uci} selected by rule {rule_label} is not a legal chess move.",
                    prefix_moves=(),  # relative to this node
                    suffix_moves=(move_uci,)
                )
                local_audits.add(event)
                wit = Witness(
                    root_fen=root_fen,
                    root_memory=root_memory,
                    prefix=[],  # relative to this node
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_rule=rule_label,
                    rule_quote=quoted_rule,
                    category='ILLEGAL_MOVE',
                    detail=f"Illegal move {move_uci} generated.",
                    suffix=[move_uci]
                )
                overall_success = False
                failure_categories.add('ILLEGAL_MOVE')
                failure_witnesses.append(wit)
                continue

            board.push(move)
            is_mate = board.is_checkmate()
            is_stale = board.is_stalemate()

            # Audit: Moves that end the game under a rule requiring a Black reply
            if (is_mate or is_stale) and rule_label in RULES_REQUIRING_REPLY:
                cat = 'CONTINUATION_CHECKMATE' if is_mate else 'CONTINUATION_STALEMATE'
                event = AuditEvent(
                    category=cat,
                    rule=rule_label,
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_move=move_uci,
                    rule_quote=quoted_rule,
                    detail=f"Rule {rule_label} text requires a Black reply and continuation, but move {move_uci} ended the game in {'checkmate' if is_mate else 'stalemate'}.",
                    prefix_moves=(),  # finding at this node
                    suffix_moves=(move_uci,)
                )
                local_audits.add(event)

            if is_mate:
                board.pop()
                if 1 > branch_max_l:
                    branch_max_l = 1
                    best_suffix = (move_uci,)
                continue

            if is_stale:
                board.pop()
                overall_success = False
                wit = Witness(
                    root_fen=root_fen,
                    root_memory=root_memory,
                    prefix=[],  # finding at this node
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_rule=rule_label,
                    rule_quote=quoted_rule,
                    category='STALEMATE',
                    detail=f"Move {move_uci} stalemated Black.",
                    suffix=[move_uci]
                )
                failure_categories.add('STALEMATE')
                failure_witnesses.append(wit)
                continue

            # Black's turn
            black_fen = board.board_fen()
            all_b_boards.add(black_fen)
            new_history_black = history_black + [black_fen]

            # Threefold repetition on Black's turn (3rd occurrence)
            if new_history_black.count(black_fen) >= 3:
                board.pop()
                overall_success = False
                wit = Witness(
                    root_fen=root_fen,
                    root_memory=root_memory,
                    prefix=[move_uci],  # relative to this node
                    finding_fen=black_fen,
                    finding_memory=next_state,
                    finding_rule='REPETITION_BLACK',
                    rule_quote="Check actual board repetition on BOTH turns",
                    category='THREEFOLD_BLACK',
                    detail=f"Board {black_fen} occurred for the 3rd time on Black's turn.",
                    suffix=[]
                )
                failure_categories.add('THREEFOLD_BLACK')
                failure_witnesses.append(wit)
                continue

            black_legal_moves = list(board.legal_moves)
            if not black_legal_moves:
                board.pop()
                overall_success = False
                wit = Witness(
                    root_fen=root_fen,
                    root_memory=root_memory,
                    prefix=[move_uci],  # relative to this node
                    finding_fen=black_fen,
                    finding_memory=next_state,
                    finding_rule='STALEMATE_BLACK',
                    rule_quote="Checkmate and stalemate detection",
                    category='STALEMATE',
                    detail=f"Black has no legal moves and is not in check in {black_fen}.",
                    suffix=[]
                )
                failure_categories.add('STALEMATE')
                failure_witnesses.append(wit)
                continue

            move_branch_max_l = 0
            move_branch_best_suffix: Tuple[str, ...] = ()
            move_branch_success = True

            for b_move in black_legal_moves:
                b_move_uci = b_move.uci()
                board.push(b_move)

                # Check queen capture
                if not board.pieces(chess.QUEEN, chess.WHITE):
                    captured_queen_fen = board.board_fen()
                    board.pop()
                    overall_success = False
                    move_branch_success = False
                    wit = Witness(
                        root_fen=root_fen,
                        root_memory=root_memory,
                        prefix=[move_uci, b_move_uci],  # relative to this node
                        finding_fen=captured_queen_fen,
                        finding_memory='QUEEN_CAPTURED',
                        finding_rule='LOSS_OF_QUEEN',
                        rule_quote="loss of the queen... is a failure",
                        category='QUEEN_LOST',
                        detail=f"Black captured White queen with {b_move_uci}.",
                        suffix=[]
                    )
                    failure_categories.add('QUEEN_LOST')
                    failure_witnesses.append(wit)
                    continue

                # Resolved state computed AFTER b.push(b_move)!
                resolved_state = resolve_black_transition(next_state, board)
                sub_fen = board.board_fen()

                # Recursive call
                (
                    sub_succ,
                    sub_l,
                    sub_suffix,
                    sub_reached,
                    sub_w_boards,
                    sub_b_boards,
                    sub_audits,
                    sub_fail_cats,
                    sub_fail_wits
                ) = self._evaluate_node(
                    board=board,
                    state=resolved_state,
                    white_moves_made=white_moves_made + 1,
                    max_white_moves=max_white_moves,
                    history_white=history_white + [sub_fen],
                    history_black=new_history_black,
                    state_stack=state_stack,
                    root_fen=root_fen,
                    root_memory=root_memory
                )
                board.pop()

                # Accumulate reached boards
                for r_fen, r_moves in sub_reached.items():
                    if r_fen not in local_reached:
                        local_reached[r_fen] = set()
                    local_reached[r_fen].update(r_moves)

                all_w_boards.update(sub_w_boards)
                all_b_boards.update(sub_b_boards)

                # Reroot child audits and failure witnesses relative to THIS node
                for sa in sub_audits:
                    local_audits.add(AuditEvent(
                        category=sa.category,
                        rule=sa.rule,
                        finding_fen=sa.finding_fen,
                        finding_memory=sa.finding_memory,
                        finding_move=sa.finding_move,
                        rule_quote=sa.rule_quote,
                        detail=sa.detail,
                        prefix_moves=(move_uci, b_move_uci) + sa.prefix_moves,
                        suffix_moves=sa.suffix_moves
                    ))

                if not sub_succ:
                    overall_success = False
                    move_branch_success = False
                    failure_categories.update(sub_fail_cats)
                    for sfw in sub_fail_wits:
                        failure_witnesses.append(Witness(
                            root_fen=sfw.root_fen,
                            root_memory=sfw.root_memory,
                            prefix=[move_uci, b_move_uci] + sfw.prefix,
                            finding_fen=sfw.finding_fen,
                            finding_memory=sfw.finding_memory,
                            finding_rule=sfw.finding_rule,
                            rule_quote=sfw.rule_quote,
                            category=sfw.category,
                            detail=sfw.detail,
                            suffix=list(sfw.suffix)
                        ))
                else:
                    if sub_l > move_branch_max_l:
                        move_branch_max_l = sub_l
                        move_branch_best_suffix = (b_move_uci,) + sub_suffix

            board.pop()

            if move_branch_success:
                total_move_l = 1 + move_branch_max_l
                if total_move_l > branch_max_l:
                    branch_max_l = total_move_l
                    best_suffix = (move_uci,) + move_branch_best_suffix

        state_stack.remove(s_key)

        # Store intrinsic DAG result in cache if no path failure
        # All audit events and witnesses stored here have prefixes relative to THIS node!
        if self.use_cache and overall_success:
            self.state_cache[s_key] = IntrinsicStateResult(
                success=True,
                intrinsic_l=branch_max_l,
                longest_line_suffix=best_suffix,
                reached_boards=local_reached,
                white_boards_in_subtree=all_w_boards,
                black_boards_in_subtree=all_b_boards,
                audit_events=local_audits,
                failure_categories=set(),
                failure_witnesses=[]
            )

        return (
            overall_success,
            branch_max_l,
            best_suffix,
            local_reached,
            all_w_boards,
            all_b_boards,
            local_audits,
            failure_categories,
            failure_witnesses
        )


def replay_and_verify_line(
    root_fen: str,
    root_memory: str,
    line_moves: List[str],
    expected_l: int,
    move_selector: Optional[Callable[[chess.Board, str], Tuple[str, List[Tuple[chess.Move, str]]]]] = None
) -> Tuple[bool, Optional[str]]:
    """
    Replays a complete line from root_fen asserting:
    1. Every White move is legal under chess rules and permitted by move_selector under active memory.
    2. Every Black move is legal under chess rules.
    3. Black transition is resolved AFTER b.push(m) on the post-reply board, matching 1.2 timing.
    4. Final White move delivers checkmate.
    5. White move count equals expected_l.
    """
    sel = move_selector if move_selector is not None else get_permitted_moves
    b = chess.Board(root_fen)
    curr_state = root_memory
    white_moves = 0

    for idx, m_uci in enumerate(line_moves):
        m = chess.Move.from_uci(m_uci)
        if b.turn == chess.WHITE:
            if m not in b.legal_moves:
                return False, f"Ply {idx} ({m_uci}): illegal White chess move in position {b.fen()}."
            rule, permitted = sel(b, curr_state)
            perm_moves = [item[0] for item in permitted]
            if m not in perm_moves:
                return False, f"Ply {idx} ({m_uci}): move not in permitted moves {[pm.uci() for pm in perm_moves]} under rule {rule} state {curr_state}."
            # Find continuation state
            for pm, nxt in permitted:
                if pm == m:
                    curr_state = nxt
                    break
            b.push(m)
            white_moves += 1
        else:
            if m not in b.legal_moves:
                return False, f"Ply {idx} ({m_uci}): illegal Black chess move in position {b.fen()}."
            b.push(m)
            # Resolve Black transition AFTER b.push(m)!
            curr_state = resolve_black_transition(curr_state, b)

    if not b.is_checkmate():
        return False, f"Line did not deliver checkmate; final FEN: {b.fen()}"
    if white_moves != expected_l:
        return False, f"White moves in line {white_moves} != expected {expected_l}"

    return True, None


def export_per_start_tsv(filepath: str, starts: List[chess.Board], results: Dict[str, Tuple[bool, int, List[str]]]):
    """
    Exports per-start.tsv:
    FEN<TAB>L<TAB>moves
    L is L(s), or '-' if start fails or incomplete.
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        for b in starts:
            fen = b.fen()
            succ, l_val, moves = results.get(fen, (False, -1, []))
            l_str = str(l_val) if succ and l_val > 0 else '-'
            moves_str = ' '.join(moves)
            f.write(f"{fen}\t{l_str}\t{moves_str}\n")


def export_reached_tsv(filepath: str, reached_boards: Dict[str, Set[str]]):
    """
    Exports reached.tsv:
    FEN<TAB>move:rule move:rule ...
    List every White move permitted on that board under any remembered state with which it occurs.
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        for b_fen in sorted(reached_boards.keys()):
            items = sorted(reached_boards[b_fen])
            items_str = ' '.join(items)
            f.write(f"{b_fen}\t{items_str}\n")


def export_measurement_md(
    filepath: str,
    total_starts_examined: int,
    starts_succeeded: int,
    max_l: Optional[int],
    mean_l: Optional[float],
    total_states_reached: int,
    failure_counts: Dict[str, int],
    gap_counts: Dict[str, int],
    one_move_counts: Dict[str, int],
    continuation_counts: Dict[str, int],
    threefold_possible: bool,
    is_complete: bool,
    witnesses: List[Witness],
    longest_witness: Optional[Witness],
    cache_evictions_count: int = 0
):
    """Writes measurement.md with exact indicators, summary table, and witnesses."""
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("# Measurement Report: KQK Knight Follow\n\n")
        f.write("## 1. Summary Indicators\n\n")
        f.write("| Indicator | Result |\n")
        f.write("| --- | --- |\n")
        f.write(f"| Legal starting positions examined | {total_starts_examined} |\n")
        f.write(f"| Starts that mate under every choice and reply | {starts_succeeded} |\n")
        max_str = str(max_l) if max_l is not None and is_complete and starts_succeeded == total_starts_examined else ""
        mean_str = f"{mean_l:.9f}" if mean_l is not None and is_complete and starts_succeeded == total_starts_examined else ""
        f.write(f"| Maximum L(s) | {max_str} |\n")
        f.write(f"| Mean L(s), each start weighted once, to nine decimals | {mean_str} |\n")
        f.write(f"| States reached (board together with remembered state) | {total_states_reached} |\n")

        # Failure types
        if failure_counts:
            fail_str = "; ".join(f"{k}: {v}" for k, v in sorted(failure_counts.items()))
        else:
            fail_str = "0"
        f.write(f"| Failure types and number of affected starts | {fail_str} |\n")

        # Gap results
        if gap_counts:
            gap_str = "; ".join(f"{k}: {v}" for k, v in sorted(gap_counts.items()))
        else:
            gap_str = "0"
        f.write(f"| Instruction-gap results, rules and affected starts | {gap_str} |\n")

        # One-move anomalies
        if one_move_counts:
            one_str = "; ".join(f"{k}: {v}" for k, v in sorted(one_move_counts.items()))
        else:
            one_str = "0"
        f.write(f"| Rules marked as one-move rules that gave no move or several | {one_str} |\n")

        # Continuation ending moves
        if continuation_counts:
            cont_str = "; ".join(f"{k}: {v}" for k, v in sorted(continuation_counts.items()))
        else:
            cont_str = "0"
        f.write(f"| Moves that end the game under a rule whose text requires a Black reply and a continuation | {cont_str} |\n")

        f.write(f"| Threefold repetition possible? | {'Yes' if threefold_possible else 'No'} |\n")
        f.write(f"| Exhaustive run complete? | {'Yes' if is_complete else 'No'} |\n")
        f.write(f"| Cache boundary evictions | {cache_evictions_count} |\n\n")

        f.write("## 2. Witnesses\n\n")
        if witnesses:
            for w in witnesses:
                f.write(w.format_report() + "\n")
        else:
            f.write("No failure, gap, or anomaly witnesses recorded.\n\n")

        f.write("## 3. Longest Mating Line\n\n")
        if longest_witness and is_complete and starts_succeeded == total_starts_examined:
            line_str = ' '.join(longest_witness.replayable_line())
            f.write(f"- **Starting FEN:** `{longest_witness.root_fen}`\n")
            f.write(f"- **Max Length L(s):** {max_l}\n")
            f.write(f"- **Complete Replayable Line:** `{line_str}`\n\n")
        else:
            f.write("Longest line undefined or run incomplete.\n\n")

        f.write("## 4. Reproduction Commands\n\n")
        f.write("```bash\n")
        f.write("python3 /work/controls_v4.py\n")
        f.write("python3 /work/measure_v4.py --full-run\n")
        f.write("```\n")


def execute_run(
    starts: List[chess.Board],
    output_dir: str,
    is_full: bool = False,
    max_count: Optional[int] = None,
    engine: Optional[UnifiedMeasurementEngine] = None,
    max_cache_size: int = 20000
):
    """
    Executes measurement run across starts with bounded memoization and safe exception handling.
    """
    os.makedirs(output_dir, exist_ok=True)
    total = len(starts) if max_count is None else min(len(starts), max_count)
    mode_str = "FULL EXHAUSTIVE ENUMERATION" if is_full else f"BOUNDED RUN (limit {total})"
    print(f"=== Starting {mode_str} on {total} positions ===", flush=True)
    print(f"Output directory: {output_dir}", flush=True)

    if engine is None:
        engine = UnifiedMeasurementEngine(use_cache=True, max_cache_size=max_cache_size)
    start_time = time.time()

    per_start_results: Dict[str, Tuple[bool, int, List[str]]] = {}

    # Deduplicated start tracking sets
    affected_starts_by_failure: Dict[str, Set[str]] = {}
    affected_starts_by_gap: Dict[str, Set[str]] = {}
    affected_starts_by_onemove: Dict[str, Set[str]] = {}
    affected_starts_by_continuation: Dict[str, Set[str]] = {}

    witnesses_by_category: Dict[str, Witness] = {}
    longest_witness: Optional[Witness] = None
    longest_line_valid = True
    longest_line_error: Optional[str] = None
    max_l_observed = 0
    total_l_sum = 0
    threefold_possible = False

    # Incremental file paths
    partial_per_start_path = os.path.join(output_dir, "per-start.tsv")
    partial_f = open(partial_per_start_path, 'w', encoding='utf-8')
    progress_json_path = os.path.join(output_dir, "progress.json")
    summary_json_path = os.path.join(output_dir, "summary.json")

    interrupted = False
    interrupted_reason = ""

    try:
        for idx, b in enumerate(starts[:total]):
            fen = b.fen()
            rule, permitted = engine.move_selector(b, 'START')
            moves_list = [m[0].uci() for m in permitted]

            succ, l_val, suffix, reached, audits, fail_cats, fail_wits = engine.evaluate_start(b, 'START', max_white_moves=50)
            per_start_results[fen] = (succ, l_val, moves_list)

            # Flush incremental partial per-start line
            l_str = str(l_val) if succ and l_val > 0 else '-'
            partial_f.write(f"{fen}\t{l_str}\t{' '.join(moves_list)}\n")
            if (idx + 1) % 500 == 0:
                partial_f.flush()

            # Bounded memoization: Check completed-root boundary eviction
            engine.check_and_evict_cache()

            if succ:
                total_l_sum += l_val
                if l_val > max_l_observed:
                    max_l_observed = l_val
                    full_line = list(suffix)
                    # Verify longest line
                    ok, replay_err = replay_and_verify_line(fen, 'START', full_line, l_val, move_selector=engine.move_selector)
                    if not ok:
                        longest_line_valid = False
                        longest_line_error = replay_err
                        print(f"[FATAL ERROR] Longest line verification failed for {fen}: {replay_err}", flush=True)
                        if 'LONGEST_LINE_REPLAY_FAILED' not in affected_starts_by_failure:
                            affected_starts_by_failure['LONGEST_LINE_REPLAY_FAILED'] = set()
                        affected_starts_by_failure['LONGEST_LINE_REPLAY_FAILED'].add(fen)
                    else:
                        longest_witness = Witness(
                            root_fen=fen,
                            root_memory='START',
                            prefix=[],
                            finding_fen=b.board_fen(),
                            finding_memory='START',
                            finding_rule=rule,
                            rule_quote=VERBATIM_RULE_QUOTATIONS.get(rule, ''),
                            category='LONGEST_LINE',
                            detail=f"Longest mating line: {l_val} White moves.",
                            suffix=full_line
                        )
            else:
                for fcat in fail_cats:
                    if fcat not in affected_starts_by_failure:
                        affected_starts_by_failure[fcat] = set()
                    affected_starts_by_failure[fcat].add(fen)
                    if fcat in ('THREEFOLD_WHITE', 'THREEFOLD_BLACK'):
                        threefold_possible = True

                for fwit in fail_wits:
                    if fwit.category not in witnesses_by_category:
                        witnesses_by_category[fwit.category] = fwit

            # Deduplicate audit events by root FEN
            for ev in audits:
                if ev.category == 'GAP':
                    if ev.rule not in affected_starts_by_gap:
                        affected_starts_by_gap[ev.rule] = set()
                    affected_starts_by_gap[ev.rule].add(fen)
                elif ev.category == 'ONE_MOVE_ANOMALY':
                    if ev.rule not in affected_starts_by_onemove:
                        affected_starts_by_onemove[ev.rule] = set()
                    affected_starts_by_onemove[ev.rule].add(fen)
                elif ev.category in ('CONTINUATION_CHECKMATE', 'CONTINUATION_STALEMATE'):
                    if ev.rule not in affected_starts_by_continuation:
                        affected_starts_by_continuation[ev.rule] = set()
                    affected_starts_by_continuation[ev.rule].add(fen)

                # Save witness for non-zero audit categories
                if ev.category not in witnesses_by_category:
                    witnesses_by_category[ev.category] = Witness(
                        root_fen=fen,
                        root_memory='START',
                        prefix=list(ev.prefix_moves),
                        finding_fen=ev.finding_fen,
                        finding_memory=ev.finding_memory,
                        finding_rule=ev.rule,
                        rule_quote=ev.rule_quote,
                        category=ev.category,
                        detail=ev.detail,
                        suffix=list(ev.suffix_moves)
                    )

            # Periodic progress reporting
            if (idx + 1) % 1000 == 0 or (idx + 1) == total:
                elapsed = time.time() - start_time
                rate = (idx + 1) / elapsed if elapsed > 0 else 0
                peak_rss = get_peak_rss_mb()
                succeeded_so_far = sum(1 for f in per_start_results if per_start_results[f][0])
                print(
                    f"[{idx + 1}/{total}] {((idx + 1)*100)/total:.1f}% | "
                    f"Elapsed: {elapsed:.1f}s ({rate:.1f} starts/s) | "
                    f"Succeeded: {succeeded_so_far} | "
                    f"States: {len(engine.states_reached)} | "
                    f"Cache: {len(engine.state_cache)} | "
                    f"Evictions: {engine.cache_evictions_count} | "
                    f"Peak RSS: {peak_rss:.1f} MiB",
                    flush=True
                )

                prog_data = {
                    "timestamp": time.time(),
                    "status": "COMPLETED" if (idx + 1) == total else "IN_PROGRESS",
                    "starts_examined": idx + 1,
                    "total_starts": total,
                    "starts_succeeded": succeeded_so_far,
                    "states_reached_count": len(engine.states_reached),
                    "state_cache_size": len(engine.state_cache),
                    "cache_evictions_count": engine.cache_evictions_count,
                    "global_reached_boards_count": len(engine.reached_boards),
                    "peak_rss_mb": peak_rss,
                    "elapsed_seconds": elapsed,
                    "rate_starts_per_sec": rate
                }
                with open(progress_json_path, 'w', encoding='utf-8') as pf:
                    json.dump(prog_data, pf, indent=2)

    except (Exception, KeyboardInterrupt) as exc:
        interrupted = True
        interrupted_reason = str(exc)
        print(f"\n[FATAL] Execution interrupted: {exc}", flush=True)

    finally:
        partial_f.flush()
        partial_f.close()

    elapsed_total = time.time() - start_time
    succeeded_count = sum(1 for fen in per_start_results if per_start_results[fen][0])

    failure_counts = {k: len(v) for k, v in affected_starts_by_failure.items()}
    gap_counts = {k: len(v) for k, v in affected_starts_by_gap.items()}
    one_move_counts = {k: len(v) for k, v in affected_starts_by_onemove.items()}
    continuation_counts = {k: len(v) for k, v in affected_starts_by_continuation.items()}

    is_complete = is_full and (total == len(starts)) and not interrupted and longest_line_valid
    is_fully_successful = is_complete and (succeeded_count == total) and longest_line_valid

    max_l = max_l_observed if is_fully_successful else None
    mean_l = (total_l_sum / total) if is_fully_successful else None

    # Write final reached.tsv and measurement.md in output_dir
    export_reached_tsv(os.path.join(output_dir, "reached.tsv"), engine.reached_boards)
    export_measurement_md(
        filepath=os.path.join(output_dir, "measurement.md"),
        total_starts_examined=len(per_start_results),
        starts_succeeded=succeeded_count,
        max_l=max_l,
        mean_l=mean_l,
        total_states_reached=len(engine.states_reached),
        failure_counts=failure_counts,
        gap_counts=gap_counts,
        one_move_counts=one_move_counts,
        continuation_counts=continuation_counts,
        threefold_possible=threefold_possible,
        is_complete=is_complete,
        witnesses=list(witnesses_by_category.values()),
        longest_witness=longest_witness,
        cache_evictions_count=engine.cache_evictions_count
    )

    # Exact-sum summary.json
    summary_data = {
        "status": "INTERRUPTED" if interrupted else ("COMPLETED" if is_complete else "BOUNDED"),
        "interrupted_reason": interrupted_reason if interrupted else None,
        "is_complete": is_complete,
        "is_fully_successful": is_fully_successful,
        "total_starts_examined": len(per_start_results),
        "total_starts_in_domain": len(starts),
        "starts_succeeded": succeeded_count,
        "starts_failed": len(per_start_results) - succeeded_count,
        "total_l_sum": total_l_sum if is_fully_successful else None,
        "mean_l_exact": f"{mean_l:.9f}" if is_fully_successful and mean_l is not None else None,
        "max_l": max_l,
        "longest_line_valid": longest_line_valid,
        "longest_line_error": longest_line_error,
        "states_reached_count": len(engine.states_reached),
        "reached_boards_count": len(engine.reached_boards),
        "state_cache_size": len(engine.state_cache),
        "max_cache_size": engine.max_cache_size,
        "cache_evictions_count": engine.cache_evictions_count,
        "failure_counts": failure_counts,
        "gap_counts": gap_counts,
        "one_move_counts": one_move_counts,
        "continuation_counts": continuation_counts,
        "threefold_possible": threefold_possible,
        "peak_rss_mb": get_peak_rss_mb(),
        "elapsed_seconds": elapsed_total
    }
    with open(summary_json_path, 'w', encoding='utf-8') as sf:
        json.dump(summary_data, sf, indent=2)

    # If full run completed and fully successful, copy to /work root
    if is_full and is_complete and is_fully_successful:
        shutil.copyfile(os.path.join(output_dir, "per-start.tsv"), "/work/per-start.tsv")
        shutil.copyfile(os.path.join(output_dir, "reached.tsv"), "/work/reached.tsv")
        shutil.copyfile(os.path.join(output_dir, "measurement.md"), "/work/measurement.md")
        shutil.copyfile(os.path.join(output_dir, "summary.json"), "/work/summary.json")

    status_word = "INTERRUPTED" if interrupted else "Complete"
    print(f"\nRun {status_word} in {elapsed_total:.2f}s. Peak RSS: {get_peak_rss_mb():.1f} MiB. Cache evictions: {engine.cache_evictions_count}.", flush=True)


def main():
    parser = argparse.ArgumentParser(description="KQK Knight Follow Exhaustive Measurement Engine v4")
    parser.add_argument("--full-run", action="store_true", help="Execute complete exhaustive measurement on all 144,508 starts into /work/output/full-v4")
    parser.add_argument("--smoke", type=int, default=0, help="Run bounded smoke check on N starts")
    parser.add_argument("--sample-varied", type=int, default=0, help="Sample N starts evenly across the full domain")
    parser.add_argument("--max-cache-size", type=int, default=20000, help="Memoization cache entry capacity before completed-root eviction")
    parser.add_argument("--output-dir", type=str, default="", help="Custom output directory")
    args = parser.parse_args()

    starts = generate_all_legal_starts()
    print(f"Domain generated: {len(starts)} legal KQK starting positions.", flush=True)

    if args.full_run:
        out_dir = args.output_dir if args.output_dir else "/work/output/full-v4"
        execute_run(starts, output_dir=out_dir, is_full=True, max_cache_size=args.max_cache_size)
    elif args.smoke > 0:
        out_dir = args.output_dir if args.output_dir else "/work/output/smoke"
        execute_run(starts, output_dir=out_dir, is_full=False, max_count=args.smoke, max_cache_size=args.max_cache_size)
    elif args.sample_varied > 0:
        step = max(1, len(starts) // args.sample_varied)
        varied_sample = starts[::step][:args.sample_varied]
        out_dir = args.output_dir if args.output_dir else "/work/output/sample_varied"
        print(f"Sampling {len(varied_sample)} starts evenly spaced across domain (step={step})...", flush=True)
        execute_run(varied_sample, output_dir=out_dir, is_full=False, max_count=len(varied_sample), max_cache_size=args.max_cache_size)
    else:
        print("Usage: python3 /work/measure_v4.py --full-run OR --smoke N OR --sample-varied N", flush=True)
        print("Awaiting Git freeze before executing --full-run.", flush=True)


if __name__ == '__main__':
    main()
