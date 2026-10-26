#!/usr/bin/env python3
"""Generic exhaustive measurement harness for the frozen KQK quarter-board selector.

Calls the unchanged `/work/kqk.py` selector (`select_candidates` and
`advance_after_black_move`) while enforcing all measurement requirements from
`prompt.md` / Stage 2 instructions:
  1. Independent enumeration of all legal White-to-move KQK positions
     (half-move clock 0, no castling rights, no en-passant square).
  2. Full exploration of every permitted White candidate (including all ties) and
     every legal Black reply.
  3. Exact tracking of actual board-history occurrences on BOTH White and Black turns:
     - Distinguishes a 2nd board occurrence (play continues) from a claimable
       threefold repetition (3rd occurrence of the same piece placement + side to move,
       which is recorded as a draw/repetition failure).
     - Enforces the 50-move rule (> 50 White moves without checkmate and without
       capture, or queen loss).
  4. Audits and records separately:
     - Chess-outcome failures (instruction gap / missing move, illegal move,
       stalemate, loss of queen, threefold repetition, 50-move limit / cycle).
     - DEEP RED instruction/continuation mismatches (including both rule-level
       continuation mismatches and phase exit-state mismatches).
     - Single-move (*) claim violations (0 or >1 candidates supplied by a *-marked rule).
     - Instruction-gap results naming the rule and witness line.
  5. Supports injecting synthetic selector callbacks for control tests (`controls.py`)
     to verify harness behavior on success, failing tied choice, 2nd board occurrence
     vs. 3-fold repetition across distinct method states on both turns, and cycles.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import gc
import hashlib
import json
import os
import sys
import time
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Set, Tuple

_MEASUREMENT_DIR = os.path.dirname(os.path.abspath(__file__))
_WORK_DIR = os.path.dirname(_MEASUREMENT_DIR)
if _WORK_DIR not in sys.path:
    sys.path.insert(0, _WORK_DIR)

import chess  # type: ignore
import kqk  # type: ignore


# ---------------------------------------------------------------------------
# Board Key and Legal KQK Position Enumeration
# ---------------------------------------------------------------------------

# BoardPosKey represents an actual board position for repetition tracking:
# (wk_sq, wq_sq_or_None, bk_sq, turn_bool)
BoardPosKey = Tuple[int, Optional[int], int, bool]

# FullStateKey includes the method memory (for White-to-move nodes):
# (wk_sq, wq_sq, bk_sq, mode, target_phase, target_rule, starting_corner)
WhiteNodeKey = Tuple[
    int, int, int, str, Optional[str], Optional[str], Optional[str]
]


def board_pos_key(board: chess.Board) -> BoardPosKey:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wq_Set = board.pieces(chess.QUEEN, chess.WHITE)
    wq = next(iter(wq_Set)) if wq_Set else None
    assert wk is not None and bk is not None
    return (wk, wq, bk, board.turn)


def board_from_kqk_squares(wk: int, wq: int, bk: int, turn: bool = chess.WHITE) -> chess.Board:
    b = chess.Board(None)
    b.clear()
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    b.castling_rights = 0
    b.ep_square = None
    b.halfmove_clock = 0
    b.fullmove_number = 1
    return b


def enumerate_legal_kqk_starts() -> Tuple[List[Tuple[int, int, int]], Dict[str, int]]:
    """Independently enumerate all 64*63*62 ordered triples of distinct squares for
    (WK, WQ, BK) with White to move, and filter by `chess.Board.is_valid()`.

    Returns:
      - list of valid (wk, wq, bk) triples
      - breakdown dictionary explaining the combinatorial derivation
    """
    total_triples = 0
    kings_adjacent = 0
    bk_in_queen_check = 0
    valid_starts: List[Tuple[int, int, int]] = []

    for wk in range(64):
        for wq in range(64):
            if wq == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wq:
                    continue
                total_triples += 1
                b = board_from_kqk_squares(wk, wq, bk, chess.WHITE)
                status = b.status()
                if status == chess.STATUS_VALID:
                    valid_starts.append((wk, wq, bk))
                else:
                    if kqk.king_distance(wk, bk) <= 1:
                        kings_adjacent += 1
                    else:
                        bk_in_queen_check += 1

    breakdown = {
        "total_distinct_square_triples_64x63x62": total_triples,
        "invalid_kings_adjacent": kings_adjacent,
        "invalid_bk_already_in_queen_check": bk_in_queen_check,
        "legal_starting_positions": len(valid_starts),
    }
    return valid_starts, breakdown


# ---------------------------------------------------------------------------
# Phase Exit-State Audit Helper
# ---------------------------------------------------------------------------

def check_phase_exit_state(
    phase: str,
    delivers_mate: bool,
    board_after_black: Optional[chess.Board],
    cage_before_white: Optional[kqk.CageInfo],
) -> Tuple[bool, Optional[str]]:
    """Verify the stated Exit state of `phase` when a phase is left:
    'Exit state describes the position when a phase is left: after Black's reply to the
    phase's last White move, or at mate.'
    """
    if phase == "ZERO_A":
        # Exit state: mate.
        if delivers_mate:
            return True, None
        return False, "Phase zero A exit state is 'mate', but phase ended without mate."

    if phase == "ZERO_B":
        # Exit state: mate.
        if delivers_mate:
            return True, None
        return False, "Phase zero B exit state is 'mate', but phase ended without mate."

    if phase == "ONE":
        # Exit state: a queen quarter cage.
        if delivers_mate:
            return False, "Phase one exit state is 'a queen quarter cage' after Black's reply, not mate."
        assert board_after_black is not None
        cage_after = kqk.get_queen_quarter_cage(board_after_black)
        if cage_after is not None:
            return True, None
        return False, f"Phase one exit state requires 'a queen quarter cage', but none exists at {board_after_black.fen()}."

    if phase == "TWO":
        # Exit state: a smaller queen quarter cage (or mate per A1).
        if delivers_mate:
            return True, None
        assert board_after_black is not None
        cage_after = kqk.get_queen_quarter_cage(board_after_black)
        if (
            cage_after is not None
            and cage_before_white is not None
            and cage_after.corner == cage_before_white.corner
            and cage_after.size < cage_before_white.size
        ):
            return True, None
        return (
            False,
            f"Phase two exit state requires 'a smaller queen quarter cage', but got {cage_after.to_dict() if cage_after else None} at {board_after_black.fen()}.",
        )

    if phase == "THREE":
        # Exit state: a one-line cage, possibly already the final cage.
        if delivers_mate:
            return False, "Phase three exit state is 'a one-line cage', not mate."
        assert board_after_black is not None
        cage_after = kqk.get_queen_quarter_cage(board_after_black)
        if cage_after is not None and cage_after.is_one_line:
            return True, None
        return (
            False,
            f"Phase three exit state requires 'a one-line cage', but got {cage_after.to_dict() if cage_after else None} at {board_after_black.fen()}.",
        )

    if phase == "FOUR":
        # Exit state: the final cage.
        if delivers_mate:
            return False, "Phase four exit state is 'the final cage', not mate."
        assert board_after_black is not None
        cage_after = kqk.get_queen_quarter_cage(board_after_black)
        if cage_after is not None and cage_after.is_final:
            return True, None
        return (
            False,
            f"Phase four exit state requires 'the final cage', but got {cage_after.to_dict() if cage_after else None} at {board_after_black.fen()}.",
        )

    if phase == "FIVE":
        # Exit state: checkmate.
        if delivers_mate:
            return True, None
        return False, "Phase five exit state is 'checkmate', but phase ended without checkmate."

    return True, None


# ---------------------------------------------------------------------------
# Generic Traversal Engine (with Exact Repetition & 2nd-vs-3rd Occurrence Tracking)
# ---------------------------------------------------------------------------

SelectorFn = Callable[[chess.Board, kqk.MethodState], kqk.SelectionResult]
AdvanceFn = Callable[[chess.Board, kqk.CandidateMove], kqk.MethodState]


@dataclass
class StartEvalSummary:
    """Complete evaluation outcome for a single starting position."""

    start_fen: str
    success: bool
    longest_mating_moves: Optional[int]
    longest_line_trace: List[Dict[str, Any]] = field(default_factory=list)
    failure_types: Set[str] = field(default_factory=set)
    failure_witness: Optional[Dict[str, Any]] = field(default_factory=lambda: None)
    deep_red_mismatches: List[Dict[str, Any]] = field(default_factory=list)
    one_move_violations: List[Dict[str, Any]] = field(default_factory=list)
    instruction_gaps: List[Dict[str, Any]] = field(default_factory=list)
    second_occurrence_seen: bool = False


@dataclass
class _SubtreeMemo:
    """Pure subtree summary for a WhiteNodeKey when no board in `subtree_boards`
    appears in the caller's ancestor path history and remaining moves fit within 50.
    """

    all_succeed: bool
    max_remaining_white_moves: int
    best_line: List[Dict[str, Any]]
    has_internal_second_occurrence: bool
    subtree_boards: FrozenSet[BoardPosKey]
    deep_red_events: List[Dict[str, Any]]
    one_move_events: List[Dict[str, Any]]
    gap_events: List[Dict[str, Any]]
    failure_types: FrozenSet[str]
    failure_witness_rel: Optional[Dict[str, Any]]


DEFAULT_MAX_CACHE_ENTRIES = 20000


class ExhaustiveEvaluator:
    """Evaluates starting positions under a selector and continuation function."""

    def __init__(
        self,
        selector_fn: SelectorFn = lambda b, s: kqk.select_candidates(b, s, raise_on_gap=False),
        advance_fn: AdvanceFn = kqk.advance_after_black_move,
        max_white_moves: int = 50,
        max_cache_entries: Optional[int] = DEFAULT_MAX_CACHE_ENTRIES,
    ) -> None:
        self.selector_fn = selector_fn
        self.advance_fn = advance_fn
        self.max_white_moves = max_white_moves
        self.max_cache_entries: Optional[int] = (
            max_cache_entries if (max_cache_entries is not None and max_cache_entries > 0) else None
        )
        self._selection_cache: Dict[WhiteNodeKey, kqk.SelectionResult] = {}
        self._clean_subtree_memo: Dict[WhiteNodeKey, _SubtreeMemo] = {}
        self.cache_evictions_count: int = 0
        self.peak_clean_subtree_memo_size: int = 0
        self.peak_selection_cache_size: int = 0
        self.cumulative_clean_subtree_memo_inserts: int = 0
        self.cumulative_clean_subtree_memo_hits: int = 0
        self.cumulative_selection_cache_inserts: int = 0
        self.cumulative_selection_cache_hits: int = 0

    def _maybe_evict_caches_between_starts(self) -> bool:
        """Evict reusable caches strictly between completed starting-position evaluations
        when either cache reaches `self.max_cache_entries`.
        """
        memo_len = len(self._clean_subtree_memo)
        sel_len = len(self._selection_cache)
        if memo_len > self.peak_clean_subtree_memo_size:
            self.peak_clean_subtree_memo_size = memo_len
        if sel_len > self.peak_selection_cache_size:
            self.peak_selection_cache_size = sel_len
        if self.max_cache_entries is not None and (
            memo_len >= self.max_cache_entries or sel_len >= self.max_cache_entries
        ):
            self._clean_subtree_memo.clear()
            self._selection_cache.clear()
            self.cache_evictions_count += 1
            gc.collect()
            return True
        return False

    def cache_telemetry(self) -> Dict[str, Any]:
        """Return bounded-cache and cumulative state-insert telemetry."""
        return {
            "max_cache_entries_threshold": self.max_cache_entries,
            "between_start_cache_evictions": self.cache_evictions_count,
            "peak_active_clean_subtree_memo_entries": max(
                self.peak_clean_subtree_memo_size, len(self._clean_subtree_memo)
            ),
            "peak_active_selection_cache_entries": max(
                self.peak_selection_cache_size, len(self._selection_cache)
            ),
            "final_active_clean_subtree_memo_entries": len(self._clean_subtree_memo),
            "final_active_selection_cache_entries": len(self._selection_cache),
            "cumulative_clean_subtree_memo_inserts_including_post_eviction": (
                self.cumulative_clean_subtree_memo_inserts
            ),
            "cumulative_clean_subtree_memo_hits": self.cumulative_clean_subtree_memo_hits,
            "cumulative_selection_cache_inserts_including_post_eviction": (
                self.cumulative_selection_cache_inserts
            ),
            "cumulative_selection_cache_hits": self.cumulative_selection_cache_hits,
            "telemetry_note": (
                "Reusable caches (_clean_subtree_memo and _selection_cache) are evicted only "
                "between fully evaluated starting positions when either active cache reaches "
                "max_cache_entries_threshold. Cumulative insert counts include states re-inserted "
                "after between-start evictions; peak/final active counts reflect bounded in-memory "
                "dictionary sizes."
            ),
        }

    @staticmethod
    def _white_node_key(board: chess.Board, state: kqk.MethodState) -> WhiteNodeKey:
        wk, wq, bk = kqk.get_pieces(board)
        return (
            wk,
            wq,
            bk,
            state.mode,
            state.target_phase,
            state.target_rule,
            state.starting_corner,
        )

    def _get_selection(
        self, board: chess.Board, state: kqk.MethodState
    ) -> kqk.SelectionResult:
        key = self._white_node_key(board, state)
        res = self._selection_cache.get(key)
        if res is None:
            res = self.selector_fn(board, state)
            self._selection_cache[key] = res
            self.cumulative_selection_cache_inserts += 1
        else:
            self.cumulative_selection_cache_hits += 1
        return res

    def evaluate_start(
        self,
        board: chess.Board,
        initial_state: Optional[kqk.MethodState] = None,
    ) -> StartEvalSummary:
        if initial_state is None:
            initial_state = kqk.MethodState(mode="initial")

        start_fen = board.fen()
        summary = StartEvalSummary(
            start_fen=start_fen,
            success=True,
            longest_mating_moves=None,
        )

        b0_key = board_pos_key(board)
        path_counts: Dict[BoardPosKey, int] = {b0_key: 1}
        path_trace: List[Dict[str, Any]] = []

        ok, max_rem, best_line, _, _ = self._dfs_white(
            board=board,
            state=initial_state,
            white_moves_played=0,
            path_counts=path_counts,
            path_trace=path_trace,
            summary=summary,
        )
        if ok and not summary.failure_types:
            summary.success = True
            summary.longest_mating_moves = max_rem
            summary.longest_line_trace = [
                {**step, "move_offset": i} for i, step in enumerate(best_line, start=1)
            ]
        else:
            summary.success = False
            summary.longest_mating_moves = None
        self._maybe_evict_caches_between_starts()
        return summary

    def _record_failure(
        self,
        summary: StartEvalSummary,
        ftype: str,
        detail: str,
        fen: str,
        state: kqk.MethodState,
        path_trace: List[Dict[str, Any]],
        extra: Optional[Dict[str, Any]] = None,
    ) -> None:
        summary.failure_types.add(ftype)
        if summary.failure_witness is None:
            w: Dict[str, Any] = {
                "failure_type": ftype,
                "detail": detail,
                "fen": fen,
                "state": state.to_dict(),
                "line": list(path_trace),
            }
            if extra:
                w.update(extra)
            summary.failure_witness = w

    def _dfs_white(
        self,
        board: chess.Board,
        state: kqk.MethodState,
        white_moves_played: int,
        path_counts: Dict[BoardPosKey, int],
        path_trace: List[Dict[str, Any]],
        summary: StartEvalSummary,
    ) -> Tuple[bool, int, List[Dict[str, Any]], FrozenSet[BoardPosKey], bool]:
        """Explore White's turn at `(board, state)`.

        Returns:
          (all_succeed, max_remaining_white_moves, best_line_from_here,
           subtree_boards_visited, subtree_had_second_occurrence)
        """
        w_pos_key = board_pos_key(board)
        node_key = self._white_node_key(board, state)

        # Check if we can use a clean memoized subtree result:
        memo = self._clean_subtree_memo.get(node_key)
        if memo is not None:
            # Safe to use memo ONLY IF:
            # 1) no board inside memo.subtree_boards (other than w_pos_key at count 1)
            #    is already in path_counts, AND w_pos_key itself has count == 1 and
            #    only appears once at the root of memo,
            # 2) not memo.has_internal_second_occurrence, and
            # 3) white_moves_played + memo.max_remaining_white_moves <= self.max_white_moves
            ancestor_overlap = False
            if path_counts.get(w_pos_key, 0) > 1 or memo.has_internal_second_occurrence:
                ancestor_overlap = True
            else:
                for b_key in path_counts:
                    if b_key != w_pos_key and b_key in memo.subtree_boards:
                        ancestor_overlap = True
                        break
            if (
                not ancestor_overlap
                and memo.all_succeed
                and (white_moves_played + memo.max_remaining_white_moves <= self.max_white_moves)
            ):
                self.cumulative_clean_subtree_memo_hits += 1
                for ev in memo.deep_red_events:
                    summary.deep_red_mismatches.append(
                        {**ev, "prefix_line": list(path_trace)}
                    )
                for ev in memo.one_move_events:
                    summary.one_move_violations.append(
                        {**ev, "prefix_line": list(path_trace)}
                    )
                return (
                    True,
                    memo.max_remaining_white_moves,
                    memo.best_line,
                    memo.subtree_boards,
                    False,
                )

        # Otherwise perform full path-history DFS from this White node:
        dr_len_before = len(summary.deep_red_mismatches)
        om_len_before = len(summary.one_move_violations)
        local_boards: Set[BoardPosKey] = {w_pos_key}
        child_frozensets: List[FrozenSet[BoardPosKey]] = []
        had_second_occ = path_counts.get(w_pos_key, 0) >= 2
        if had_second_occ:
            summary.second_occurrence_seen = True

        res = self._get_selection(board, state)
        cage_before = kqk.get_queen_quarter_cage(board)

        # Check one-move (*) claim violation at this position:
        local_one_move_events: List[Dict[str, Any]] = []
        if res.single_move_violation is not None:
            ev = {
                "fen": board.fen(),
                "state": state.to_dict(),
                "phase": res.active_phase,
                "rule": res.selecting_rule,
                "candidate_ucis": [c.uci for c in res.candidates],
                "violation": res.single_move_violation,
                "line": list(path_trace),
            }
            summary.one_move_violations.append(ev)
            local_one_move_events.append(ev)

        # Check instruction gap or missing candidates:
        if res.is_instruction_gap or not res.candidates:
            gap_ev = {
                "fen": board.fen(),
                "state": state.to_dict(),
                "phase": res.active_phase,
                "rule": res.selecting_rule,
                "gap_type": res.gap_type or "NO_CANDIDATES",
                "gap_reason": res.gap_reason or "Selector returned no candidates.",
                "line": list(path_trace),
            }
            summary.instruction_gaps.append(gap_ev)
            self._record_failure(
                summary,
                "instruction_gap",
                gap_ev["gap_reason"],
                board.fen(),
                state,
                path_trace,
                {"rule": res.selecting_rule, "gap_type": gap_ev["gap_type"]},
            )
            return False, 0, [], frozenset(local_boards), had_second_occ

        # Check 50-move limit before making move (if playing this move exceeds max_white_moves):
        if white_moves_played + 1 > self.max_white_moves:
            self._record_failure(
                summary,
                "fifty_move_limit",
                f"Exceeded {self.max_white_moves} White moves without checkmate.",
                board.fen(),
                state,
                path_trace,
            )
            return False, 0, [], frozenset(local_boards), had_second_occ

        all_succeed = True
        max_rem_moves = 0
        best_line: List[Dict[str, Any]] = []
        local_deep_red_events: List[Dict[str, Any]] = []

        for cand in res.candidates:
            wmove = chess.Move.from_uci(cand.uci)
            if wmove not in board.legal_moves:
                self._record_failure(
                    summary,
                    "illegal_move",
                    f"Rule {cand.selecting_rule} supplied illegal move {cand.uci}.",
                    board.fen(),
                    state,
                    path_trace,
                )
                all_succeed = False
                continue

            b_after_w = board.copy(stack=False)
            b_after_w.push(wmove)
            step_entry: Dict[str, Any] = {
                "move_offset": len(path_trace) + 1,
                "fen_before_white": board.fen(),
                "state_before_white": state.to_dict(),
                "phase": res.active_phase,
                "rule": res.selecting_rule,
                "candidates_uci": [c.uci for c in res.candidates],
                "white_uci": cand.uci,
                "white_san": cand.san,
            }

            if cand.deep_red_mismatch:
                dr_ev = {
                    "fen": board.fen(),
                    "state": state.to_dict(),
                    "phase": res.active_phase,
                    "rule": cand.selecting_rule,
                    "white_uci": cand.uci,
                    "white_san": cand.san,
                    "reason": cand.deep_red_reason,
                    "line": list(path_trace) + [step_entry],
                }
                summary.deep_red_mismatches.append(dr_ev)
                local_deep_red_events.append(dr_ev)

            # Check terminal outcomes immediately after White's move:
            if b_after_w.is_checkmate():
                if 1 > max_rem_moves:
                    max_rem_moves = 1
                    best_line = [step_entry]
                continue

            if b_after_w.is_stalemate():
                self._record_failure(
                    summary,
                    "stalemate",
                    f"White move {cand.uci} ({cand.san}) under rule {cand.selecting_rule} delivered stalemate.",
                    board.fen(),
                    state,
                    path_trace + [step_entry],
                )
                all_succeed = False
                continue

            # Check repetition on Black's turn!
            b_pos_key = board_pos_key(b_after_w)
            local_boards.add(b_pos_key)
            new_b_count = path_counts.get(b_pos_key, 0) + 1
            if new_b_count >= 2:
                had_second_occ = True
                summary.second_occurrence_seen = True
            if new_b_count >= 3:
                self._record_failure(
                    summary,
                    "threefold_repetition_black_turn",
                    f"Threefold repetition reached on Black's turn at {b_after_w.fen()}.",
                    b_after_w.fen(),
                    state,
                    path_trace + [step_entry],
                    {"repeated_board_key": list(b_pos_key), "occurrence_count": new_b_count},
                )
                all_succeed = False
                continue

            path_counts[b_pos_key] = new_b_count
            try:
                for bmove in b_after_w.legal_moves:
                    b_after_b = b_after_w.copy(stack=False)
                    b_after_b.push(bmove)

                    def _build_full_step(bm: chess.Move = bmove, bab: chess.Board = b_after_b, ns: Optional[kqk.MethodState] = None) -> Dict[str, Any]:
                        d = {
                            **step_entry,
                            "black_uci": bm.uci(),
                            "black_san": b_after_w.san(bm),
                            "fen_after_black": bab.fen(),
                        }
                        if ns is not None:
                            d["next_state"] = ns.to_dict()
                        return d

                    # Check if White's queen was captured:
                    if not b_after_b.pieces(chess.QUEEN, chess.WHITE):
                        self._record_failure(
                            summary,
                            "queen_lost",
                            f"Black move {bmove.uci()} ({b_after_w.san(bmove)}) captured White's queen.",
                            b_after_w.fen(),
                            state,
                            path_trace + [_build_full_step()],
                        )
                        all_succeed = False
                        continue

                    next_state = self.advance_fn(b_after_b, cand)

                    # Check phase exit-state compliance when leaving a phase:
                    leaving_phase = False
                    if next_state.mode == "proceed_phase" and next_state.target_phase != res.active_phase:
                        leaving_phase = True
                    elif (
                        next_state.mode == "continue_rule"
                        and next_state.target_rule in kqk.RULE_TO_PHASE
                        and kqk.RULE_TO_PHASE[next_state.target_rule] != res.active_phase
                    ):
                        leaving_phase = True
                    if leaving_phase and res.active_phase is not None:
                        exit_ok, exit_err = check_phase_exit_state(
                            res.active_phase, False, b_after_b, cage_before
                        )
                        if not exit_ok:
                            dr_ev = {
                                "fen": board.fen(),
                                "state": state.to_dict(),
                                "phase": res.active_phase,
                                "rule": cand.selecting_rule,
                                "white_uci": cand.uci,
                                "black_uci": bmove.uci(),
                                "reason": exit_err,
                                "line": list(path_trace) + [_build_full_step(ns=next_state)],
                            }
                            summary.deep_red_mismatches.append(dr_ev)
                            local_deep_red_events.append(dr_ev)

                    # Check repetition on White's next turn:
                    next_w_key = board_pos_key(b_after_b)
                    local_boards.add(next_w_key)
                    new_w_count = path_counts.get(next_w_key, 0) + 1
                    if new_w_count >= 2:
                        had_second_occ = True
                        summary.second_occurrence_seen = True
                    if new_w_count >= 3:
                        self._record_failure(
                            summary,
                            "threefold_repetition_white_turn",
                            f"Threefold repetition reached on White's turn at {b_after_b.fen()}.",
                            b_after_b.fen(),
                            next_state,
                            path_trace + [_build_full_step(ns=next_state)],
                            {
                                "repeated_board_key": list(next_w_key),
                                "occurrence_count": new_w_count,
                            },
                        )
                        all_succeed = False
                        continue

                    path_counts[next_w_key] = new_w_count
                    lazy_step = {
                        **step_entry,
                        "black_uci": bmove.uci(),
                    }
                    path_trace.append(lazy_step)
                    try:
                        child_ok, child_rem, child_line, child_boards, child_sec = (
                            self._dfs_white(
                                board=b_after_b,
                                state=next_state,
                                white_moves_played=white_moves_played + 1,
                                path_counts=path_counts,
                                path_trace=path_trace,
                                summary=summary,
                            )
                        )
                        child_frozensets.append(child_boards)
                        if child_sec:
                            had_second_occ = True
                        if not child_ok:
                            all_succeed = False
                        else:
                            if 1 + child_rem > max_rem_moves:
                                max_rem_moves = 1 + child_rem
                                best_line = [_build_full_step(ns=next_state)] + child_line
                    finally:
                        path_trace.pop()
                        if new_w_count == 1:
                            del path_counts[next_w_key]
                        else:
                            path_counts[next_w_key] = new_w_count - 1
            finally:
                if new_b_count == 1:
                    del path_counts[b_pos_key]
                else:
                    path_counts[b_pos_key] = new_b_count - 1

        subtree_frozen: FrozenSet[BoardPosKey] = (
            frozenset(local_boards).union(*child_frozensets)
            if child_frozensets
            else frozenset(local_boards)
        )

        had_audit_event = (
            len(summary.deep_red_mismatches) > dr_len_before
            or len(summary.one_move_violations) > om_len_before
        )

        # Cache in _clean_subtree_memo ONLY if completely clean
        # (all succeed, no 2nd board occurrence, and no audit event anywhere in the subtree):
        if (
            all_succeed
            and not had_second_occ
            and not had_audit_event
            and node_key not in self._clean_subtree_memo
        ):
            self._clean_subtree_memo[node_key] = _SubtreeMemo(
                all_succeed=True,
                max_remaining_white_moves=max_rem_moves,
                best_line=best_line,
                has_internal_second_occurrence=False,
                subtree_boards=subtree_frozen,
                deep_red_events=local_deep_red_events,
                one_move_events=local_one_move_events,
                gap_events=[],
                failure_types=frozenset(),
                failure_witness_rel=None,
            )
            self.cumulative_clean_subtree_memo_inserts += 1

        return all_succeed, max_rem_moves, best_line, subtree_frozen, had_second_occ


# ---------------------------------------------------------------------------
# Command-Line Interface for Enumeration, Smoke Tests, and Full Run
# ---------------------------------------------------------------------------

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def format_line_as_pgn(start_fen: str, line: List[Dict[str, Any]]) -> str:
    headers = [
        '[Event "KQK Quarter-Board Exhaustive Measurement"]',
        f'[FEN "{start_fen}"]',
        '[SetUp "1"]',
    ]
    moves_str: List[str] = []
    for idx, step in enumerate(line, start=1):
        w_san = step.get("white_san", step.get("white_uci"))
        rule = step.get("rule", "?")
        part = f"{idx}. {w_san} {{{rule}}}"
        if "black_san" in step:
            part += f" {step['black_san']}"
        moves_str.append(part)
    return "\n".join(headers) + "\n\n" + " ".join(moves_str)


def build_per_start_record(
    start_index: int, s_res: StartEvalSummary
) -> Dict[str, Any]:
    """Construct a single-line JSONL record for an evaluated starting position."""
    failure_cats = sorted(s_res.failure_types)
    gap_rules = sorted({ev.get("rule", "?") for ev in s_res.instruction_gaps})
    star_rules = sorted({ev.get("rule", "?") for ev in s_res.one_move_violations})
    cont_rules = sorted({ev.get("rule", "?") for ev in s_res.deep_red_mismatches})
    threefold_seen = (
        "threefold_repetition_white_turn" in s_res.failure_types
        or "threefold_repetition_black_turn" in s_res.failure_types
    )
    return {
        "start_index": start_index,
        "start_fen": s_res.start_fen,
        "success": s_res.success,
        "longest_white_moves": s_res.longest_mating_moves if s_res.success else None,
        "failure_categories": failure_cats,
        "has_instruction_gap": bool(s_res.instruction_gaps),
        "instruction_gap_rules": gap_rules,
        "has_star_violation": bool(s_res.one_move_violations),
        "star_violation_rules": star_rules,
        "has_continuation_mismatch": bool(s_res.deep_red_mismatches),
        "continuation_mismatch_rules": cont_rules,
        "second_board_occurrence_seen": s_res.second_occurrence_seen,
        "threefold_repetition_seen": threefold_seen,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Exhaustive measurement harness for the frozen KQK quarter-board selector."
    )
    parser.add_argument(
        "--enumerate-only",
        action="store_true",
        help="Only enumerate and report the number of legal KQK starting positions.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Run a limited smoke test on the first N legal starting positions.",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Run the full-domain exhaustive measurement across all legal starting positions.",
    )
    parser.add_argument(
        "--output-json",
        default=None,
        help="Path to write the machine-readable JSON summary.",
    )
    parser.add_argument(
        "--save-per-start",
        default=None,
        help="Path to incrementally write one JSONL record per evaluated starting position.",
    )
    parser.add_argument(
        "--progress-every",
        type=int,
        default=5000,
        help="Log progress every K starting positions (default: 5000).",
    )
    parser.add_argument(
        "--max-cache-entries",
        type=int,
        default=DEFAULT_MAX_CACHE_ENTRIES,
        help=(
            f"Between-start cache eviction threshold for _clean_subtree_memo and _selection_cache "
            f"(default: {DEFAULT_MAX_CACHE_ENTRIES}; 0 for unbounded)."
        ),
    )
    args = parser.parse_args(argv)

    t0 = time.time()
    start_iso = datetime.now(timezone.utc).isoformat()
    valid_starts, breakdown = enumerate_legal_kqk_starts()

    if args.enumerate_only:
        out = {
            "mode": "enumerate_only",
            "timestamp_utc": start_iso,
            "enumeration": breakdown,
            "elapsed_seconds": round(time.time() - t0, 3),
        }
        print(json.dumps(out, indent=2))
        if args.output_json:
            with open(args.output_json, "w") as f:
                json.dump(out, f, indent=2)
        return 0

    if not args.full and args.limit is None:
        parser.error("Specify either --enumerate-only, --limit N, or --full.")

    subset = valid_starts if args.full else valid_starts[: args.limit]
    evaluator = ExhaustiveEvaluator(max_cache_entries=args.max_cache_entries)

    universal_success_count = 0
    total_longest_sum = 0
    max_longest: Optional[int] = None
    max_longest_start_fen: Optional[str] = None
    max_longest_line: List[Dict[str, Any]] = []

    failure_type_counts: Dict[str, int] = {}
    failed_starts_count = 0
    first_failure_witness: Optional[Dict[str, Any]] = None

    deep_red_starts_count = 0
    deep_red_by_rule: Dict[str, int] = {}
    first_deep_red_witness: Optional[Dict[str, Any]] = None

    one_move_starts_count = 0
    one_move_by_rule: Dict[str, int] = {}
    first_one_move_witness: Optional[Dict[str, Any]] = None

    gap_starts_count = 0
    gap_by_rule: Dict[str, int] = {}
    first_gap_witness: Optional[Dict[str, Any]] = None

    second_occ_starts_count = 0
    per_start_records_written = 0

    per_start_fh = (
        open(args.save_per_start, "w", encoding="utf-8", buffering=1)
        if args.save_per_start
        else None
    )
    try:
        for idx, (wk, wq, bk) in enumerate(subset, start=1):
            b = board_from_kqk_squares(wk, wq, bk, chess.WHITE)
            s_res = evaluator.evaluate_start(b)
            if per_start_fh is not None:
                rec = build_per_start_record(idx, s_res)
                per_start_fh.write(json.dumps(rec) + "\n")
                per_start_fh.flush()
                per_start_records_written += 1

            if s_res.second_occurrence_seen:
                second_occ_starts_count += 1

            if s_res.success:
                universal_success_count += 1
                assert s_res.longest_mating_moves is not None
                L_s = s_res.longest_mating_moves
                total_longest_sum += L_s
                if max_longest is None or L_s > max_longest:
                    max_longest = L_s
                    max_longest_start_fen = s_res.start_fen
                    max_longest_line = s_res.longest_line_trace
            else:
                failed_starts_count += 1
                for ft in s_res.failure_types:
                    failure_type_counts[ft] = failure_type_counts.get(ft, 0) + 1
                if first_failure_witness is None and s_res.failure_witness is not None:
                    first_failure_witness = {
                        "start_fen": s_res.start_fen,
                        **s_res.failure_witness,
                    }

            if s_res.deep_red_mismatches:
                deep_red_starts_count += 1
                rules_hit = {ev.get("rule", "?") for ev in s_res.deep_red_mismatches}
                for r in rules_hit:
                    deep_red_by_rule[r] = deep_red_by_rule.get(r, 0) + 1
                if first_deep_red_witness is None:
                    first_deep_red_witness = {
                        "start_fen": s_res.start_fen,
                        "event": s_res.deep_red_mismatches[0],
                    }

            if s_res.one_move_violations:
                one_move_starts_count += 1
                rules_hit = {ev.get("rule", "?") for ev in s_res.one_move_violations}
                for r in rules_hit:
                    one_move_by_rule[r] = one_move_by_rule.get(r, 0) + 1
                if first_one_move_witness is None:
                    first_one_move_witness = {
                        "start_fen": s_res.start_fen,
                        "event": s_res.one_move_violations[0],
                    }

            if s_res.instruction_gaps:
                gap_starts_count += 1
                rules_hit = {ev.get("rule", "?") for ev in s_res.instruction_gaps}
                for r in rules_hit:
                    gap_by_rule[r] = gap_by_rule.get(r, 0) + 1
                if first_gap_witness is None:
                    first_gap_witness = {
                        "start_fen": s_res.start_fen,
                        "event": s_res.instruction_gaps[0],
                    }

            if args.progress_every and idx % args.progress_every == 0:
                elapsed = time.time() - t0
                print(
                    f"[PROGRESS] {idx}/{len(subset)} starts evaluated "
                    f"({elapsed:.2f}s, universal_success={universal_success_count}, "
                    f"failed={failed_starts_count}, max_L={max_longest}, "
                    f"evictions={evaluator.cache_evictions_count}, "
                    f"active_memo={len(evaluator._clean_subtree_memo)})",
                    flush=True,
                )
    finally:
        if per_start_fh is not None:
            per_start_fh.close()

    end_iso = datetime.now(timezone.utc).isoformat()
    elapsed_total = round(time.time() - t0, 3)

    is_complete_full_run = bool(args.full and len(subset) == len(valid_starts))
    all_starts_succeeded = is_complete_full_run and (failed_starts_count == 0)

    summary_data: Dict[str, Any] = {
        "mode": "full" if args.full else f"smoke_limit_{args.limit}",
        "start_time_utc": start_iso,
        "end_time_utc": end_iso,
        "elapsed_seconds": elapsed_total,
        "hashes": {
            "prompt_md": sha256_file(os.path.join(_WORK_DIR, "prompt.md")),
            "instructions_md": sha256_file(os.path.join(_WORK_DIR, "instructions.md")),
            "reading_md": sha256_file(os.path.join(_WORK_DIR, "reading.md")),
            "kqk_py": sha256_file(os.path.join(_WORK_DIR, "kqk.py")),
            "harness_py": sha256_file(os.path.abspath(__file__)),
        },
        "enumeration": breakdown,
        "cache_telemetry": evaluator.cache_telemetry(),
        "legal_starting_positions_examined": len(subset),
        "all_start_denominator": len(subset),
        "starts_that_mate_under_every_choice_and_reply": universal_success_count,
        "failed_starts_count": failed_starts_count,
        "failed_start_length_treatment": (
            "Failed starts (starts where any permitted White candidate choice or legal "
            "Black reply fails to force checkmate within 50 White moves) have "
            "longest_white_moves = null in per-start JSONL and are excluded from "
            "successful_cohort_total_longest_sum and successful_cohort_denominator; "
            "when failed_starts_count > 0 (or on a partial run), all_start_max_L and "
            "all_start_mean_L are reported as null alongside the successful-cohort metrics."
        ),
        "all_start_max_L": max_longest if all_starts_succeeded else None,
        "all_start_mean_L": (
            round(total_longest_sum / len(subset), 6) if all_starts_succeeded else None
        ),
        "successful_cohort_total_longest_sum": total_longest_sum,
        "successful_cohort_denominator": universal_success_count,
        "successful_cohort_max_L": max_longest,
        "successful_cohort_mean_L": (
            round(total_longest_sum / universal_success_count, 6)
            if universal_success_count > 0
            else None
        ),
        "per_start_jsonl_path": args.save_per_start,
        "per_start_records_written": per_start_records_written,
        "failure_types_and_affected_starts": failure_type_counts,
        "first_failure_witness": first_failure_witness,
        "deep_red_affected_starts": deep_red_starts_count,
        "deep_red_by_rule": deep_red_by_rule,
        "first_deep_red_witness": first_deep_red_witness,
        "one_move_claim_violations_affected_starts": one_move_starts_count,
        "one_move_claim_violations_by_rule": one_move_by_rule,
        "first_one_move_witness": first_one_move_witness,
        "instruction_gap_affected_starts": gap_starts_count,
        "instruction_gap_by_rule": gap_by_rule,
        "first_instruction_gap_witness": first_gap_witness,
        "starts_with_second_board_occurrence": second_occ_starts_count,
        "exhaustive_run_and_draw_checks_complete": is_complete_full_run,
        "longest_line_start_fen": max_longest_start_fen,
        "longest_line_pgn": (
            format_line_as_pgn(max_longest_start_fen, max_longest_line)
            if max_longest_start_fen
            else None
        ),
        "longest_line_steps": max_longest_line,
    }

    if args.output_json:
        with open(args.output_json, "w") as f:
            json.dump(summary_data, f, indent=2)
    print(json.dumps(summary_data, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
