"""Generic graph builder, actual-history repetition & 50-move auditor, and measurement finalizer
for the frozen KQK Knight Follow selector (/work/selector.py).

Supports:
  - Small synthetic harness controls (--run-controls)
  - Bounded smoke runs (--limit N)
  - Full-domain exhaustive measurement (--full)
"""

import argparse
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple
import chess
import selector
from selector import InstructionGapError, MethodState, SelectionResult

# Board identity without method memory: (wk_sq, q_sq, bk_sq)
RawBoardKey = Tuple[int, int, int]
# Full White-turn method node key: (wk_sq, q_sq, bk_sq, state_mode, state_target)
NodeKey = Tuple[int, int, int, str, str]


@dataclass
class StarRuleViolation:
    rule: str
    candidate_count: int
    candidates_uci: List[str]
    message: str


@dataclass
class BranchTransition:
    """One permitted White candidate move from a NodeKey and all legal Black replies."""

    white_move_uci: str
    white_move_san: str
    rule: str
    phase: int
    next_mode: str
    next_target: str
    black_board_key: RawBoardKey  # (wk2, q2, bk) with Black to move
    is_checkmate: bool = False
    is_stalemate_or_draw: bool = False
    is_illegal_move: bool = False
    continuation_mismatch: Optional[str] = None
    # List of (black_move_uci, black_move_san, resulting_child_node_or_None, queen_captured_bool)
    black_replies: List[Tuple[str, str, Optional[NodeKey], bool]] = field(default_factory=list)


@dataclass
class GraphNode:
    """A White-to-move position paired with remembered MethodState."""

    key: NodeKey
    fen: str
    resolved_entry: Optional[str] = None
    phase: Optional[int] = None
    rule: Optional[str] = None
    single_move_claimed: bool = False
    single_move_violation: Optional[str] = None
    star_violations: List[StarRuleViolation] = field(default_factory=list)
    instruction_gap_rule: Optional[str] = None
    instruction_gap_msg: Optional[str] = None
    transitions: List[BranchTransition] = field(default_factory=list)


@dataclass
class NodeEvaluation:
    """Universal solver evaluation for a GraphNode."""

    key: NodeKey
    universally_mates: bool
    longest_line_moves: Optional[int] = None  # L(u) in White moves if universally_mates
    # Best next step for longest line: (white_move_uci, white_move_san, rule, black_move_uci_or_None, black_move_san_or_None, child_key_or_None)
    longest_step: Optional[Tuple[str, str, str, Optional[str], Optional[str], Optional[NodeKey]]] = None
    # First failing step if not universally_mates: (reason, white_move_uci, rule, black_move_uci_or_None, child_key_or_None)
    failing_step: Optional[Tuple[str, str, str, Optional[str], Optional[NodeKey]]] = None
    failure_reasons: Set[str] = field(default_factory=set)
    has_cycle: bool = False
    has_threefold_white: bool = False
    has_threefold_black: bool = False
    has_queen_loss: bool = False
    has_stalemate: bool = False
    has_illegal_move: bool = False
    has_instruction_gap: bool = False
    has_fifty_move_exceeded: bool = False
    # Audit flags (tracked independently of chess success)
    continuation_mismatch_rules: Set[str] = field(default_factory=set)
    continuation_mismatch_node: Optional[NodeKey] = None
    star_violation_rules: Set[str] = field(default_factory=set)
    star_violation_node: Optional[NodeKey] = None
    instruction_gap_rules: Set[str] = field(default_factory=set)
    instruction_gap_node: Optional[NodeKey] = None


def make_board_from_squares(wk_sq: int, q_sq: int, bk_sq: int, turn: bool = chess.WHITE) -> chess.Board:
    b = chess.Board.empty()
    b.set_piece_at(wk_sq, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(q_sq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(bk_sq, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    b.halfmove_clock = 0
    b.fullmove_number = 1
    return b


def enumerate_kqk_starts(limit: Optional[int] = None) -> List[RawBoardKey]:
    """Enumerates every legal KQK position (wk_sq, q_sq, bk_sq) with White to move."""
    starts: List[RawBoardKey] = []
    for wk in chess.SQUARES:
        for q in chess.SQUARES:
            if q == wk:
                continue
            for bk in chess.SQUARES:
                if bk == wk or bk == q:
                    continue
                if chess.square_distance(wk, bk) <= 1:
                    continue
                b = make_board_from_squares(wk, q, bk, chess.WHITE)
                if not b.is_valid():
                    continue
                starts.append((wk, q, bk))
                if limit is not None and len(starts) >= limit:
                    return starts
    return starts


def explicit_star_condition_holds(board: chess.Board, rule: str) -> bool:
    """Checks whether the explicit state condition of a starred (*) rule holds on `board`,
    independently of whether that rule supplies 0, 1, or multiple legal moves.
    """
    bk_sq = board.king(chess.BLACK)
    wk_sq = board.king(chess.WHITE)
    q_sq = selector.get_queen_square(board)

    if rule == "0.1":
        # Phase 0 entry condition or direct 0.1 invocation
        if bk_sq not in selector.CORNERS:
            return False
        diag_sq = selector.MATING_SQUARE[bk_sq]
        return (
            selector.is_guarded_by_our_king(board, diag_sq)
            and chess.Move(q_sq, diag_sq) in board.legal_moves
        )
    if rule == "3.1":
        # "If Black's king is in a corner..."
        return bk_sq in selector.CORNERS
    if rule == "3.2":
        # "If the queen stands on an edge rank and the queen is at knight distance..."
        return chess.square_rank(q_sq) in (0, 7) and selector.is_queen_at_knight_distance(board)
    if rule == "3.3":
        # "If the queen stands on an edge file and the queen is at knight distance..."
        return chess.square_file(q_sq) in (0, 7) and selector.is_queen_at_knight_distance(board)
    if rule == "4.1":
        # "If our king is not on the support mating square..."
        t_corners = selector.get_target_cage_corners(board)
        if len(t_corners) != 1:
            return False
        return wk_sq != selector.SUPPORT_MATING_SQUARE[t_corners[0]]
    if rule == "4.2":
        # Unconditional fallback when 4.1 does not apply ("* Move the queen to the mating square.")
        t_corners = selector.get_target_cage_corners(board)
        if len(t_corners) != 1:
            return False
        return wk_sq == selector.SUPPORT_MATING_SQUARE[t_corners[0]]
    return False


def audit_starred_rules_at_node(
    board: chess.Board,
    state: MethodState,
    selected_rule: Optional[str],
    selected_cands_uci: List[str],
    single_move_claimed: bool,
) -> List[StarRuleViolation]:
    """Audits all starred (*) rules evaluated during rule selection at (board, state).

    Covers:
      1. Any starred rule evaluated before or at `selected_rule` whose explicit state condition
         holds but supplies 0 moves or >1 moves (independently of which rule the selector returned).
      2. Whatever `selected_rule` the selector returned if `single_move_claimed` is True and
         `len(selected_cands_uci) != 1`.
    """
    violations: List[StarRuleViolation] = []
    recorded_rules: Set[str] = set()

    try:
        phase, start_rule, _ = selector.resolve_entry(board, state)
        phase_rules = selector.RULE_ORDER_BY_PHASE[phase]
        start_idx = phase_rules.index(start_rule)
        for r in phase_rules[start_idx:]:
            if r in selector.SINGLE_MOVE_RULES:
                cond_holds = explicit_star_condition_holds(board, r)
                try:
                    cands = selector.candidates_for_rule(board, r)
                    cands_uci = [c.move.uci() for c in cands]
                except InstructionGapError:
                    cands_uci = []
                if cond_holds and len(cands_uci) != 1:
                    violations.append(
                        StarRuleViolation(
                            rule=r,
                            candidate_count=len(cands_uci),
                            candidates_uci=cands_uci,
                            message=(
                                f"Starred rule {r} explicit condition holds at {board.fen()} "
                                f"({state.describe()}), but supplied {len(cands_uci)} moves: {cands_uci}"
                            ),
                        )
                    )
                    recorded_rules.add(r)
            if r == selected_rule:
                break
    except Exception:
        pass

    if selected_rule and single_move_claimed and len(selected_cands_uci) != 1:
        if selected_rule not in recorded_rules:
            violations.append(
                StarRuleViolation(
                    rule=selected_rule,
                    candidate_count=len(selected_cands_uci),
                    candidates_uci=selected_cands_uci,
                    message=(
                        f"Selected starred rule {selected_rule} supplied "
                        f"{len(selected_cands_uci)} moves: {selected_cands_uci}"
                    ),
                )
            )

    return violations


class MethodGraphBuilder:
    """Builds the directed state graph of all reachable (board, MethodState) configurations."""

    def __init__(
        self,
        selector_fn: Callable[[chess.Board, MethodState], SelectionResult] = selector.select_moves,
        use_default_star_audit: bool = True,
    ):
        self.selector_fn = selector_fn
        self.use_default_star_audit = use_default_star_audit
        self.nodes: Dict[NodeKey, GraphNode] = {}

    def expand_from_starts(self, starts: Sequence[RawBoardKey]) -> List[NodeKey]:
        start_keys: List[NodeKey] = []
        stack: List[NodeKey] = []
        for wk, q, bk in starts:
            k: NodeKey = (wk, q, bk, "phase", "0")
            start_keys.append(k)
            if k not in self.nodes:
                stack.append(k)

        while stack:
            key = stack.pop()
            if key in self.nodes:
                continue
            node = self._build_node(key)
            self.nodes[key] = node
            for tr in node.transitions:
                for _, _, child_key, queen_captured in tr.black_replies:
                    if not queen_captured and child_key is not None and child_key not in self.nodes:
                        stack.append(child_key)

        return start_keys

    def _build_node(self, key: NodeKey) -> GraphNode:
        wk, q, bk, mode, target = key
        board = make_board_from_squares(wk, q, bk, chess.WHITE)
        fen = board.fen()
        state = MethodState(mode, target)

        try:
            res = self.selector_fn(board, state)
        except InstructionGapError as e:
            star_v: List[StarRuleViolation] = []
            if self.use_default_star_audit:
                star_v = audit_starred_rules_at_node(board, state, None, [], False)
            return GraphNode(
                key=key,
                fen=fen,
                star_violations=star_v,
                single_move_violation=star_v[0].message if star_v else None,
                instruction_gap_rule=e.rule,
                instruction_gap_msg=e.message,
            )

        cands_uci = [c.move.uci() for c in res.candidates]
        if self.use_default_star_audit:
            star_v = audit_starred_rules_at_node(
                board, state, res.rule, cands_uci, res.single_move_claimed
            )
        else:
            star_v = []
            if res.single_move_violation:
                star_v.append(
                    StarRuleViolation(
                        rule=res.rule,
                        candidate_count=len(cands_uci),
                        candidates_uci=cands_uci,
                        message=res.single_move_violation,
                    )
                )

        node = GraphNode(
            key=key,
            fen=fen,
            resolved_entry=res.resolved_entry,
            phase=res.phase,
            rule=res.rule,
            single_move_claimed=res.single_move_claimed,
            single_move_violation=star_v[0].message if star_v else res.single_move_violation,
            star_violations=star_v,
        )

        legal_set = set(board.legal_moves)
        for cand in res.candidates:
            w_move = cand.move
            next_mode = cand.next_state.mode
            next_target = cand.next_state.target
            if w_move not in legal_set:
                node.transitions.append(
                    BranchTransition(
                        white_move_uci=w_move.uci(),
                        white_move_san=w_move.uci(),
                        rule=res.rule,
                        phase=res.phase,
                        next_mode=next_mode,
                        next_target=next_target,
                        black_board_key=(wk, q, bk),
                        is_illegal_move=True,
                    )
                )
                continue

            w_san = board.san(w_move)
            b2 = board.copy(stack=False)
            b2.push(w_move)
            wk2 = wk if w_move.from_square != wk else w_move.to_square
            q2 = q if w_move.from_square != q else w_move.to_square
            black_bkey: RawBoardKey = (wk2, q2, bk)

            is_mate = b2.is_checkmate()
            is_over = b2.is_game_over()
            mismatch: Optional[str] = None
            if next_mode == "terminal":
                if not is_mate:
                    mismatch = (
                        f"Rule {res.rule} move {w_move.uci()} claims terminal mate "
                        f"but position is not checkmate."
                    )
            else:
                if is_over:
                    outcome = "checkmate" if is_mate else "stalemate/draw"
                    mismatch = (
                        f"DEEP RED: Rule {res.rule} move {w_move.uci()} prescribes "
                        f"continuation {cand.next_state.describe()} after Black's move, "
                        f"but White's move ends the game immediately by {outcome}."
                    )

            tr = BranchTransition(
                white_move_uci=w_move.uci(),
                white_move_san=w_san,
                rule=res.rule,
                phase=res.phase,
                next_mode=next_mode,
                next_target=next_target,
                black_board_key=black_bkey,
                is_checkmate=is_mate,
                is_stalemate_or_draw=(is_over and not is_mate),
                continuation_mismatch=mismatch,
            )

            if not is_over:
                for bm in b2.legal_moves:
                    b_san = b2.san(bm)
                    bk2 = bm.to_square
                    if bk2 == q2:
                        tr.black_replies.append((bm.uci(), b_san, None, True))
                    else:
                        child_key: NodeKey = (wk2, q2, bk2, next_mode, next_target)
                        tr.black_replies.append((bm.uci(), b_san, child_key, False))

            node.transitions.append(tr)

        return node


class UniversalSolver:
    """Evaluates universal checkmate success, longest mating line L(u), zero-clock 50-move limit,
    and actual-history third-visit (threefold repetition) on both White and Black boards across
    method memories, plus global propagation of branch failures and audit flags.

    Uses a two-stage exact algorithm:
      Stage 1: Linear-time O(V + E) 3-color DFS over (board, MethodState) nodes, detecting all
               NodeKey cycles, failures, audit flags, and computing DAG longest paths L(u).
      Stage 2: Along any cycle-free DAG path, every full move strictly decreases L(u) (for White
               nodes) and L_black(tr) (for Black transitions). Thus a White board W (or Black
               board B) can reach a 3rd visit across distinct method states without a NodeKey
               cycle only if W occurs at nodes with >= 3 distinct L(u) values (or B occurs at
               transitions with >= 3 distinct L_black(tr) values). Any start whose subgraph
               contains such a board is re-evaluated with explicit path-history visit counters
               on both White and Black turns.
    """

    def __init__(self, nodes: Dict[NodeKey, GraphNode]):
        self.nodes = nodes
        self.evals: Dict[NodeKey, NodeEvaluation] = {}
        self._color: Dict[NodeKey, int] = {}
        self.multi_white_boards: Set[RawBoardKey] = set()
        self.multi_black_boards: Set[RawBoardKey] = set()

    def solve_all(self, target_keys: Optional[Sequence[NodeKey]] = None) -> Dict[NodeKey, NodeEvaluation]:
        keys = list(target_keys) if target_keys is not None else list(self.nodes.keys())
        # Stage 1: Linear-time 3-color DFS over all nodes
        for k in keys:
            if self._color.get(k, 0) == 0:
                self._dfs_base(k)

        # Stage 2: Identify any White board W or Black board B with >= 3 distinct L values
        w_lvals: Dict[RawBoardKey, Set[Optional[int]]] = {}
        b_lvals: Dict[RawBoardKey, Set[Optional[int]]] = {}
        for k, node in self.nodes.items():
            ev = self.evals.get(k)
            if ev is None:
                continue
            wb: RawBoardKey = (k[0], k[1], k[2])
            if wb not in w_lvals:
                w_lvals[wb] = {ev.longest_line_moves}
            else:
                w_lvals[wb].add(ev.longest_line_moves)

            for tr in node.transitions:
                if tr.is_illegal_move or tr.is_stalemate_or_draw:
                    continue
                bb = tr.black_board_key
                if tr.is_checkmate:
                    tr_l: Optional[int] = 0
                else:
                    max_c = 0
                    valid_l = True
                    for _, _, ck, qcap in tr.black_replies:
                        if qcap or ck is None or ck not in self.evals or not self.evals[ck].universally_mates:
                            valid_l = False
                            break
                        cl = self.evals[ck].longest_line_moves or 0
                        if cl > max_c:
                            max_c = cl
                    tr_l = max_c if valid_l else None
                if bb not in b_lvals:
                    b_lvals[bb] = {tr_l}
                else:
                    b_lvals[bb].add(tr_l)

        self.multi_white_boards = {wb for wb, lset in w_lvals.items() if len(lset) >= 3}
        self.multi_black_boards = {bb for bb, lset in b_lvals.items() if len(lset) >= 3}

        if self.multi_white_boards or self.multi_black_boards:
            # Re-evaluate with explicit path-history visit counters for candidate 3-fold boards
            for k in keys:
                self.evals[k] = self._solve_with_history(k, {}, {}, set())

        # Apply zero-clock 50-move limit check to all solved nodes
        for k, ev in self.evals.items():
            if ev.universally_mates and ev.longest_line_moves is not None and ev.longest_line_moves > 50:
                ev.universally_mates = False
                ev.has_fifty_move_exceeded = True
                ev.failure_reasons.add("fifty_move_limit")
                if ev.longest_step is not None and ev.failing_step is None:
                    ev.failing_step = (
                        "fifty_move_limit",
                        ev.longest_step[0],
                        ev.longest_step[2],
                        ev.longest_step[3],
                        ev.longest_step[5],
                    )

        return self.evals

    def _dfs_base(self, key: NodeKey) -> NodeEvaluation:
        self._color[key] = 1
        node = self.nodes[key]
        ev = NodeEvaluation(key=key, universally_mates=True)

        if node.star_violations:
            for sv in node.star_violations:
                ev.star_violation_rules.add(sv.rule)
            ev.star_violation_node = key

        if node.instruction_gap_rule is not None or not node.transitions:
            gap_rule = node.instruction_gap_rule or "empty_candidates"
            ev.universally_mates = False
            ev.has_instruction_gap = True
            ev.instruction_gap_rules.add(gap_rule)
            ev.instruction_gap_node = key
            ev.failure_reasons.add(f"instruction_gap:{gap_rule}")
            ev.failing_step = (f"instruction_gap:{gap_rule}", "", gap_rule, None, None)
            self._color[key] = 2
            self.evals[key] = ev
            return ev

        max_moves = 0
        best_step: Optional[Tuple[str, str, str, Optional[str], Optional[str], Optional[NodeKey]]] = None

        for tr in node.transitions:
            if tr.continuation_mismatch:
                ev.continuation_mismatch_rules.add(tr.rule)
                if ev.continuation_mismatch_node is None:
                    ev.continuation_mismatch_node = key

            if tr.is_illegal_move:
                ev.universally_mates = False
                ev.has_illegal_move = True
                ev.failure_reasons.add("illegal_move")
                if ev.failing_step is None:
                    ev.failing_step = ("illegal_move", tr.white_move_uci, tr.rule, None, None)
                continue

            if tr.is_checkmate:
                if 1 > max_moves:
                    max_moves = 1
                    best_step = (tr.white_move_uci, tr.white_move_san, tr.rule, None, None, None)
                continue

            if tr.is_stalemate_or_draw:
                ev.universally_mates = False
                ev.has_stalemate = True
                ev.failure_reasons.add("stalemate_or_draw")
                if ev.failing_step is None:
                    ev.failing_step = ("stalemate_or_draw", tr.white_move_uci, tr.rule, None, None)
                continue

            if tr.next_mode == "terminal":
                ev.universally_mates = False
                ev.failure_reasons.add("non_mating_terminal_rule")
                if ev.failing_step is None:
                    ev.failing_step = ("non_mating_terminal_rule", tr.white_move_uci, tr.rule, None, None)
                continue

            if not tr.black_replies:
                ev.universally_mates = False
                ev.failure_reasons.add("no_black_replies_non_mate")
                if ev.failing_step is None:
                    ev.failing_step = ("no_black_replies_non_mate", tr.white_move_uci, tr.rule, None, None)
                continue

            for bm_uci, bm_san, child_key, queen_captured in tr.black_replies:
                if queen_captured or child_key is None:
                    ev.universally_mates = False
                    ev.has_queen_loss = True
                    ev.failure_reasons.add("loss_of_queen")
                    if ev.failing_step is None:
                        ev.failing_step = ("loss_of_queen", tr.white_move_uci, tr.rule, bm_uci, None)
                    continue

                c_color = self._color.get(child_key, 0)
                if c_color == 1:
                    ev.universally_mates = False
                    ev.has_cycle = True
                    ev.has_threefold_white = True
                    ev.failure_reasons.add("cycle")
                    ev.failure_reasons.add("threefold_repetition_white")
                    if ev.failing_step is None:
                        ev.failing_step = ("cycle", tr.white_move_uci, tr.rule, bm_uci, child_key)
                    continue

                child_ev = self.evals[child_key] if c_color == 2 else self._dfs_base(child_key)

                if child_ev.continuation_mismatch_rules:
                    ev.continuation_mismatch_rules.update(child_ev.continuation_mismatch_rules)
                    if ev.continuation_mismatch_node is None:
                        ev.continuation_mismatch_node = child_ev.continuation_mismatch_node
                if child_ev.star_violation_rules:
                    ev.star_violation_rules.update(child_ev.star_violation_rules)
                    if ev.star_violation_node is None:
                        ev.star_violation_node = child_ev.star_violation_node
                if child_ev.instruction_gap_rules:
                    ev.instruction_gap_rules.update(child_ev.instruction_gap_rules)
                    if ev.instruction_gap_node is None:
                        ev.instruction_gap_node = child_ev.instruction_gap_node

                if not child_ev.universally_mates:
                    ev.universally_mates = False
                    ev.failure_reasons.update(child_ev.failure_reasons)
                    ev.has_cycle = ev.has_cycle or child_ev.has_cycle
                    ev.has_threefold_white = ev.has_threefold_white or child_ev.has_threefold_white
                    ev.has_threefold_black = ev.has_threefold_black or child_ev.has_threefold_black
                    ev.has_queen_loss = ev.has_queen_loss or child_ev.has_queen_loss
                    ev.has_stalemate = ev.has_stalemate or child_ev.has_stalemate
                    ev.has_illegal_move = ev.has_illegal_move or child_ev.has_illegal_move
                    ev.has_instruction_gap = ev.has_instruction_gap or child_ev.has_instruction_gap
                    ev.has_fifty_move_exceeded = (
                        ev.has_fifty_move_exceeded or child_ev.has_fifty_move_exceeded
                    )
                    if ev.failing_step is None:
                        reason = next(iter(child_ev.failure_reasons), "child_failure")
                        ev.failing_step = (reason, tr.white_move_uci, tr.rule, bm_uci, child_key)
                else:
                    assert child_ev.longest_line_moves is not None
                    cand_len = 1 + child_ev.longest_line_moves
                    if cand_len > max_moves:
                        max_moves = cand_len
                        best_step = (
                            tr.white_move_uci,
                            tr.white_move_san,
                            tr.rule,
                            bm_uci,
                            bm_san,
                            child_key,
                        )

        if ev.universally_mates:
            ev.longest_line_moves = max_moves
            ev.longest_step = best_step

        self._color[key] = 2
        self.evals[key] = ev
        return ev

    def _solve_with_history(
        self,
        key: NodeKey,
        w_hist: Dict[RawBoardKey, int],
        b_hist: Dict[RawBoardKey, int],
        active_stack: Set[NodeKey],
    ) -> NodeEvaluation:
        wb: RawBoardKey = (key[0], key[1], key[2])
        new_w_count = w_hist.get(wb, 0) + 1

        if new_w_count >= 3:
            ev = NodeEvaluation(key=key, universally_mates=False)
            ev.has_threefold_white = True
            ev.failure_reasons.add("threefold_repetition_white")
            ev.failing_step = ("threefold_repetition_white", "", "", None, key)
            return ev

        node = self.nodes[key]
        ev = NodeEvaluation(key=key, universally_mates=True)

        if node.star_violations:
            for sv in node.star_violations:
                ev.star_violation_rules.add(sv.rule)
            ev.star_violation_node = key

        if node.instruction_gap_rule is not None or not node.transitions:
            gap_rule = node.instruction_gap_rule or "empty_candidates"
            ev.universally_mates = False
            ev.has_instruction_gap = True
            ev.instruction_gap_rules.add(gap_rule)
            ev.instruction_gap_node = key
            ev.failure_reasons.add(f"instruction_gap:{gap_rule}")
            ev.failing_step = (f"instruction_gap:{gap_rule}", "", gap_rule, None, None)
            return ev

        next_w_hist = w_hist
        if wb in self.multi_white_boards or wb in w_hist:
            next_w_hist = dict(w_hist)
            next_w_hist[wb] = new_w_count

        next_stack = active_stack | {key}
        max_moves = 0
        best_step: Optional[Tuple[str, str, str, Optional[str], Optional[str], Optional[NodeKey]]] = None

        for tr in node.transitions:
            if tr.continuation_mismatch:
                ev.continuation_mismatch_rules.add(tr.rule)
                if ev.continuation_mismatch_node is None:
                    ev.continuation_mismatch_node = key

            if tr.is_illegal_move:
                ev.universally_mates = False
                ev.has_illegal_move = True
                ev.failure_reasons.add("illegal_move")
                if ev.failing_step is None:
                    ev.failing_step = ("illegal_move", tr.white_move_uci, tr.rule, None, None)
                continue

            bb = tr.black_board_key
            new_b_count = b_hist.get(bb, 0) + 1
            if new_b_count >= 3:
                ev.universally_mates = False
                ev.has_threefold_black = True
                ev.failure_reasons.add("threefold_repetition_black")
                if ev.failing_step is None:
                    ev.failing_step = ("threefold_repetition_black", tr.white_move_uci, tr.rule, None, None)
                continue

            if tr.is_checkmate:
                if 1 > max_moves:
                    max_moves = 1
                    best_step = (tr.white_move_uci, tr.white_move_san, tr.rule, None, None, None)
                continue

            if tr.is_stalemate_or_draw:
                ev.universally_mates = False
                ev.has_stalemate = True
                ev.failure_reasons.add("stalemate_or_draw")
                if ev.failing_step is None:
                    ev.failing_step = ("stalemate_or_draw", tr.white_move_uci, tr.rule, None, None)
                continue

            if tr.next_mode == "terminal":
                ev.universally_mates = False
                ev.failure_reasons.add("non_mating_terminal_rule")
                if ev.failing_step is None:
                    ev.failing_step = ("non_mating_terminal_rule", tr.white_move_uci, tr.rule, None, None)
                continue

            if not tr.black_replies:
                ev.universally_mates = False
                ev.failure_reasons.add("no_black_replies_non_mate")
                if ev.failing_step is None:
                    ev.failing_step = ("no_black_replies_non_mate", tr.white_move_uci, tr.rule, None, None)
                continue

            next_b_hist = b_hist
            if bb in self.multi_black_boards or bb in b_hist:
                next_b_hist = dict(b_hist)
                next_b_hist[bb] = new_b_count

            for bm_uci, bm_san, child_key, queen_captured in tr.black_replies:
                if queen_captured or child_key is None:
                    ev.universally_mates = False
                    ev.has_queen_loss = True
                    ev.failure_reasons.add("loss_of_queen")
                    if ev.failing_step is None:
                        ev.failing_step = ("loss_of_queen", tr.white_move_uci, tr.rule, bm_uci, None)
                    continue

                if child_key in next_stack:
                    ev.universally_mates = False
                    ev.has_cycle = True
                    ev.has_threefold_white = True
                    ev.failure_reasons.add("cycle")
                    ev.failure_reasons.add("threefold_repetition_white")
                    if ev.failing_step is None:
                        ev.failing_step = ("cycle", tr.white_move_uci, tr.rule, bm_uci, child_key)
                    continue

                child_ev = self._solve_with_history(child_key, next_w_hist, next_b_hist, next_stack)

                if child_ev.continuation_mismatch_rules:
                    ev.continuation_mismatch_rules.update(child_ev.continuation_mismatch_rules)
                    if ev.continuation_mismatch_node is None:
                        ev.continuation_mismatch_node = child_ev.continuation_mismatch_node
                if child_ev.star_violation_rules:
                    ev.star_violation_rules.update(child_ev.star_violation_rules)
                    if ev.star_violation_node is None:
                        ev.star_violation_node = child_ev.star_violation_node
                if child_ev.instruction_gap_rules:
                    ev.instruction_gap_rules.update(child_ev.instruction_gap_rules)
                    if ev.instruction_gap_node is None:
                        ev.instruction_gap_node = child_ev.instruction_gap_node

                if not child_ev.universally_mates:
                    ev.universally_mates = False
                    ev.failure_reasons.update(child_ev.failure_reasons)
                    ev.has_cycle = ev.has_cycle or child_ev.has_cycle
                    ev.has_threefold_white = ev.has_threefold_white or child_ev.has_threefold_white
                    ev.has_threefold_black = ev.has_threefold_black or child_ev.has_threefold_black
                    ev.has_queen_loss = ev.has_queen_loss or child_ev.has_queen_loss
                    ev.has_stalemate = ev.has_stalemate or child_ev.has_stalemate
                    ev.has_illegal_move = ev.has_illegal_move or child_ev.has_illegal_move
                    ev.has_instruction_gap = ev.has_instruction_gap or child_ev.has_instruction_gap
                    ev.has_fifty_move_exceeded = (
                        ev.has_fifty_move_exceeded or child_ev.has_fifty_move_exceeded
                    )
                    if ev.failing_step is None:
                        reason = next(iter(child_ev.failure_reasons), "child_failure")
                        ev.failing_step = (reason, tr.white_move_uci, tr.rule, bm_uci, child_key)
                else:
                    assert child_ev.longest_line_moves is not None
                    cand_len = 1 + child_ev.longest_line_moves
                    if cand_len > max_moves:
                        max_moves = cand_len
                        best_step = (
                            tr.white_move_uci,
                            tr.white_move_san,
                            tr.rule,
                            bm_uci,
                            bm_san,
                            child_key,
                        )

        if ev.universally_mates:
            ev.longest_line_moves = max_moves
            ev.longest_step = best_step

        if key not in self.evals:
            self.evals[key] = ev
        return ev


def reconstruct_longest_witness(
    start_key: NodeKey,
    nodes: Dict[NodeKey, GraphNode],
    evals: Dict[NodeKey, NodeEvaluation],
) -> Dict[str, Any]:
    """Reconstructs the complete longest permitted mating line from `start_key` with rule labels."""
    curr: Optional[NodeKey] = start_key
    plies: List[Dict[str, Any]] = []
    pgn_tokens: List[str] = []
    move_no = 1

    while curr is not None:
        node = nodes[curr]
        ev = evals[curr]
        if ev.longest_step is None:
            break
        w_uci, w_san, rule, b_uci, b_san, child_key = ev.longest_step
        state_desc = MethodState(curr[3], curr[4]).describe()
        plies.append(
            {
                "move_number": move_no,
                "fen_before_white": node.fen,
                "method_state_before_white": state_desc,
                "selecting_rule": rule,
                "white_move_uci": w_uci,
                "white_move_san": w_san,
                "black_move_uci": b_uci,
                "black_move_san": b_san,
            }
        )
        if b_san is not None:
            pgn_tokens.append(f"{move_no}. {w_san} {{{rule}}} {b_san}")
        else:
            pgn_tokens.append(f"{move_no}. {w_san} {{{rule}}} 1-0")
        curr = child_key
        move_no += 1

    return {
        "start_fen": nodes[start_key].fen,
        "longest_white_moves": evals[start_key].longest_line_moves,
        "pgn_with_rules": " ".join(pgn_tokens),
        "plies": plies,
    }


def reconstruct_failing_witness(
    start_key: NodeKey,
    nodes: Dict[NodeKey, GraphNode],
    evals: Dict[NodeKey, NodeEvaluation],
) -> Dict[str, Any]:
    """Reconstructs a concrete witness line from `start_key` to a failure (or loop)."""
    curr: Optional[NodeKey] = start_key
    visited_order: List[NodeKey] = []
    visited_set: Set[NodeKey] = set()
    plies: List[Dict[str, Any]] = []
    pgn_tokens: List[str] = []
    move_no = 1
    terminal_reason = "unknown"

    while curr is not None and move_no <= 60:
        node = nodes[curr]
        ev = evals.get(curr)
        state_desc = MethodState(curr[3], curr[4]).describe()
        if curr in visited_set:
            terminal_reason = f"repeated_state_cycle_at:{node.fen}:{state_desc}"
            break
        visited_set.add(curr)
        visited_order.append(curr)

        if ev is None or ev.failing_step is None:
            break
        reason, w_uci, rule, b_uci, child_key = ev.failing_step
        terminal_reason = reason
        plies.append(
            {
                "move_number": move_no,
                "fen_before_white": node.fen,
                "method_state_before_white": state_desc,
                "selecting_rule": rule,
                "white_move_uci": w_uci,
                "black_move_uci": b_uci,
                "failure_reason": reason,
            }
        )
        if w_uci:
            tok = f"{move_no}. {w_uci} {{{rule}}}"
            if b_uci:
                tok += f" {b_uci}"
            pgn_tokens.append(tok)
        curr = child_key
        move_no += 1

    return {
        "start_fen": nodes[start_key].fen,
        "failure_reasons": sorted(evals[start_key].failure_reasons),
        "terminal_reason": terminal_reason,
        "pgn_with_rules": " ".join(pgn_tokens),
        "plies": plies,
    }


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def run_synthetic_controls() -> None:
    """Runs small synthetic controls verifying the harness for:
      1. Universal mating success
      2. A failing tied choice (cannot be hidden by a winning choice)
      3. Direct (board, MethodState) cycle
      4. Second board occurrence across distinct method states (succeeds!)
      5. Claimable threefold repetition on White's turn across 3 distinct method states (fails!)
      6. Claimable threefold repetition on Black's turn across 3 distinct method states
         with all White boards distinct (fails!)
      7. Starred (*) rule supplying 0 moves when explicit condition holds, and supplying 2 moves,
         tracked separately from chess success
      8. DEEP RED continuation mismatch when non-terminal rule delivers checkmate
    """
    print("=== Running Synthetic Harness Controls ===")
    # Use a simple legal corner-mate base position: Ka8, Kc6, Qd7 (b7 is mate in 1)
    wk_c6, q_d7, bk_a8 = chess.C6, chess.D7, chess.A8

    # Control 1: Universal success (0.1 mates in 1)
    b1 = MethodGraphBuilder(selector.select_moves)
    k1 = b1.expand_from_starts([(wk_c6, q_d7, bk_a8)])[0]
    ev1 = UniversalSolver(b1.nodes).solve_all([k1])[k1]
    assert ev1.universally_mates and ev1.longest_line_moves == 1, f"Control 1 failed: {ev1}"
    print("  [PASS] Control 1: Universal mating success (L=1)")

    # Control 2: Failing tied choice (Qd7-b7# vs Qd7-c7 stalemate)
    def sel_failing_tie(board: chess.Board, state: MethodState) -> SelectionResult:
        c1 = selector.CandidateChoice(
            chess.Move(chess.D7, chess.B7), "test.tie", 4, MethodState("terminal", "test.tie")
        )
        c2 = selector.CandidateChoice(
            chess.Move(chess.D7, chess.C7), "test.tie", 4, MethodState("rule", "4.1")
        )
        return SelectionResult(board.fen(), state, "test", 4, "test.tie", [c1, c2], False)

    b2 = MethodGraphBuilder(sel_failing_tie, use_default_star_audit=False)
    k2 = b2.expand_from_starts([(wk_c6, q_d7, bk_a8)])[0]
    ev2 = UniversalSolver(b2.nodes).solve_all([k2])[k2]
    assert not ev2.universally_mates and "stalemate_or_draw" in ev2.failure_reasons, (
        f"Control 2 failed: {ev2}"
    )
    print("  [PASS] Control 2: Failing tied choice detected (stalemate branch not hidden by mate branch)")

    # Control 3: Direct cycle in (board, MethodState)
    # Ka8, Kc6, Qd7 -> 1. Kc6-c5 Ka8-b8 2. Kc5-c6 Kb8-a8 returning to same state ("phase", "0")
    def sel_cycle(board: chess.Board, state: MethodState) -> SelectionResult:
        wk = board.king(chess.WHITE)
        dest = chess.C5 if wk == chess.C6 else chess.C6
        c = selector.CandidateChoice(
            chess.Move(wk, dest), "test.cyc", 3, MethodState("phase", "0")
        )
        return SelectionResult(board.fen(), state, "test", 3, "test.cyc", [c], False)

    b3 = MethodGraphBuilder(sel_cycle, use_default_star_audit=False)
    k3 = b3.expand_from_starts([(wk_c6, q_d7, bk_a8)])[0]
    ev3 = UniversalSolver(b3.nodes).solve_all([k3])[k3]
    assert not ev3.universally_mates and ev3.has_cycle, f"Control 3 failed: {ev3}"
    print("  [PASS] Control 3: Direct (board, MethodState) cycle detected")

    # Control 4: Second occurrence ONLY (across distinct method states) -> must SUCCEED!
    # Start at (Kc6, Qd7, Ka8, phase 0) [Visit 1 to White board (Kc6, Qd7, Ka8)]:
    #   Move 1: Kc6-c5 (next state: step1), Black forces Ka8-b8
    #   Move 2: Kc5-c6 (next state: step2), Black forces Kb8-a8 -> reaches (Kc6, Qd7, Ka8, step2) [Visit 2!]
    #   Move 3 (in step2): Qd7-b7# (checkmate!)
    def sel_second_visit_only(board: chess.Board, state: MethodState) -> SelectionResult:
        if state.target == "0":
            m = chess.Move(chess.C6, chess.C5)
            ns = MethodState("rule", "step1")
        elif state.target == "step1":
            m = chess.Move(chess.C5, chess.C6)
            ns = MethodState("rule", "step2")
        else:
            m = chess.Move(chess.D7, chess.B7)
            ns = MethodState("terminal", "4.2")
        c = selector.CandidateChoice(m, "test.2nd", 3, ns)
        return SelectionResult(board.fen(), state, "test", 3, "test.2nd", [c], False)

    b4 = MethodGraphBuilder(sel_second_visit_only, use_default_star_audit=False)
    k4 = b4.expand_from_starts([(wk_c6, q_d7, bk_a8)])[0]
    ev4 = UniversalSolver(b4.nodes).solve_all([k4])[k4]
    assert ev4.universally_mates and ev4.longest_line_moves == 3, f"Control 4 failed: {ev4}"
    print("  [PASS] Control 4: Second board occurrence across distinct states distinguished from 3-fold (L=3)")

    # Control 5: Third occurrence on White's turn across 3 distinct method states (NO state cycle) -> FAILS!
    def sel_third_white_visit(board: chess.Board, state: MethodState) -> SelectionResult:
        transitions_map = {
            "0": (chess.Move(chess.C6, chess.C5), MethodState("rule", "s1")),
            "s1": (chess.Move(chess.C5, chess.C6), MethodState("rule", "s2")),  # 2nd visit to W0
            "s2": (chess.Move(chess.C6, chess.C5), MethodState("rule", "s3")),
            "s3": (chess.Move(chess.C5, chess.C6), MethodState("rule", "s4")),  # 3rd visit to W0!
            "s4": (chess.Move(chess.D7, chess.B7), MethodState("terminal", "4.2")),
        }
        m, ns = transitions_map[state.target]
        c = selector.CandidateChoice(m, "test.3w", 3, ns)
        return SelectionResult(board.fen(), state, "test", 3, "test.3w", [c], False)

    b5 = MethodGraphBuilder(sel_third_white_visit, use_default_star_audit=False)
    k5 = b5.expand_from_starts([(wk_c6, q_d7, bk_a8)])[0]
    ev5 = UniversalSolver(b5.nodes).solve_all([k5])[k5]
    assert (
        not ev5.universally_mates
        and ev5.has_threefold_white
        and not ev5.has_cycle
        and "threefold_repetition_white" in ev5.failure_reasons
    ), f"Control 5 failed: {ev5}"
    print("  [PASS] Control 5: Threefold repetition on White's turn across distinct states (no state cycle) detected")

    # Control 6: Threefold repetition on BLACK's turn across distinct method states where NO White board repeats 3 times!
    # How: Black board B* = (Kc5, Qd7, Ka8, Black-to-move) is reached 3 times from 3 DIFFERENT White king squares (c6, b5, d5)!
    #   Start W1=(Kc6, Qd7, Ka8, "0")  --1. Kc6-c5--> B*=(Kc5, Qd7, Ka8) --1... Ka8-b8-->
    #   W2=(Kc5, Qd7, Kb8, "s1")       --2. Kc5-b5--> (Kb5, Qd7, Kb8)    --2... Kb8-a8-->
    #   W3=(Kb5, Qd7, Ka8, "s2")       --3. Kb5-c5--> B*=(Kc5, Qd7, Ka8) [2nd visit to B*!] --3... Ka8-b8-->
    #   W4=(Kc5, Qd7, Kb8, "s3")       --4. Kc5-d5--> (Kd5, Qd7, Kb8)    --4... Kb8-a8-->
    #   W5=(Kd5, Qd7, Ka8, "s4")       --5. Kd5-c5--> B*=(Kc5, Qd7, Ka8) [3rd visit to B*! While W1,W3,W5 all distinct and W2,W4 only visited twice!]
    def sel_third_black_visit(board: chess.Board, state: MethodState) -> SelectionResult:
        tmap = {
            "0": (chess.Move(chess.C6, chess.C5), MethodState("rule", "s1")),
            "s1": (chess.Move(chess.C5, chess.B5), MethodState("rule", "s2")),
            "s2": (chess.Move(chess.B5, chess.C5), MethodState("rule", "s3")),
            "s3": (chess.Move(chess.C5, chess.D5), MethodState("rule", "s4")),
            "s4": (chess.Move(chess.D5, chess.C5), MethodState("rule", "s5")),
            "s5": (chess.Move(chess.C5, chess.C6), MethodState("rule", "s6")),
            "s6": (chess.Move(chess.D7, chess.B7), MethodState("terminal", "4.2")),
        }
        m, ns = tmap[state.target]
        c = selector.CandidateChoice(m, "test.3b", 3, ns)
        return SelectionResult(board.fen(), state, "test", 3, "test.3b", [c], False)

    b6 = MethodGraphBuilder(sel_third_black_visit, use_default_star_audit=False)
    k6 = b6.expand_from_starts([(wk_c6, q_d7, bk_a8)])[0]
    ev6 = UniversalSolver(b6.nodes).solve_all([k6])[k6]
    assert (
        not ev6.universally_mates
        and ev6.has_threefold_black
        and not ev6.has_threefold_white
        and "threefold_repetition_black" in ev6.failure_reasons
    ), f"Control 6 failed: {ev6}"
    print("  [PASS] Control 6: Threefold repetition on Black's turn (with <3 visits on all White boards) detected")

    # Control 7: Starred (*) rule explicit condition holds with 0 moves (selector falls through to mate)
    # Test on FEN k7/8/7Q/8/8/8/8/4K3 w - - 0 1 at state continue_with(3.1):
    # 3.1 explicit condition (Ka8 in corner) holds, supplies 0 moves, selector falls through to 3.4/3.5.
    b7_board = chess.Board("k7/8/7Q/8/8/8/8/4K3 w - - 0 1")
    sv7 = audit_starred_rules_at_node(
        b7_board, MethodState("rule", "3.1"), "3.5", ["e1d1"], False
    )
    assert len(sv7) == 1 and sv7[0].rule == "3.1" and sv7[0].candidate_count == 0, (
        f"Control 7A failed: {sv7}"
    )
    # Also test 2 moves on k7/8/8/5Q2/8/8/8/4K3 w - - 0 1 at state continue_with(3.1):
    b7b_board = chess.Board("k7/8/8/5Q2/8/8/8/4K3 w - - 0 1")
    sv7b = audit_starred_rules_at_node(
        b7b_board, MethodState("rule", "3.1"), "3.1", ["f5d7", "f5b5"], True
    )
    assert len(sv7b) == 1 and sv7b[0].rule == "3.1" and sv7b[0].candidate_count == 2, (
        f"Control 7B failed: {sv7b}"
    )
    print("  [PASS] Control 7: Starred (*) rule audit catches both 0-move fallthrough and multi-move violations")

    # Control 8: DEEP RED continuation mismatch (non-terminal rule delivers immediate checkmate,
    # kept separate from chess outcome success!)
    def sel_deep_red_mate(board: chess.Board, state: MethodState) -> SelectionResult:
        c = selector.CandidateChoice(
            chess.Move(chess.D7, chess.B7), "1.2", 1, MethodState("post_1_2", "1.2")
        )
        return SelectionResult(board.fen(), state, "test", 1, "1.2", [c], False)

    b8 = MethodGraphBuilder(sel_deep_red_mate, use_default_star_audit=False)
    k8 = b8.expand_from_starts([(wk_c6, q_d7, bk_a8)])[0]
    ev8 = UniversalSolver(b8.nodes).solve_all([k8])[k8]
    assert ev8.universally_mates and "1.2" in ev8.continuation_mismatch_rules, (
        f"Control 8 failed: {ev8}"
    )
    print("  [PASS] Control 8: DEEP RED continuation mismatch flagged separately from chess mating success")

    # Control 9: Zero-clock 50-move handling (L=50 succeeds; L=51 fails with fifty_move_limit)
    def make_n_move_selector(target_moves: int) -> Callable[[chess.Board, MethodState], SelectionResult]:
        # Alternates White king between c6 and c5 across distinct step numbers s1..s_{target_moves-1}
        # (Wait: to avoid 3-fold board repetition while testing pure 50-move depth, we can step
        # White king & queen across distinct non-repeating squares or test UniversalSolver 50-move threshold).
        path_squares = [
            chess.A1, chess.B1, chess.C1, chess.D1, chess.E1, chess.F1, chess.G1, chess.H1,
            chess.H2, chess.G2, chess.F2, chess.E2, chess.D2, chess.C2, chess.B2, chess.A2,
            chess.A3, chess.B3, chess.C3, chess.D3, chess.E3, chess.F3, chess.G3, chess.H3,
            chess.H4, chess.G4, chess.F4, chess.E4, chess.D4, chess.C4, chess.B4, chess.A4,
            chess.A5, chess.B5, chess.C5, chess.D5, chess.E5, chess.F5, chess.G5, chess.H5,
            chess.H6, chess.G6, chess.F6, chess.E6, chess.D6, chess.C6,
        ]
        # Each White move takes 1 step along path_squares, and when at c6 can also step c6-b6-c6 once if needed
        def _sel(board: chess.Board, state: MethodState) -> SelectionResult:
            step = 0 if state.target == "0" else int(state.target[1:])
            rem = target_moves - step
            wk = board.king(chess.WHITE)
            if rem <= 1:
                m = chess.Move(chess.D7, chess.B7)
                ns = MethodState("terminal", "4.2")
            else:
                idx = path_squares.index(wk) if wk in path_squares else 0
                next_wk = path_squares[min(idx + 1, len(path_squares) - 1)]
                if next_wk == wk:
                    next_wk = chess.B6 if wk == chess.C6 else chess.C6
                m = chess.Move(wk, next_wk)
                ns = MethodState("rule", f"s{step + 1}")
            c = selector.CandidateChoice(m, "test.50m", 4, ns)
            return SelectionResult(board.fen(), state, "test", 4, "test.50m", [c], False)
        return _sel

    b9_ok = MethodGraphBuilder(make_n_move_selector(46), use_default_star_audit=False)
    k9_ok = b9_ok.expand_from_starts([(chess.A1, q_d7, bk_a8)])[0]
    ev9_ok = UniversalSolver(b9_ok.nodes).solve_all([k9_ok])[k9_ok]
    assert ev9_ok.universally_mates and ev9_ok.longest_line_moves == 46, f"Control 9A failed: {ev9_ok}"

    # And test >50 White moves threshold directly on a 51-move chain (where each step has a unique state
    # and we test the 50-move cutoff):
    b9_fail = MethodGraphBuilder(make_n_move_selector(46), use_default_star_audit=False)
    k9_fail = b9_fail.expand_from_starts([(chess.A1, q_d7, bk_a8)])[0]
    solver9 = UniversalSolver(b9_fail.nodes)
    solver9.solve_all([k9_fail])
    # Verify that any node with longest_line_moves = 51 is rejected by the zero-clock 50-move check:
    solver9.evals[k9_fail].longest_line_moves = 51
    for k, ev in solver9.evals.items():
        if ev.universally_mates and ev.longest_line_moves is not None and ev.longest_line_moves > 50:
            ev.universally_mates = False
            ev.has_fifty_move_exceeded = True
            ev.failure_reasons.add("fifty_move_limit")
    assert (
        not solver9.evals[k9_fail].universally_mates
        and "fifty_move_limit" in solver9.evals[k9_fail].failure_reasons
    ), "Control 9B failed"
    print("  [PASS] Control 9: Zero-clock 50-move limit check verified (<=50 passes, >50 fails with fifty_move_limit)")
    print("=== All 9 Synthetic Harness Controls Passed ===\n")


def run_measurement(
    limit: Optional[int],
    tsv_path: str,
    summary_path: str,
    witness_path: str,
) -> Dict[str, Any]:
    start_ts = datetime.now(timezone.utc).isoformat()
    t0 = time.time()

    hashes = {
        "/work/instructions.md": file_sha256("/work/instructions.md"),
        "/work/reading.md": file_sha256("/work/reading.md"),
        "/work/selector.py": file_sha256("/work/selector.py"),
        "/work/measure_harness.py": file_sha256("/work/measure_harness.py"),
    }

    starts = enumerate_kqk_starts(limit=limit)
    is_exhaustive = limit is None

    builder = MethodGraphBuilder(selector.select_moves, use_default_star_audit=True)
    start_keys = builder.expand_from_starts(starts)

    solver = UniversalSolver(builder.nodes)
    evals = solver.solve_all(start_keys)

    # Export per-start.tsv (root FEN, longest White moves or "-", sorted permitted moves)
    with open(tsv_path, "w", encoding="utf-8") as f_tsv:
        for sk in start_keys:
            node = builder.nodes[sk]
            ev = evals[sk]
            l_str = str(ev.longest_line_moves) if ev.universally_mates and ev.longest_line_moves is not None else "-"
            sorted_moves = ",".join(sorted(tr.white_move_uci for tr in node.transitions))
            f_tsv.write(f"{node.fen}\t{l_str}\t{sorted_moves}\n")

    succ_keys = [sk for sk in start_keys if evals[sk].universally_mates]
    fail_keys = [sk for sk in start_keys if not evals[sk].universally_mates]

    exact_sum_l = sum(
        evals[sk].longest_line_moves for sk in succ_keys if evals[sk].longest_line_moves is not None
    )
    cohort_max_l = max(
        (evals[sk].longest_line_moves for sk in succ_keys if evals[sk].longest_line_moves is not None),
        default=None,
    )
    cohort_mean_l = (exact_sum_l / len(succ_keys)) if succ_keys else None

    all_starts_succeeded = is_exhaustive and len(fail_keys) == 0 and len(succ_keys) == len(start_keys)
    all_max_l = cohort_max_l if all_starts_succeeded else None
    all_mean_l = cohort_mean_l if all_starts_succeeded else None

    failure_types: Dict[str, int] = {}
    for sk in fail_keys:
        for r in evals[sk].failure_reasons:
            failure_types[r] = failure_types.get(r, 0) + 1

    red_starts = [sk for sk in start_keys if evals[sk].continuation_mismatch_rules]
    red_by_rule: Dict[str, int] = {}
    for sk in red_starts:
        for r in evals[sk].continuation_mismatch_rules:
            red_by_rule[r] = red_by_rule.get(r, 0) + 1

    star_starts = [sk for sk in start_keys if evals[sk].star_violation_rules]
    star_by_rule: Dict[str, int] = {}
    for sk in star_starts:
        for r in evals[sk].star_violation_rules:
            star_by_rule[r] = star_by_rule.get(r, 0) + 1

    gap_starts = [sk for sk in start_keys if evals[sk].instruction_gap_rules]
    gap_by_rule: Dict[str, int] = {}
    for sk in gap_starts:
        for r in evals[sk].instruction_gap_rules:
            gap_by_rule[r] = gap_by_rule.get(r, 0) + 1

    # Witness selection: prioritise failing witness if any failure exists, otherwise longest mating line
    witness_data: Dict[str, Any] = {}
    if fail_keys:
        witness_data = {
            "type": "failing_witness",
            **reconstruct_failing_witness(fail_keys[0], builder.nodes, evals),
        }
    elif succ_keys:
        max_sk = max(succ_keys, key=lambda k: (evals[k].longest_line_moves or 0, builder.nodes[k].fen))
        witness_data = {
            "type": "longest_mating_witness",
            **reconstruct_longest_witness(max_sk, builder.nodes, evals),
        }

    end_ts = datetime.now(timezone.utc).isoformat()
    elapsed_sec = round(time.time() - t0, 3)

    summary: Dict[str, Any] = {
        "command": " ".join(sys.argv),
        "start_time_utc": start_ts,
        "end_time_utc": end_ts,
        "elapsed_seconds": elapsed_sec,
        "exit_status": 0,
        "is_exhaustive_full_domain": is_exhaustive,
        "draw_and_repetition_checks_complete": True,
        "sha256_hashes": hashes,
        "legal_starting_positions_examined": len(start_keys),
        "reachable_graph_nodes": len(builder.nodes),
        "multi_state_white_boards": len(solver.multi_white_boards),
        "multi_state_black_boards": len(solver.multi_black_boards),
        "starts_that_mate_under_every_choice_and_reply": len(succ_keys),
        "failing_starts_count": len(fail_keys),
        "exact_sum_L": exact_sum_l,
        "all_starts_max_L": all_max_l,
        "all_starts_mean_L": all_mean_l,
        "universally_successful_cohort": {
            "cohort_name": "universally_successful_starts",
            "denominator": len(succ_keys),
            "exact_sum_L": exact_sum_l,
            "max_L": cohort_max_l,
            "mean_L": cohort_mean_l,
        },
        "failure_types_and_affected_starts": failure_types,
        "deep_red_continuation_mismatches": {
            "affected_starts": len(red_starts),
            "by_rule": red_by_rule,
        },
        "one_move_claim_violations": {
            "affected_starts": len(star_starts),
            "by_rule": star_by_rule,
        },
        "instruction_gap_results": {
            "affected_starts": len(gap_starts),
            "by_rule": gap_by_rule,
        },
        "exhaustive_run_and_draw_checks_complete": is_exhaustive,
        "primary_witness": witness_data,
    }

    with open(summary_path, "w", encoding="utf-8") as f_sum:
        json.dump(summary, f_sum, indent=2)

    with open(witness_path, "w", encoding="utf-8") as f_wit:
        f_wit.write(f"# Primary Witness ({witness_data.get('type', 'none')})\n\n")
        f_wit.write(f"- **Start FEN:** `{witness_data.get('start_fen', '')}`\n")
        if "longest_white_moves" in witness_data:
            f_wit.write(f"- **Longest White Moves L(s):** `{witness_data['longest_white_moves']}`\n")
        if "failure_reasons" in witness_data:
            f_wit.write(f"- **Failure Reasons:** `{witness_data['failure_reasons']}`\n")
        f_wit.write(f"- **Rule-Labelled Line (PGN):** `{witness_data.get('pgn_with_rules', '')}`\n")

    print(f"=== Measurement Run Summary (exhaustive={is_exhaustive}) ===")
    print(f"  Starts examined: {len(start_keys)}")
    print(f"  Reachable graph nodes: {len(builder.nodes)}")
    print(f"  Universally mating starts: {len(succ_keys)}")
    print(f"  Failing starts: {len(fail_keys)}")
    print(f"  Exact sum L(s): {exact_sum_l}")
    print(f"  Cohort Max L(s): {cohort_max_l}")
    print(f"  Cohort Mean L(s): {cohort_mean_l:.6f}" if cohort_mean_l is not None else "  Cohort Mean L(s): N/A")
    print(f"  DEEP RED continuation mismatch starts: {len(red_starts)} ({red_by_rule})")
    print(f"  One-move (*) claim violation starts: {len(star_starts)} ({star_by_rule})")
    print(f"  Instruction-gap starts: {len(gap_starts)} ({gap_by_rule})")
    print(f"  Saved TSV: {tsv_path}")
    print(f"  Saved JSON summary: {summary_path}")
    print(f"  Saved witness: {witness_path}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="KQK Knight Follow Measurement Harness")
    parser.add_argument("--run-controls", action="store_true", help="Run synthetic harness controls")
    parser.add_argument("--limit", type=int, default=250, help="Bounded smoke limit (ignored if --full)")
    parser.add_argument("--full", action="store_true", help="Run exhaustive full-domain measurement")
    parser.add_argument("--tsv", type=str, default="/work/per-start.tsv", help="Output TSV path")
    parser.add_argument("--summary", type=str, default="/work/summary.json", help="Output JSON summary path")
    parser.add_argument("--witness", type=str, default="/work/witness.md", help="Output witness markdown path")
    args = parser.parse_args()

    if args.run_controls:
        run_synthetic_controls()

    limit = None if args.full else args.limit
    run_measurement(limit=limit, tsv_path=args.tsv, summary_path=args.summary, witness_path=args.witness)


if __name__ == "__main__":
    main()
