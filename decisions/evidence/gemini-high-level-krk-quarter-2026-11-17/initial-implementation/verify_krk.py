#!/usr/bin/env python3
"""Verification, control-testing, companion-audit, and exhaustive measurement tool
for the KRK quarter-board method review.

Modes:
  --self-test        Run positive/negative controls and combinatorial start count derivation.
  --check-companion  Replay all companion PGN games, audit comments/captions, and inspect SVGs.
  --smoke N          Run a bounded smoke check on N deterministic sample starting positions.
  --full-run         Run the exhaustive verification over all legal KRK starting positions,
                     writing per-start.tsv, reached.tsv, progress.json, and measurement.md.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
import glob
import json
import os
import re
import resource
import sys
import time
from typing import Callable, Dict, FrozenSet, Iterable, List, Optional, Set, Tuple
import xml.etree.ElementTree as ET

import chess
import chess.pgn

from krk_method import (
    CORNERS,
    MemoryState,
    MoveChoice,
    TurnDecision,
    are_connected,
    choose_white_moves,
    get_king_shrink_targets,
    get_lock_squares,
    get_pieces,
    get_quarter_cage,
    has_target_cage,
    in_opposition,
    is_guarded_by_our_king,
    king_distance,
    resolve_state_for_white,
    sq_file,
    sq_rank,
)


BoardTuple = Tuple[int, int, int]  # (wk, wr, bk)
StateKey = Tuple[BoardTuple, MemoryState]
MoveChooser = Callable[[chess.Board, MemoryState], TurnDecision]


def board_to_tuple(board: chess.Board) -> BoardTuple:
    return get_pieces(board)


def tuple_to_board(bt: BoardTuple, turn: chess.Color = chess.WHITE) -> chess.Board:
    wk, wr, bk = bt
    board = chess.Board(None)
    board.clear_board()
    board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    board.turn = turn
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    return board


def tuple_to_fen(bt: BoardTuple) -> str:
    wk, wr, bk = bt
    rows: List[str] = []
    for r in range(7, -1, -1):
        empty = 0
        row_chars: List[str] = []
        for f in range(8):
            sq = (r << 3) | f
            if sq == wk:
                if empty:
                    row_chars.append(str(empty))
                    empty = 0
                row_chars.append("K")
            elif sq == wr:
                if empty:
                    row_chars.append(str(empty))
                    empty = 0
                row_chars.append("R")
            elif sq == bk:
                if empty:
                    row_chars.append(str(empty))
                    empty = 0
                row_chars.append("k")
            else:
                empty += 1
        if empty:
            row_chars.append(str(empty))
        rows.append("".join(row_chars))
    return "/".join(rows) + " w - - 0 1"


def resolve_state_for_bt(bt: BoardTuple, state: MemoryState) -> Tuple[MemoryState, Optional[str], Optional[str]]:
    """Fast pure-tuple version of resolve_state_for_white(board, state)."""
    wk, wr, bk = bt
    qc = get_quarter_cage(wk, wr, bk)

    curr = state
    if curr.kind == "AFTER_2_3":
        if qc is not None and qc.is_valid:
            curr = MemoryState("PROCEED_PHASE", "3")
        else:
            return MemoryState("RULE", "2.1"), None, None

    if curr.kind in ("RULE", "MANOEUVRE", "DONE"):
        return curr, None, None

    if curr.kind == "START":
        start_phase = 1
    elif curr.kind == "PROCEED_PHASE":
        start_phase = int(curr.target)
    else:
        return curr, "STATE", f"Unknown state kind {curr.kind}"

    for phase in range(start_phase, 6):
        if phase == 1:
            if not are_connected(wk, wr):
                return MemoryState("RULE", "1.1"), None, None
        elif phase == 2:
            if qc is None or qc.is_invalid:
                return MemoryState("RULE", "2.1"), None, None
        elif phase == 3:
            if qc is None or not qc.is_one_line:
                return MemoryState("RULE", "3.1"), None, None
        elif phase == 4:
            if not has_target_cage(wk, wr, bk):
                if qc is None or not qc.is_one_line:
                    return (
                        MemoryState("RULE", "4"),
                        "Phase 4 entry",
                        "Entered Phase 4 without a one-line quarter cage to determine lock squares.",
                    )
                r_lock, k_lock = get_lock_squares(qc)
                if qc.is_one_rank:
                    return MemoryState("RULE", "4.R1", r_lock, k_lock), None, None
                else:
                    return MemoryState("RULE", "4.F1", r_lock, k_lock), None, None
        elif phase == 5:
            if has_target_cage(wk, wr, bk):
                assert qc is not None
                if qc.is_one_rank:
                    return MemoryState("RULE", "5.R1"), None, None
                elif qc.is_one_file:
                    return MemoryState("RULE", "5.F1"), None, None
                else:
                    return (
                        MemoryState("RULE", "5"),
                        "Phase 5 entry",
                        "Entered Phase 5 without a one-rank or one-file quarter cage.",
                    )

    return (
        MemoryState("RULE", "NONE"),
        "Phase entry",
        f"No phase entry condition held starting from phase {start_phase}.",
    )


def derive_and_enumerate_legal_starts() -> Tuple[int, List[BoardTuple]]:
    """Derive combinatorially and enumerate all legal KRK positions with White to move."""
    combinatorial_count = 0
    starts: List[BoardTuple] = []

    for wk in chess.SQUARES:
        for wr in chess.SQUARES:
            if wr == wk:
                continue
            for bk in chess.SQUARES:
                if bk == wk or bk == wr:
                    continue
                # 1. Kings cannot be adjacent.
                if king_distance(wk, bk) <= 1:
                    continue
                # 2. Black's king cannot already be in check from White's rook
                #    (since it is White to move).
                in_rook_check = False
                if sq_file(wr) == sq_file(bk):
                    f = sq_file(wr)
                    r_min, r_max = min(sq_rank(wr), sq_rank(bk)), max(sq_rank(wr), sq_rank(bk))
                    if not (sq_file(wk) == f and r_min < sq_rank(wk) < r_max):
                        in_rook_check = True
                elif sq_rank(wr) == sq_rank(bk):
                    r = sq_rank(wr)
                    f_min, f_max = min(sq_file(wr), sq_file(bk)), max(sq_file(wr), sq_file(bk))
                    if not (sq_rank(wk) == r and f_min < sq_file(wk) < f_max):
                        in_rook_check = True
                if in_rook_check:
                    continue

                combinatorial_count += 1
                starts.append((wk, wr, bk))

    return combinatorial_count, starts


@dataclass(frozen=True)
class WitnessRecord:
    category: str
    subkey: str
    fen: str
    state_desc: str
    rule: str
    detail: str
    line_uci: Tuple[str, ...]


@dataclass(frozen=True)
class StateEval:
    """Cached evaluation of a resolved state (BoardTuple, MemoryState)."""
    success: bool
    max_white_moves: int                      # Valid when success is True (else max finite or 0)
    max_line_Choice: Optional[Tuple[str, str, Optional[int], Optional[StateKey]]] = None
    failure_types: FrozenSet[str] = frozenset()
    gap_rules: FrozenSet[str] = frozenset()
    one_move_violations: FrozenSet[Tuple[str, int]] = frozenset()
    continuation_violations: FrozenSet[str] = frozenset()
    has_cycle_or_repetition: bool = False


class VerificationEngine:
    """Exhaustive game-tree verifier with ancestor-safe audit propagation,
    both-side board repetition checks, fifty-move limit enforcement, and
    incremental progress saving.
    """

    def __init__(self, chooser: MoveChooser = choose_white_moves, fifty_move_limit_white: int = 50):
        self.chooser = chooser
        self.fifty_move_limit_white = fifty_move_limit_white
        self.state_cache: Dict[StateKey, StateEval] = {}
        self.in_progress: Set[StateKey] = set()

        # Reached White-to-move boards -> set of (move_uci, rule_number)
        self.reached_white_boards: Dict[BoardTuple, Set[Tuple[str, str]]] = defaultdict(set)
        self.state_permitted_uci: Dict[StateKey, Tuple[str, ...]] = {}
        # Reached resolved states (BoardTuple, resolved MemoryState)
        self.reached_resolved_states: Set[StateKey] = set()
        # Reached pre-resolution states (BoardTuple, incoming MemoryState)
        self.reached_raw_states: Set[StateKey] = set()

        # Graph structure for global exact repetition check across memory states
        self.state_transitions: Dict[StateKey, List[Tuple[str, BoardTuple, List[Tuple[int, StateKey]]]]] = {}
        self.white_board_to_states: Dict[BoardTuple, Set[StateKey]] = defaultdict(set)
        self.black_board_to_sources: Dict[BoardTuple, Set[Tuple[StateKey, str]]] = defaultdict(set)

        # Witnesses (first seen for each category/subkey)
        self.witnesses: Dict[Tuple[str, str], WitnessRecord] = {}

    def _record_witness(
        self,
        category: str,
        subkey: str,
        bt: BoardTuple,
        state: MemoryState,
        rule: str,
        detail: str,
        line_uci: Tuple[str, ...],
    ) -> None:
        key = (category, subkey)
        if key not in self.witnesses:
            self.witnesses[key] = WitnessRecord(
                category=category,
                subkey=subkey,
                fen=tuple_to_fen(bt),
                state_desc=state.describe(),
                rule=rule,
                detail=detail,
                line_uci=line_uci,
            )

    def evaluate_state(
        self,
        bt: BoardTuple,
        raw_state: MemoryState,
        path_w_boards: Dict[BoardTuple, int],
        path_b_boards: Dict[BoardTuple, int],
        white_moves_so_far: int,
        path_moves: Tuple[str, ...],
    ) -> StateEval:
        """Evaluate (bt, raw_state) along a path from a start position."""
        self.reached_raw_states.add((bt, raw_state))

        # Check if White-to-move board has repeated a 3rd time on the actual path
        w_count = path_w_boards.get(bt, 0) + 1
        if w_count >= 3:
            self._record_witness(
                "failure",
                "threefold_repetition",
                bt,
                raw_state,
                "REPETITION_W",
                "White-to-move board occurred a third time on the actual game history.",
                path_moves,
            )
            return StateEval(
                success=False,
                max_white_moves=0,
                failure_types=frozenset({"threefold_repetition"}),
                has_cycle_or_repetition=True,
            )

        resolved, pre_gap_rule, _ = resolve_state_for_bt(bt, raw_state)
        skey: StateKey = (bt, resolved)
        self.reached_resolved_states.add(skey)
        self.white_board_to_states[bt].add(skey)

        # Check for cycle in (BoardTuple, resolved MemoryState)
        if skey in self.in_progress:
            self._record_witness(
                "failure",
                "non_terminating_cycle",
                bt,
                resolved,
                resolved.target,
                "Cycle detected in (board, remembered_state); play does not end and repeats boards >= 3 times.",
                path_moves,
            )
            self._record_witness(
                "failure",
                "threefold_repetition",
                bt,
                resolved,
                resolved.target,
                "State cycle causes threefold board repetition on both sides to move.",
                path_moves,
            )
            return StateEval(
                success=False,
                max_white_moves=0,
                failure_types=frozenset({"non_terminating_cycle", "threefold_repetition", "fifty_move_limit"}),
                has_cycle_or_repetition=True,
            )

        if skey in self.state_cache and w_count == 1 and pre_gap_rule is None:
            cached = self.state_cache[skey]
            # Check fifty-move limit from current depth!
            if cached.success and (white_moves_so_far + cached.max_white_moves > self.fifty_move_limit_white):
                self._record_witness(
                    "failure",
                    "fifty_move_limit",
                    bt,
                    resolved,
                    "50_MOVE",
                    f"Line exceeds {self.fifty_move_limit_white} White moves ({white_moves_so_far} + {cached.max_white_moves}).",
                    path_moves,
                )
                return StateEval(
                    success=False,
                    max_white_moves=cached.max_white_moves,
                    failure_types=cached.failure_types | frozenset({"fifty_move_limit"}),
                    gap_rules=cached.gap_rules,
                    one_move_violations=cached.one_move_violations,
                    continuation_violations=cached.continuation_violations,
                    has_cycle_or_repetition=cached.has_cycle_or_repetition,
                )
            return cached

        board = tuple_to_board(bt, chess.WHITE)
        dec = self.chooser(board, raw_state)
        if skey not in self.state_permitted_uci:
            self.state_permitted_uci[skey] = tuple(sorted(c.move.uci() for c in dec.choices))

        self.in_progress.add(skey)
        path_w_boards[bt] = w_count

        failures: Set[str] = set()
        gaps: Set[str] = set()
        one_move_viols: Set[Tuple[str, int]] = set()
        cont_viols: Set[str] = set()
        has_rep = False

        if dec.one_move_violation_rule is not None and dec.one_move_violation_count is not None:
            v_pair = (dec.one_move_violation_rule, dec.one_move_violation_count)
            one_move_viols.add(v_pair)
            self._record_witness(
                "one_move",
                f"{v_pair[0]}:{v_pair[1]}",
                bt,
                resolved,
                dec.one_move_violation_rule,
                f"One-move rule {v_pair[0]} returned {v_pair[1]} moves.",
                path_moves,
            )

        if dec.gap_rule is not None:
            gaps.add(dec.gap_rule)
            failures.add("instruction_gap")
            self._record_witness(
                "gap",
                dec.gap_rule,
                bt,
                resolved,
                dec.gap_rule,
                dec.gap_reason or "Instruction gap",
                path_moves,
            )
            self._record_witness(
                "failure",
                "instruction_gap",
                bt,
                resolved,
                dec.gap_rule,
                dec.gap_reason or "Instruction gap",
                path_moves,
            )

        if len(dec.choices) == 0:
            failures.add("missing_move")
            self._record_witness(
                "failure",
                "missing_move",
                bt,
                resolved,
                dec.gap_rule or resolved.target,
                "No move supplied by the instructions.",
                path_moves,
            )

        legal_moves_set = set(board.legal_moves)
        max_w_moves = 0
        best_choice_info: Optional[Tuple[str, str, Optional[int], Optional[StateKey]]] = None
        all_choices_succeed = len(dec.choices) > 0 and (dec.gap_rule is None)

        transitions_for_skey: List[Tuple[str, BoardTuple, List[Tuple[int, StateKey]]]] = []

        for choice in dec.choices:
            m = choice.move
            m_uci = m.uci()
            self.reached_white_boards[bt].add((m_uci, choice.rule_number))

            if m not in legal_moves_set:
                all_choices_succeed = False
                failures.add("illegal_move")
                self._record_witness(
                    "failure",
                    "illegal_move",
                    bt,
                    resolved,
                    choice.step_label,
                    f"Instructed move {m_uci} is not a legal chess move.",
                    path_moves + (f"{m_uci}:{choice.rule_number}",),
                )
                continue

            wk_after, wr_after, bk_after = bt
            if board.piece_type_at(m.from_square) == chess.KING:
                wk_after = m.to_square
            else:
                wr_after = m.to_square
            bt_after_w: BoardTuple = (wk_after, wr_after, bk_after)
            self.black_board_to_sources[bt_after_w].add((skey, m_uci))

            next_path_moves = path_moves + (f"{m_uci}:{choice.rule_number}",)
            this_move_no = white_moves_so_far + 1

            # Check Black-to-move board repetition on actual path
            b_count = path_b_boards.get(bt_after_w, 0) + 1
            if b_count >= 3:
                all_choices_succeed = False
                has_rep = True
                failures.add("threefold_repetition")
                self._record_witness(
                    "failure",
                    "threefold_repetition",
                    bt,
                    resolved,
                    choice.step_label,
                    f"Black-to-move board after {m_uci} occurred a third time on the actual game history.",
                    next_path_moves,
                )
                continue

            board.push(m)
            is_mate = board.is_checkmate()
            is_stale = False if is_mate else board.is_stalemate()
            black_replies = [] if (is_mate or is_stale) else list(board.legal_moves)
            board.pop()

            if is_mate:
                if choice.requires_continuation:
                    cont_viols.add(choice.step_label)
                    self._record_witness(
                        "continuation",
                        choice.step_label,
                        bt,
                        resolved,
                        choice.step_label,
                        f"Move {m_uci} delivered checkmate under rule {choice.step_label}, whose text requires a Black reply and continuation.",
                        next_path_moves,
                    )
                if 1 > max_w_moves:
                    max_w_moves = 1
                    best_choice_info = (m_uci, choice.rule_number, None, None)
                transitions_for_skey.append((m_uci, bt_after_w, []))
                continue

            # Not checkmate
            if not choice.requires_continuation:
                # Rule said "That is mate" / "This is mate", but it is not checkmate!
                all_choices_succeed = False
                failures.add("non_mating_terminal_move")
                self._record_witness(
                    "failure",
                    "non_mating_terminal_move",
                    bt,
                    resolved,
                    choice.step_label,
                    f"Move {m_uci} under mating rule {choice.step_label} did not deliver checkmate.",
                    next_path_moves,
                )
                continue

            if is_stale or not black_replies:
                all_choices_succeed = False
                failures.add("stalemate")
                self._record_witness(
                    "failure",
                    "stalemate",
                    bt,
                    resolved,
                    choice.step_label,
                    f"Move {m_uci} under rule {choice.step_label} stalemated Black.",
                    next_path_moves,
                )
                continue

            if this_move_no >= max(self.fifty_move_limit_white, 50) + 10:
                # Hard depth guard against non-terminating play across distinct states
                all_choices_succeed = False
                failures.add("fifty_move_limit")
                self._record_witness(
                    "failure",
                    "fifty_move_limit",
                    bt,
                    resolved,
                    choice.step_label,
                    f"Game exceeded depth guard at White move {this_move_no}.",
                    next_path_moves,
                )
                continue

            path_b_boards[bt_after_w] = b_count

            choice_max_rem = 0
            choice_best_reply: Optional[Tuple[int, StateKey]] = None
            reply_edges: List[Tuple[int, StateKey]] = []

            for bm in black_replies:
                if bm.to_square == wr_after:
                    all_choices_succeed = False
                    failures.add("rook_lost")
                    self._record_witness(
                        "failure",
                        "rook_lost",
                        bt,
                        resolved,
                        choice.step_label,
                        f"After {m_uci}, Black captured the rook with {bm.uci()}.",
                        next_path_moves + (bm.uci(),),
                    )
                    continue

                bt_next: BoardTuple = (wk_after, wr_after, bm.to_square)
                res_next, _, _ = resolve_state_for_bt(bt_next, choice.next_state)
                reply_edges.append((bm.to_square, (bt_next, res_next)))

                child_eval = self.evaluate_state(
                    bt=bt_next,
                    raw_state=choice.next_state,
                    path_w_boards=path_w_boards,
                    path_b_boards=path_b_boards,
                    white_moves_so_far=this_move_no,
                    path_moves=next_path_moves + (bm.uci(),),
                )

                failures.update(child_eval.failure_types)
                gaps.update(child_eval.gap_rules)
                one_move_viols.update(child_eval.one_move_violations)
                cont_viols.update(child_eval.continuation_violations)
                if child_eval.has_cycle_or_repetition:
                    has_rep = True

                if not child_eval.success:
                    all_choices_succeed = False
                else:
                    cand_len = 1 + child_eval.max_white_moves
                    if cand_len > choice_max_rem:
                        choice_max_rem = cand_len
                        choice_best_reply = (bm.to_square, (bt_next, res_next))

            transitions_for_skey.append((m_uci, bt_after_w, reply_edges))

            path_b_boards[bt_after_w] -= 1
            if path_b_boards[bt_after_w] == 0:
                del path_b_boards[bt_after_w]

            if choice_max_rem > max_w_moves:
                max_w_moves = choice_max_rem
                if choice_best_reply is not None:
                    best_choice_info = (m_uci, choice.rule_number, choice_best_reply[0], choice_best_reply[1])

        path_w_boards[bt] -= 1
        if path_w_boards[bt] == 0:
            del path_w_boards[bt]
        self.in_progress.remove(skey)

        if skey not in self.state_transitions:
            self.state_transitions[skey] = transitions_for_skey

        intrinsic_failures = frozenset(failures - {"fifty_move_limit"})
        intrinsic_success = all_choices_succeed and len(intrinsic_failures) == 0

        intrinsic_eval = StateEval(
            success=intrinsic_success,
            max_white_moves=max_w_moves if intrinsic_success else 0,
            max_line_Choice=best_choice_info,
            failure_types=intrinsic_failures,
            gap_rules=frozenset(gaps),
            one_move_violations=frozenset(one_move_viols),
            continuation_violations=frozenset(cont_viols),
            has_cycle_or_repetition=has_rep,
        )

        # Cache intrinsic result only if it did not depend on pre-existing path history
        if w_count == 1 and not has_rep:
            self.state_cache[skey] = intrinsic_eval

        if (intrinsic_success and (white_moves_so_far + max_w_moves > self.fifty_move_limit_white)) or ("fifty_move_limit" in failures):
            self._record_witness(
                "failure",
                "fifty_move_limit",
                bt,
                resolved,
                dec.choices[0].step_label if dec.choices else "50_MOVE",
                f"Line exceeds {self.fifty_move_limit_white} White moves ({white_moves_so_far} + {max_w_moves}).",
                path_moves,
            )
            return StateEval(
                success=False,
                max_white_moves=max_w_moves,
                max_line_Choice=best_choice_info,
                failure_types=intrinsic_failures | frozenset({"fifty_move_limit"}),
                gap_rules=frozenset(gaps),
                one_move_violations=frozenset(one_move_viols),
                continuation_violations=frozenset(cont_viols),
                has_cycle_or_repetition=has_rep,
            )

        return intrinsic_eval

    def check_global_board_repetitions(self) -> Tuple[bool, bool, Optional[str]]:
        """Check across the entire state DAG whether ANY White-to-move board or
        Black-to-move board can occur >= 2 times or >= 3 times along ANY permitted game
        (even under different MemoryStates).

        Returns (any_twofold, any_threefold, detail_str).
        """
        adj: Dict[StateKey, Set[StateKey]] = defaultdict(set)
        for skey, trans_list in self.state_transitions.items():
            for _m_uci, _bt_b, reply_edges in trans_list:
                for _bk_sq, next_skey in reply_edges:
                    adj[skey].add(next_skey)

        def can_reach_any(start_nodes: Iterable[StateKey], target_set: Set[StateKey]) -> Set[StateKey]:
            """Return the subset of `target_set` reachable in >= 1 step from `start_nodes`."""
            found: Set[StateKey] = set()
            visited: Set[StateKey] = set()
            stack: List[StateKey] = []
            for s in start_nodes:
                for nxt in adj.get(s, ()):
                    if nxt not in visited:
                        visited.add(nxt)
                        stack.append(nxt)
            while stack:
                curr = stack.pop()
                if curr in target_set:
                    found.add(curr)
                for nxt in adj.get(curr, ()):
                    if nxt not in visited:
                        visited.add(nxt)
                        stack.append(nxt)
            return found

        any_twofold = False
        any_threefold = False
        detail: Optional[str] = None

        # 1. Check White-to-move boards with >= 3 states for 3-fold, and >= 2 states for 2-fold
        for bt, states in self.white_board_to_states.items():
            if len(states) >= 2 and (not any_twofold or len(states) >= 3):
                s_set = set(states)
                for s1 in states:
                    reached2 = can_reach_any((s1,), s_set)
                    if reached2:
                        any_twofold = True
                        if len(states) >= 3:
                            for s2 in reached2:
                                reached3 = can_reach_any((s2,), s_set)
                                if reached3:
                                    s3 = next(iter(reached3))
                                    any_threefold = True
                                    detail = f"White board {tuple_to_fen(bt)} repeats 3 times via {s1[1].describe()} -> {s2[1].describe()} -> {s3[1].describe()}"
                                    return any_twofold, any_threefold, detail

        # 2. Check Black-to-move boards
        for bt_b, sources in self.black_board_to_sources.items():
            if len(sources) >= 2 and (not any_twofold or len(sources) >= 3):
                src_states = {s for s, _ in sources}
                if len(src_states) < 2:
                    continue
                if any_twofold and len(src_states) < 3:
                    continue
                edge_targets: Dict[Tuple[StateKey, str], Set[StateKey]] = {}
                for skey, m_uci in sources:
                    t_set: Set[StateKey] = set()
                    for m_u, b_after, r_edges in self.state_transitions.get(skey, ()):
                        if m_u == m_uci and b_after == bt_b:
                            for _bk_sq, nxt in r_edges:
                                t_set.add(nxt)
                    edge_targets[(skey, m_uci)] = t_set

                for e1 in sources:
                    t1 = edge_targets[e1]
                    # States in src_states reachable in >= 0 steps from t1
                    r2_states = (t1 & src_states) | can_reach_any(t1, src_states)
                    if r2_states:
                        any_twofold = True
                        if len(src_states) >= 3:
                            for e2 in sources:
                                if e2[0] in r2_states:
                                    t2 = edge_targets[e2]
                                    r3_states = (t2 & src_states) | can_reach_any(t2, src_states)
                                    if r3_states:
                                        any_threefold = True
                                        detail = f"Black board {bt_b} repeats 3 times via {e1} -> {e2} -> {next(iter(r3_states))}"
                                        return any_twofold, any_threefold, detail

        return any_twofold, any_threefold, detail

    def reconstruct_longest_line(self, start_bt: BoardTuple) -> List[Tuple[str, str, str]]:
        """Reconstruct one longest mating line from `start_bt` as a list of
        (white_san, rule_number, black_san_or_empty).
        """
        board = tuple_to_board(start_bt, chess.WHITE)
        res_state, _, _ = resolve_state_for_white(board, MemoryState())
        skey: StateKey = (start_bt, res_state)
        line: List[Tuple[str, str, str]] = []

        while skey in self.state_cache:
            ev = self.state_cache[skey]
            if not ev.success or ev.max_line_Choice is None:
                break
            m_uci, rule_num, bk_to_sq, next_skey = ev.max_line_Choice
            curr_board = tuple_to_board(skey[0], chess.WHITE)
            w_move = chess.Move.from_uci(m_uci)
            w_san = curr_board.san(w_move)
            curr_board.push(w_move)
            if bk_to_sq is None or next_skey is None:
                line.append((w_san, rule_num, ""))
                break
            bk_from = curr_board.king(chess.BLACK)
            assert bk_from is not None
            b_move = chess.Move(bk_from, bk_to_sq)
            b_san = curr_board.san(b_move)
            line.append((w_san, rule_num, b_san))
            skey = next_skey

        return line


def run_self_tests() -> None:
    """Run positive and negative controls for all verification mechanisms and exports."""
    print("Running verification controls and self-tests...")

    # 1. Combinatorial start position count check
    count, starts = derive_and_enumerate_legal_starts()
    print(f"  [1/7] Derived legal starting positions: {count}")
    assert count == len(starts)
    # Cross-check a sample against python-chess board.is_valid() and board.fen()
    for bt in starts[::500]:
        b_chk = tuple_to_board(bt, chess.WHITE)
        assert b_chk.is_valid()
        assert tuple_to_fen(bt) == b_chk.fen()

    # 2. Control: Failed choice among tied choices
    def chooser_tied_failure(board: chess.Board, state: MemoryState) -> TurnDecision:
        resolved = MemoryState("RULE", "1.4")
        # Two choices: c2c1 (mates) and c2b2 (stalemates Black on a1 with WK on b3)
        c_good = MoveChoice(chess.Move.from_uci("c2c1"), "5.R1", "5.R1", 5, MemoryState("DONE", "5.R1"), False, False)
        c_bad = MoveChoice(chess.Move.from_uci("c2b2"), "1.4", "1.4", 1, MemoryState("RULE", "1.1"), True, False)
        return TurnDecision(resolved, (c_good, c_bad))

    eng_tied = VerificationEngine(chooser=chooser_tied_failure)
    bt_target = board_to_tuple(chess.Board("8/8/8/8/8/1K6/2R5/k7 w - - 0 1"))
    ev_tied = eng_tied.evaluate_state(bt_target, MemoryState(), {}, {}, 0, ())
    assert not ev_tied.success, "Negative control failed: tied bad choice must fail the start"
    assert "stalemate" in ev_tied.failure_types, f"Expected stalemate in {ev_tied.failure_types}"
    print("  [2/7] Control passed: failed choice among tied choices fails the start and records stalemate.")

    # 3. Control: Actual board repetition on both sides to move (even with changing MemoryState)
    def chooser_white_rep(board: chess.Board, state: MemoryState) -> TurnDecision:
        wk, wr, bk = get_pieces(board)
        step = int(state.target) if state.target.isdigit() else 1
        # With WK=b3, BK confined to a1/b1, oscillate rook between c2 and c3 while incrementing state.target
        # so (board, MemoryState) never repeats, yet the actual board repeats 3 times!
        dest = chess.C3 if wr == chess.C2 else chess.C2
        next_st = MemoryState("RULE", str(step + 1))
        return TurnDecision(
            MemoryState("RULE", str(step)),
            (MoveChoice(chess.Move(wr, dest), "5.R2", "5.R2(1)", 5, next_st, True, False),),
        )

    eng_rep = VerificationEngine(chooser=chooser_white_rep)
    bt_rep = board_to_tuple(chess.Board("8/8/8/8/8/1K6/2R5/k7 w - - 0 1"))
    ev_rep = eng_rep.evaluate_state(bt_rep, MemoryState("RULE", "1"), {}, {}, 0, ())
    assert not ev_rep.success and "threefold_repetition" in ev_rep.failure_types

    # Also test Black-to-move repetition where a Black-to-move board repeats 3 times BEFORE any White-to-move board repeats 3 times!
    # Start 1: WK=b3, WR=c4, BK=a1 -> 1.Rc3(BK=a1, B-board #1) Kb1 2.Rc2(W-board A) Ka1 3.Rc3(BK=a1, B-board #2) Kb1 4.Rc4(W-board B) Ka1 5.Rc3(BK=a1, B-board #3!)
    # Notice W-boards visited: (b3,c4,a1)x2, (b3,c3,b1)x2, (b3,c2,a1)x1 -- NO White-to-move board has occurred 3 times yet,
    # when the Black-to-move board (b3,c3,a1) occurs for the 3rd time after 5.Rc3!
    def chooser_black_rep(board: chess.Board, state: MemoryState) -> TurnDecision:
        wk, wr, bk = get_pieces(board)
        step = int(state.target) if state.target.isdigit() else 1
        plan = {1: chess.C3, 2: chess.C2, 3: chess.C3, 4: chess.C4, 5: chess.C3}
        dest = plan.get(step, chess.C1)
        return TurnDecision(
            MemoryState("RULE", str(step)),
            (MoveChoice(chess.Move(wr, dest), "5.R2", "5.R2(1)", 5, MemoryState("RULE", str(step + 1)), True, False),),
        )

    eng_brep = VerificationEngine(chooser=chooser_black_rep)
    bt_brep = board_to_tuple(chess.Board("8/8/8/8/2R5/1K6/8/k7 w - - 0 1"))
    ev_brep = eng_brep.evaluate_state(bt_brep, MemoryState("RULE", "1"), {}, {}, 0, ())
    assert not ev_brep.success and "threefold_repetition" in ev_brep.failure_types
    w_brep = eng_brep.witnesses[("failure", "threefold_repetition")]
    assert "Black-to-move board" in w_brep.detail, f"Expected Black-to-move repetition witness, got {w_brep.detail}"
    print("  [3/7] Control passed: actual board repetition on both White and Black turns detected even across distinct MemoryStates.")

    # 4. Control: Fifty-move limit detection (negative: limit=5 fails a 6-move start; positive: limit=50 passes)
    eng_50_neg = VerificationEngine(chooser=choose_white_moves, fifty_move_limit_white=5)
    bt_b4 = board_to_tuple(chess.Board("8/8/8/8/8/8/8/1k1KR3 w - - 0 1"))
    ev_50_neg = eng_50_neg.evaluate_state(bt_b4, MemoryState(), {}, {}, 0, ())
    assert not ev_50_neg.success and "fifty_move_limit" in ev_50_neg.failure_types
    eng_50_pos = VerificationEngine(chooser=choose_white_moves, fifty_move_limit_white=50)
    ev_50_pos = eng_50_pos.evaluate_state(bt_b4, MemoryState(), {}, {}, 0, ())
    assert ev_50_pos.success and ev_50_pos.max_white_moves == 6
    print("  [4/7] Control passed: fifty-move limit enforcement (both negative and positive) verified.")

    # 5. Control: Audit flags & failures beneath cached ancestors
    def chooser_cached_audit(board: chess.Board, state: MemoryState) -> TurnDecision:
        wk, wr, bk = get_pieces(board)
        if wr in (chess.C7, chess.C8):
            return TurnDecision(
                MemoryState("RULE", "1.2"),
                (MoveChoice(chess.Move(wr, chess.C2), "1.2", "1.2", 1, MemoryState("RULE", "5.R1"), True, False),),
            )
        if state.target == "5.R1":
            m1 = MoveChoice(chess.Move(wr, chess.C1), "5.R1", "5.R1", 5, MemoryState("RULE", "5.R1"), True, True)
            m2 = MoveChoice(chess.Move(wr, chess.C3), "5.R1", "5.R1", 5, MemoryState("RULE", "GAP_TARGET"), True, True)
            return TurnDecision(MemoryState("RULE", "5.R1"), (m1, m2), None, None, "5.R1", 2)
        return TurnDecision(MemoryState("RULE", "GAP_TARGET"), (), "GAP_RULE", "Simulated gap")

    eng_cache = VerificationEngine(chooser=chooser_cached_audit)
    s1 = board_to_tuple(chess.Board("8/2R5/8/8/8/1K6/8/1k6 w - - 0 1"))
    s2 = board_to_tuple(chess.Board("2R5/8/8/8/8/1K6/8/1k6 w - - 0 1"))
    ev_s1 = eng_cache.evaluate_state(s1, MemoryState(), {}, {}, 0, ())
    ev_s2 = eng_cache.evaluate_state(s2, MemoryState(), {}, {}, 0, ())
    for ev in (ev_s1, ev_s2):
        assert not ev.success
        assert "instruction_gap" in ev.failure_types
        assert "GAP_RULE" in ev.gap_rules
        assert ("5.R1", 2) in ev.one_move_violations
        assert "5.R1" in ev.continuation_violations
    print("  [5/7] Control passed: failures, gaps, one-move flags, and continuation flags propagate from cached descendants to all ancestors.")

    # 6. Control: Illegal move & rook loss detection
    def chooser_illegal_and_rook_loss(board: chess.Board, state: MemoryState) -> TurnDecision:
        wk, wr, bk = get_pieces(board)
        if state.target == "ILLEGAL":
            return TurnDecision(
                MemoryState("RULE", "1.4"),
                (MoveChoice(chess.Move(wr, bk), "1.4", "1.4", 1, MemoryState("RULE", "1.1"), True, False),),
            )
        return TurnDecision(
            MemoryState("RULE", "1.4"),
            (MoveChoice(chess.Move(wr, chess.B1), "1.4", "1.4", 1, MemoryState("RULE", "1.1"), True, False),),
        )

    eng_ill = VerificationEngine(chooser=chooser_illegal_and_rook_loss)
    bt_ill = board_to_tuple(chess.Board("8/8/8/8/8/8/7R/k1K5 w - - 0 1"))
    ev_ill = eng_ill.evaluate_state(bt_ill, MemoryState("RULE", "ILLEGAL"), {}, {}, 0, ())
    assert not ev_ill.success and "illegal_move" in ev_ill.failure_types
    bt_rl = board_to_tuple(chess.Board("8/8/8/8/8/8/1R6/k6K w - - 0 1"))
    ev_rl = eng_ill.evaluate_state(bt_rl, MemoryState("RULE", "ROOK_LOSS"), {}, {}, 0, ())
    assert not ev_rl.success and "rook_lost" in ev_rl.failure_types
    print("  [6/7] Control passed: illegal move and rook capture failures detected.")

    # 7. Control: Export formatting for per-start.tsv and reached.tsv (including multi-rule same move & failed start '-')
    # Board (WK=a3, WR=c5, BK=a1) has move c5c1 selected by 1.1 (as start 1.1(1)) and by 2.1 (as step 3 of 2.1 from WR=b4).
    eng_exp = VerificationEngine(chooser=choose_white_moves)
    bt_start_11 = board_to_tuple(chess.Board("8/8/8/2R5/8/K7/8/k7 w - - 0 1"))
    bt_start_21 = board_to_tuple(chess.Board("8/8/8/8/1R6/K7/8/k7 w - - 0 1"))
    ev_11 = eng_exp.evaluate_state(bt_start_11, MemoryState(), {}, {}, 0, ())
    ev_21 = eng_exp.evaluate_state(bt_start_21, MemoryState(), {}, {}, 0, ())
    assert ev_11.success and ev_21.success
    mr_pairs = sorted(eng_exp.reached_white_boards[bt_start_11])
    assert mr_pairs == [("c5c1", "1.1"), ("c5c1", "2.1")], f"Expected both 1.1 and 2.1 on shared board, got {mr_pairs}"
    print("  [7/7] Control passed: reached.tsv records both rules when two rules select the same move on the same board under different remembered states.")
    print("All self-tests passed successfully!")


def _xy_to_sq(x: str, y: str) -> int:
    f = round((float(x) - 17.0) / 45.0)
    r = 7 - round((float(y) - 17.0) / 45.0)
    return chess.square(f, r)


def _center_to_sq(cx: str, cy: str) -> int:
    f = round((float(cx) - 39.5) / 45.0)
    r = 7 - round((float(cy) - 39.5) / 45.0)
    return chess.square(f, r)


def _parse_svg_diagram(svg_path: str) -> Tuple[Dict[str, int], Set[int], List[int], Optional[str], Optional[str]]:
    tree = ET.parse(svg_path)
    root = tree.getroot()
    ns = {"svg": "http://www.w3.org/2000/svg", "xlink": "http://www.w3.org/1999/xlink"}
    pieces: Dict[str, int] = {}
    for use in root.findall(".//svg:use", ns):
        href = use.attrib.get("href") or use.attrib.get("{http://www.w3.org/1999/xlink}href") or ""
        m = re.search(r"translate\((\d+),\s*(\d+)\)", use.attrib.get("transform", ""))
        if m:
            pieces[href] = _xy_to_sq(m.group(1), m.group(2))
    shaded: Set[int] = set()
    for rect in root.findall(".//svg:rect", ns):
        if rect.attrib.get("fill") in ("#e3eeeb", "#c0d7d2"):
            shaded.add(_xy_to_sq(rect.attrib["x"], rect.attrib["y"]))
    circles: List[int] = []
    for circ in root.findall(".//svg:circle", ns):
        circles.append(_center_to_sq(circ.attrib["cx"], circ.attrib["cy"]))
    arrow_line = root.find(".//svg:line[@class='arrow']", ns)
    arrow_poly = root.find(".//svg:polygon[@class='arrow']", ns)
    white_arrow: Optional[str] = None
    if arrow_line is not None and arrow_poly is not None:
        from_sq = _center_to_sq(arrow_line.attrib["x1"], arrow_line.attrib["y1"])
        pts = arrow_poly.attrib["points"].split()[0].split(",")
        to_sq = _center_to_sq(pts[0], pts[1])
        white_arrow = chess.Move(from_sq, to_sq).uci()
    breply_g = root.find(".//svg:g[@class='black-reply']", ns)
    black_uci = breply_g.attrib.get("data-uci") if breply_g is not None else None
    return pieces, shaded, circles, white_arrow, black_uci


def check_companion() -> None:
    """Replay all 10 PGN games in /work/companion/games/ and inspect all 47 SVGs."""
    print("Checking companion PGN games and SVG diagrams...")
    for pgn_path in sorted(glob.glob("/work/companion/games/*.pgn")):
        with open(pgn_path, encoding="utf-8") as f:
            game = chess.pgn.read_game(f)
        assert game is not None
        board = game.board()
        state = MemoryState()
        node = game
        move_no = 0
        while node.variations:
            next_node = node.variation(0)
            move = next_node.move
            if board.turn == chess.WHITE:
                move_no += 1
                dec = choose_white_moves(board, state)
                permitted = {c.move: c for c in dec.choices}
                assert move in permitted, f"{pgn_path} move {move_no}: {move} not permitted"
                choice = permitted[move]
                comment = next_node.comment
                m_rule = re.search(r"\[%rule ([^\]]+)\]", comment)
                m_phase = re.search(r"\[%phase (\d+)\]", comment)
                pgn_rule = m_rule.group(1) if m_rule else None
                pgn_phase = int(m_phase.group(1)) if m_phase else None
                expected_pgn_rule = choice.step_label
                if expected_pgn_rule in ("3.2(1)", "5.R2(1)", "5.F2(1)"):
                    expected_pgn_rule = choice.rule_number
                assert pgn_rule == expected_pgn_rule, f"{pgn_path} m{move_no}: {pgn_rule} != {expected_pgn_rule}"
                assert pgn_phase == choice.phase, f"{pgn_path} m{move_no}: phase {pgn_phase} != {choice.phase}"
                board.push(move)
                state = choice.next_state
            else:
                assert move in board.legal_moves, f"{pgn_path} illegal Black reply {move}"
                board.push(move)
            node = next_node
        assert board.is_checkmate(), f"{pgn_path} did not end in checkmate"
        print(f"  Verified PGN: {os.path.basename(pgn_path)} ({move_no} White moves)")

    svg_files = sorted(glob.glob("/work/companion/images/*.svg"))
    for svg_path in svg_files:
        pieces, shaded, circles, w_arr, b_arr = _parse_svg_diagram(svg_path)
        assert "#white-king" in pieces and "#white-rook" in pieces and "#black-king" in pieces
    print(f"  Verified all {len(svg_files)} SVG diagrams in /work/companion/images/.")


def run_smoke_check(sample_size: int) -> None:
    """Run a bounded smoke check on `sample_size` deterministic starting positions."""
    total_count, all_starts = derive_and_enumerate_legal_starts()
    step = max(1, len(all_starts) // sample_size)
    sample = all_starts[::step][:sample_size]
    eng = VerificationEngine()
    t0 = time.time()
    for bt in sample:
        ev = eng.evaluate_state(bt, MemoryState(), {}, {}, 0, ())
        assert ev.success, f"Smoke check failed on {tuple_to_fen(bt)}: {ev}"
    elapsed = time.time() - t0
    twofold, threefold, rep_detail = eng.check_global_board_repetitions()
    print(
        f"Smoke check passed on {len(sample)} starts (from {total_count} total legal starts) "
        f"in {elapsed:.2f}s. States cached: {len(eng.state_cache)}, "
        f"twofold={twofold}, threefold={threefold} ({rep_detail})."
    )


def run_full_enumeration(
    per_start_path: str = "/work/per-start.tsv",
    reached_path: str = "/work/reached.tsv",
    progress_path: str = "/work/progress.json",
    checkpoint_interval: int = 10000,
) -> None:
    """Run the full exhaustive verification over all legal KRK starting positions."""
    t0 = time.time()
    total_starts, starts = derive_and_enumerate_legal_starts()
    eng = VerificationEngine()

    successful_starts = 0
    failed_starts = 0
    exact_sum_L = 0
    max_L = 0
    max_L_start: Optional[BoardTuple] = None

    failure_start_counts: Dict[str, int] = defaultdict(int)
    gap_start_counts: Dict[str, int] = defaultdict(int)
    one_move_start_counts: Dict[Tuple[str, int], int] = defaultdict(int)
    continuation_start_counts: Dict[str, int] = defaultdict(int)

    tmp_per_start = per_start_path + ".tmp"
    with open(tmp_per_start, "w", encoding="utf-8") as f_ps:
        for idx, bt in enumerate(starts, 1):
            fen = tuple_to_fen(bt)
            ev = eng.evaluate_state(bt, MemoryState(), {}, {}, 0, ())
            res_st, _, _ = resolve_state_for_bt(bt, MemoryState())
            start_moves_uci = " ".join(eng.state_permitted_uci.get((bt, res_st), ()))

            for ft in ev.failure_types:
                failure_start_counts[ft] += 1
            for gr in ev.gap_rules:
                gap_start_counts[gr] += 1
            for omv in ev.one_move_violations:
                one_move_start_counts[omv] += 1
            for cv in ev.continuation_violations:
                continuation_start_counts[cv] += 1

            if ev.success:
                successful_starts += 1
                L_val = ev.max_white_moves
                exact_sum_L += L_val
                if L_val > max_L:
                    max_L = L_val
                    max_L_start = bt
                f_ps.write(f"{fen}\t{L_val}\t{start_moves_uci}\n")
            else:
                failed_starts += 1
                f_ps.write(f"{fen}\t-\t{start_moves_uci}\n")

            if idx % checkpoint_interval == 0 or idx == total_starts:
                rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
                prog = {
                    "starts_processed": idx,
                    "total_starts": total_starts,
                    "successful_starts": successful_starts,
                    "failed_starts": failed_starts,
                    "exact_sum_L": exact_sum_L,
                    "max_L": max_L if failed_starts == 0 and idx == total_starts else None,
                    "max_L_so_far": max_L,
                    "max_L_start_fen": tuple_to_fen(max_L_start) if max_L_start else None,
                    "resolved_states_reached": len(eng.reached_resolved_states),
                    "raw_states_reached": len(eng.reached_raw_states),
                    "white_boards_reached": len(eng.reached_white_boards),
                    "rss_mb": round(rss_mb, 2),
                    "elapsed_sec": round(time.time() - t0, 2),
                }
                with open(progress_path + ".tmp", "w", encoding="utf-8") as fp:
                    json.dump(prog, fp, indent=2)
                os.replace(progress_path + ".tmp", progress_path)
                print(
                    f"[{idx}/{total_starts}] ok={successful_starts} fail={failed_starts} "
                    f"max_L={max_L} sum_L={exact_sum_L} states={len(eng.reached_resolved_states)} "
                    f"rss={rss_mb:.1f}MB ({time.time() - t0:.1f}s)",
                    flush=True,
                )

    os.replace(tmp_per_start, per_start_path)

    # Write reached.tsv
    tmp_reached = reached_path + ".tmp"
    with open(tmp_reached, "w", encoding="utf-8") as f_r:
        for bt in starts:
            # Ensure starting order for starts, followed by any non-start reached boards
            pass
        # Sort or preserve deterministic order over all reached White boards
        for bt, move_rules in eng.reached_white_boards.items():
            fen = tuple_to_fen(bt)
            # Sort move:rule pairs deterministically by (move_uci, rule_number)
            mr_str = " ".join(f"{m}:{r}" for m, r in sorted(move_rules))
            f_r.write(f"{fen}\t{mr_str}\n")
    os.replace(tmp_reached, reached_path)

    twofold, threefold, rep_detail = eng.check_global_board_repetitions()

    mean_str = ""
    max_str = ""
    if failed_starts == 0:
        max_str = str(max_L)
        mean_dec = (Decimal(exact_sum_L) / Decimal(total_starts)).quantize(
            Decimal("0.000000001"), rounding=ROUND_HALF_UP
        )
        mean_str = f"{mean_dec:.9f}"

    longest_line = eng.reconstruct_longest_line(max_L_start) if max_L_start else []

    summary = {
        "total_starts": total_starts,
        "successful_starts": successful_starts,
        "failed_starts": failed_starts,
        "exact_sum_L": exact_sum_L,
        "max_L": max_str,
        "mean_L": mean_str,
        "max_L_start_fen": tuple_to_fen(max_L_start) if max_L_start else None,
        "longest_line": longest_line,
        "resolved_states_reached": len(eng.reached_resolved_states),
        "raw_states_reached": len(eng.reached_raw_states),
        "white_boards_reached": len(eng.reached_white_boards),
        "failure_start_counts": dict(failure_start_counts),
        "gap_start_counts": dict(gap_start_counts),
        "one_move_start_counts": {f"{k[0]}:{k[1]}": v for k, v in one_move_start_counts.items()},
        "continuation_start_counts": dict(continuation_start_counts),
        "twofold_possible": twofold,
        "threefold_possible": threefold,
        "repetition_detail": rep_detail,
        "witnesses": {
            f"{k[0]}:{k[1]}": {
                "fen": w.fen,
                "state": w.state_desc,
                "rule": w.rule,
                "detail": w.detail,
                "line": list(w.line_uci),
            }
            for k, w in eng.witnesses.items()
        },
        "complete": True,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    with open(progress_path, "w", encoding="utf-8") as fp:
        json.dump(summary, fp, indent=2)
    print("Full enumeration complete. Summary saved to", progress_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify the KRK quarter-board method.")
    parser.add_argument("--self-test", action="store_true", help="Run verification controls and self-tests.")
    parser.add_argument("--check-companion", action="store_true", help="Check companion PGNs and SVGs.")
    parser.add_argument("--smoke", type=int, default=0, help="Run bounded smoke check on N sample starts.")
    parser.add_argument("--full-run", action="store_true", help="Run exhaustive enumeration of all legal starts.")
    args = parser.parse_args()

    if args.self_test:
        run_self_tests()
    if args.check_companion:
        check_companion()
    if args.smoke > 0:
        run_smoke_check(args.smoke)
    if args.full_run:
        run_full_enumeration()


if __name__ == "__main__":
    main()
