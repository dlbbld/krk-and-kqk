#!/usr/bin/env python3
"""Revised verification, control-testing, companion-audit, and exhaustive measurement
program (`verify_krk_v3.py`) for the KRK quarter-board method review.

Addresses all four verification-machinery requirements from the coordinator follow-up:
1. Strict separation of path-independent intrinsic state evaluation (`IntrinsicStateEval`)
   from history/depth-dependent checks (such as `fifty_move_limit` at arbitrary root depths
   `white_moves_so_far`), preventing cache poisoning regardless of evaluation order.
2. Full integration of global cross-memory board repetition detection (on both White's
   and Black's turns to move) into `evaluate_state`, per-start outcomes, overall statistics,
   and `per-start.tsv` / `reached.tsv` exports, distinguishing twofold from threefold
   repetition and propagating across previously cached subtrees.
3. Recording every reached White-to-move board in `reached_white_boards` and `reached.tsv`
   immediately upon reaching the board—even when the choice set is empty (`instruction_gap`
   or `missing_move`) or occurs on a failed branch—while keeping failed starts in
   `per-start.tsv` with `-` and leaving overall maximum/mean undefined if any start fails
   or work is incomplete.
4. Complete, replayable witnesses (`WitnessRecord`) storing `root_fen`, `root_state`,
   `prefix_moves` (replaying from `root_fen` to `finding_fen`), `finding_fen`,
   `finding_state_desc`, `rule`, verbatim `quoted_instruction` from `/work/method.md`,
   and `continuation_moves` (including the actual long suffix for `fifty_move_limit`
   and exact both-turn repetition locations for `threefold_repetition`), while preserving
   all continuation findings when a move delivers checkmate.
"""

from __future__ import annotations

import argparse
from collections import deque, defaultdict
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
    ONE_MOVE_RULES,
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


# Verbatim rule quotations from /work/method.md
RULE_QUOTATIONS: Dict[str, str] = {
    "1.1": (
        "1.1 Stalemate prevention. If Black's king is in a corner and the kings "
        "are in opposition, perform the corner mating task."
    ),
    "1.1(1)": (
        "1.1 Stalemate prevention / Corner mating task (step 1): "
        "If the rook is on the kings' file/rank or an adjacent file/rank, move the rook "
        "along its rank/file to the file/rank two files/ranks away from the kings' edge "
        "file/rank. * Otherwise: move the rook along its file/rank onto Black's king's "
        "rank/file. This is mate. *"
    ),
    "1.1(2)": (
        "1.1 Corner mating task (step 2): Rook waiting move. After Black's reply, move "
        "the rook one square along its file/rank farther from Black's king's rank/file. "
        "If that would leave the board, move it one square the other way instead. *"
    ),
    "1.1(3)": (
        "1.1 Corner mating task (step 3): Rank/File mate. After Black's reply, move "
        "the rook along its file/rank onto Black's king's rank/file. This is mate. *"
    ),
    "1.2": (
        "1.2 Build the quarter cage. If the rook can move to a square guarded by "
        "our king so that there is a valid quarter cage, do so - Then after any Black "
        "move, proceed to phase three."
    ),
    "1.3": (
        "1.3 Connect. If the rook can move to a square guarded by our king, do so - "
        "Then after any Black move, proceed to phase two."
    ),
    "1.4": (
        "1.4 Prepare the connection. Move the rook to our king's file or an adjacent "
        "file, or to our king's rank or an adjacent rank, to a square not attacked by "
        "Black's king - Then after any Black move, continue with 1.1."
    ),
    "2.1": (
        "2.1 Stalemate prevention. If Black's king is in a corner and the kings "
        "are in opposition, perform the corner mating task."
    ),
    "2.1(1)": (
        "2.1 Stalemate prevention / Corner mating task (step 1): "
        "If the rook is on the kings' file/rank or an adjacent file/rank, move the rook "
        "along its rank/file to the file/rank two files/ranks away from the kings' edge "
        "file/rank. * Otherwise: move the rook along its file/rank onto Black's king's "
        "rank/file. This is mate. *"
    ),
    "2.1(2)": (
        "2.1 Corner mating task (step 2): Rook waiting move. After Black's reply, move "
        "the rook one square along its file/rank farther from Black's king's rank/file. "
        "If that would leave the board, move it one square the other way instead. *"
    ),
    "2.1(3)": (
        "2.1 Corner mating task (step 3): Rank/File mate. After Black's reply, move "
        "the rook along its file/rank onto Black's king's rank/file. This is mate. *"
    ),
    "2.2": (
        "2.2 Build with the rook. If the rook can move to a square guarded by our king "
        "which builds a valid quarter cage, do so - Then after any Black move, proceed "
        "to phase three."
    ),
    "2.3": (
        "2.3 Step the rook off the shared line. If the rook is on our king's rank, "
        "move it one square along its file, in either direction. Otherwise the rook is "
        "on our king's file: move it one square along its rank, in either direction - "
        "Then after Black's move, if there is a valid quarter cage, proceed to phase "
        "three. Otherwise, continue with 2.1."
    ),
    "3.1": (
        "3.1 Shrink. * If the rook can move to a square guarded by our king which "
        "creates a smaller valid quarter cage with the same quarter cage corner, play "
        "the move creating the smallest such valid quarter cage - Then if after White's "
        "move there is a one-rank quarter cage or a one-file quarter cage, after any "
        "Black move, proceed to phase four. Otherwise, after any Black move, continue "
        "with 3.1."
    ),
    "3.2": (
        "3.2 Shrink with king and rook. If our king can move to a king shrink target, "
        "perform this two-move manoeuvre: 1. King to shrink target. Move our king to "
        "the king shrink target. *"
    ),
    "3.2(1)": (
        "3.2 Shrink with king and rook. If our king can move to a king shrink target, "
        "perform this two-move manoeuvre: 1. King to shrink target. Move our king to "
        "the king shrink target. *"
    ),
    "3.2(2)": (
        "3.2(2) Shrink with rook. After Black's reply, if our king is on the rook's "
        "rank, move the rook one square along its file towards Black's king's rank. "
        "Otherwise move the rook one square along its rank towards Black's king's file. * "
        "If after the rook move there is a one-rank quarter cage or a one-file quarter "
        "cage, then after Black's reply proceed to phase four. Otherwise, after Black's "
        "reply continue with 3.1."
    ),
    "3.3": (
        "3.3 King waiting move. * If our king is at king distance one from a king shrink "
        "target but cannot move onto it because Black's king attacks it: "
        "- If our king is on the rook's file, move our king along its rank onto Black's king's file. "
        "- Otherwise, if the kings share a file, move our king along its rank onto the rook's file, guarding the rook. "
        "- Otherwise, if our king is on the rook's rank, move our king along its file onto Black's king's rank. "
        "- Otherwise, move our king along its file onto the rook's rank, guarding the rook. "
        "Then after any Black move, continue with 3.1."
    ),
    "3.4": (
        "3.4 Approach. Move our king along its rank onto the rook's file, or along "
        "its file onto the rook's rank. Either move may be chosen. Then after any "
        "Black move, continue with 3.1."
    ),
    "4.R1": (
        "4.R1 Approach or reach the rook cage lock square. * If the rook is not on the "
        "rook cage lock square and can move to a square guarded by our king which creates "
        "a smaller valid quarter cage with the same quarter cage corner, play the move "
        "creating the smallest such valid quarter cage - Then after any Black move, "
        "continue with 4.R1."
    ),
    "4.R2": (
        "4.R2 Build the target cage. * If the rook is on the rook cage lock square and "
        "our king can move onto the king cage lock square, do so - Then after any Black "
        "move, continue with 5.R1."
    ),
    "4.R3": (
        "4.R3 King backward step to force shrinking. * If the kings share a file with "
        "one square between them, move our king onto the rook's file, guarding the rook - "
        "Then after any Black move, continue with 4.R1."
    ),
    "4.R4": (
        "4.R4 Approach the king cage lock square. * "
        "- If our king is on the king cage lock square's rank, move our king one square "
        "along that rank towards the king cage lock square. "
        "- Otherwise, if our king is on the rook's rank, move our king diagonally to the "
        "square that guards the rook and is outside the valid quarter cage. "
        "- Otherwise, move our king one square along its file onto the rook's rank. "
        "Then after any Black move, continue with 4.R1."
    ),
    "4.F1": (
        "4.F1 Approach or reach the rook cage lock square. * If the rook is not on the "
        "rook cage lock square and can move to a square guarded by our king which creates "
        "a smaller valid quarter cage with the same quarter cage corner, play the move "
        "creating the smallest such valid quarter cage - Then after any Black move, "
        "continue with 4.F1."
    ),
    "4.F2": (
        "4.F2 Build the target cage. * If the rook is on the rook cage lock square and "
        "our king can move onto the king cage lock square, do so - Then after any Black "
        "move, continue with 5.F1."
    ),
    "4.F3": (
        "4.F3 King backward step to force shrinking. * If the kings share a rank with "
        "one square between them, move our king onto the rook's rank, guarding the rook - "
        "Then after any Black move, continue with 4.F1."
    ),
    "4.F4": (
        "4.F4 Approach the king cage lock square. * "
        "- If our king is on the king cage lock square's file, move our king one square "
        "along that file towards the king cage lock square. "
        "- Otherwise, if our king is on the rook's file, move our king diagonally to the "
        "square that guards the rook and is outside the valid quarter cage. "
        "- Otherwise, move our king one square along its rank onto the rook's file. "
        "Then after any Black move, continue with 4.F1."
    ),
    "5.R1": (
        "5.R1 Mate. * If Black's king is in the quarter cage's corner, move the rook "
        "along its file onto Black's king's rank. That is mate."
    ),
    "5.R2": (
        "5.R2 Wait and mate. Perform this two-move manoeuvre: "
        "1. Rook waiting move. Move the rook one square along its file to the square "
        "guarded by our king. * "
        "2. Rank mate. After Black's reply, move the rook along its file onto Black's "
        "king's rank. That is mate. *"
    ),
    "5.R2(1)": (
        "5.R2(1) Rook waiting move. Move the rook one square along its file to the "
        "square guarded by our king. *"
    ),
    "5.R2(2)": (
        "5.R2(2) Rank mate. After Black's reply, move the rook along its file onto "
        "Black's king's rank. That is mate. *"
    ),
    "5.F1": (
        "5.F1 Mate. * If Black's king is in the quarter cage's corner, move the rook "
        "along its rank onto Black's king's file. That is mate."
    ),
    "5.F2": (
        "5.F2 Wait and mate. Perform this two-move manoeuvre: "
        "1. Rook waiting move. Move the rook one square along its rank to the square "
        "guarded by our king. * "
        "2. File mate. After Black's reply, move the rook along its rank onto Black's "
        "king's file. That is mate. *"
    ),
    "5.F2(1)": (
        "5.F2(1) Rook waiting move. Move the rook one square along its rank to the "
        "square guarded by our king. *"
    ),
    "5.F2(2)": (
        "5.F2(2) File mate. After Black's reply, move the rook along its rank onto "
        "Black's king's file. That is mate. *"
    ),
}


def get_rule_quotation(rule_label: str) -> str:
    if rule_label in RULE_QUOTATIONS:
        return RULE_QUOTATIONS[rule_label]
    base = rule_label.split("(")[0].split(":")[0]
    if base in RULE_QUOTATIONS:
        return RULE_QUOTATIONS[base]
    return (
        "How to follow the instructions: The instructions guarantee that a rule whose "
        "condition holds supplies at least one move. They also guarantee that, whenever "
        "you enter a phase or resume checking at the rule you are referred to, one pass "
        "through the applicable rules supplies a move."
    )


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


def tuple_to_fen(bt: BoardTuple, turn: chess.Color = chess.WHITE) -> str:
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
    turn_ch = "w" if turn == chess.WHITE else "b"
    return "/".join(rows) + f" {turn_ch} - - 0 1"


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
                if king_distance(wk, bk) <= 1:
                    continue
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
class RelativeWitness:
    """Path-independent relative witness stored on an IntrinsicStateEval node `skey`."""
    category: str
    subkey: str
    rel_prefix: Tuple[str, ...]        # Moves from `skey` to `finding_bt`
    finding_bt: BoardTuple
    finding_state: MemoryState
    rule: str
    quoted_instruction: str
    detail: str
    rel_continuation: Tuple[str, ...] = ()
    repetition_locations: Tuple[Tuple[int, str, str], ...] = ()  # (rel_ply_from_finding, turn, fen)


@dataclass(frozen=True)
class WitnessRecord:
    """Complete, replayable witness anchored at a starting/root position."""
    category: str
    subkey: str
    root_fen: str
    root_state_desc: str
    prefix_moves: Tuple[str, ...]      # Moves from `root_fen` to `finding_fen`
    finding_fen: str
    finding_state_desc: str
    rule: str
    quoted_instruction: str
    detail: str
    continuation_moves: Tuple[str, ...] = ()
    repetition_locations: Tuple[Tuple[int, str, str], ...] = ()  # (ply_from_root, turn, fen)

    @property
    def fen(self) -> str:
        """Alias for finding_fen for backwards compatibility."""
        return self.finding_fen

    @property
    def state_desc(self) -> str:
        """Alias for finding_state_desc."""
        return self.finding_state_desc

    @property
    def line_uci(self) -> Tuple[str, ...]:
        """Full replayable move line from root_fen (`prefix_moves + continuation_moves`)."""
        return self.prefix_moves + self.continuation_moves

    def to_dict(self) -> Dict[str, object]:
        return {
            "category": self.category,
            "subkey": self.subkey,
            "root_fen": self.root_fen,
            "root_state": self.root_state_desc,
            "prefix_moves": list(self.prefix_moves),
            "finding_fen": self.finding_fen,
            "finding_state": self.finding_state_desc,
            "rule": self.rule,
            "quoted_instruction": self.quoted_instruction,
            "detail": self.detail,
            "continuation_moves": list(self.continuation_moves),
            "full_line": list(self.line_uci),
            "repetition_locations": [
                {"ply": p, "turn": t, "fen": f} for p, t, f in self.repetition_locations
            ],
        }


@dataclass(frozen=True)
class IntrinsicStateEval:
    """Path-independent intrinsic evaluation of a resolved state `skey = (bt, resolved)`."""
    intrinsic_success: bool
    max_white_moves: int               # Max White moves to mate when intrinsic_success is True (else 0)
    max_finite_moves: int              # Max White moves along any finite line (even if another choice fails)
    best_step: Optional[Tuple[str, str, Optional[str], Optional[StateKey]]] = None
    failure_types: FrozenSet[str] = frozenset()
    gap_rules: FrozenSet[str] = frozenset()
    one_move_violations: FrozenSet[Tuple[str, int]] = frozenset()
    continuation_violations: FrozenSet[str] = frozenset()
    rel_witnesses: Tuple[Tuple[Tuple[str, str], RelativeWitness], ...] = ()
    has_cycle: bool = False

    def witness_map(self) -> Dict[Tuple[str, str], RelativeWitness]:
        return dict(self.rel_witnesses)


@dataclass(frozen=True)
class StateEval:
    """Full evaluation of `(bt, raw_state)` at a given root depth and path history."""
    success: bool
    max_white_moves: int
    max_line_Choice: Optional[Tuple[str, str, Optional[int], Optional[StateKey]]] = None
    failure_types: FrozenSet[str] = frozenset()
    gap_rules: FrozenSet[str] = frozenset()
    one_move_violations: FrozenSet[Tuple[str, int]] = frozenset()
    continuation_violations: FrozenSet[str] = frozenset()
    has_cycle_or_repetition: bool = False


# Transition record: (w_move_uci, rule_number, step_label, bt_after_w, [(b_move_uci, bk_to_sq, next_skey), ...])
TransitionEntry = Tuple[str, str, str, BoardTuple, List[Tuple[str, int, StateKey]]]


class VerificationEngine:
    """Exhaustive game-tree verifier with strict separation of path-independent
    intrinsic caching from history/depth checks, cross-memory repetition propagation,
    empty-choice board registration, and replayable witness generation.
    """

    def __init__(self, chooser: MoveChooser = choose_white_moves, fifty_move_limit_white: int = 50):
        self.chooser = chooser
        self.fifty_move_limit_white = fifty_move_limit_white

        # Purely path-independent intrinsic cache
        self.state_cache: Dict[StateKey, IntrinsicStateEval] = {}
        self.in_progress: Set[StateKey] = set()

        # Reached White-to-move boards -> set of (move_uci, rule_number).
        # Every reached White board is registered as a key even if its move set is empty!
        self.reached_white_boards: Dict[BoardTuple, Set[Tuple[str, str]]] = {}
        self.state_permitted_uci: Dict[StateKey, Tuple[str, ...]] = {}
        self.reached_resolved_states: Set[StateKey] = set()
        self.reached_raw_states: Set[StateKey] = set()

        # Graph structure for global & cross-memory repetition checks
        self.state_transitions: Dict[StateKey, List[TransitionEntry]] = {}
        self.best_step_map: Dict[StateKey, Tuple[str, str, Optional[str], Optional[StateKey]]] = {}
        self.reverse_adj: Dict[StateKey, Set[Tuple[StateKey, str, str]]] = defaultdict(set)
        self.white_board_to_states: Dict[BoardTuple, Set[StateKey]] = defaultdict(set)
        self.black_board_to_sources: Dict[BoardTuple, Set[Tuple[StateKey, str, str]]] = defaultdict(set)
        self.checked_threefold_w_boards: Set[BoardTuple] = set()
        self.checked_threefold_b_boards: Set[BoardTuple] = set()

        # Replayable witnesses keyed by (category, subkey)
        self.witnesses: Dict[Tuple[str, str], WitnessRecord] = {}

    def _register_white_board(self, bt: BoardTuple) -> Set[Tuple[str, str]]:
        if bt not in self.reached_white_boards:
            self.reached_white_boards[bt] = set()
        return self.reached_white_boards[bt]

    def _materialize_witness(
        self,
        root_bt: BoardTuple,
        root_state: MemoryState,
        prefix_to_skey: Tuple[str, ...],
        rw: RelativeWitness,
    ) -> WitnessRecord:
        full_prefix = prefix_to_skey + rw.rel_prefix
        finding_ply = len(full_prefix)
        abs_rep_locs = tuple(
            (finding_ply + rel_ply, turn_str, fen_str)
            for rel_ply, turn_str, fen_str in rw.repetition_locations
        )
        return WitnessRecord(
            category=rw.category,
            subkey=rw.subkey,
            root_fen=tuple_to_fen(root_bt, chess.WHITE),
            root_state_desc=root_state.describe(),
            prefix_moves=full_prefix,
            finding_fen=tuple_to_fen(rw.finding_bt, chess.WHITE),
            finding_state_desc=rw.finding_state.describe(),
            rule=rw.rule,
            quoted_instruction=rw.quoted_instruction,
            detail=rw.detail,
            continuation_moves=rw.rel_continuation,
            repetition_locations=abs_rep_locs,
        )

    def _record_witness_obj(self, w: WitnessRecord) -> None:
        key = (w.category, w.subkey)
        if key not in self.witnesses:
            self.witnesses[key] = w

    def reconstruct_suffix_uci(self, skey: StateKey, max_steps: int = 120) -> Tuple[str, ...]:
        """Reconstruct the actual longest move sequence (`w_uci:rule`, `b_uci`, ...) from `skey`."""
        moves: List[str] = []
        curr: Optional[StateKey] = skey
        visited: Set[StateKey] = set()
        steps = 0
        while curr is not None and steps < max_steps:
            if curr in visited:
                break
            visited.add(curr)
            bstep = self.best_step_map.get(curr)
            if bstep is None and curr in self.state_cache:
                bstep = self.state_cache[curr].best_step
            if bstep is None:
                break
            m_uci, rule_num, bm_uci, next_skey = bstep
            moves.append(f"{m_uci}:{rule_num}")
            if bm_uci is None or next_skey is None:
                break
            moves.append(bm_uci)
            curr = next_skey
            steps += 1
        return tuple(moves)

    def _eval_intrinsic(
        self,
        bt: BoardTuple,
        raw_state: MemoryState,
        path_w_boards: Dict[BoardTuple, int],
        path_b_boards: Dict[BoardTuple, int],
        use_cache: bool,
    ) -> IntrinsicStateEval:
        """Evaluate path-independent intrinsic properties of `(bt, raw_state)`."""
        self.reached_raw_states.add((bt, raw_state))
        w_board_set = self._register_white_board(bt)

        w_count = path_w_boards.get(bt, 0) + 1
        if w_count >= 3:
            rw = RelativeWitness(
                category="failure",
                subkey="threefold_repetition",
                rel_prefix=(),
                finding_bt=bt,
                finding_state=raw_state,
                rule=raw_state.target,
                quoted_instruction=get_rule_quotation(raw_state.target),
                detail="White-to-move board occurred a third time on the actual game history.",
                rel_continuation=(),
            )
            return IntrinsicStateEval(
                intrinsic_success=False,
                max_white_moves=0,
                max_finite_moves=0,
                failure_types=frozenset({"threefold_repetition"}),
                rel_witnesses=((("failure", "threefold_repetition"), rw),),
                has_cycle=True,
            )

        board = tuple_to_board(bt, chess.WHITE)
        resolved, pre_gap_rule, pre_gap_reason = resolve_state_for_bt(bt, raw_state)
        skey: StateKey = (bt, resolved)
        self.reached_resolved_states.add(skey)
        self.white_board_to_states[bt].add(skey)

        if skey in self.in_progress:
            rw_cyc = RelativeWitness(
                category="failure",
                subkey="non_terminating_cycle",
                rel_prefix=(),
                finding_bt=bt,
                finding_state=resolved,
                rule=resolved.target,
                quoted_instruction=get_rule_quotation(resolved.target),
                detail="Cycle detected in (board, remembered_state); play does not end and repeats boards >= 3 times.",
                rel_continuation=(),
            )
            rw_rep = RelativeWitness(
                category="failure",
                subkey="threefold_repetition",
                rel_prefix=(),
                finding_bt=bt,
                finding_state=resolved,
                rule=resolved.target,
                quoted_instruction=get_rule_quotation(resolved.target),
                detail="State cycle causes threefold board repetition on both sides to move.",
                rel_continuation=(),
            )
            return IntrinsicStateEval(
                intrinsic_success=False,
                max_white_moves=0,
                max_finite_moves=0,
                failure_types=frozenset({"non_terminating_cycle", "threefold_repetition", "fifty_move_limit"}),
                rel_witnesses=(
                    (("failure", "non_terminating_cycle"), rw_cyc),
                    (("failure", "threefold_repetition"), rw_rep),
                ),
                has_cycle=True,
            )

        if use_cache and skey in self.state_cache and w_count == 1 and pre_gap_rule is None:
            return self.state_cache[skey]

        dec = self.chooser(board, raw_state)
        resolved = dec.resolved_state
        skey = (bt, resolved)
        self.reached_resolved_states.add(skey)
        self.white_board_to_states[bt].add(skey)

        if use_cache and skey in self.state_cache and w_count == 1 and dec.gap_rule is None:
            return self.state_cache[skey]

        if skey not in self.state_permitted_uci:
            self.state_permitted_uci[skey] = tuple(sorted(c.move.uci() for c in dec.choices))

        self.in_progress.add(skey)
        path_w_boards[bt] = w_count

        failures: Set[str] = set()
        gaps: Set[str] = set()
        one_move_viols: Set[Tuple[str, int]] = set()
        cont_viols: Set[str] = set()
        rel_w_map: Dict[Tuple[str, str], RelativeWitness] = {}
        has_cycle = False

        def add_rel_witness(rw: RelativeWitness) -> None:
            k = (rw.category, rw.subkey)
            if k not in rel_w_map:
                rel_w_map[k] = rw

        if dec.one_move_violation_rule is not None and dec.one_move_violation_count is not None:
            v_pair = (dec.one_move_violation_rule, dec.one_move_violation_count)
            one_move_viols.add(v_pair)
            cont_moves = tuple(f"{c.move.uci()}:{c.rule_number}" for c in dec.choices[:1])
            add_rel_witness(
                RelativeWitness(
                    category="one_move",
                    subkey=f"{v_pair[0]}:{v_pair[1]}",
                    rel_prefix=(),
                    finding_bt=bt,
                    finding_state=resolved,
                    rule=dec.one_move_violation_rule,
                    quoted_instruction=get_rule_quotation(dec.one_move_violation_rule),
                    detail=f"One-move rule {v_pair[0]} returned {v_pair[1]} moves.",
                    rel_continuation=cont_moves,
                )
            )

        if dec.gap_rule is not None:
            gaps.add(dec.gap_rule)
            failures.add("instruction_gap")
            for cat, subk in (("gap", dec.gap_rule), ("failure", "instruction_gap")):
                add_rel_witness(
                    RelativeWitness(
                        category=cat,
                        subkey=subk,
                        rel_prefix=(),
                        finding_bt=bt,
                        finding_state=resolved,
                        rule=dec.gap_rule,
                        quoted_instruction=get_rule_quotation(dec.gap_rule),
                        detail=dec.gap_reason or "Instruction gap",
                        rel_continuation=(),
                    )
                )

        if len(dec.choices) == 0:
            failures.add("missing_move")
            rule_lbl = dec.gap_rule or resolved.target
            add_rel_witness(
                RelativeWitness(
                    category="failure",
                    subkey="missing_move",
                    rel_prefix=(),
                    finding_bt=bt,
                    finding_state=resolved,
                    rule=rule_lbl,
                    quoted_instruction=get_rule_quotation(rule_lbl),
                    detail="No move supplied by the instructions.",
                    rel_continuation=(),
                )
            )

        legal_moves_set = set(board.legal_moves)
        max_w_moves = 0
        max_finite = 0
        best_step_success: Optional[Tuple[str, str, Optional[str], Optional[StateKey]]] = None
        best_step_any: Optional[Tuple[str, str, Optional[str], Optional[StateKey]]] = None
        all_choices_succeed = len(dec.choices) > 0 and (dec.gap_rule is None)

        transitions_for_skey: List[TransitionEntry] = []

        for choice in dec.choices:
            m = choice.move
            m_uci = m.uci()
            w_board_set.add((m_uci, choice.rule_number))
            w_token = f"{m_uci}:{choice.rule_number}"

            if m not in legal_moves_set:
                all_choices_succeed = False
                failures.add("illegal_move")
                add_rel_witness(
                    RelativeWitness(
                        category="failure",
                        subkey="illegal_move",
                        rel_prefix=(),
                        finding_bt=bt,
                        finding_state=resolved,
                        rule=choice.step_label,
                        quoted_instruction=get_rule_quotation(choice.step_label),
                        detail=f"Instructed move {m_uci} is not a legal chess move.",
                        rel_continuation=(w_token,),
                    )
                )
                continue

            wk_after, wr_after, bk_after = bt
            if board.piece_type_at(m.from_square) == chess.KING:
                wk_after = m.to_square
            else:
                wr_after = m.to_square
            bt_after_w: BoardTuple = (wk_after, wr_after, bk_after)
            self.black_board_to_sources[bt_after_w].add((skey, m_uci, choice.rule_number))

            # Check Black-to-move board repetition on active path
            b_count = path_b_boards.get(bt_after_w, 0) + 1
            if b_count >= 3:
                all_choices_succeed = False
                has_cycle = True
                failures.add("threefold_repetition")
                add_rel_witness(
                    RelativeWitness(
                        category="failure",
                        subkey="threefold_repetition",
                        rel_prefix=(),
                        finding_bt=bt,
                        finding_state=resolved,
                        rule=choice.step_label,
                        quoted_instruction=get_rule_quotation(choice.step_label),
                        detail=f"Black-to-move board after {m_uci} occurred a third time on the actual game history.",
                        rel_continuation=(w_token,),
                    )
                )
                continue

            board.push(m)
            is_mate = board.is_checkmate()
            is_stale = False if is_mate else board.is_stalemate()
            black_replies = [] if (is_mate or is_stale) else list(board.legal_moves)
            board.pop()

            if is_mate:
                # Always record continuation finding if rule text requires a Black reply and continuation
                if choice.requires_continuation:
                    cont_viols.add(choice.step_label)
                    add_rel_witness(
                        RelativeWitness(
                            category="continuation",
                            subkey=choice.step_label,
                            rel_prefix=(),
                            finding_bt=bt,
                            finding_state=resolved,
                            rule=choice.step_label,
                            quoted_instruction=get_rule_quotation(choice.step_label),
                            detail=(
                                f"Move {m_uci} delivered checkmate under rule {choice.step_label}, "
                                "whose text requires a Black reply and continuation."
                            ),
                            rel_continuation=(w_token,),
                        )
                    )
                if 1 > max_w_moves:
                    max_w_moves = 1
                    best_step_success = (m_uci, choice.rule_number, None, None)
                if 1 > max_finite:
                    max_finite = 1
                    best_step_any = (m_uci, choice.rule_number, None, None)
                transitions_for_skey.append((m_uci, choice.rule_number, choice.step_label, bt_after_w, []))
                continue

            if not choice.requires_continuation:
                all_choices_succeed = False
                failures.add("non_mating_terminal_move")
                add_rel_witness(
                    RelativeWitness(
                        category="failure",
                        subkey="non_mating_terminal_move",
                        rel_prefix=(),
                        finding_bt=bt,
                        finding_state=resolved,
                        rule=choice.step_label,
                        quoted_instruction=get_rule_quotation(choice.step_label),
                        detail=f"Move {m_uci} under mating rule {choice.step_label} did not deliver checkmate.",
                        rel_continuation=(w_token,),
                    )
                )
                # Also register any White boards reachable after Black's reply on this failed terminal branch
                for bm in black_replies:
                    if bm.to_square != wr_after:
                        self._register_white_board((wk_after, wr_after, bm.to_square))
                continue

            if is_stale or not black_replies:
                all_choices_succeed = False
                failures.add("stalemate")
                add_rel_witness(
                    RelativeWitness(
                        category="failure",
                        subkey="stalemate",
                        rel_prefix=(),
                        finding_bt=bt,
                        finding_state=resolved,
                        rule=choice.step_label,
                        quoted_instruction=get_rule_quotation(choice.step_label),
                        detail=f"Move {m_uci} under rule {choice.step_label} stalemated Black.",
                        rel_continuation=(w_token,),
                    )
                )
                continue

            if len(path_w_boards) >= max(self.fifty_move_limit_white, 50) + 15:
                # Guard against infinite non-repeating state chains in synthetic negative controls
                all_choices_succeed = False
                has_cycle = True
                failures.add("fifty_move_limit")
                add_rel_witness(
                    RelativeWitness(
                        category="failure",
                        subkey="fifty_move_limit",
                        rel_prefix=(),
                        finding_bt=bt,
                        finding_state=resolved,
                        rule=choice.step_label,
                        quoted_instruction=get_rule_quotation(choice.step_label),
                        detail=f"Synthetic non-repeating chain exceeded depth guard ({len(path_w_boards)}).",
                        rel_continuation=(w_token,),
                    )
                )
                continue

            path_b_boards[bt_after_w] = b_count

            choice_ok = True
            choice_max_w = 0
            choice_best_rep_w: Optional[Tuple[str, StateKey]] = None
            choice_max_fin = 0
            choice_best_rep_fin: Optional[Tuple[str, StateKey]] = None
            reply_edges: List[Tuple[str, int, StateKey]] = []

            for bm in black_replies:
                bm_uci = bm.uci()
                if bm.to_square == wr_after:
                    all_choices_succeed = False
                    choice_ok = False
                    failures.add("rook_lost")
                    add_rel_witness(
                        RelativeWitness(
                            category="failure",
                            subkey="rook_lost",
                            rel_prefix=(),
                            finding_bt=bt,
                            finding_state=resolved,
                            rule=choice.step_label,
                            quoted_instruction=get_rule_quotation(choice.step_label),
                            detail=f"After {m_uci}, Black captured the rook with {bm_uci}.",
                            rel_continuation=(w_token, bm_uci),
                        )
                    )
                    continue

                bt_next: BoardTuple = (wk_after, wr_after, bm.to_square)
                self._register_white_board(bt_next)
                res_next, _, _ = resolve_state_for_bt(bt_next, choice.next_state)
                next_skey: StateKey = (bt_next, res_next)
                reply_edges.append((bm_uci, bm.to_square, next_skey))
                self.reverse_adj[next_skey].add((skey, w_token, bm_uci))

                child_eval = self._eval_intrinsic(
                    bt=bt_next,
                    raw_state=choice.next_state,
                    path_w_boards=path_w_boards,
                    path_b_boards=path_b_boards,
                    use_cache=use_cache,
                )

                failures.update(child_eval.failure_types)
                gaps.update(child_eval.gap_rules)
                one_move_viols.update(child_eval.one_move_violations)
                cont_viols.update(child_eval.continuation_violations)
                if child_eval.has_cycle:
                    has_cycle = True

                for (w_cat, w_sub), child_rw in child_eval.rel_witnesses:
                    if (w_cat, w_sub) not in rel_w_map:
                        add_rel_witness(
                            RelativeWitness(
                                category=child_rw.category,
                                subkey=child_rw.subkey,
                                rel_prefix=(w_token, bm_uci) + child_rw.rel_prefix,
                                finding_bt=child_rw.finding_bt,
                                finding_state=child_rw.finding_state,
                                rule=child_rw.rule,
                                quoted_instruction=child_rw.quoted_instruction,
                                detail=child_rw.detail,
                                rel_continuation=child_rw.rel_continuation,
                                repetition_locations=child_rw.repetition_locations,
                            )
                        )

                cand_fin = 1 + child_eval.max_finite_moves
                if cand_fin > choice_max_fin:
                    choice_max_fin = cand_fin
                    choice_best_rep_fin = (bm_uci, next_skey)

                if not child_eval.intrinsic_success:
                    all_choices_succeed = False
                    choice_ok = False
                else:
                    cand_len = 1 + child_eval.max_white_moves
                    if cand_len > choice_max_w:
                        choice_max_w = cand_len
                        choice_best_rep_w = (bm_uci, next_skey)

            transitions_for_skey.append((m_uci, choice.rule_number, choice.step_label, bt_after_w, reply_edges))

            path_b_boards[bt_after_w] -= 1
            if path_b_boards[bt_after_w] == 0:
                del path_b_boards[bt_after_w]

            if choice_max_fin > max_finite and choice_best_rep_fin is not None:
                max_finite = choice_max_fin
                best_step_any = (m_uci, choice.rule_number, choice_best_rep_fin[0], choice_best_rep_fin[1])

            if choice_ok and choice_max_w > max_w_moves and choice_best_rep_w is not None:
                max_w_moves = choice_max_w
                best_step_success = (m_uci, choice.rule_number, choice_best_rep_w[0], choice_best_rep_w[1])

        path_w_boards[bt] -= 1
        if path_w_boards[bt] == 0:
            del path_w_boards[bt]
        self.in_progress.remove(skey)

        if skey not in self.state_transitions:
            self.state_transitions[skey] = transitions_for_skey

        intrinsic_ok = all_choices_succeed and len(failures) == 0
        chosen_best_step = best_step_success if intrinsic_ok else (best_step_any or best_step_success)
        chosen_max_fin = max_w_moves if intrinsic_ok else max(max_finite, max_w_moves)

        intrinsic_res = IntrinsicStateEval(
            intrinsic_success=intrinsic_ok,
            max_white_moves=max_w_moves if intrinsic_ok else 0,
            max_finite_moves=chosen_max_fin,
            best_step=chosen_best_step,
            failure_types=frozenset(failures),
            gap_rules=frozenset(gaps),
            one_move_violations=frozenset(one_move_viols),
            continuation_violations=frozenset(cont_viols),
            rel_witnesses=tuple(rel_w_map.items()),
            has_cycle=has_cycle,
        )

        if chosen_best_step is not None:
            self.best_step_map[skey] = chosen_best_step

        if use_cache and w_count == 1 and not has_cycle:
            self.state_cache[skey] = intrinsic_res

        # Immediately check if any board at `bt` or `bt_after_w` now has >= 3 states/sources
        # across the cached graph (cross-memory threefold repetition discovery!).
        if len(self.white_board_to_states[bt]) >= 3 and bt not in self.checked_threefold_w_boards:
            self._check_and_propagate_white_board_threefold(bt)
        for _m_u, _r_n, _s_l, bt_b, _r_e in transitions_for_skey:
            if len(self.black_board_to_sources[bt_b]) >= 3 and bt_b not in self.checked_threefold_b_boards:
                self._check_and_propagate_black_board_threefold(bt_b)

        if use_cache and skey in self.state_cache:
            return self.state_cache[skey]
        return intrinsic_res

    def _find_shortest_state_path(
        self, start_nodes: List[ Tuple[StateKey, Tuple[str, ...]] ], target_set: Set[StateKey], non_empty: bool = True
    ) -> Optional[Tuple[StateKey, Tuple[str, ...]]]:
        """BFS over `self.state_transitions` from `start_nodes` to find the shortest path
        to any state in `target_set`.
        """
        q: deque[Tuple[StateKey, Tuple[str, ...]]] = deque()
        visited: Set[StateKey] = set()

        for s, pref in start_nodes:
            if not non_empty and s in target_set:
                return s, pref
            for m_uci, rule_num, _sl, _bt_b, reply_edges in self.state_transitions.get(s, ()):
                w_tok = f"{m_uci}:{rule_num}"
                for bm_uci, _bk_sq, nxt in reply_edges:
                    if nxt not in visited:
                        visited.add(nxt)
                        q.append((nxt, pref + (w_tok, bm_uci)))

        while q:
            curr, path = q.popleft()
            if curr in target_set:
                return curr, path
            for m_uci, rule_num, _sl, _bt_b, reply_edges in self.state_transitions.get(curr, ()):
                w_tok = f"{m_uci}:{rule_num}"
                for bm_uci, _bk_sq, nxt in reply_edges:
                    if nxt not in visited:
                        visited.add(nxt)
                        q.append((nxt, path + (w_tok, bm_uci)))
        return None

    def _propagate_failure_to_ancestors(self, origin_skey: StateKey, rw_at_origin: RelativeWitness) -> None:
        """Propagate a newly discovered cross-memory failure witness backward to `origin_skey`
        and all its cached ancestors in `self.state_cache`.
        """
        q: deque[Tuple[StateKey, Tuple[str, ...]]] = deque([(origin_skey, ())])
        visited: Set[StateKey] = {origin_skey}

        # Immediately record a baseline witness anchored at origin if not yet present
        if ("failure", rw_at_origin.subkey) not in self.witnesses:
            w_orig = self._materialize_witness(origin_skey[0], origin_skey[1], (), rw_at_origin)
            self._record_witness_obj(w_orig)

        while q:
            curr_skey, rel_path_to_origin = q.popleft()
            parents = self.reverse_adj.get(curr_skey, set())

            # If curr_skey is a root start or has no parents, anchor witness at this root start
            if not parents or curr_skey[1] == MemoryState():
                w_root = self._materialize_witness(curr_skey[0], curr_skey[1], rel_path_to_origin, rw_at_origin)
                self.witnesses[(rw_at_origin.category, rw_at_origin.subkey)] = w_root

            if curr_skey in self.state_cache:
                old = self.state_cache[curr_skey]
                w_map = old.witness_map()
                w_key = (rw_at_origin.category, rw_at_origin.subkey)
                if w_key not in w_map:
                    w_map[w_key] = RelativeWitness(
                        category=rw_at_origin.category,
                        subkey=rw_at_origin.subkey,
                        rel_prefix=rel_path_to_origin + rw_at_origin.rel_prefix,
                        finding_bt=rw_at_origin.finding_bt,
                        finding_state=rw_at_origin.finding_state,
                        rule=rw_at_origin.rule,
                        quoted_instruction=rw_at_origin.quoted_instruction,
                        detail=rw_at_origin.detail,
                        rel_continuation=rw_at_origin.rel_continuation,
                        repetition_locations=rw_at_origin.repetition_locations,
                    )
                new_failures = old.failure_types | frozenset({rw_at_origin.subkey})
                self.state_cache[curr_skey] = IntrinsicStateEval(
                    intrinsic_success=False,
                    max_white_moves=0,
                    max_finite_moves=old.max_finite_moves,
                    best_step=old.best_step,
                    failure_types=new_failures,
                    gap_rules=old.gap_rules,
                    one_move_violations=old.one_move_violations,
                    continuation_violations=old.continuation_violations,
                    rel_witnesses=tuple(w_map.items()),
                    has_cycle=True,
                )
            for parent_skey, w_tok, bm_uci in parents:
                if parent_skey not in visited:
                    visited.add(parent_skey)
                    q.append((parent_skey, (w_tok, bm_uci) + rel_path_to_origin))

    def _check_and_propagate_white_board_threefold(self, bt: BoardTuple) -> bool:
        states = self.white_board_to_states.get(bt, set())
        if len(states) < 2:
            return False
        s_set = set(states)
        for s1 in list(states):
            r2 = self._find_shortest_state_path([(s1, ())], s_set, non_empty=True)
            if r2 is not None:
                s2, path_1_2 = r2
                r3 = self._find_shortest_state_path([(s2, ())], s_set, non_empty=True)
                if r3 is not None:
                    s3, path_2_3 = r3
                    self.checked_threefold_w_boards.add(bt)
                    w_fen = tuple_to_fen(bt, chess.WHITE)
                    rep_locs = (
                        (0, "w", w_fen),
                        (len(path_1_2), "w", w_fen),
                        (len(path_1_2) + len(path_2_3), "w", w_fen),
                    )
                    rw = RelativeWitness(
                        category="failure",
                        subkey="threefold_repetition",
                        rel_prefix=(),
                        finding_bt=bt,
                        finding_state=s1[1],
                        rule=s1[1].target,
                        quoted_instruction=get_rule_quotation(s1[1].target),
                        detail=(
                            f"White-to-move board {w_fen} repeats 3 times across states "
                            f"{s1[1].describe()} -> {s2[1].describe()} -> {s3[1].describe()}."
                        ),
                        rel_continuation=path_1_2 + path_2_3,
                        repetition_locations=rep_locs,
                    )
                    self._propagate_failure_to_ancestors(s1, rw)
                    return True
        return False

    def _check_and_propagate_black_board_threefold(self, bt_b: BoardTuple) -> bool:
        sources = self.black_board_to_sources.get(bt_b, set())
        src_by_state: Dict[StateKey, Tuple[str, str]] = {s: (m_u, r_n) for s, m_u, r_n in sources}
        if len(src_by_state) < 2:
            return False
        src_states = set(src_by_state.keys())

        def reply_seeds(skey: StateKey, m_uci: str, rule_num: str) -> List[Tuple[StateKey, Tuple[str, ...]]]:
            w_tok = f"{m_uci}:{rule_num}"
            seeds: List[Tuple[StateKey, Tuple[str, ...]]] = []
            for m_u, _r_n, _sl, b_after, r_edges in self.state_transitions.get(skey, ()):
                if m_u == m_uci and b_after == bt_b:
                    for bm_uci, _bk_sq, nxt in r_edges:
                        seeds.append((nxt, (w_tok, bm_uci)))
            return seeds

        for s1, (m1, r1) in list(src_by_state.items()):
            seeds1 = reply_seeds(s1, m1, r1)
            r2 = self._find_shortest_state_path(seeds1, src_states, non_empty=False)
            if r2 is not None:
                s2, path_1_2 = r2
                m2, r2_num = src_by_state[s2]
                seeds2 = reply_seeds(s2, m2, r2_num)
                r3 = self._find_shortest_state_path(seeds2, src_states, non_empty=False)
                if r3 is not None:
                    s3, path_2_3 = r3
                    m3, r3_num = src_by_state[s3]
                    self.checked_threefold_b_boards.add(bt_b)
                    b_fen = tuple_to_fen(bt_b, chess.BLACK)
                    full_cont = path_1_2 + path_2_3 + (f"{m3}:{r3_num}",)
                    rep_locs = (
                        (1, "b", b_fen),
                        (len(path_1_2) + 1, "b", b_fen),
                        (len(full_cont), "b", b_fen),
                    )
                    rw = RelativeWitness(
                        category="failure",
                        subkey="threefold_repetition",
                        rel_prefix=(),
                        finding_bt=s1[0],
                        finding_state=s1[1],
                        rule=r1,
                        quoted_instruction=get_rule_quotation(r1),
                        detail=(
                            f"Black-to-move board {b_fen} repeats 3 times across states "
                            f"{s1[1].describe()} -> {s2[1].describe()} -> {s3[1].describe()}."
                        ),
                        rel_continuation=full_cont,
                        repetition_locations=rep_locs,
                    )
                    self._propagate_failure_to_ancestors(s1, rw)
                    return True
        return False

    def evaluate_state(
        self,
        bt: BoardTuple,
        raw_state: MemoryState,
        path_w_boards: Optional[Dict[BoardTuple, int]] = None,
        path_b_boards: Optional[Dict[BoardTuple, int]] = None,
        white_moves_so_far: int = 0,
        path_moves: Tuple[str, ...] = (),
        root_bt: Optional[BoardTuple] = None,
        root_state: Optional[MemoryState] = None,
        use_cache: bool = True,
    ) -> StateEval:
        """Evaluate `(bt, raw_state)` at root depth `white_moves_so_far` and path history.

        Path-independent intrinsic evaluation is cached separately from `white_moves_so_far`,
        so history-dependent `fifty_move_limit` failures never poison `self.state_cache`.
        """
        if path_w_boards is None:
            path_w_boards = {}
        if path_b_boards is None:
            path_b_boards = {}
        actual_root_bt = root_bt if root_bt is not None else bt
        actual_root_state = root_state if root_state is not None else raw_state

        intrinsic = self._eval_intrinsic(
            bt=bt,
            raw_state=raw_state,
            path_w_boards=path_w_boards,
            path_b_boards=path_b_boards,
            use_cache=use_cache,
        )

        resolved, _, _ = resolve_state_for_bt(bt, raw_state)
        skey: StateKey = (bt, resolved)

        # Materialize any witnesses from intrinsic evaluation anchored at `actual_root_bt`
        for (_cat, _sub), rw in intrinsic.rel_witnesses:
            w_rec = self._materialize_witness(actual_root_bt, actual_root_state, path_moves, rw)
            self._record_witness_obj(w_rec)

        failures = set(intrinsic.failure_types)
        is_fifty_exceeded = (
            intrinsic.max_finite_moves > 0
            and (white_moves_so_far + intrinsic.max_finite_moves > self.fifty_move_limit_white)
        )
        if is_fifty_exceeded:
            failures.add("fifty_move_limit")
            long_suffix = self.reconstruct_suffix_uci(skey)
            first_rule = (
                long_suffix[0].split(":")[1]
                if long_suffix and ":" in long_suffix[0]
                else resolved.target
            )
            w_50 = WitnessRecord(
                category="failure",
                subkey="fifty_move_limit",
                root_fen=tuple_to_fen(actual_root_bt, chess.WHITE),
                root_state_desc=actual_root_state.describe(),
                prefix_moves=path_moves,
                finding_fen=tuple_to_fen(bt, chess.WHITE),
                finding_state_desc=resolved.describe(),
                rule=first_rule,
                quoted_instruction=get_rule_quotation(first_rule),
                detail=(
                    f"Line reaches {white_moves_so_far + intrinsic.max_finite_moves} White moves "
                    f"(> limit {self.fifty_move_limit_white}): {white_moves_so_far} prefix White moves "
                    f"+ {intrinsic.max_finite_moves} suffix White moves."
                ),
                continuation_moves=long_suffix,
            )
            self._record_witness_obj(w_50)

        overall_ok = intrinsic.intrinsic_success and not is_fifty_exceeded and len(failures) == 0
        best_choice_compat: Optional[Tuple[str, str, Optional[int], Optional[StateKey]]] = None
        if intrinsic.best_step is not None:
            m_u, r_n, bm_u, nxt_s = intrinsic.best_step
            bk_sq = chess.Move.from_uci(bm_u).to_square if bm_u is not None else None
            best_choice_compat = (m_u, r_n, bk_sq, nxt_s)

        return StateEval(
            success=overall_ok,
            max_white_moves=intrinsic.max_white_moves if overall_ok else intrinsic.max_finite_moves,
            max_line_Choice=best_choice_compat,
            failure_types=frozenset(failures),
            gap_rules=intrinsic.gap_rules,
            one_move_violations=intrinsic.one_move_violations,
            continuation_violations=intrinsic.continuation_violations,
            has_cycle_or_repetition=intrinsic.has_cycle or ("threefold_repetition" in failures),
        )

    def check_global_board_repetitions(self) -> Tuple[bool, bool, Optional[str]]:
        """Check across the entire state graph whether ANY White-to-move board or
        Black-to-move board can occur >= 2 times (twofold) or >= 3 times (threefold)
        along ANY permitted game, propagating any threefold findings to all ancestors.
        """
        any_twofold = False
        any_threefold = False
        detail: Optional[str] = None

        # 1. White-to-move boards
        for bt, states in list(self.white_board_to_states.items()):
            if len(states) >= 2:
                s_set = set(states)
                for s1 in list(states):
                    r2 = self._find_shortest_state_path([(s1, ())], s_set, non_empty=True)
                    if r2 is not None:
                        any_twofold = True
                        if self._check_and_propagate_white_board_threefold(bt):
                            any_threefold = True
                            s2, _ = r2
                            detail = f"White board {tuple_to_fen(bt)} repeats 3 times starting from {s1[1].describe()} -> {s2[1].describe()}"

        # 2. Black-to-move boards
        for bt_b, sources in list(self.black_board_to_sources.items()):
            src_by_state = {s: (m_u, r_n) for s, m_u, r_n in sources}
            if len(src_by_state) >= 2:
                src_states = set(src_by_state.keys())
                for s1, (m1, r1) in list(src_by_state.items()):
                    w_tok = f"{m1}:{r1}"
                    seeds1: List[Tuple[StateKey, Tuple[str, ...]]] = []
                    for m_u, _r_n, _sl, b_after, r_edges in self.state_transitions.get(s1, ()):
                        if m_u == m1 and b_after == bt_b:
                            for bm_uci, _bk_sq, nxt in r_edges:
                                seeds1.append((nxt, (w_tok, bm_uci)))
                    r2 = self._find_shortest_state_path(seeds1, src_states, non_empty=False)
                    if r2 is not None:
                        any_twofold = True
                        if self._check_and_propagate_black_board_threefold(bt_b):
                            any_threefold = True
                            detail = f"Black board {tuple_to_fen(bt_b, chess.BLACK)} repeats 3 times starting from {s1[1].describe()}"

        if "threefold_repetition" in {k[1] for k in self.witnesses if k[0] == "failure"}:
            any_threefold = True
            any_twofold = True
            if detail is None:
                detail = self.witnesses[("failure", "threefold_repetition")].detail

        return any_twofold, any_threefold, detail

    def reconstruct_longest_line(self, start_bt: BoardTuple) -> List[Tuple[str, str, str]]:
        """Reconstruct one longest mating line from `start_bt` as a list of
        `(white_san, rule_number, black_san_or_empty)`.
        """
        res_state, _, _ = resolve_state_for_bt(start_bt, MemoryState())
        skey: StateKey = (start_bt, res_state)
        line: List[Tuple[str, str, str]] = []
        visited: Set[StateKey] = set()

        while skey in self.state_cache and skey not in visited:
            visited.add(skey)
            ev = self.state_cache[skey]
            if ev.best_step is None:
                break
            m_uci, rule_num, bm_uci, next_skey = ev.best_step
            curr_board = tuple_to_board(skey[0], chess.WHITE)
            w_move = chess.Move.from_uci(m_uci)
            w_san = curr_board.san(w_move)
            curr_board.push(w_move)
            if bm_uci is None or next_skey is None:
                line.append((w_san, rule_num, ""))
                break
            b_move = chess.Move.from_uci(bm_uci)
            b_san = curr_board.san(b_move)
            line.append((w_san, rule_num, b_san))
            skey = next_skey

        return line


def verify_witness_replay(w: WitnessRecord, chooser: MoveChooser = choose_white_moves) -> bool:
    """Independently replay `w.prefix_moves` from `w.root_fen` to verify that it
    reaches `w.finding_fen` and that `w.continuation_moves` is valid from `w.finding_fen`.
    """
    board = chess.Board(w.root_fen)
    for token in w.prefix_moves:
        if board.turn == chess.WHITE:
            m_uci = token.split(":")[0]
            move = chess.Move.from_uci(m_uci)
            assert move in board.legal_moves, f"Illegal prefix White move {m_uci} on {board.fen()}"
            board.push(move)
        else:
            move = chess.Move.from_uci(token)
            assert move in board.legal_moves, f"Illegal prefix Black move {token} on {board.fen()}"
            board.push(move)

    reached_fen = tuple_to_fen(board_to_tuple(board), chess.WHITE)
    assert reached_fen == w.finding_fen, f"Prefix replay reached {reached_fen}, expected finding_fen {w.finding_fen}"
    assert len(w.quoted_instruction) > 10, "Missing quoted instruction"

    # Also verify continuation moves (unless the test is specifically for illegal_move)
    if w.subkey == "illegal_move" and w.continuation_moves:
        m_uci = w.continuation_moves[0].split(":")[0]
        assert chess.Move.from_uci(m_uci) not in board.legal_moves
        return True

    rep_board_counts: Dict[Tuple[BoardTuple, str], List[int]] = defaultdict(list)
    ply = len(w.prefix_moves)
    bt0 = board_to_tuple(board)
    rep_board_counts[(bt0, "w")].append(ply)

    for token in w.continuation_moves:
        ply += 1
        if board.turn == chess.WHITE:
            m_uci = token.split(":")[0]
            move = chess.Move.from_uci(m_uci)
            assert move in board.legal_moves, f"Illegal continuation White move {m_uci} on {board.fen()}"
            board.push(move)
            if len(board.pieces(chess.ROOK, chess.WHITE)) == 1:
                rep_board_counts[(board_to_tuple(board), "b")].append(ply)
        else:
            move = chess.Move.from_uci(token)
            assert move in board.legal_moves, f"Illegal continuation Black move {token} on {board.fen()}"
            board.push(move)
            if len(board.pieces(chess.ROOK, chess.WHITE)) == 1:
                rep_board_counts[(board_to_tuple(board), "w")].append(ply)

    if w.subkey == "stalemate" and w.continuation_moves:
        assert board.is_stalemate()
    elif w.subkey == "rook_lost" and w.continuation_moves:
        assert len(board.pieces(chess.ROOK, chess.WHITE)) == 0
    elif w.category == "continuation" and w.continuation_moves:
        assert board.is_checkmate()
    elif w.subkey == "threefold_repetition" and w.repetition_locations:
        for loc_ply, loc_turn, loc_fen in w.repetition_locations:
            b_chk = chess.Board(loc_fen)
            bt_chk = board_to_tuple(b_chk)
            assert loc_ply in rep_board_counts[(bt_chk, loc_turn)], (
                f"Expected repetition at ply {loc_ply} ({loc_turn}, {loc_fen}), "
                f"seen at {rep_board_counts[(bt_chk, loc_turn)]}"
            )
    return True


def run_enumeration_on_starts(
    starts: List[BoardTuple],
    total_expected_starts: int,
    chooser: MoveChooser = choose_white_moves,
    fifty_move_limit_white: int = 50,
    per_start_path: str = "/work/per-start.tsv",
    reached_path: str = "/work/reached.tsv",
    progress_path: str = "/work/progress.json",
    checkpoint_interval: int = 10000,
    verbose: bool = True,
) -> Dict[str, object]:
    """Run enumeration over `starts`, integrate global cross-memory repetitions BEFORE
    finalizing per-start outcomes, statistics, and TSV exports, and return summary dict.
    """
    t0 = time.time()
    eng = VerificationEngine(chooser=chooser, fifty_move_limit_white=fifty_move_limit_white)

    # Pass 1: Evaluate all starts in `starts` and save incremental progress
    for idx, bt in enumerate(starts, 1):
        eng.evaluate_state(bt, MemoryState(), {}, {}, 0, (), bt, MemoryState())

        if checkpoint_interval > 0 and (idx % checkpoint_interval == 0 or idx == len(starts)):
            rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
            prog = {
                "phase": "evaluating_starts",
                "starts_processed": idx,
                "total_starts": total_expected_starts,
                "resolved_states_reached": len(eng.reached_resolved_states),
                "raw_states_reached": len(eng.reached_raw_states),
                "white_boards_reached": len(eng.reached_white_boards),
                "rss_mb": round(rss_mb, 2),
                "elapsed_sec": round(time.time() - t0, 2),
            }
            with open(progress_path + ".tmp", "w", encoding="utf-8") as fp:
                json.dump(prog, fp, indent=2)
            os.replace(progress_path + ".tmp", progress_path)
            if verbose:
                print(
                    f"[{idx}/{total_expected_starts}] states={len(eng.reached_resolved_states)} "
                    f"boards={len(eng.reached_white_boards)} rss={rss_mb:.1f}MB ({time.time() - t0:.1f}s)",
                    flush=True,
                )

    # Pass 2: Global cross-memory repetition integration BEFORE finalizing outcomes & exports!
    twofold, threefold, rep_detail = eng.check_global_board_repetitions()

    # Pass 3: Finalize per-start outcomes, exact sums, counts, and write per-start.tsv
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
        for bt in starts:
            fen = tuple_to_fen(bt, chess.WHITE)
            ev = eng.evaluate_state(bt, MemoryState(), {}, {}, 0, (), bt, MemoryState())
            res_st, _, _ = resolve_state_for_bt(bt, MemoryState())
            moves_set = eng.state_permitted_uci.get((bt, res_st))
            if moves_set is None:
                for (b_key, _st), moves in eng.state_permitted_uci.items():
                    if b_key == bt:
                        moves_set = moves
                        break
            start_moves_uci = " ".join(moves_set or ())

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

    os.replace(tmp_per_start, per_start_path)

    # Pass 4: Write reached.tsv (including any reached White boards with empty move sets!)
    tmp_reached = reached_path + ".tmp"
    with open(tmp_reached, "w", encoding="utf-8") as f_r:
        for bt, move_rules in eng.reached_white_boards.items():
            fen = tuple_to_fen(bt, chess.WHITE)
            mr_str = " ".join(f"{m}:{r}" for m, r in sorted(move_rules))
            f_r.write(f"{fen}\t{mr_str}\n")
    os.replace(tmp_reached, reached_path)

    is_complete = len(starts) == total_expected_starts
    all_succeeded = is_complete and (failed_starts == 0)

    mean_str: Optional[str] = None
    max_val: Optional[int] = None
    if all_succeeded and total_expected_starts > 0:
        max_val = max_L
        mean_dec = (Decimal(exact_sum_L) / Decimal(total_expected_starts)).quantize(
            Decimal("0.000000001"), rounding=ROUND_HALF_UP
        )
        mean_str = f"{mean_dec:.9f}"

    longest_line = eng.reconstruct_longest_line(max_L_start) if (all_succeeded and max_L_start) else []
    rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

    summary: Dict[str, object] = {
        "starts_processed": len(starts),
        "total_starts": total_expected_starts,
        "successful_starts": successful_starts,
        "failed_starts": failed_starts,
        "exact_sum_L": exact_sum_L,
        "max_L": max_val,
        "mean_L": mean_str,
        "max_L_start_fen": tuple_to_fen(max_L_start) if (all_succeeded and max_L_start) else None,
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
        "witnesses": {f"{k[0]}:{k[1]}": w.to_dict() for k, w in eng.witnesses.items()},
        "complete": is_complete,
        "rss_mb": round(rss_mb, 2),
        "elapsed_sec": round(time.time() - t0, 2),
    }
    with open(progress_path + ".tmp", "w", encoding="utf-8") as fp:
        json.dump(summary, fp, indent=2)
    os.replace(progress_path + ".tmp", progress_path)

    if verbose:
        print(
            f"Enumeration complete ({len(starts)}/{total_expected_starts}): "
            f"ok={successful_starts}, fail={failed_starts}, max_L={max_val}, mean_L={mean_str}"
        )
    return summary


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
        pieces, _shaded, _circles, _w_arr, _b_arr = _parse_svg_diagram(svg_path)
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
    twofold, threefold, rep_detail = eng.check_global_board_repetitions()
    assert not threefold, f"Unexpected threefold repetition in smoke check: {rep_detail}"
    elapsed = time.time() - t0
    rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    print(
        f"Smoke check passed on {len(sample)} starts (from {total_count} total legal starts) "
        f"in {elapsed:.2f}s. States cached: {len(eng.state_cache)}, boards: {len(eng.reached_white_boards)}, "
        f"twofold={twofold}, threefold={threefold}, rss={rss_mb:.1f}MB."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify the KRK quarter-board method (v2).")
    parser.add_argument("--check-companion", action="store_true", help="Check companion PGNs and SVGs.")
    parser.add_argument("--smoke", type=int, default=0, help="Run bounded smoke check on N sample starts.")
    parser.add_argument("--full-run", action="store_true", help="Run exhaustive enumeration of all legal starts.")
    args = parser.parse_args()

    if args.check_companion:
        check_companion()
    if args.smoke > 0:
        run_smoke_check(args.smoke)
    if args.full_run:
        total_starts, starts = derive_and_enumerate_legal_starts()
        run_enumeration_on_starts(starts, total_starts)


if __name__ == "__main__":
    main()
