#!/usr/bin/env python3
"""
Generic exhaustive measurement and verification harness for the KQK half-board method.

Calls the frozen first-stage selector (/work/selector.py) without modifying it,
and also accepts injectable control selectors for harness verification controls.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import gc
import hashlib
import json
from pathlib import Path
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

_WORK_DIR = Path(__file__).resolve().parent.parent
if str(_WORK_DIR) not in sys.path:
    sys.path.insert(0, str(_WORK_DIR))

import chess  # type: ignore
import selector  # type: ignore


# ---------------------------------------------------------------------------
# Exact Rule Quotations from instructions.md (for witness reporting)
# ---------------------------------------------------------------------------

RULE_QUOTATIONS: Dict[str, str] = {
    "ZA1": "ZA1 Corner opposition mate. Play any mate in one.",
    "ZB1": (
        "ZB1 Create the final cage. * If the queen can move to a cage lock square "
        "for Black's starting corner, creating the final cage, do so - Then after any "
        "Black move, continue with ZB5."
    ),
    "ZB2": (
        "ZB2 Prepare the queen. * Move the queen to the square two diagonal steps "
        "inward from Black's starting corner - Then after any Black move, continue with ZB3."
    ),
    "ZB3": (
        "ZB3 Create the final cage. * If the queen can move to a cage lock square "
        "for Black's starting corner, creating the final cage, do so - Then after any "
        "Black move, continue with ZB5."
    ),
    "ZB4": (
        "ZB4 Prepare with the king. * Move our king one square along its file "
        "towards the queen's rank, or along its rank towards the queen's file - Then "
        "after any Black move, continue with ZB3."
    ),
    "ZB5": (
        "ZB5 Reach the support mating square. If our king is not on the support "
        "mating square, move it to an available square outside the queen quarter cage with the "
        "smallest king distance to the support mating square - Then after any "
        "Black move, continue with ZB5."
    ),
    "ZB6": "ZB6 Mate. * Move the queen to the mating square. This is mate.",
    "B1": (
        "B1 Half cage now. First exclude queen destinations a knight's move from a "
        "corner if Black's king is in that corner or at king distance one from it. "
        "If the queen can make a half cage by moving to a remaining square that Black's "
        "king does not attack or that our king guards, then: "
        "- If only rank cages can be made, make the smallest rank cage. "
        "- If only file cages can be made, make the smallest file cage. "
        "- If both rank and file cages can be made, make either the smallest rank cage or the smallest file cage. "
        "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two."
    ),
    "B2": (
        "B2 Enter an empty edge line. If the queen is not on an empty edge line "
        "and can move to an empty edge line where the black king does not attack "
        "it, move it to any such square - Then after Black's move, if there is "
        "a half cage, proceed to phase two. Otherwise, continue with B1."
    ),
    "B3": (
        "B3 Go to a corner. The queen is not in a corner: move it to a corner "
        "where the black king does not attack it - Then after any Black move, continue with B1."
    ),
    "B4": (
        "B4 Go to another corner. Move the queen to another corner where the black "
        "king does not attack it - Then after any Black move, continue with B1."
    ),
    "FR1": (
        "FR1 Tighten the half cage. If the queen can tighten the rank cage by moving "
        "to an unattacked square, without moving to knight distance from Black "
        "when Black is in a corner, do so as far as possible. Diagonal queen "
        "moves are allowed - Then after any Black move, continue with FR1."
    ),
    "FR2": (
        "FR2 Half-cage tightening square attacked. * Moving the queen one square along "
        "its file towards Black would tighten the half cage, but that square is attacked: "
        "move the queen along its rank to the edge file farthest from the black "
        "king's file - Then after any Black move, continue with FR1."
    ),
    "FR3": (
        "FR3 Diagonal check. * If the kings stand in opposition on an edge file, "
        "Black's king is one square from a corner, and the queen is two squares "
        "diagonally inward from that corner, move the queen one square diagonally "
        "onto Black's rank, away from Black's file - Then after any Black move, continue with FR1."
    ),
    "FR4": (
        "FR4 Straight check. * If the kings stand in opposition, move the queen "
        "one square along its file onto Black's rank to check. A check on rank 1 "
        "or rank 8 is mate. If the check is on another rank, then after any Black "
        "move, continue with FR1."
    ),
    "FR5": (
        "FR5 King approach. * If our king is not on the king approach square, move "
        "it towards that square - Then after any Black move, continue with FR1."
    ),
    "FR6": (
        "FR6 Wait. * Move the queen along its rank to the edge file farthest "
        "from the black king's file. If already there, move it one square inward "
        "instead - Then after any Black move, continue with FR1."
    ),
    "FF1": (
        "FF1 Tighten the half cage. If the queen can tighten the file cage by moving "
        "to an unattacked square, without moving to knight distance from Black "
        "when Black is in a corner, do so as far as possible. Diagonal queen "
        "moves are allowed - Then after any Black move, continue with FF1."
    ),
    "FF2": (
        "FF2 Half-cage tightening square attacked. * Moving the queen one square along "
        "its rank towards Black would tighten the half cage, but that square is attacked: "
        "move the queen along its file to the edge rank farthest from the black "
        "king's rank - Then after any Black move, continue with FF1."
    ),
    "FF3": (
        "FF3 Diagonal check. * If the kings stand in opposition on an edge rank, "
        "Black's king is one square from a corner, and the queen is two squares "
        "diagonally inward from that corner, move the queen one square diagonally "
        "onto Black's file, away from Black's rank - Then after any Black move, continue with FF1."
    ),
    "FF4": (
        "FF4 Straight check. * If the kings stand in opposition, move the queen "
        "one square along its rank onto Black's file to check. A check on the a-file "
        "or h-file is mate. If the check is on another file, then after any Black "
        "move, continue with FF1."
    ),
    "FF5": (
        "FF5 King approach. * If our king is not on the king approach square, move "
        "it towards that square - Then after any Black move, continue with FF1."
    ),
    "FF6": (
        "FF6 Wait. * Move the queen along its file to the edge rank farthest "
        "from the black king's rank. If already there, move it one square inward "
        "instead - Then after any Black move, continue with FF1."
    ),
}


# ---------------------------------------------------------------------------
# Independent Derivation & Enumeration of Legal KQK Starting Positions
# ---------------------------------------------------------------------------

def enumerate_legal_kqk_starts() -> Tuple[List[Tuple[int, int, int]], Dict[str, int]]:
    """
    Independently derive and enumerate every legal position with:
      - White king (wk), White queen (wq), Black king (bk)
      - White to move
      - Half-move clock 0, no castling rights, no en-passant square.

    Returns:
      (list of (bk, wk, wq) integer square tuples, breakdown dictionary)
    """
    total_distinct_triples = 0
    adjacent_kings_rejected = 0
    black_in_check_rejected = 0
    legal_starts: List[Tuple[int, int, int]] = []

    for bk in chess.SQUARES:
        for wk in chess.SQUARES:
            if wk == bk:
                continue
            for wq in chess.SQUARES:
                if wq == bk or wq == wk:
                    continue
                total_distinct_triples += 1
                if selector.king_distance(bk, wk) <= 1:
                    adjacent_kings_rejected += 1
                    continue
                b = make_kqk_board(bk, wk, wq, turn=chess.WHITE)
                if not b.is_valid():
                    black_in_check_rejected += 1
                    continue
                legal_starts.append((bk, wk, wq))

    breakdown = {
        "total_distinct_square_triples_64x63x62": total_distinct_triples,
        "rejected_adjacent_kings": adjacent_kings_rejected,
        "rejected_black_king_already_in_check": black_in_check_rejected,
        "legal_starting_positions": len(legal_starts),
    }
    return legal_starts, breakdown


def make_kqk_board(bk: int, wk: int, wq: Optional[int], turn: bool = chess.WHITE) -> chess.Board:
    b = chess.Board(None)
    b.clear()
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    if wq is not None:
        b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.turn = turn
    b.castling_rights = 0
    b.ep_square = None
    b.halfmove_clock = 0
    b.fullmove_number = 1
    return b


def board_pos_key(board: chess.Board) -> Tuple[int, int, Optional[int], bool]:
    """
    Canonical board position key for repetition detection on BOTH turns:
    (black_king_sq, white_king_sq, white_queen_sq_or_None, turn_is_white).
    Since KQK has no castling or en-passant, two KQK boards have identical
    piece placement and side to move iff their (bk, wk, wq, turn) tuples match.
    """
    bk = board.king(chess.BLACK)
    wk = board.king(chess.WHITE)
    qs = list(board.pieces(chess.QUEEN, chess.WHITE))
    wq = qs[0] if qs else None
    assert bk is not None and wk is not None
    return (bk, wk, wq, board.turn)


# ---------------------------------------------------------------------------
# Witness and Outcome Data Structures
# ---------------------------------------------------------------------------

BoardPosKey = Tuple[int, int, Optional[int], bool]
WhiteStateKey = Tuple[int, int, int, selector.MethodMemory]


@dataclass
class WitnessRecord:
    category: str
    start_fen: str
    event_fen: str
    memory_at_event: Dict[str, Any]
    selecting_rule: Optional[str]
    rule_quotation: Optional[str]
    line_uci: List[str]
    line_san_with_rules: List[str]
    details: str
    repeated_board_fen: Optional[str] = None
    occurrence_memories: Optional[List[Dict[str, Any]]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class StartEvaluation:
    start_triple: Tuple[int, int, int]
    start_fen: str
    succeeded: bool
    longest_mating_moves: Optional[int]
    longest_line_uci: List[str] = field(default_factory=list)
    longest_line_san_with_rules: List[str] = field(default_factory=list)
    failure_types: Set[str] = field(default_factory=set)
    has_twofold_board_occurrence: bool = False
    has_continuation_mismatch: bool = False
    continuation_mismatch_rules: Set[str] = field(default_factory=set)
    has_single_move_violation: bool = False
    single_move_violation_rules: Set[str] = field(default_factory=set)
    has_instruction_gap: bool = False
    instruction_gap_rules: Set[str] = field(default_factory=set)


# ---------------------------------------------------------------------------
# Selector Cache and Subtree Summary for Exact Path-History Verification
# ---------------------------------------------------------------------------

@dataclass
class SubtreeSummary:
    """
    Pure subtree summary for a White-to-move state u = (bk, wk, wq, eff_memory)
    when evaluated from an empty ancestor history.
    Used ONLY as a fast path when:
      1) u's subtree is completely free of internal cycles, internal 2-fold/3-fold
         board repetitions, failures, gaps, (*) violations, and continuation mismatches;
      2) current_white_moves + max_white_moves <= max_moves_limit; AND
      3) reachable_board_positions is disjoint from the current ancestor path's board_counts.
    Whenever any of (1)-(3) does not hold, the harness expands the exact path with full
    ancestor history so every witness line, 2-fold/3-fold board repetition across distinct
    method states, and 50-move breach is captured exactly.
    """
    clean_success: bool
    max_white_moves: int
    longest_tail_uci: List[str]
    longest_tail_san_rules: List[str]
    reachable_board_positions: Set[BoardPosKey]


class MeasurementEngine:
    def __init__(
        self,
        selector_fn: Callable[[chess.Board, selector.MethodMemory], selector.SelectionResult] = selector.select_candidates,
        max_white_moves: int = 50,
        max_witnesses_per_category: int = 20,
        max_cache_entries: Optional[int] = 15000,
    ) -> None:
        self.selector_fn = selector_fn
        self.max_white_moves = max_white_moves
        self.max_witnesses_per_category = max_witnesses_per_category
        self.max_cache_entries = max_cache_entries
        self._selector_cache: Dict[WhiteStateKey, selector.SelectionResult] = {}
        self._subtree_cache: Dict[WhiteStateKey, SubtreeSummary] = {}
        self._computing_subtree: Set[WhiteStateKey] = set()
        self._mem_to_id: Dict[selector.MethodMemory, int] = {}
        self._distinct_selector_state_ids: Set[int] = set()
        self.selector_cache_misses: int = 0
        self.cache_evictions_count: int = 0
        self.witnesses: Dict[str, List[WitnessRecord]] = {}

    def maybe_evict_caches_between_starts(self) -> bool:
        """
        Evict reusable completed selector and subtree caches ONLY between fully
        evaluated starts when either cache reaches max_cache_entries.
        """
        if self.max_cache_entries is not None and self.max_cache_entries > 0:
            if (
                len(self._subtree_cache) >= self.max_cache_entries
                or len(self._selector_cache) >= self.max_cache_entries
            ):
                self._subtree_cache.clear()
                self._selector_cache.clear()
                self.cache_evictions_count += 1
                gc.collect()
                return True
        return False

    def _add_witness(self, w: WitnessRecord) -> None:
        lst = self.witnesses.setdefault(w.category, [])
        if len(lst) < self.max_witnesses_per_category:
            lst.append(w)

    @staticmethod
    def normalize_memory(board: chess.Board, mem: selector.MethodMemory) -> selector.MethodMemory:
        if mem.transition == "after_B2":
            if selector.has_half_cage(board):
                return selector.MethodMemory(phase="Phase1", transition="proceed_phase2")
            return selector.MethodMemory(phase="Phase1", transition="continue_rule", next_rule="B1")
        return mem

    def call_selector(self, bk: int, wk: int, wq: int, mem: selector.MethodMemory) -> Tuple[chess.Board, selector.SelectionResult]:
        board = make_kqk_board(bk, wk, wq, turn=chess.WHITE)
        key = (bk, wk, wq, mem)
        res = self._selector_cache.get(key)
        if res is None:
            res = self.selector_fn(board, mem)
            self._selector_cache[key] = res
            self.selector_cache_misses += 1
            mem_id = self._mem_to_id.get(mem)
            if mem_id is None:
                mem_id = len(self._mem_to_id)
                self._mem_to_id[mem] = mem_id
            self._distinct_selector_state_ids.add((mem_id << 18) | (bk << 12) | (wk << 6) | wq)
        return board, res

    def _get_subtree_summary(
        self, bk: int, wk: int, wq: int, eff_mem: selector.MethodMemory, depth: int = 0
    ) -> Optional[SubtreeSummary]:
        if depth >= self.max_white_moves:
            return None
        key = (bk, wk, wq, eff_mem)
        if key in self._subtree_cache:
            return self._subtree_cache[key]
        if key in self._computing_subtree:
            return None

        self._computing_subtree.add(key)
        try:
            board, res = self.call_selector(bk, wk, wq, eff_mem)
            if (
                res.instruction_gap
                or not res.candidates
                or res.single_move_violation
                or res.continuation_mismatch_detected
                or any(t.status == "true_condition_no_legal_move" for t in res.rule_traces)
            ):
                summary = SubtreeSummary(False, 0, [], [], set())
                self._subtree_cache[key] = summary
                return summary

            w_pos: BoardPosKey = (bk, wk, wq, chess.WHITE)
            reachable: Set[BoardPosKey] = {w_pos}
            max_moves = 0
            best_uci: List[str] = []
            best_san: List[str] = []

            for cand in res.candidates:
                mv = chess.Move.from_uci(cand.uci)
                if mv not in board.legal_moves or cand.continuation_mismatch:
                    summary = SubtreeSummary(False, 0, [], [], set())
                    self._subtree_cache[key] = summary
                    return summary

                b_after_w = board.copy()
                b_after_w.push(mv)
                san_label = f"{cand.san} [{cand.selecting_rule}]"

                if b_after_w.is_game_over():
                    if not b_after_w.is_checkmate():
                        summary = SubtreeSummary(False, 0, [], [], set())
                        self._subtree_cache[key] = summary
                        return summary
                    b_pos = board_pos_key(b_after_w)
                    if b_pos == w_pos:
                        summary = SubtreeSummary(False, 0, [], [], set())
                        self._subtree_cache[key] = summary
                        return summary
                    reachable.add(b_pos)
                    if 1 > max_moves:
                        max_moves = 1
                        best_uci = [cand.uci]
                        best_san = [san_label]
                    continue

                b_pos = board_pos_key(b_after_w)
                if b_pos == w_pos:
                    summary = SubtreeSummary(False, 0, [], [], set())
                    self._subtree_cache[key] = summary
                    return summary
                reachable.add(b_pos)

                for b_mv in b_after_w.legal_moves:
                    b_san = b_after_w.san(b_mv)
                    b_after_b = b_after_w.copy()
                    b_after_b.push(b_mv)
                    qs_next = list(b_after_b.pieces(chess.QUEEN, chess.WHITE))
                    if len(qs_next) != 1 or b_after_b.is_game_over():
                        summary = SubtreeSummary(False, 0, [], [], set())
                        self._subtree_cache[key] = summary
                        return summary

                    bk_n = b_after_b.king(chess.BLACK)
                    wk_n = b_after_b.king(chess.WHITE)
                    wq_n = qs_next[0]
                    assert bk_n is not None and wk_n is not None
                    next_mem = self.normalize_memory(b_after_b, cand.memory_after_black_reply(b_after_b))

                    child_sum = self._get_subtree_summary(bk_n, wk_n, wq_n, next_mem, depth + 1)
                    if child_sum is None or not child_sum.clean_success:
                        summary = SubtreeSummary(False, 0, [], [], set())
                        self._subtree_cache[key] = summary
                        return summary

                    # If w_pos or b_pos appears in child_sum.reachable_board_positions,
                    # there is an internal 2-fold board occurrence inside u's subtree!
                    if w_pos in child_sum.reachable_board_positions or b_pos in child_sum.reachable_board_positions:
                        summary = SubtreeSummary(False, 0, [], [], set())
                        self._subtree_cache[key] = summary
                        return summary

                    reachable.update(child_sum.reachable_board_positions)
                    cand_len = 1 + child_sum.max_white_moves
                    if cand_len > self.max_white_moves:
                        summary = SubtreeSummary(False, 0, [], [], set())
                        self._subtree_cache[key] = summary
                        return summary
                    if cand_len > max_moves:
                        max_moves = cand_len
                        best_uci = [cand.uci, b_mv.uci()] + child_sum.longest_tail_uci
                        best_san = [san_label, b_san] + child_sum.longest_tail_san_rules

            summary = SubtreeSummary(True, max_moves, best_uci, best_san, reachable)
            self._subtree_cache[key] = summary
            return summary
        finally:
            self._computing_subtree.remove(key)


    def evaluate_start(self, bk: int, wk: int, wq: int) -> StartEvaluation:
        start_board = make_kqk_board(bk, wk, wq, turn=chess.WHITE)
        start_fen = start_board.fen()
        init_mem = selector.MethodMemory()

        eval_rec = StartEvaluation(
            start_triple=(bk, wk, wq),
            start_fen=start_fen,
            succeeded=True,
            longest_mating_moves=0,
        )

        # Fast-path check at root if the entire root subtree is clean:
        root_sum = self._get_subtree_summary(bk, wk, wq, init_mem)
        if root_sum is not None and root_sum.clean_success and root_sum.max_white_moves <= self.max_white_moves:
            eval_rec.succeeded = True
            eval_rec.longest_mating_moves = root_sum.max_white_moves
            eval_rec.longest_line_uci = list(root_sum.longest_tail_uci)
            eval_rec.longest_line_san_with_rules = list(root_sum.longest_tail_san_rules)
            return eval_rec

        # Full path-history DFS when root subtree is not trivially clean:
        board_counts: Dict[BoardPosKey, int] = {}
        board_occ_memories: Dict[BoardPosKey, List[Dict[str, Any]]] = {}
        active_states: Set[Tuple[int, int, Optional[int], bool, selector.MethodMemory]] = set()
        line_uci: List[str] = []
        line_san: List[str] = []

        def record_board_occurrence(
            pos: BoardPosKey,
            fen_str: str,
            mem_obj: selector.MethodMemory,
            last_rule: Optional[str],
        ) -> int:
            cnt = board_counts.get(pos, 0) + 1
            board_counts[pos] = cnt
            occ_list = board_occ_memories.setdefault(pos, [])
            occ_list.append({
                "occurrence": cnt,
                "turn": "white" if pos[3] == chess.WHITE else "black",
                "fen": fen_str,
                "memory": mem_obj.to_dict(),
                "ply": len(line_uci),
            })
            if cnt == 2:
                eval_rec.has_twofold_board_occurrence = True
                self._add_witness(
                    WitnessRecord(
                        category="twofold_board_occurrence",
                        start_fen=start_fen,
                        event_fen=fen_str,
                        memory_at_event=mem_obj.to_dict(),
                        selecting_rule=last_rule,
                        rule_quotation=RULE_QUOTATIONS.get(last_rule or ""),
                        line_uci=list(line_uci),
                        line_san_with_rules=list(line_san),
                        details=(
                            f"Board position occurred a 2nd time on "
                            f"{'White' if pos[3] == chess.WHITE else 'Black'} turn."
                        ),
                        repeated_board_fen=fen_str,
                        occurrence_memories=[dict(x) for x in occ_list],
                    )
                )
            elif cnt >= 3:
                eval_rec.succeeded = False
                eval_rec.failure_types.add("threefold_repetition")
                self._add_witness(
                    WitnessRecord(
                        category="threefold_repetition",
                        start_fen=start_fen,
                        event_fen=fen_str,
                        memory_at_event=mem_obj.to_dict(),
                        selecting_rule=last_rule,
                        rule_quotation=RULE_QUOTATIONS.get(last_rule or ""),
                        line_uci=list(line_uci),
                        line_san_with_rules=list(line_san),
                        details=(
                            f"Claimable threefold board repetition on "
                            f"{'White' if pos[3] == chess.WHITE else 'Black'} turn."
                        ),
                        repeated_board_fen=fen_str,
                        occurrence_memories=[dict(x) for x in occ_list],
                    )
                )
            return cnt

        def unrecord_board_occurrence(pos: BoardPosKey) -> None:
            board_occ_memories[pos].pop()
            if not board_occ_memories[pos]:
                del board_occ_memories[pos]
            c = board_counts[pos] - 1
            if c == 0:
                del board_counts[pos]
            else:
                board_counts[pos] = c

        def dfs_white(
            cur_bk: int,
            cur_wk: int,
            cur_wq: int,
            cur_mem: selector.MethodMemory,
            white_moves_done: int,
            last_rule: Optional[str],
        ) -> Optional[Tuple[int, List[str], List[str]]]:
            eff_mem = self.normalize_memory(make_kqk_board(cur_bk, cur_wk, cur_wq, chess.WHITE), cur_mem)

            # Check if we can use the clean subtree summary from here:
            sub = self._get_subtree_summary(cur_bk, cur_wk, cur_wq, eff_mem)
            if (
                sub is not None
                and sub.clean_success
                and (white_moves_done + sub.max_white_moves <= self.max_white_moves)
                and sub.reachable_board_positions.isdisjoint(board_counts.keys())
            ):
                return (sub.max_white_moves, sub.longest_tail_uci, sub.longest_tail_san_rules)

            board, res = self.call_selector(cur_bk, cur_wk, cur_wq, eff_mem)
            w_pos: BoardPosKey = (cur_bk, cur_wk, cur_wq, chess.WHITE)
            cnt_w = record_board_occurrence(w_pos, board.fen(), eff_mem, last_rule)
            state_key = (cur_bk, cur_wk, cur_wq, chess.WHITE, eff_mem)
            is_state_cycle = state_key in active_states

            try:
                if cnt_w >= 3:
                    return None
                if is_state_cycle:
                    eval_rec.succeeded = False
                    eval_rec.failure_types.add("cycle_in_state")
                    self._add_witness(
                        WitnessRecord(
                            category="cycle_in_state",
                            start_fen=start_fen,
                            event_fen=board.fen(),
                            memory_at_event=eff_mem.to_dict(),
                            selecting_rule=last_rule,
                            rule_quotation=RULE_QUOTATIONS.get(last_rule or ""),
                            line_uci=list(line_uci),
                            line_san_with_rules=list(line_san),
                            details="Cycle in (board, turn, method_memory) state.",
                            repeated_board_fen=board.fen(),
                            occurrence_memories=[dict(x) for x in board_occ_memories.get(w_pos, [])],
                        )
                    )
                    # Continue until 3rd occurrence so threefold_repetition is also explicitly witnessed
                    # unless already at 3rd occurrence.

                if white_moves_done >= self.max_white_moves:
                    eval_rec.succeeded = False
                    eval_rec.failure_types.add("fifty_move_limit")
                    self._add_witness(
                        WitnessRecord(
                            category="fifty_move_limit",
                            start_fen=start_fen,
                            event_fen=board.fen(),
                            memory_at_event=eff_mem.to_dict(),
                            selecting_rule=last_rule,
                            rule_quotation=RULE_QUOTATIONS.get(last_rule or ""),
                            line_uci=list(line_uci),
                            line_san_with_rules=list(line_san),
                            details=f"Reached {white_moves_done} White moves without checkmate.",
                        )
                    )
                    return None

                # Check (*) zero-move violations on applicable starred rules in rule_traces:
                for rt in res.rule_traces:
                    if rt.status == "true_condition_no_legal_move" and rt.rule in selector.SINGLE_MOVE_CLAIMED_RULES:
                        eval_rec.has_single_move_violation = True
                        eval_rec.single_move_violation_rules.add(rt.rule)
                        self._add_witness(
                            WitnessRecord(
                                category="single_move_violation_zero_moves",
                                start_fen=start_fen,
                                event_fen=board.fen(),
                                memory_at_event=eff_mem.to_dict(),
                                selecting_rule=rt.rule,
                                rule_quotation=RULE_QUOTATIONS.get(rt.rule),
                                line_uci=list(line_uci),
                                line_san_with_rules=list(line_san),
                                details=f"Starred rule {rt.rule} condition held but supplied 0 legal moves: {rt.notes}",
                            )
                        )

                # Check (*) multi-move violations:
                if res.single_move_violation:
                    eval_rec.has_single_move_violation = True
                    for c in res.candidates:
                        if c.claimed_single_move:
                            eval_rec.single_move_violation_rules.add(c.selecting_rule)
                    r_viol = next((c.selecting_rule for c in res.candidates if c.claimed_single_move), None)
                    self._add_witness(
                        WitnessRecord(
                            category="single_move_violation_multiple_moves",
                            start_fen=start_fen,
                            event_fen=board.fen(),
                            memory_at_event=eff_mem.to_dict(),
                            selecting_rule=r_viol,
                            rule_quotation=RULE_QUOTATIONS.get(r_viol or ""),
                            line_uci=list(line_uci),
                            line_san_with_rules=list(line_san),
                            details=f"Starred rule {r_viol} supplied multiple moves: {[c.uci for c in res.candidates]}",
                        )
                    )

                # Check instruction gap:
                if res.instruction_gap or not res.candidates:
                    eval_rec.succeeded = False
                    eval_rec.has_instruction_gap = True
                    eval_rec.failure_types.add("instruction_gap")
                    g_rule = res.gap_label or "UNKNOWN_GAP"
                    eval_rec.instruction_gap_rules.add(g_rule)
                    self._add_witness(
                        WitnessRecord(
                            category="instruction_gap",
                            start_fen=start_fen,
                            event_fen=board.fen(),
                            memory_at_event=eff_mem.to_dict(),
                            selecting_rule=g_rule,
                            rule_quotation=None,
                            line_uci=list(line_uci),
                            line_san_with_rules=list(line_san),
                            details=res.gap_details or "Selector returned instruction_gap.",
                        )
                    )
                    return None

                active_states.add(state_key)
                max_rem = 0
                best_u: List[str] = []
                best_s: List[str] = []
                all_branches_mate = True

                try:
                    for cand in res.candidates:
                        mv = chess.Move.from_uci(cand.uci)
                        if mv not in board.legal_moves:
                            eval_rec.succeeded = False
                            eval_rec.failure_types.add("illegal_move")
                            all_branches_mate = False
                            self._add_witness(
                                WitnessRecord(
                                    category="illegal_move",
                                    start_fen=start_fen,
                                    event_fen=board.fen(),
                                    memory_at_event=eff_mem.to_dict(),
                                    selecting_rule=cand.selecting_rule,
                                    rule_quotation=RULE_QUOTATIONS.get(cand.selecting_rule),
                                    line_uci=list(line_uci) + [cand.uci],
                                    line_san_with_rules=list(line_san) + [f"{cand.uci} [{cand.selecting_rule}]"],
                                    details=f"Candidate {cand.uci} is not a legal move.",
                                )
                            )
                            continue

                        san_label = f"{cand.san} [{cand.selecting_rule}]"
                        line_uci.append(cand.uci)
                        line_san.append(san_label)

                        # Check DEEP RED continuation mismatch:
                        if cand.continuation_mismatch:
                            eval_rec.has_continuation_mismatch = True
                            eval_rec.continuation_mismatch_rules.add(cand.selecting_rule)
                            self._add_witness(
                                WitnessRecord(
                                    category="continuation_mismatch",
                                    start_fen=start_fen,
                                    event_fen=board.fen(),
                                    memory_at_event=eff_mem.to_dict(),
                                    selecting_rule=cand.selecting_rule,
                                    rule_quotation=RULE_QUOTATIONS.get(cand.selecting_rule),
                                    line_uci=list(line_uci),
                                    line_san_with_rules=list(line_san),
                                    details=cand.mismatch_reason or "Continuation mismatch.",
                                )
                            )

                        b_after_w = board.copy()
                        b_after_w.push(mv)
                        b_pos = board_pos_key(b_after_w)
                        cnt_b = record_board_occurrence(
                            b_pos,
                            b_after_w.fen(),
                            cand.memory_after_white_move,
                            cand.selecting_rule,
                        )

                        try:
                            if cnt_b >= 3:
                                all_branches_mate = False
                            elif b_after_w.is_checkmate():
                                if 1 > max_rem:
                                    max_rem = 1
                                    best_u = [cand.uci]
                                    best_s = [san_label]
                            elif b_after_w.is_stalemate():
                                eval_rec.succeeded = False
                                eval_rec.failure_types.add("stalemate")
                                all_branches_mate = False
                                self._add_witness(
                                    WitnessRecord(
                                        category="stalemate",
                                        start_fen=start_fen,
                                        event_fen=board.fen(),
                                        memory_at_event=eff_mem.to_dict(),
                                        selecting_rule=cand.selecting_rule,
                                        rule_quotation=RULE_QUOTATIONS.get(cand.selecting_rule),
                                        line_uci=list(line_uci),
                                        line_san_with_rules=list(line_san),
                                        details=f"White move {cand.uci} ({cand.san}) produces stalemate.",
                                    )
                                )
                            elif b_after_w.is_game_over():
                                eval_rec.succeeded = False
                                eval_rec.failure_types.add("other_draw")
                                all_branches_mate = False
                            else:
                                for b_mv in b_after_w.legal_moves:
                                    b_san = b_after_w.san(b_mv)
                                    b_after_b = b_after_w.copy()
                                    b_after_b.push(b_mv)
                                    line_uci.append(b_mv.uci())
                                    line_san.append(b_san)
                                    try:
                                        qs_next = list(b_after_b.pieces(chess.QUEEN, chess.WHITE))
                                        if len(qs_next) != 1:
                                            eval_rec.succeeded = False
                                            eval_rec.failure_types.add("queen_lost")
                                            all_branches_mate = False
                                            self._add_witness(
                                                WitnessRecord(
                                                    category="queen_lost",
                                                    start_fen=start_fen,
                                                    event_fen=b_after_w.fen(),
                                                    memory_at_event=cand.memory_after_white_move.to_dict(),
                                                    selecting_rule=cand.selecting_rule,
                                                    rule_quotation=RULE_QUOTATIONS.get(cand.selecting_rule),
                                                    line_uci=list(line_uci),
                                                    line_san_with_rules=list(line_san),
                                                    details=f"Black reply {b_mv.uci()} ({b_san}) captures White's queen.",
                                                )
                                            )
                                            continue

                                        bk_n = b_after_b.king(chess.BLACK)
                                        wk_n = b_after_b.king(chess.WHITE)
                                        wq_n = qs_next[0]
                                        assert bk_n is not None and wk_n is not None
                                        next_mem = cand.memory_after_black_reply(b_after_b)

                                        sub_res = dfs_white(
                                            bk_n,
                                            wk_n,
                                            wq_n,
                                            next_mem,
                                            white_moves_done + 1,
                                            cand.selecting_rule,
                                        )
                                        if sub_res is None:
                                            all_branches_mate = False
                                        else:
                                            rem_len, rem_u, rem_s = sub_res
                                            if 1 + rem_len > max_rem:
                                                max_rem = 1 + rem_len
                                                best_u = [cand.uci, b_mv.uci()] + rem_u
                                                best_s = [san_label, b_san] + rem_s
                                    finally:
                                        line_uci.pop()
                                        line_san.pop()
                        finally:
                            unrecord_board_occurrence(b_pos)
                            line_uci.pop()
                            line_san.pop()
                finally:
                    if not is_state_cycle:
                        active_states.remove(state_key)

                if all_branches_mate and eval_rec.succeeded:
                    return (max_rem, best_u, best_s)
                return None
            finally:
                unrecord_board_occurrence(w_pos)

        ans = dfs_white(bk, wk, wq, init_mem, 0, None)
        if ans is not None and eval_rec.succeeded:
            eval_rec.longest_mating_moves = ans[0]
            eval_rec.longest_line_uci = ans[1]
            eval_rec.longest_line_san_with_rules = ans[2]
        else:
            eval_rec.succeeded = False
            eval_rec.longest_mating_moves = None

        return eval_rec


# ---------------------------------------------------------------------------
# Batch Evaluation and Summary Aggregation
# ---------------------------------------------------------------------------

def format_pgn_with_rules(start_fen: str, san_with_rules: List[str]) -> str:
    """Format a ply list of ['Qh5 [FR2]', 'Ka8', ...] as a PGN move text."""
    parts: List[str] = [f'[SetUp "1"]', f'[FEN "{start_fen}"]', ""]
    move_tokens: List[str] = []
    for idx, tok in enumerate(san_with_rules):
        if idx % 2 == 0:
            mnum = (idx // 2) + 1
            move_tokens.append(f"{mnum}. {tok}")
        else:
            move_tokens.append(tok)
    parts.append(" ".join(move_tokens))
    return "\n".join(parts)


def build_per_start_record(start_index: int, ev: StartEvaluation) -> Dict[str, Any]:
    """Build a JSON-serializable per-start record for JSONL output."""
    is_success = bool(ev.succeeded and ev.longest_mating_moves is not None)
    return {
        "start_index": start_index,
        "start_triple": list(ev.start_triple),
        "start_fen": ev.start_fen,
        "succeeded": is_success,
        "longest_white_moves_L": ev.longest_mating_moves if is_success else None,
        "failure_categories": sorted(ev.failure_types),
        "has_instruction_gap": ev.has_instruction_gap,
        "instruction_gap_rules": sorted(ev.instruction_gap_rules),
        "has_single_move_violation": ev.has_single_move_violation,
        "single_move_violation_rules": sorted(ev.single_move_violation_rules),
        "has_continuation_mismatch": ev.has_continuation_mismatch,
        "continuation_mismatch_rules": sorted(ev.continuation_mismatch_rules),
        "has_twofold_board_occurrence": ev.has_twofold_board_occurrence,
        "has_threefold_repetition": "threefold_repetition" in ev.failure_types,
        "has_cycle_in_state": "cycle_in_state" in ev.failure_types,
    }


def run_measurement_on_starts(
    starts: List[Tuple[int, int, int]],
    engine: Optional[MeasurementEngine] = None,
    progress_every: int = 10000,
    is_full_domain: bool = False,
    save_per_start: Optional[str] = None,
    max_cache_entries: Optional[int] = 15000,
) -> Dict[str, Any]:
    eng = engine if engine is not None else MeasurementEngine(max_cache_entries=max_cache_entries)
    t0 = time.time()

    total_examined = len(starts)
    universally_successful = 0
    l_values: List[int] = []
    max_l: Optional[int] = None
    max_l_start_fen: Optional[str] = None
    max_l_uci: List[str] = []
    max_l_san_rules: List[str] = []

    failure_type_counts: Dict[str, int] = {}
    failed_starts_count = 0
    twofold_starts_count = 0

    mismatch_starts_count = 0
    mismatch_rule_counts: Dict[str, int] = {}

    single_move_viol_starts_count = 0
    single_move_viol_rule_counts: Dict[str, int] = {}

    gap_starts_count = 0
    gap_rule_counts: Dict[str, int] = {}

    per_start_fh = None
    records_written = 0
    if save_per_start is not None:
        per_start_path = Path(save_per_start)
        per_start_path.parent.mkdir(parents=True, exist_ok=True)
        per_start_fh = per_start_path.open("w", encoding="utf-8")

    try:
        for i, (bk, wk, wq) in enumerate(starts, start=1):
            ev = eng.evaluate_start(bk, wk, wq)
            if ev.succeeded and ev.longest_mating_moves is not None:
                universally_successful += 1
                l_val = ev.longest_mating_moves
                l_values.append(l_val)
                if max_l is None or l_val > max_l:
                    max_l = l_val
                    max_l_start_fen = ev.start_fen
                    max_l_uci = ev.longest_line_uci
                    max_l_san_rules = ev.longest_line_san_with_rules
            else:
                failed_starts_count += 1
                for ft in ev.failure_types:
                    failure_type_counts[ft] = failure_type_counts.get(ft, 0) + 1

            if ev.has_twofold_board_occurrence:
                twofold_starts_count += 1

            if ev.has_continuation_mismatch:
                mismatch_starts_count += 1
                for r in ev.continuation_mismatch_rules:
                    mismatch_rule_counts[r] = mismatch_rule_counts.get(r, 0) + 1

            if ev.has_single_move_violation:
                single_move_viol_starts_count += 1
                for r in ev.single_move_violation_rules:
                    single_move_viol_rule_counts[r] = single_move_viol_rule_counts.get(r, 0) + 1

            if ev.has_instruction_gap:
                gap_starts_count += 1
                for r in ev.instruction_gap_rules:
                    gap_rule_counts[r] = gap_rule_counts.get(r, 0) + 1

            if per_start_fh is not None:
                rec = build_per_start_record(i, ev)
                per_start_fh.write(json.dumps(rec) + "\n")
                per_start_fh.flush()
                records_written += 1

            eng.maybe_evict_caches_between_starts()

            if progress_every > 0 and (i % progress_every == 0 or i == total_examined):
                elapsed = time.time() - t0
                print(
                    f"[progress] {i}/{total_examined} starts examined "
                    f"({elapsed:.2f}s, ok={universally_successful}, fail={failed_starts_count}, "
                    f"distinct_states={len(eng._distinct_selector_state_ids)}, "
                    f"resident_selector_cache={len(eng._selector_cache)}, "
                    f"resident_subtree_cache={len(eng._subtree_cache)}, "
                    f"evictions={eng.cache_evictions_count})",
                    flush=True,
                )
    finally:
        if per_start_fh is not None:
            per_start_fh.close()

    elapsed_total = time.time() - t0
    all_succeeded = (universally_successful == total_examined and total_examined > 0)
    exact_sum_l = int(sum(l_values))
    mean_l_all = (exact_sum_l / len(l_values)) if (all_succeeded and l_values) else None
    max_l_all = max_l if all_succeeded else None

    cohort_mean_l = (exact_sum_l / len(l_values)) if l_values else None

    return {
        "is_full_domain": is_full_domain,
        "exhaustive_run_and_draw_checks_complete": is_full_domain,
        "elapsed_seconds": round(elapsed_total, 4),
        "legal_starting_positions_examined": total_examined,
        "starts_that_mate_under_every_choice_and_reply": universally_successful,
        "failed_starts_count": failed_starts_count,
        "all_starts_denominator": total_examined,
        "all_starts_sum_L": exact_sum_l if all_succeeded else None,
        "all_starts_max_L": max_l_all,
        "all_starts_mean_L": round(mean_l_all, 6) if mean_l_all is not None else None,
        "successful_cohort_denominator": universally_successful,
        "successful_cohort_sum_L": exact_sum_l,
        "successful_cohort_max_L": max_l,
        "successful_cohort_mean_L": round(cohort_mean_l, 6) if cohort_mean_l is not None else None,
        "failed_start_length_treatment": (
            "Failed starts have longest_white_moves_L = null in per-start JSONL and are excluded "
            "from successful_cohort_sum_L, successful_cohort_denominator, successful_cohort_max_L, "
            "and successful_cohort_mean_L. All-starts length statistics (all_starts_sum_L, "
            "all_starts_max_L, all_starts_mean_L) are defined only when failed_starts_count == 0 "
            "(otherwise null)."
        ),
        "per_start_jsonl_path": str(save_per_start) if save_per_start is not None else None,
        "per_start_records_written": records_written if save_per_start is not None else 0,
        "longest_line_example": {
            "start_fen": max_l_start_fen,
            "white_moves_L": max_l,
            "line_uci": max_l_uci,
            "line_san_with_rules": max_l_san_rules,
            "pgn_with_rules": (
                format_pgn_with_rules(max_l_start_fen, max_l_san_rules)
                if max_l_start_fen is not None
                else None
            ),
        },
        "failure_types_and_affected_starts": failure_type_counts,
        "twofold_board_occurrence_affected_starts": twofold_starts_count,
        "deep_red_continuation_mismatches": {
            "affected_starts": mismatch_starts_count,
            "by_rule": mismatch_rule_counts,
        },
        "one_move_claim_violations": {
            "affected_starts": single_move_viol_starts_count,
            "by_rule": single_move_viol_rule_counts,
        },
        "instruction_gap_results": {
            "affected_starts": gap_starts_count,
            "by_rule": gap_rule_counts,
        },
        "selector_unique_states_evaluated": len(eng._distinct_selector_state_ids),
        "selector_cache_miss_evaluations": eng.selector_cache_misses,
        "between_start_cache_evictions": eng.cache_evictions_count,
        "max_cache_entries_threshold": eng.max_cache_entries,
        "final_resident_selector_cache_entries": len(eng._selector_cache),
        "final_resident_subtree_cache_entries": len(eng._subtree_cache),
        "witnesses": {k: [w.to_dict() for w in v] for k, v in eng.witnesses.items()},
    }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generic exhaustive measurement harness for KQK half-board."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("count-starts", help="Derive and report the number of legal KQK White-to-move starts.")

    p_smoke = sub.add_parser("smoke", help="Run a small explicitly limited smoke test on a few FENs.")
    p_smoke.add_argument("--output-json", default=None, help="Optional file path to save smoke JSON output.")
    p_smoke.add_argument(
        "--save-per-start",
        default=None,
        help="Optional file path to incrementally write one JSONL record per start.",
    )
    p_smoke.add_argument(
        "--max-cache-entries",
        type=int,
        default=15000,
        help="Maximum selector/subtree cache entries before between-start eviction (0 disables).",
    )

    p_full = sub.add_parser("full-run", help="Run exhaustive measurement across all legal KQK starts.")
    p_full.add_argument("--output-json", required=True, help="Path to write machine-readable summary JSON.")
    p_full.add_argument(
        "--save-per-start",
        default=None,
        help="Optional file path to incrementally write one JSONL record per start.",
    )
    p_full.add_argument("--progress-every", type=int, default=10000, help="Progress log interval.")
    p_full.add_argument(
        "--max-cache-entries",
        type=int,
        default=15000,
        help="Maximum selector/subtree cache entries before between-start eviction (0 disables).",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.cmd == "count-starts":
        _, breakdown = enumerate_legal_kqk_starts()
        print(json.dumps(breakdown, indent=2))
        return 0

    if args.cmd == "smoke":
        smoke_fens = [
            "k7/8/K7/8/8/8/8/1Q6 w - - 0 1",
            "k7/8/1Q6/1K6/8/8/8/8 w - - 0 1",
            "2k5/8/1K6/8/8/8/3Q4/8 w - - 0 1",
            "k7/2K5/7Q/8/8/8/8/8 w - - 0 1",
            "8/1k6/8/Q7/K7/8/8/8 w - - 0 1",
            "QK6/3k4/8/8/8/8/8/8 w - - 0 1",
        ]
        starts: List[Tuple[int, int, int]] = []
        for fen in smoke_fens:
            b = chess.Board(fen)
            assert b.is_valid(), f"Invalid smoke FEN: {fen}"
            starts.append(selector.get_pieces(b))
        res = run_measurement_on_starts(
            starts,
            progress_every=0,
            is_full_domain=False,
            save_per_start=args.save_per_start,
            max_cache_entries=args.max_cache_entries,
        )
        out_str = json.dumps(res, indent=2)
        if args.output_json:
            Path(args.output_json).write_text(out_str + "\n", encoding="utf-8")
        print(out_str)
        return 0

    if args.cmd == "full-run":
        starts, breakdown = enumerate_legal_kqk_starts()
        print(f"[start] Enumerated {len(starts)} legal KQK starts: {json.dumps(breakdown)}", flush=True)
        res = run_measurement_on_starts(
            starts,
            progress_every=args.progress_every,
            is_full_domain=True,
            save_per_start=args.save_per_start,
            max_cache_entries=args.max_cache_entries,
        )
        res["enumeration_breakdown"] = breakdown
        Path(args.output_json).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        print(f"[done] Saved full-run summary to {args.output_json}", flush=True)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
