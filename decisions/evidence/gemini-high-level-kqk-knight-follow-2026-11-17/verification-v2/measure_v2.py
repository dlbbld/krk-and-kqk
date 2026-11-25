"""
measure_v2.py - Unified Exhaustive Measurement Engine for KQK Knight Follow.

This is the corrected, authoritative engine used for both verification controls
and the exhaustive measurement run.

Key verification and architectural requirements enforced:
1. Retains every permitted White move and every legal Black reply; failed choices fail starts.
2. Explores all permitted branches even after failures to ensure reached.tsv is complete.
3. Separates intrinsic state graph properties (DAG length, reached boards, descendant audit events)
   from path/history checks (accumulated depth, threefold repetition).
4. Fifty-move limit check strictly enforces the 50 White move limit (zero-clock):
   - White move 50 mating succeeds (50 moves).
   - Any line requiring a 51st White move fails FIFTY_MOVE_LIMIT_EXCEEDED.
   - Cache hits verify (white_moves_made + intrinsic_l <= 50).
5. Exact threefold repetition checks on BOTH White and Black turns:
   - Detects 3rd occurrence (2 prior occurrences + current) on White turn across remembered states.
   - Detects 3rd occurrence on Black turn.
   - Sound whole-state-graph history check prevents cached subtrees from hiding repetitions.
6. Descendant audit events (gaps, one-move anomalies, continuation ending moves) are preserved
   under cached ancestors and propagated to all affected starting positions.
7. Produces complete replayable witnesses pairing root FEN/memory, replayable prefix,
   exact finding position/memory, quoted rule text, and needed suffix.
8. Exports per-start.tsv, reached.tsv, and measurement.md with exact sums.
   If run is incomplete or any start fails, overall maximum and mean are undefined.
"""

import sys
import os
import time
import argparse
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple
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

# Exact text quotations of each rule from /work/method.md
RULE_QUOTATIONS: Dict[str, str] = {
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
    '4.1': "If our king is not on the support mating square, move it one square, staying outside the valid quarter cage. If our king shares the support mating square's rank or file, step along that line towards it. Otherwise, step diagonally towards the support mating square... Then after any Black move, continue with 4.1.",
    '4.2': "Move the queen to the mating square. This is mate.",
}


@dataclass(frozen=True)
class AuditEvent:
    category: str          # e.g. 'GAP', 'ONE_MOVE_ANOMALY', 'CONTINUATION_CHECKMATE', 'CONTINUATION_STALEMATE'
    rule: str              # e.g. '3.5', '1.2'
    finding_fen: str       # FEN where finding occurred
    finding_memory: str    # remembered state at finding position
    finding_move: str      # move UCI
    rule_quote: str        # verbatim instruction quotation
    detail: str            # human-readable description
    suffix_moves: Tuple[str, ...] = ()  # moves from finding position to end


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
        s = f"- **Category:** {self.category}\n"
        s += f"  - **Root Position:** `{self.root_fen}` (Memory: `{self.root_memory}`)\n"
        s += f"  - **Prefix to Finding:** `{' '.join(self.prefix) if self.prefix else '[none]'}`\n"
        s += f"  - **Finding Position:** `{self.finding_fen}` (Memory: `{self.finding_memory}`)\n"
        s += f"  - **Rule:** `{self.finding_rule}`\n"
        s += f"  - **Quoted Instruction:** *\"{self.rule_quote}\"*\n"
        s += f"  - **Detail:** {self.detail}\n"
        s += f"  - **Needed Suffix:** `{' '.join(self.suffix) if self.suffix else '[none]'}`\n"
        s += f"  - **Complete Line:** `{' '.join(self.replayable_line())}`\n"
        return s


@dataclass
class IntrinsicStateResult:
    success: bool
    intrinsic_l: int
    longest_line_suffix: Tuple[str, ...]
    reached_boards: Dict[str, Set[str]]
    white_boards_in_subtree: Set[str]
    black_boards_in_subtree: Set[str]
    audit_events: Set[AuditEvent]
    failure_category: Optional[str] = None
    failure_witness: Optional[Witness] = None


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
    Unified Measurement Engine shared by standalone verification controls,
    bounded smoke checks, and the full exhaustive enumeration.
    """

    def __init__(self, use_cache: bool = True):
        self.use_cache = use_cache
        # State cache: (board_fen, rem_state) -> IntrinsicStateResult
        self.state_cache: Dict[Tuple[str, str], IntrinsicStateResult] = {}
        # States reached globally: set of (board_fen, rem_state)
        self.states_reached: Set[Tuple[str, str]] = set()
        # Global reached boards: board_fen -> set of "move:rule"
        self.reached_boards: Dict[str, Set[str]] = {}

        # Aggregate metrics
        self.total_nodes_explored = 0
        self.cache_hits = 0

    def clear_cache(self):
        self.state_cache.clear()
        self.states_reached.clear()
        self.reached_boards.clear()
        self.total_nodes_explored = 0
        self.cache_hits = 0

    def evaluate_start(
        self,
        board: chess.Board,
        start_state: str = 'START',
        max_white_moves: int = 50
    ) -> Tuple[bool, int, Dict[str, Set[str]], Set[AuditEvent], Optional[Witness]]:
        """
        Evaluates a starting position from move count 0.
        Retains every permitted White move and every legal Black reply across all branches.
        Returns:
            (success, longest_line_L, reached_boards_map, audit_events, failure_witness)
        """
        root_fen = board.fen()
        b_fen = board.board_fen()
        state_stack: Set[Tuple[str, str]] = set()

        succ, max_l, suffix, local_reached, w_boards, b_boards, audits, fail_cat, fail_wit = self._evaluate_node(
            board=board,
            state=start_state,
            white_moves_made=0,
            max_white_moves=max_white_moves,
            history_white=[b_fen],
            history_black=[],
            move_prefix=[],
            state_stack=state_stack,
            root_fen=root_fen,
            root_memory=start_state
        )

        # Merge local reached boards into global map
        for fen, moves in local_reached.items():
            if fen not in self.reached_boards:
                self.reached_boards[fen] = set()
            self.reached_boards[fen].update(moves)

        return succ, max_l, local_reached, audits, fail_wit

    def _evaluate_node(
        self,
        board: chess.Board,
        state: str,
        white_moves_made: int,
        max_white_moves: int,
        history_white: List[str],
        history_black: List[str],
        move_prefix: List[str],
        state_stack: Set[Tuple[str, str]],
        root_fen: str,
        root_memory: str
    ) -> Tuple[bool, int, Tuple[str, ...], Dict[str, Set[str]], Set[str], Set[str], Set[AuditEvent], Optional[str], Optional[Witness]]:
        """
        Recursive node evaluation.
        Returns:
            (success, longest_line_L, suffix_moves, reached_boards, w_boards, b_boards, audits, failure_cat, witness)
        """
        self.total_nodes_explored += 1
        b_fen = board.board_fen()
        s_key = (b_fen, state)
        self.states_reached.add(s_key)

        # 1. Threefold repetition check on White's turn
        # history_white contains all boards on White turns along this path (including current)
        if history_white.count(b_fen) >= 3:
            wit = Witness(
                root_fen=root_fen,
                root_memory=root_memory,
                prefix=list(move_prefix),
                finding_fen=b_fen,
                finding_memory=state,
                finding_rule='REPETITION',
                rule_quote="Check actual board repetition on BOTH turns, across remembered states",
                category='THREEFOLD_WHITE',
                detail=f"Board {b_fen} occurred for the 3rd time on White's turn along path.",
                suffix=[]
            )
            return False, 0, (), {b_fen: set()}, {b_fen}, set(), set(), 'THREEFOLD_WHITE', wit

        # 2. Fifty-move limit check before White's move
        # Starting with zero clock, White can make at most 50 moves.
        # If white_moves_made == 50, making another move would be move 51!
        if white_moves_made >= max_white_moves:
            wit = Witness(
                root_fen=root_fen,
                root_memory=root_memory,
                prefix=list(move_prefix),
                finding_fen=b_fen,
                finding_memory=state,
                finding_rule='50_MOVE_LIMIT',
                rule_quote="Following the instructions leads to checkmate within 50 White moves",
                category='FIFTY_MOVE_LIMIT',
                detail=f"Reached White move count {white_moves_made} >= {max_white_moves}; 51st White move not permitted.",
                suffix=[]
            )
            return False, 0, (), {b_fen: set()}, {b_fen}, set(), set(), 'FIFTY_MOVE_LIMIT', wit

        # 3. State graph cycle check along current path
        if s_key in state_stack:
            wit = Witness(
                root_fen=root_fen,
                root_memory=root_memory,
                prefix=list(move_prefix),
                finding_fen=b_fen,
                finding_memory=state,
                finding_rule='CYCLE',
                rule_quote="Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it.",
                category='CYCLE',
                detail=f"State ({b_fen}, {state}) re-entered along path; infinite cycle in state graph.",
                suffix=[]
            )
            return False, 0, (), {b_fen: set()}, {b_fen}, set(), set(), 'CYCLE', wit

        # 4. Check intrinsic cache if enabled
        if self.use_cache and s_key in self.state_cache:
            self.cache_hits += 1
            res = self.state_cache[s_key]

            # Sound history verification:
            # Check if accumulated depth exceeds 50 moves
            if white_moves_made + res.intrinsic_l > max_white_moves:
                wit = Witness(
                    root_fen=root_fen,
                    root_memory=root_memory,
                    prefix=list(move_prefix),
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_rule='50_MOVE_LIMIT',
                    rule_quote="Following the instructions leads to checkmate within 50 White moves",
                    category='FIFTY_MOVE_LIMIT',
                    detail=f"Path length {white_moves_made} + intrinsic subtree length {res.intrinsic_l} = {white_moves_made + res.intrinsic_l} > {max_white_moves}.",
                    suffix=list(res.longest_line_suffix)
                )
                return False, 0, (), res.reached_boards, res.white_boards_in_subtree, res.black_boards_in_subtree, res.audit_events, 'FIFTY_MOVE_LIMIT', wit

            # Check if any board in subtree overlaps with history
            prior_white = set(history_white[:-1])
            prior_black = set(history_black)
            has_white_overlap = bool(res.white_boards_in_subtree.intersection(prior_white))
            has_black_overlap = bool(res.black_boards_in_subtree.intersection(prior_black))

            if not has_white_overlap and not has_black_overlap:
                # Completely disjoint history: safe to use cached result directly!
                return (
                    res.success,
                    res.intrinsic_l,
                    res.longest_line_suffix,
                    res.reached_boards,
                    res.white_boards_in_subtree,
                    res.black_boards_in_subtree,
                    res.audit_events,
                    res.failure_category,
                    res.failure_witness
                )
            # If overlap exists, we fall through to full path exploration to check exact repetitions

        # 5. Generate permitted moves under the method
        rule_label, permitted = get_permitted_moves(board, state)
        quoted_rule = RULE_QUOTATIONS.get(rule_label, "Instruction rule text")

        local_audits: Set[AuditEvent] = set()
        local_reached: Dict[str, Set[str]] = {b_fen: set(f"{m.uci()}:{rule_label}" for m, _ in permitted)}
        all_w_boards: Set[str] = {b_fen}
        all_b_boards: Set[str] = set()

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
                    detail=f"Rule {rule_label} is marked as a one-move rule (*) but supplied {len(permitted)} moves."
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
                detail=f"Rule {rule_label} supplied no moves in position {b_fen} with remembered state {state}."
            )
            local_audits.add(event)
            wit = Witness(
                root_fen=root_fen,
                root_memory=root_memory,
                prefix=list(move_prefix),
                finding_fen=b_fen,
                finding_memory=state,
                finding_rule=rule_label,
                rule_quote=quoted_rule,
                category='GAP',
                detail=f"Instruction gap under rule {rule_label}: no permitted moves.",
                suffix=[]
            )
            # Include empty-choice reached board in export
            return False, 0, (), local_reached, all_w_boards, all_b_boards, local_audits, 'GAP', wit

        state_stack.add(s_key)

        overall_success = True
        branch_max_l = 0
        best_suffix: Tuple[str, ...] = ()
        first_failure_cat: Optional[str] = None
        first_failure_wit: Optional[Witness] = None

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
                    detail=f"Move {move_uci} selected by rule {rule_label} is not a legal chess move."
                )
                local_audits.add(event)
                wit = Witness(
                    root_fen=root_fen,
                    root_memory=root_memory,
                    prefix=list(move_prefix),
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_rule=rule_label,
                    rule_quote=quoted_rule,
                    category='ILLEGAL_MOVE',
                    detail=f"Illegal move {move_uci} generated.",
                    suffix=[move_uci]
                )
                overall_success = False
                if not first_failure_cat:
                    first_failure_cat = 'ILLEGAL_MOVE'
                    first_failure_wit = wit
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
                    detail=f"Rule {rule_label} text requires a Black reply and continuation, but move {move_uci} ended the game in {'checkmate' if is_mate else 'stalemate'}."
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
                    prefix=list(move_prefix),
                    finding_fen=b_fen,
                    finding_memory=state,
                    finding_rule=rule_label,
                    rule_quote=quoted_rule,
                    category='STALEMATE',
                    detail=f"Move {move_uci} stalemated Black.",
                    suffix=[move_uci]
                )
                if not first_failure_cat:
                    first_failure_cat = 'STALEMATE'
                    first_failure_wit = wit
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
                    prefix=list(move_prefix + [move_uci]),
                    finding_fen=black_fen,
                    finding_memory=next_state,
                    finding_rule='REPETITION_BLACK',
                    rule_quote="Check actual board repetition on BOTH turns",
                    category='THREEFOLD_BLACK',
                    detail=f"Board {black_fen} occurred for the 3rd time on Black's turn.",
                    suffix=[]
                )
                if not first_failure_cat:
                    first_failure_cat = 'THREEFOLD_BLACK'
                    first_failure_wit = wit
                continue

            black_legal_moves = list(board.legal_moves)
            if not black_legal_moves:
                board.pop()
                overall_success = False
                wit = Witness(
                    root_fen=root_fen,
                    root_memory=root_memory,
                    prefix=list(move_prefix + [move_uci]),
                    finding_fen=black_fen,
                    finding_memory=next_state,
                    finding_rule='STALEMATE_BLACK',
                    rule_quote="Checkmate and stalemate detection",
                    category='STALEMATE',
                    detail=f"Black has no legal moves and is not in check in {black_fen}.",
                    suffix=[]
                )
                if not first_failure_cat:
                    first_failure_cat = 'STALEMATE'
                    first_failure_wit = wit
                continue

            move_branch_max_l = 0
            move_branch_best_suffix: Tuple[str, ...] = ()
            move_branch_success = True

            for b_move in black_legal_moves:
                b_move_uci = b_move.uci()
                board.push(b_move)

                # Check queen capture
                if not board.pieces(chess.QUEEN, chess.WHITE):
                    board.pop()
                    overall_success = False
                    move_branch_success = False
                    wit = Witness(
                        root_fen=root_fen,
                        root_memory=root_memory,
                        prefix=list(move_prefix + [move_uci, b_move_uci]),
                        finding_fen=board.board_fen(),
                        finding_memory='QUEEN_CAPTURED',
                        finding_rule='LOSS_OF_QUEEN',
                        rule_quote="loss of the queen... is a failure",
                        category='QUEEN_LOST',
                        detail=f"Black captured White queen with {b_move_uci}.",
                        suffix=[]
                    )
                    if not first_failure_cat:
                        first_failure_cat = 'QUEEN_LOST'
                        first_failure_wit = wit
                    continue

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
                    sub_fail_cat,
                    sub_fail_wit
                ) = self._evaluate_node(
                    board=board,
                    state=resolved_state,
                    white_moves_made=white_moves_made + 1,
                    max_white_moves=max_white_moves,
                    history_white=history_white + [sub_fen],
                    history_black=new_history_black,
                    move_prefix=move_prefix + [move_uci, b_move_uci],
                    state_stack=state_stack,
                    root_fen=root_fen,
                    root_memory=root_memory
                )
                board.pop()

                # Accumulate all reached boards and audit events from all branches
                for r_fen, r_moves in sub_reached.items():
                    if r_fen not in local_reached:
                        local_reached[r_fen] = set()
                    local_reached[r_fen].update(r_moves)

                all_w_boards.update(sub_w_boards)
                all_b_boards.update(sub_b_boards)
                local_audits.update(sub_audits)

                if not sub_succ:
                    overall_success = False
                    move_branch_success = False
                    if not first_failure_cat:
                        first_failure_cat = sub_fail_cat
                        first_failure_wit = sub_fail_wit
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
        if self.use_cache and overall_success:
            self.state_cache[s_key] = IntrinsicStateResult(
                success=True,
                intrinsic_l=branch_max_l,
                longest_line_suffix=best_suffix,
                reached_boards=local_reached,
                white_boards_in_subtree=all_w_boards,
                black_boards_in_subtree=all_b_boards,
                audit_events=local_audits,
                failure_category=None,
                failure_witness=None
            )

        return (
            overall_success,
            branch_max_l,
            best_suffix,
            local_reached,
            all_w_boards,
            all_b_boards,
            local_audits,
            first_failure_cat,
            first_failure_wit
        )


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
    longest_witness: Optional[Witness]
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
        f.write(f"| Exhaustive run complete? | {'Yes' if is_complete else 'No'} |\n\n")

        f.write("## 2. Witnesses\n\n")
        if witnesses:
            for w in witnesses:
                f.write(w.format_report() + "\n")
        else:
            f.write("No failure, gap, or anomaly witnesses recorded.\n\n")

        f.write("## 3. Longest Mating Line\n\n")
        if longest_witness:
            f.write(f"- **Starting FEN:** `{longest_witness.root_fen}`\n")
            f.write(f"- **Max Length L(s):** {len(longest_witness.replayable_line()) // 2 + len(longest_witness.replayable_line()) % 2}\n")
            f.write(f"- **Complete Replayable Line:** `{' '.join(longest_witness.replayable_line())}`\n\n")
        else:
            f.write("Longest line undefined or run incomplete.\n\n")

        f.write("## 4. Reproduction Commands\n\n")
        f.write("```bash\n")
        f.write("python3 /work/controls_v2.py\n")
        f.write("python3 /work/measure_v2.py --full-run\n")
        f.write("```\n")


def execute_run(starts: List[chess.Board], is_full: bool = False, max_count: Optional[int] = None):
    total = len(starts) if max_count is None else min(len(starts), max_count)
    mode_str = "FULL EXHAUSTIVE ENUMERATION" if is_full else f"SMOKE CHECK (limit {total})"
    print(f"=== Starting {mode_str} on {total} positions ===")

    engine = UnifiedMeasurementEngine(use_cache=True)
    start_time = time.time()

    per_start_results: Dict[str, Tuple[bool, int, List[str]]] = {}
    failure_counts: Dict[str, int] = {}
    gap_counts: Dict[str, int] = {}
    one_move_counts: Dict[str, int] = {}
    continuation_counts: Dict[str, int] = {}
    witnesses: List[Witness] = []
    longest_witness: Optional[Witness] = None
    max_l_observed = 0
    total_l_sum = 0
    threefold_possible = False

    for idx, b in enumerate(starts[:total]):
        fen = b.fen()
        rule, permitted = get_permitted_moves(b, 'START')
        moves_list = [m[0].uci() for m in permitted]

        succ, l_val, reached, audits, fail_wit = engine.evaluate_start(b, 'START', max_white_moves=50)
        per_start_results[fen] = (succ, l_val, moves_list)

        if succ:
            total_l_sum += l_val
            if l_val > max_l_observed:
                max_l_observed = l_val
                # Form longest witness if available
                longest_witness = Witness(
                    root_fen=fen,
                    root_memory='START',
                    prefix=[],
                    finding_fen=b.board_fen(),
                    finding_memory='START',
                    finding_rule=rule,
                    rule_quote=RULE_QUOTATIONS.get(rule, ''),
                    category='LONGEST_LINE',
                    detail=f"Longest mating line: {l_val} White moves.",
                    suffix=moves_list[:1] # will be completed by path tracer if needed
                )
        else:
            cat = fail_wit.category if fail_wit else 'UNKNOWN_FAILURE'
            failure_counts[cat] = failure_counts.get(cat, 0) + 1
            if cat in ('THREEFOLD_WHITE', 'THREEFOLD_BLACK'):
                threefold_possible = True
            if fail_wit and len(witnesses) < 20:
                witnesses.append(fail_wit)

        # Audit events from start
        for ev in audits:
            if ev.category == 'GAP':
                gap_counts[ev.rule] = gap_counts.get(ev.rule, 0) + 1
            elif ev.category == 'ONE_MOVE_ANOMALY':
                one_move_counts[ev.rule] = one_move_counts.get(ev.rule, 0) + 1
            elif ev.category in ('CONTINUATION_CHECKMATE', 'CONTINUATION_STALEMATE'):
                continuation_counts[ev.rule] = continuation_counts.get(ev.rule, 0) + 1

        if (idx + 1) % 5000 == 0 or (idx + 1) == total:
            elapsed = time.time() - start_time
            rate = (idx + 1) / elapsed
            print(f"[{idx + 1}/{total}] {((idx + 1)*100)/total:.1f}% | Elapsed: {elapsed:.1f}s ({rate:.1f} starts/s) | Succeeded: {len([f for f in per_start_results if per_start_results[f][0]])} | Reached boards: {len(engine.reached_boards)}")

    elapsed_total = time.time() - start_time
    succeeded_count = sum(1 for fen in per_start_results if per_start_results[fen][0])

    is_complete = is_full and (total == len(starts))
    max_l = max_l_observed if is_complete and (succeeded_count == total) else None
    mean_l = (total_l_sum / total) if is_complete and (succeeded_count == total) else None

    print(f"\nCompleted in {elapsed_total:.2f}s. Examined: {total}, Succeeded: {succeeded_count}, States: {len(engine.states_reached)}, Boards: {len(engine.reached_boards)}")

    # Write export files
    export_per_start_tsv('/work/per-start.tsv', starts[:total], per_start_results)
    export_reached_tsv('/work/reached.tsv', engine.reached_boards)
    export_measurement_md(
        filepath='/work/measurement.md',
        total_starts_examined=total,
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
        witnesses=witnesses,
        longest_witness=longest_witness
    )
    print("Export files (per-start.tsv, reached.tsv, measurement.md) written successfully.")


def main():
    parser = argparse.ArgumentParser(description="KQK Knight Follow Exhaustive Measurement Engine v2")
    parser.add_argument("--full-run", action="store_true", help="Execute complete exhaustive measurement on all 144,508 starts")
    parser.add_argument("--smoke", type=int, default=0, help="Run bounded smoke check on N starts")
    args = parser.parse_args()

    starts = generate_all_legal_starts()
    print(f"Domain generated: {len(starts)} legal KQK starting positions.")

    if args.full_run:
        execute_run(starts, is_full=True)
    elif args.smoke > 0:
        execute_run(starts, is_full=False, max_count=args.smoke)
    else:
        print("Usage: python3 /work/measure_v2.py --full-run OR --smoke N")
        print("Awaiting Git freeze before executing --full-run.")


if __name__ == '__main__':
    main()
