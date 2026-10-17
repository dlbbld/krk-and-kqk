#!/usr/bin/env python3
"""Literal implementation of KRK half-board from instructions.md."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import List, Optional, Tuple
import chess

CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)


@dataclass(frozen=True)
class MethodState:
    """Remembered state required by the instructions across White moves."""
    phase: str = "INIT"              # "INIT", "P0", "P1", "P2", "P3", "DONE"
    continuation: Optional[str] = None  # e.g., "Q1_2", "Q1_3", "Q2_2", "Q2_3", "B1", "FR1", "FR3", "FF1", "FF3"
    play_mode: Optional[str] = None  # None, "rank", or "file"


@dataclass(frozen=True)
class Candidate:
    """A candidate White move selected by the first applicable rule."""
    move: chess.Move
    rule: str
    next_state: MethodState


def sign(x: int) -> int:
    return (x > 0) - (x < 0)


def chebyshev(sq1: chess.Square, sq2: chess.Square) -> int:
    return max(
        abs(chess.square_file(sq1) - chess.square_file(sq2)),
        abs(chess.square_rank(sq1) - chess.square_rank(sq2)),
    )


def get_pieces(board: chess.Board) -> Tuple[chess.Square, chess.Square, chess.Square]:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1:
        raise ValueError("Position must have White King, White Rook, and Black King.")
    return wk, rooks[0], bk


def bk_can_capture_rook(
    board_after: chess.Board,
    wr_sq: chess.Square,
    bk_sq: chess.Square,
    strict_unattacked: bool = False,
) -> bool:
    """Check whether the black king can capture the rook when Black is to move."""
    if strict_unattacked:
        return chebyshev(wr_sq, bk_sq) <= 1
    return any(
        m.from_square == bk_sq and m.to_square == wr_sq
        for m in board_after.legal_moves
    )


def rank_cage_depth(
    board: chess.Board,
    white_to_move: bool = True,
    strict_unattacked: bool = False,
) -> Optional[int]:
    """Return rank-cage depth if a rank cage exists, else None."""
    wk, wr, bk = get_pieces(board)
    r_wk, r_wr, r_bk = chess.square_rank(wk), chess.square_rank(wr), chess.square_rank(bk)
    if (r_bk - r_wr) * (r_wk - r_wr) >= 0:
        return None
    if not white_to_move and bk_can_capture_rook(board, wr, bk, strict_unattacked):
        return None
    return (7 - r_wr) if r_bk > r_wr else r_wr


def file_cage_depth(
    board: chess.Board,
    white_to_move: bool = True,
    strict_unattacked: bool = False,
) -> Optional[int]:
    """Return file-cage depth if a file cage exists, else None."""
    wk, wr, bk = get_pieces(board)
    f_wk, f_wr, f_bk = chess.square_file(wk), chess.square_file(wr), chess.square_file(bk)
    if (f_bk - f_wr) * (f_wk - f_wr) >= 0:
        return None
    if not white_to_move and bk_can_capture_rook(board, wr, bk, strict_unattacked):
        return None
    return (7 - f_wr) if f_bk > f_wr else f_wr


def is_on_empty_edge_line(
    sq: chess.Square, wk: chess.Square, bk: chess.Square
) -> bool:
    """True if sq lies on rank 1, rank 8, a-file, or h-file with neither king on that line."""
    f_sq, r_sq = chess.square_file(sq), chess.square_rank(sq)
    f_wk, r_wk = chess.square_file(wk), chess.square_rank(wk)
    f_bk, r_bk = chess.square_file(bk), chess.square_rank(bk)

    if r_sq in (0, 7) and r_wk != r_sq and r_bk != r_sq:
        return True
    if f_sq in (0, 7) and f_wk != f_sq and f_bk != f_sq:
        return True
    return False


def phase_zero_initial(board: chess.Board) -> List[Candidate]:
    """Check Q1 and Q2 at the start of Phase Zero."""
    wk, wr, bk = get_pieces(board)
    f_wk, r_wk = chess.square_file(wk), chess.square_rank(wk)
    f_wr, r_wr = chess.square_file(wr), chess.square_rank(wr)
    f_bk, r_bk = chess.square_file(bk), chess.square_rank(bk)

    # Q1 Corner mate — kings sharing a rank
    if bk in CORNERS and r_wk == r_bk and abs(f_wk - f_bk) == 2 and abs(r_wr - r_bk) == 1:
        target_r = r_wr + (r_wr - r_bk)
        move = chess.Move(wr, chess.square(f_wr, target_r))
        if move in board.legal_moves:
            return [Candidate(move, "Q1.1", MethodState("P0", "Q1_2", None))]

    # Q2 Corner mate — kings sharing a file
    if bk in CORNERS and f_wk == f_bk and abs(r_wk - r_bk) == 2 and abs(f_wr - f_bk) == 1:
        target_f = f_wr + (f_wr - f_bk)
        move = chess.Move(wr, chess.square(target_f, r_wr))
        if move in board.legal_moves:
            return [Candidate(move, "Q2.1", MethodState("P0", "Q2_2", None))]

    return []


def phase_zero_continuation(board: chess.Board, state: MethodState) -> List[Candidate]:
    """Execute steps 2 and 3 of Q1 or Q2."""
    _, wr, bk = get_pieces(board)
    f_wr, r_wr = chess.square_file(wr), chess.square_rank(wr)
    f_bk, r_bk = chess.square_file(bk), chess.square_rank(bk)

    if state.continuation == "Q1_2":
        step = 1 if f_wr > f_bk else -1
        target_f = f_wr + step
        if not (0 <= target_f <= 7):
            target_f = f_wr - step
        move = chess.Move(wr, chess.square(target_f, r_wr))
        return [Candidate(move, "Q1.2", MethodState("P0", "Q1_3", None))]

    if state.continuation == "Q1_3":
        move = chess.Move(wr, chess.square(f_bk, r_wr))
        return [Candidate(move, "Q1.3", MethodState("DONE", None, None))]

    if state.continuation == "Q2_2":
        step = 1 if r_wr > r_bk else -1
        target_r = r_wr + step
        if not (0 <= target_r <= 7):
            target_r = r_wr - step
        move = chess.Move(wr, chess.square(f_wr, target_r))
        return [Candidate(move, "Q2.2", MethodState("P0", "Q2_3", None))]

    if state.continuation == "Q2_3":
        move = chess.Move(wr, chess.square(f_wr, r_bk))
        return [Candidate(move, "Q2.3", MethodState("DONE", None, None))]

    raise ValueError(f"Unknown Phase Zero continuation: {state.continuation}")


def phase_one_candidates(
    board: chess.Board, strict_unattacked: bool = False
) -> List[Candidate]:
    """Scan B1, B2, B3, B4 and return candidates from the first applicable rule."""
    wk, wr, bk = get_pieces(board)
    rook_moves = [m for m in board.legal_moves if m.from_square == wr]

    # B1 Cage now: smallest rank cage or smallest file cage; which of the two is free
    rank_cages: List[Tuple[int, chess.Move]] = []
    file_cages: List[Tuple[int, chess.Move]] = []
    for m in rook_moves:
        b2 = board.copy(stack=False)
        b2.push(m)
        rd = rank_cage_depth(b2, white_to_move=False, strict_unattacked=strict_unattacked)
        if rd is not None:
            rank_cages.append((rd, m))
        fd = file_cage_depth(b2, white_to_move=False, strict_unattacked=strict_unattacked)
        if fd is not None:
            file_cages.append((fd, m))

    if rank_cages or file_cages:
        selected_moves: List[chess.Move] = []
        if rank_cages:
            min_r = min(d for d, _ in rank_cages)
            for d, m in rank_cages:
                if d == min_r and m not in selected_moves:
                    selected_moves.append(m)
        if file_cages:
            min_f = min(d for d, _ in file_cages)
            for d, m in file_cages:
                if d == min_f and m not in selected_moves:
                    selected_moves.append(m)
        return [
            Candidate(m, "B1", MethodState("P2", "P2", None))
            for m in selected_moves
        ]

    # B2 Enter an edge line
    if wr not in CORNERS and not is_on_empty_edge_line(wr, wk, bk):
        b2_moves = [
            m for m in rook_moves
            if is_on_empty_edge_line(m.to_square, wk, bk)
            and chebyshev(m.to_square, bk) > 1
        ]
        if b2_moves:
            return [
                Candidate(m, "B2", MethodState("P1", "B1", None))
                for m in b2_moves
            ]

    # B3 Go to a corner
    if wr not in CORNERS:
        b3_moves = [
            m for m in rook_moves
            if m.to_square in CORNERS and chebyshev(m.to_square, bk) > 1
        ]
        if b3_moves:
            return [
                Candidate(m, "B3", MethodState("P1", "B1", None))
                for m in b3_moves
            ]

    # B4 Go to another corner
    b4_moves = [
        m for m in rook_moves
        if m.to_square in CORNERS
        and m.to_square != wr
        and chebyshev(m.to_square, bk) > 1
    ]
    if b4_moves:
        return [
            Candidate(m, "B4", MethodState("P1", "B1", None))
            for m in b4_moves
        ]

    return []


def phase_three_rank_candidates(
    board: chess.Board, start_rule: str = "FR1", prefix: str = ""
) -> List[Candidate]:
    """Scan Rank Instructions starting from start_rule ('FR1' or 'FR3')."""
    wk, wr, bk = get_pieces(board)
    f_wk, r_wk = chess.square_file(wk), chess.square_rank(wk)
    f_wr, r_wr = chess.square_file(wr), chess.square_rank(wr)
    f_bk, r_bk = chess.square_file(bk), chess.square_rank(bk)

    cur_depth = (7 - r_wr) if r_bk > r_wr else r_wr
    far_file = 7 if f_bk <= 3 else 0

    if start_rule == "FR1":
        # FR1 Tighten cage
        tighten_moves: List[Tuple[int, chess.Move]] = []
        for m in board.legal_moves:
            if m.from_square != wr:
                continue
            to_sq = m.to_square
            if chebyshev(to_sq, bk) <= 1:
                continue
            r_new = chess.square_rank(to_sq)
            # Keep kings on their respective sides of the rook's rank and reduce depth
            if sign(r_bk - r_new) == sign(r_bk - r_wr) and sign(r_wk - r_new) == sign(r_wk - r_wr):
                new_depth = (7 - r_new) if r_bk > r_new else r_new
                if new_depth < cur_depth:
                    tighten_moves.append((new_depth, m))
        if tighten_moves:
            min_d = min(d for d, _ in tighten_moves)
            return [
                Candidate(m, f"{prefix}FR1", MethodState("P3", "FR1", "rank"))
                for d, m in tighten_moves
                if d == min_d
            ]

        # FR2 Tighten cage square attacked
        r_step = r_wr + sign(r_bk - r_wr)
        if sign(r_bk - r_step) == sign(r_bk - r_wr) and sign(r_wk - r_step) == sign(r_wk - r_wr):
            step_sq = chess.square(f_wr, r_step)
            if chess.Move(wr, step_sq) in board.legal_moves and chebyshev(step_sq, bk) == 1:
                evade_move = chess.Move(wr, chess.square(far_file, r_wr))
                if evade_move in board.legal_moves:
                    return [
                        Candidate(evade_move, f"{prefix}FR2", MethodState("P3", "FR1", "rank"))
                    ]

    # FR3 Evade rook
    if chebyshev(wr, bk) == 1:
        evade_move = chess.Move(wr, chess.square(far_file, r_wr))
        if evade_move in board.legal_moves:
            return [
                Candidate(evade_move, f"{prefix}FR3", MethodState("P3", "FR1", "rank"))
            ]

    # FR4 Check
    if f_wk == f_bk and abs(r_wk - r_bk) == 2:
        chk_move = chess.Move(wr, chess.square(f_wr, r_bk))
        if chk_move in board.legal_moves:
            next_state = (
                MethodState("DONE", None, "rank")
                if r_bk in (0, 7)
                else MethodState("P3", "FR3", "rank")
            )
            return [Candidate(chk_move, f"{prefix}FR4", next_state)]

    # FR5 King approach
    r_target = r_wr + sign(r_wk - r_wr)
    f_target = f_bk + (1 if f_bk <= 3 else -1)
    if (f_wk, r_wk) != (f_target, r_target):
        next_f = f_wk + sign(f_target - f_wk)
        next_r = r_wk + sign(r_target - r_wk)
        # Keep our king on its side of the rook's rank, outside the cage
        if sign(next_r - r_wr) == sign(r_wk - r_wr):
            k_move = chess.Move(wk, chess.square(next_f, next_r))
            if k_move in board.legal_moves:
                return [
                    Candidate(k_move, f"{prefix}FR5", MethodState("P3", "FR1", "rank"))
                ]

    # FR6 Wait
    wait_file = far_file if f_wr != far_file else (6 if far_file == 7 else 1)
    wait_move = chess.Move(wr, chess.square(wait_file, r_wr))
    if wait_move in board.legal_moves:
        return [
            Candidate(wait_move, f"{prefix}FR6", MethodState("P3", "FR1", "rank"))
        ]

    return []


def phase_three_file_candidates(
    board: chess.Board, start_rule: str = "FF1", prefix: str = ""
) -> List[Candidate]:
    """Scan File Instructions starting from start_rule ('FF1' or 'FF3')."""
    wk, wr,