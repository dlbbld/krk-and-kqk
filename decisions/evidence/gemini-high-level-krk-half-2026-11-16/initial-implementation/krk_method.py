#!/usr/bin/env python3
"""
Independent implementation of the KRK half-board method as specified in
/work/method.md ("Definitions", "How to follow the instructions", and
"Playing instructions").

Uses /work/chess (python-chess 1.11.2) strictly for board representation,
legal moves, and checkmate/stalemate detection. Never chooses moves using
an engine or tablebase and never repairs instruction gaps silently.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

# Ensure local /work/chess is importable
WORK_DIR = os.path.dirname(os.path.abspath(__file__))
if WORK_DIR not in sys.path:
    sys.path.insert(0, WORK_DIR)

import chess


# ---------------------------------------------------------------------------
# Definitions (/work/method.md lines 28-89)
# ---------------------------------------------------------------------------

def get_krk_squares(board: chess.Board) -> Tuple[int, int, int]:
    """Return (wk_sq, wr_sq, bk_sq) from a legal KRK board."""
    wk_squares = list(board.pieces(chess.KING, chess.WHITE))
    wr_squares = list(board.pieces(chess.ROOK, chess.WHITE))
    bk_squares = list(board.pieces(chess.KING, chess.BLACK))
    if len(wk_squares) != 1 or len(wr_squares) != 1 or len(bk_squares) != 1:
        raise ValueError(f"Not a valid KRK position: {board.fen()}")
    return wk_squares[0], wr_squares[0], bk_squares[0]


def in_opposition(wk: int, bk: int) -> bool:
    """Opposition: The kings share a rank or file with one square between them."""
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)
    return (wk_f == bk_f and abs(wk_r - bk_r) == 2) or (
        wk_r == bk_r and abs(wk_f - bk_f) == 2
    )


def is_corner(sq: int) -> bool:
    """True if sq is one of the four corner squares a1, h1, a8, h8."""
    return chess.square_file(sq) in (0, 7) and chess.square_rank(sq) in (0, 7)


def rank_cage_depth(wk: int, wr: int, bk: int) -> Optional[int]:
    """
    Rank cage: When Black's king and our king are on opposite sides of the
    rook's rank, we call the ranks on Black's king's side, including the rook's
    rank, the rank cage.
    Depth: The number of ranks in a rank cage.
    """
    wk_r = chess.square_rank(wk)
    wr_r = chess.square_rank(wr)
    bk_r = chess.square_rank(bk)
    if wk_r < wr_r < bk_r:
        return 8 - wr_r
    if bk_r < wr_r < wk_r:
        return wr_r + 1
    return None


def file_cage_depth(wk: int, wr: int, bk: int) -> Optional[int]:
    """
    File cage: When Black's king and our king are on opposite sides of the
    rook's file, we call the files on Black's king's side, including the rook's
    file, the file cage.
    Depth: The number of files in a file cage.
    """
    wk_f = chess.square_file(wk)
    wr_f = chess.square_file(wr)
    bk_f = chess.square_file(bk)
    if wk_f < wr_f < bk_f:
        return 8 - wr_f
    if bk_f < wr_f < wk_f:
        return wr_f + 1
    return None


def has_half_cage(wk: int, wr: int, bk: int) -> bool:
    """Half cage: A rank cage or a file cage."""
    return (
        rank_cage_depth(wk, wr, bk) is not None
        or file_cage_depth(wk, wr, bk) is not None
    )


def is_on_king_free_edge_line(sq: int, wk: int, bk: int) -> bool:
    """
    King-free edge line: One of the four outer lines - rank 1, rank 8, the
    a-file or the h-file - with neither king standing on it. Each line includes
    its two corner squares.
    """
    sq_f, sq_r = chess.square_file(sq), chess.square_rank(sq)
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)

    if sq_r == 0 and wk_r != 0 and bk_r != 0:
        return True
    if sq_r == 7 and wk_r != 7 and bk_r != 7:
        return True
    if sq_f == 0 and wk_f != 0 and bk_f != 0:
        return True
    if sq_f == 7 and wk_f != 7 and bk_f != 7:
        return True
    return False


def king_approach_square_rank(wr: int, bk: int) -> Optional[int]:
    """
    King approach square for rank play:
    Defined only when Black's king is on a rank immediately next to the rook's
    rank.
    1. Find the square on Black's king's file, on the rank immediately next to
       the rook's rank on the opposite side from Black's king.
    2. The king approach square is the neighbouring square on that rank towards
       file h if Black's king is on files a-d, or towards file a if Black's king
       is on files e-h.
    """
    wr_r = chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)
    if abs(bk_r - wr_r) != 1:
        return None
    opp_r = 2 * wr_r - bk_r
    if not (0 <= opp_r <= 7):
        return None
    target_f = bk_f + 1 if bk_f <= 3 else bk_f - 1
    return chess.square(target_f, opp_r)


def king_approach_square_file(wr: int, bk: int) -> Optional[int]:
    """
    King approach square for file play:
    Defined only when Black's king is on a file immediately next to the rook's
    file.
    1. Find the square on Black's king's rank, on the file immediately next to
       the rook's file on the opposite side from Black's king.
    2. The king approach square is the neighbouring square on that file towards
       rank 8 if Black's king is on ranks 1-4, or towards rank 1 if Black's king
       is on ranks 5-8.
    """
    wr_f = chess.square_file(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)
    if abs(bk_f - wr_f) != 1:
        return None
    opp_f = 2 * wr_f - bk_f
    if not (0 <= opp_f <= 7):
        return None
    target_r = bk_r + 1 if bk_r <= 3 else bk_r - 1
    return chess.square(opp_f, target_r)


def king_step_towards(wk: int, target_sq: int) -> int:
    """
    Moving our king towards a square: Step towards it along the shared rank or
    file. If neither is shared, step diagonally, reducing both coordinate
    differences.
    """
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    t_f, t_r = chess.square_file(target_sq), chess.square_rank(target_sq)
    df = 0 if t_f == wk_f else (1 if t_f > wk_f else -1)
    dr = 0 if t_r == wk_r else (1 if t_r > wk_r else -1)
    return chess.square(wk_f + df, wk_r + dr)


def farthest_edge_file(bk_f: int) -> int:
    """Return the edge file (0=a or 7=h) farthest from Black's king's file."""
    return 7 if bk_f <= 3 else 0


def farthest_edge_rank(bk_r: int) -> int:
    """Return the edge rank (0=1 or 7=8) farthest from Black's king's rank."""
    return 7 if bk_r <= 3 else 0


# ---------------------------------------------------------------------------
# Remembered State and Move Result Types
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MethodState:
    """
    Represents the facts the method requires the player to remember:
    - pointer: where in the instructions control currently resides
      ("START", "0.1_STEP_2", "0.1_STEP_3", "0.2_STEP_2", "0.2_STEP_3",
       "1.1", "PHASE_2_ENTER", "2.R1", "2.R5_POST_CHECK", "2.R5_STEP_2",
       "2.F1", "2.F5_POST_CHECK", "2.F5_STEP_2", "MATE_EXPECTED")
    - direction: in Phase 2, the chosen playing direction ("rank" or "file"),
      or None before Phase 2 direction selection.
    """
    pointer: str = "START"
    direction: Optional[str] = None

    def describe(self) -> str:
        if self.direction:
            return f"pointer={self.pointer}, direction={self.direction}"
        return f"pointer={self.pointer}"


@dataclass(frozen=True)
class SelectedMove:
    move: chess.Move
    rule: str
    companion_rule: str
    phase: int
    next_state: MethodState
    is_one_move_rule: bool
    text_requires_reply_and_continuation: bool


@dataclass(frozen=True)
class InstructionGap:
    rule: str
    reason: str


@dataclass
class TurnResult:
    moves: List[SelectedMove] = field(default_factory=list)
    gaps: List[InstructionGap] = field(default_factory=list)
    one_move_violations: List[Tuple[str, int, List[chess.Move]]] = field(
        default_factory=list
    )


# ---------------------------------------------------------------------------
# Phase and Rule Evaluation (/work/method.md lines 90-268)
# ---------------------------------------------------------------------------

def _legal_moves_from_to(
    board: chess.Board, from_sq: int, to_sq: int
) -> List[chess.Move]:
    """Return the legal move(s) from from_sq to to_sq on board (0 or 1 in KRK)."""
    if not (0 <= from_sq <= 63 and 0 <= to_sq <= 63) or from_sq == to_sq:
        return []
    candidate = chess.Move(from_sq, to_sq)
    return [candidate] if candidate in board.legal_moves else []


def _record_one_move_rule(
    res: TurnResult,
    rule: str,
    companion_rule: str,
    phase: int,
    moves: List[chess.Move],
    next_state: MethodState,
    text_requires_reply_and_continuation: bool,
) -> None:
    """
    Record the result of a rule/step marked with (*) whose condition holds.
    If it yields 0 moves, record both a one-move violation and an instruction gap.
    If it yields >1 moves, record a one-move violation and return all permitted moves.
    """
    if len(moves) != 1:
        res.one_move_violations.append((companion_rule, len(moves), list(moves)))
    if not moves:
        res.gaps.append(
            InstructionGap(
                rule=rule,
                reason=f"Rule {companion_rule} condition held but supplied no legal move.",
            )
        )
        return
    for mv in moves:
        res.moves.append(
            SelectedMove(
                move=mv,
                rule=rule,
                companion_rule=companion_rule,
                phase=phase,
                next_state=next_state,
                is_one_move_rule=True,
                text_requires_reply_and_continuation=text_requires_reply_and_continuation,
            )
        )


def _check_phase_0_entry(wk: int, wr: int, bk: int) -> bool:
    """
    Phase 0 Enter if: Black's king is in a corner, the kings are in opposition,
    and either the kings share a file and the rook stands on the neighbouring
    file, or the kings share a rank and the rook stands on the neighbouring rank.
    """
    if not is_corner(bk) or not in_opposition(wk, bk):
        return False
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)
    if wk_f == bk_f and abs(wr_f - wk_f) == 1:
        return True
    if wk_r == bk_r and abs(wr_r - wk_r) == 1:
        return True
    return False


def _eval_phase_0_start(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """Evaluate Phase 0 on entry (0.1 step 1 or 0.2 step 1)."""
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)

    if wk_f == bk_f:
        # 0.1 Stalemate prevention - sharing a file (step 1)
        # "1. Move the rook along its rank one square further from the kings' file. *"
        step_f = 1 if wr_f > wk_f else -1
        target_f = wr_f + step_f
        moves = (
            _legal_moves_from_to(board, wr, chess.square(target_f, wr_r))
            if 0 <= target_f <= 7
            else []
        )
        _record_one_move_rule(
            res=res,
            rule="0.1",
            companion_rule="0.1(1)",
            phase=0,
            moves=moves,
            next_state=MethodState(pointer="0.1_STEP_2", direction=None),
            text_requires_reply_and_continuation=True,
        )
    else:
        # 0.2 Stalemate prevention - sharing a rank (step 1)
        # "1. Move the rook along its file one square further from the kings' rank. *"
        step_r = 1 if wr_r > wk_r else -1
        target_r = wr_r + step_r
        moves = (
            _legal_moves_from_to(board, wr, chess.square(wr_f, target_r))
            if 0 <= target_r <= 7
            else []
        )
        _record_one_move_rule(
            res=res,
            rule="0.2",
            companion_rule="0.2(1)",
            phase=0,
            moves=moves,
            next_state=MethodState(pointer="0.2_STEP_2", direction=None),
            text_requires_reply_and_continuation=True,
        )


def _eval_0_1_step_2(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    0.1 step 2:
    "2. After Black's reply, move the rook one square along its file farther
    from Black's king's rank. If that would leave the board, move it one
    square the other way instead. *"
    """
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_r = chess.square_rank(bk)
    if wr_r == bk_r:
        _record_one_move_rule(
            res, "0.1", "0.1(2)", 0, [], MethodState("0.1_STEP_3", None), True
        )
        return
    away_step = 1 if wr_r > bk_r else -1
    target_r = wr_r + away_step
    if not (0 <= target_r <= 7):
        target_r = wr_r - away_step
    moves = (
        _legal_moves_from_to(board, wr, chess.square(wr_f, target_r))
        if 0 <= target_r <= 7
        else []
    )
    _record_one_move_rule(
        res=res,
        rule="0.1",
        companion_rule="0.1(2)",
        phase=0,
        moves=moves,
        next_state=MethodState(pointer="0.1_STEP_3", direction=None),
        text_requires_reply_and_continuation=True,
    )


def _eval_0_1_step_3(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    0.1 step 3:
    "3. After Black's reply, move the rook along its file onto Black's king's
    rank: mate. *"
    """
    wr_f = chess.square_file(wr)
    bk_r = chess.square_rank(bk)
    moves = _legal_moves_from_to(board, wr, chess.square(wr_f, bk_r))
    _record_one_move_rule(
        res=res,
        rule="0.1",
        companion_rule="0.1(3)",
        phase=0,
        moves=moves,
        next_state=MethodState(pointer="MATE_EXPECTED", direction=None),
        text_requires_reply_and_continuation=False,
    )


def _eval_0_2_step_2(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    0.2 step 2:
    "2. After Black's reply, move the rook one square along its rank farther
    from Black's king's file. If that would leave the board, move it one
    square the other way instead. *"
    """
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f = chess.square_file(bk)
    if wr_f == bk_f:
        _record_one_move_rule(
            res, "0.2", "0.2(2)", 0, [], MethodState("0.2_STEP_3", None), True
        )
        return
    away_step = 1 if wr_f > bk_f else -1
    target_f = wr_f + away_step
    if not (0 <= target_f <= 7):
        target_f = wr_f - away_step
    moves = (
        _legal_moves_from_to(board, wr, chess.square(target_f, wr_r))
        if 0 <= target_f <= 7
        else []
    )
    _record_one_move_rule(
        res=res,
        rule="0.2",
        companion_rule="0.2(2)",
        phase=0,
        moves=moves,
        next_state=MethodState(pointer="0.2_STEP_3", direction=None),
        text_requires_reply_and_continuation=True,
    )


def _eval_0_2_step_3(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    0.2 step 3:
    "3. After Black's reply, move the rook along its rank onto Black's king's
    file: mate. *"
    """
    wr_r = chess.square_rank(wr)
    bk_f = chess.square_file(bk)
    moves = _legal_moves_from_to(board, wr, chess.square(bk_f, wr_r))
    _record_one_move_rule(
        res=res,
        rule="0.2",
        companion_rule="0.2(3)",
        phase=0,
        moves=moves,
        next_state=MethodState(pointer="MATE_EXPECTED", direction=None),
        text_requires_reply_and_continuation=False,
    )


def _eval_phase_1_from_1_1(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """Evaluate Phase 1 rules 1.1, 1.2, 1.3, 1.4 in order."""
    bk_attacks = board.attacks(bk)
    wk_attacks = board.attacks(wk)
    rook_moves = [mv for mv in board.legal_moves if mv.from_square == wr]

    # 1.1 Half cage now.
    # "If the rook can make a half cage by moving to a square that Black's king
    # does not attack or that our king guards, make the smallest rank cage or
    # the smallest file cage such a move can make. If both can be made, either
    # may be chosen, even when their depths differ - Then after any Black move,
    # proceed to phase two."
    eligible_1_1 = [
        mv
        for mv in rook_moves
        if (mv.to_square not in bk_attacks) or (mv.to_square in wk_attacks)
    ]
    rank_cages: List[Tuple[int, chess.Move]] = []
    file_cages: List[Tuple[int, chess.Move]] = []
    for mv in eligible_1_1:
        rc_d = rank_cage_depth(wk, mv.to_square, bk)
        if rc_d is not None:
            rank_cages.append((rc_d, mv))
        fc_d = file_cage_depth(wk, mv.to_square, bk)
        if fc_d is not None:
            file_cages.append((fc_d, mv))

    chosen_1_1: List[chess.Move] = []
    if rank_cages:
        min_rc = min(d for d, _ in rank_cages)
        for d, mv in rank_cages:
            if d == min_rc and mv not in chosen_1_1:
                chosen_1_1.append(mv)
    if file_cages:
        min_fc = min(d for d, _ in file_cages)
        for d, mv in file_cages:
            if d == min_fc and mv not in chosen_1_1:
                chosen_1_1.append(mv)

    if chosen_1_1:
        next_st = MethodState(pointer="PHASE_2_ENTER", direction=None)
        for mv in chosen_1_1:
            res.moves.append(
                SelectedMove(
                    move=mv,
                    rule="1.1",
                    companion_rule="1.1",
                    phase=1,
                    next_state=next_st,
                    is_one_move_rule=False,
                    text_requires_reply_and_continuation=True,
                )
            )
        return

    # 1.2 Reach a king-free edge line.
    # "If the rook is not on a king-free edge line and can move to a king-free
    # edge line where Black's king does not attack it, move it to any such
    # square, including a corner - Then after any Black move, continue with 1.1."
    if not is_on_king_free_edge_line(wr, wk, bk):
        chosen_1_2 = [
            mv
            for mv in rook_moves
            if is_on_king_free_edge_line(mv.to_square, wk, bk)
            and (mv.to_square not in bk_attacks)
        ]
        if chosen_1_2:
            next_st = MethodState(pointer="1.1", direction=None)
            for mv in chosen_1_2:
                res.moves.append(
                    SelectedMove(
                        move=mv,
                        rule="1.2",
                        companion_rule="1.2",
                        phase=1,
                        next_state=next_st,
                        is_one_move_rule=False,
                        text_requires_reply_and_continuation=True,
                    )
                )
            return

    # 1.3 Go to a corner.
    # "If the rook is not in a corner, move it to a corner where Black's king
    # does not attack it - Then after any Black move, continue with 1.1."
    if not is_corner(wr):
        chosen_1_3 = [
            mv
            for mv in rook_moves
            if is_corner(mv.to_square) and (mv.to_square not in bk_attacks)
        ]
        if not chosen_1_3:
            res.gaps.append(
                InstructionGap(
                    rule="1.3",
                    reason="Rule 1.3 condition held (rook not in a corner) but no safe corner move was available.",
                )
            )
            return
        next_st = MethodState(pointer="1.1", direction=None)
        for mv in chosen_1_3:
            res.moves.append(
                SelectedMove(
                    move=mv,
                    rule="1.3",
                    companion_rule="1.3",
                    phase=1,
                    next_state=next_st,
                    is_one_move_rule=False,
                    text_requires_reply_and_continuation=True,
                )
            )
        return

    # 1.4 Go to another corner.
    # "Move the rook to another corner where Black's king does not attack it -
    # Then after any Black move, continue with 1.1."
    chosen_1_4 = [
        mv
        for mv in rook_moves
        if is_corner(mv.to_square)
        and mv.to_square != wr
        and (mv.to_square not in bk_attacks)
    ]
    if not chosen_1_4:
        res.gaps.append(
            InstructionGap(
                rule="1.4",
                reason="Reached rule 1.4 (rook in a corner) but no other safe corner move was available.",
            )
        )
        return
    next_st = MethodState(pointer="1.1", direction=None)
    for mv in chosen_1_4:
        res.moves.append(
            SelectedMove(
                move=mv,
                rule="1.4",
                companion_rule="1.4",
                phase=1,
                next_state=next_st,
                is_one_move_rule=False,
                text_requires_reply_and_continuation=True,
            )
        )


def _eval_phase_2_rank(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """Evaluate Phase 2 Rank Instructions 2.R1 through 2.R7 in order."""
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)
    bk_attacks = board.attacks(bk)
    rook_moves = [mv for mv in board.legal_moves if mv.from_square == wr]
    curr_d = rank_cage_depth(wk, wr, bk)
    next_r1 = MethodState(pointer="2.R1", direction="rank")

    # 2.R1 Tighten the rank cage. *
    # "If you can tighten the rank cage by moving the rook to a square Black's
    # king does not attack, tighten as much as possible - Then after any Black
    # move, continue with 2.R1."
    if curr_d is not None:
        tightening_moves: List[Tuple[int, chess.Move]] = []
        for mv in rook_moves:
            if mv.to_square not in bk_attacks:
                new_d = rank_cage_depth(wk, mv.to_square, bk)
                if new_d is not None and new_d < curr_d:
                    tightening_moves.append((new_d, mv))
        if tightening_moves:
            min_d = min(d for d, _ in tightening_moves)
            best_moves = [mv for d, mv in tightening_moves if d == min_d]
            _record_one_move_rule(
                res, "2.R1", "2.R1", 2, best_moves, next_r1, True
            )
            return

    # 2.R2 Tightening square attacked. *
    # "If moving the rook one square along its file towards Black's king would
    # tighten the rank cage, but that square is attacked, move the rook along
    # its rank to the edge file farthest from Black's king's file - Then after
    # any Black move, continue with 2.R1."
    if curr_d is not None and bk_r != wr_r:
        step_r = 1 if bk_r > wr_r else -1
        one_sq = chess.square(wr_f, wr_r + step_r)
        one_d = rank_cage_depth(wk, one_sq, bk)
        if (
            one_d is not None
            and one_d < curr_d
            and chess.Move(wr, one_sq) in board.legal_moves
            and (one_sq in bk_attacks)
        ):
            far_f = farthest_edge_file(bk_f)
            moves = _legal_moves_from_to(board, wr, chess.square(far_f, wr_r))
            _record_one_move_rule(
                res, "2.R2", "2.R2", 2, moves, next_r1, True
            )
            return

    # 2.R3 Evade rook. *
    # "If Black's king attacks the rook (it does not matter whether our own king
    # guards it or not), move the rook along its rank to the edge file farthest
    # from Black's king's file - Then after any Black move, continue with 2.R1."
    if wr in bk_attacks:
        far_f = farthest_edge_file(bk_f)
        moves = _legal_moves_from_to(board, wr, chess.square(far_f, wr_r))
        _record_one_move_rule(res, "2.R3", "2.R3", 2, moves, next_r1, True)
        return

    # 2.R4 Check in king opposition. *
    # "If the kings stand in opposition, move the rook along its file onto
    # Black's king's rank to check. A check on rank 1 or rank 8 is mate. If the
    # check is on another rank, then after any Black move, continue with 2.R1."
    if in_opposition(wk, bk):
        moves = _legal_moves_from_to(board, wr, chess.square(wr_f, bk_r))
        is_edge_mate = bk_r in (0, 7)
        next_st = (
            MethodState(pointer="MATE_EXPECTED", direction="rank")
            if is_edge_mate
            else next_r1
        )
        _record_one_move_rule(
            res,
            "2.R4",
            "2.R4",
            2,
            moves,
            next_st,
            text_requires_reply_and_continuation=not is_edge_mate,
        )
        return

    # 2.R5 Check with mate trap. *
    # "If the rank cage has depth greater than two, Black's king is two ranks
    # from our king with the rook on the rank between them, and either our king
    # is on file c with Black's king on file a or b, or our king is on file f
    # with Black's king on file g or h, move the rook along its file onto
    # Black's king's rank to check - Then after Black's reply, if we still have
    # a rank cage, continue with 2.R1. Otherwise continue with this two-move
    # manoeuvre:"
    if (
        curr_d is not None
        and curr_d > 2
        and abs(bk_r - wk_r) == 2
        and wr_r == (bk_r + wk_r) // 2
        and (
            (wk_f == 2 and bk_f in (0, 1))
            or (wk_f == 5 and bk_f in (6, 7))
        )
    ):
        moves = _legal_moves_from_to(board, wr, chess.square(wr_f, bk_r))
        _record_one_move_rule(
            res=res,
            rule="2.R5",
            companion_rule="2.R5",
            phase=2,
            moves=moves,
            next_state=MethodState(pointer="2.R5_POST_CHECK", direction="rank"),
            text_requires_reply_and_continuation=True,
        )
        return

    # 2.R6 King approach. *
    # "Determine the king approach square anew from Black's king's current
    # position. If our king is not on it, move it towards that square - Then
    # after any Black move, continue with 2.R1."
    kas = king_approach_square_rank(wr, bk)
    if kas is None:
        res.gaps.append(
            InstructionGap(
                rule="2.R6",
                reason="Reached 2.R6 but king approach square is undefined (Black's king not on a rank immediately next to the rook's rank).",
            )
        )
        return
    if wk != kas:
        step_sq = king_step_towards(wk, kas)
        moves = _legal_moves_from_to(board, wk, step_sq)
        _record_one_move_rule(res, "2.R6", "2.R6", 2, moves, next_r1, True)
        return

    # 2.R7 Rook waiting move. *
    # "Move the rook along its rank to the edge file farthest from Black's
    # king's file. If it is already on that file, move it one square inward
    # instead - Then after any Black move, continue with 2.R1."
    far_f = farthest_edge_file(bk_f)
    target_f = far_f if wr_f != far_f else (1 if far_f == 0 else 6)
    moves = _legal_moves_from_to(board, wr, chess.square(target_f, wr_r))
    _record_one_move_rule(res, "2.R7", "2.R7", 2, moves, next_r1, True)


def _eval_2_r5_post_check(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    Continuation after Black's reply to 2.R5 initial check:
    "Then after Black's reply, if we still have a rank cage, continue with 2.R1.
    Otherwise continue with this two-move manoeuvre:
    1. Move the rook along its rank to the edge file farthest from Black's
       king's file. If it is already on that file, move it one square inward
       instead. *"
    """
    if rank_cage_depth(wk, wr, bk) is not None:
        _eval_phase_2_rank(board, wk, wr, bk, res)
        return
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f = chess.square_file(bk)
    far_f = farthest_edge_file(bk_f)
    target_f = far_f if wr_f != far_f else (1 if far_f == 0 else 6)
    moves = _legal_moves_from_to(board, wr, chess.square(target_f, wr_r))
    _record_one_move_rule(
        res=res,
        rule="2.R5",
        companion_rule="2.R5(1)",
        phase=2,
        moves=moves,
        next_state=MethodState(pointer="2.R5_STEP_2", direction="rank"),
        text_requires_reply_and_continuation=True,
    )


def _eval_2_r5_step_2(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    2.R5 step 2:
    "2. After Black's reply, move the rook along its rank onto Black's king's
    file: mate. *"
    """
    wr_r = chess.square_rank(wr)
    bk_f = chess.square_file(bk)
    moves = _legal_moves_from_to(board, wr, chess.square(bk_f, wr_r))
    _record_one_move_rule(
        res=res,
        rule="2.R5",
        companion_rule="2.R5(2)",
        phase=2,
        moves=moves,
        next_state=MethodState(pointer="MATE_EXPECTED", direction="rank"),
        text_requires_reply_and_continuation=False,
    )


def _eval_phase_2_file(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """Evaluate Phase 2 File Instructions 2.F1 through 2.F7 in order."""
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)
    bk_attacks = board.attacks(bk)
    rook_moves = [mv for mv in board.legal_moves if mv.from_square == wr]
    curr_d = file_cage_depth(wk, wr, bk)
    next_f1 = MethodState(pointer="2.F1", direction="file")

    # 2.F1 Tighten the file cage. *
    if curr_d is not None:
        tightening_moves: List[Tuple[int, chess.Move]] = []
        for mv in rook_moves:
            if mv.to_square not in bk_attacks:
                new_d = file_cage_depth(wk, mv.to_square, bk)
                if new_d is not None and new_d < curr_d:
                    tightening_moves.append((new_d, mv))
        if tightening_moves:
            min_d = min(d for d, _ in tightening_moves)
            best_moves = [mv for d, mv in tightening_moves if d == min_d]
            _record_one_move_rule(
                res, "2.F1", "2.F1", 2, best_moves, next_f1, True
            )
            return

    # 2.F2 Tightening square attacked. *
    if curr_d is not None and bk_f != wr_f:
        step_f = 1 if bk_f > wr_f else -1
        one_sq = chess.square(wr_f + step_f, wr_r)
        one_d = file_cage_depth(wk, one_sq, bk)
        if (
            one_d is not None
            and one_d < curr_d
            and chess.Move(wr, one_sq) in board.legal_moves
            and (one_sq in bk_attacks)
        ):
            far_r = farthest_edge_rank(bk_r)
            moves = _legal_moves_from_to(board, wr, chess.square(wr_f, far_r))
            _record_one_move_rule(
                res, "2.F2", "2.F2", 2, moves, next_f1, True
            )
            return

    # 2.F3 Evade rook. *
    if wr in bk_attacks:
        far_r = farthest_edge_rank(bk_r)
        moves = _legal_moves_from_to(board, wr, chess.square(wr_f, far_r))
        _record_one_move_rule(res, "2.F3", "2.F3", 2, moves, next_f1, True)
        return

    # 2.F4 Check in king opposition. *
    if in_opposition(wk, bk):
        moves = _legal_moves_from_to(board, wr, chess.square(bk_f, wr_r))
        is_edge_mate = bk_f in (0, 7)
        next_st = (
            MethodState(pointer="MATE_EXPECTED", direction="file")
            if is_edge_mate
            else next_f1
        )
        _record_one_move_rule(
            res,
            "2.F4",
            "2.F4",
            2,
            moves,
            next_st,
            text_requires_reply_and_continuation=not is_edge_mate,
        )
        return

    # 2.F5 Check with mate trap. *
    if (
        curr_d is not None
        and curr_d > 2
        and abs(bk_f - wk_f) == 2
        and wr_f == (bk_f + wk_f) // 2
        and (
            (wk_r == 2 and bk_r in (0, 1))
            or (wk_r == 5 and bk_r in (6, 7))
        )
    ):
        moves = _legal_moves_from_to(board, wr, chess.square(bk_f, wr_r))
        _record_one_move_rule(
            res=res,
            rule="2.F5",
            companion_rule="2.F5",
            phase=2,
            moves=moves,
            next_state=MethodState(pointer="2.F5_POST_CHECK", direction="file"),
            text_requires_reply_and_continuation=True,
        )
        return

    # 2.F6 King approach. *
    kas = king_approach_square_file(wr, bk)
    if kas is None:
        res.gaps.append(
            InstructionGap(
                rule="2.F6",
                reason="Reached 2.F6 but king approach square is undefined (Black's king not on a file immediately next to the rook's file).",
            )
        )
        return
    if wk != kas:
        step_sq = king_step_towards(wk, kas)
        moves = _legal_moves_from_to(board, wk, step_sq)
        _record_one_move_rule(res, "2.F6", "2.F6", 2, moves, next_f1, True)
        return

    # 2.F7 Rook waiting move. *
    far_r = farthest_edge_rank(bk_r)
    target_r = far_r if wr_r != far_r else (1 if far_r == 0 else 6)
    moves = _legal_moves_from_to(board, wr, chess.square(wr_f, target_r))
    _record_one_move_rule(res, "2.F7", "2.F7", 2, moves, next_f1, True)


def _eval_2_f5_post_check(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    Continuation after Black's reply to 2.F5 initial check:
    "Then after Black's reply, if we still have a file cage, continue with 2.F1.
    Otherwise continue with this two-move manoeuvre:
    1. Move the rook along its file to the edge rank farthest from Black's
       king's rank. If it is already on that rank, move it one square inward
       instead. *"
    """
    if file_cage_depth(wk, wr, bk) is not None:
        _eval_phase_2_file(board, wk, wr, bk, res)
        return
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_r = chess.square_rank(bk)
    far_r = farthest_edge_rank(bk_r)
    target_r = far_r if wr_r != far_r else (1 if far_r == 0 else 6)
    moves = _legal_moves_from_to(board, wr, chess.square(wr_f, target_r))
    _record_one_move_rule(
        res=res,
        rule="2.F5",
        companion_rule="2.F5(1)",
        phase=2,
        moves=moves,
        next_state=MethodState(pointer="2.F5_STEP_2", direction="file"),
        text_requires_reply_and_continuation=True,
    )


def _eval_2_f5_step_2(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    2.F5 step 2:
    "2. After Black's reply, move the rook along its file onto Black's king's
    rank: mate. *"
    """
    wr_f = chess.square_file(wr)
    bk_r = chess.square_rank(bk)
    moves = _legal_moves_from_to(board, wr, chess.square(wr_f, bk_r))
    _record_one_move_rule(
        res=res,
        rule="2.F5",
        companion_rule="2.F5(2)",
        phase=2,
        moves=moves,
        next_state=MethodState(pointer="MATE_EXPECTED", direction="file"),
        text_requires_reply_and_continuation=False,
    )


def _eval_phase_2_enter(
    board: chess.Board, wk: int, wr: int, bk: int, res: TurnResult
) -> None:
    """
    Phase 2 entry and direction selection:
    "Enter if: there is a half cage."
    "Before your first move in this phase, select the playing direction:
    - If only a rank cage exists, the playing direction is rank play.
    - Otherwise, if only a file cage exists, it is file play.
    - Otherwise, both half cages exist: choose either direction."
    """
    has_rc = rank_cage_depth(wk, wr, bk) is not None
    has_fc = file_cage_depth(wk, wr, bk) is not None
    if not has_rc and not has_fc:
        res.gaps.append(
            InstructionGap(
                rule="Phase 2 Entry",
                reason="Proceeded to Phase 2, but Phase 2 entry condition ('there is a half cage') does not hold and no later phase exists.",
            )
        )
        return
    if has_rc:
        _eval_phase_2_rank(board, wk, wr, bk, res)
    if has_fc:
        _eval_phase_2_file(board, wk, wr, bk, res)


def get_permitted_moves(
    board: chess.Board, state: MethodState = MethodState()
) -> TurnResult:
    """
    Return every move the KRK half-board method permits for White on `board`
    with remembered `state`, along with any instruction gaps or one-move rule
    violations encountered.
    """
    res = TurnResult()
    try:
        wk, wr, bk = get_krk_squares(board)
    except ValueError as exc:
        res.gaps.append(InstructionGap(rule=state.pointer, reason=str(exc)))
        return res

    ptr = state.pointer
    if ptr == "START":
        if _check_phase_0_entry(wk, wr, bk):
            _eval_phase_0_start(board, wk, wr, bk, res)
        elif not has_half_cage(wk, wr, bk):
            _eval_phase_1_from_1_1(board, wk, wr, bk, res)
        else:
            _eval_phase_2_enter(board, wk, wr, bk, res)
    elif ptr == "0.1_STEP_2":
        _eval_0_1_step_2(board, wk, wr, bk, res)
    elif ptr == "0.1_STEP_3":
        _eval_0_1_step_3(board, wk, wr, bk, res)
    elif ptr == "0.2_STEP_2":
        _eval_0_2_step_2(board, wk, wr, bk, res)
    elif ptr == "0.2_STEP_3":
        _eval_0_2_step_3(board, wk, wr, bk, res)
    elif ptr == "1.1":
        _eval_phase_1_from_1_1(board, wk, wr, bk, res)
    elif ptr == "PHASE_2_ENTER":
        _eval_phase_2_enter(board, wk, wr, bk, res)
    elif ptr == "2.R1":
        _eval_phase_2_rank(board, wk, wr, bk, res)
    elif ptr == "2.R5_POST_CHECK":
        _eval_2_r5_post_check(board, wk, wr, bk, res)
    elif ptr == "2.R5_STEP_2":
        _eval_2_r5_step_2(board, wk, wr, bk, res)
    elif ptr == "2.F1":
        _eval_phase_2_file(board, wk, wr, bk, res)
    elif ptr == "2.F5_POST_CHECK":
        _eval_2_f5_post_check(board, wk, wr, bk, res)
    elif ptr == "2.F5_STEP_2":
        _eval_2_f5_step_2(board, wk, wr, bk, res)
    elif ptr == "MATE_EXPECTED":
        res.gaps.append(
            InstructionGap(
                rule="MATE_EXPECTED",
                reason="Previous rule stated 'mate', but game continued to another White turn.",
            )
        )
    else:
        res.gaps.append(
            InstructionGap(
                rule=ptr,
                reason=f"Unknown state pointer: {ptr}",
            )
        )

    return res
