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
            target_r = f_wr - step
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
    wk, wr, bk = get_pieces(board)
    f_wk, r_wk = chess.square_file(wk), chess.square_rank(wk)
    f_wr, r_wr = chess.square_file(wr), chess.square_rank(wr)
    f_bk, r_bk = chess.square_file(bk), chess.square_rank(bk)

    cur_depth = (7 - f_wr) if f_bk > f_wr else f_wr
    far_rank = 7 if r_bk <= 3 else 0

    if start_rule == "FF1":
        # FF1 Tighten cage
        tighten_moves: List[Tuple[int, chess.Move]] = []
        for m in board.legal_moves:
            if m.from_square != wr:
                continue
            to_sq = m.to_square
            if chebyshev(to_sq, bk) <= 1:
                continue
            f_new = chess.square_file(to_sq)
            # Keep kings on their respective sides of the rook's file and reduce depth
            if sign(f_bk - f_new) == sign(f_bk - f_wr) and sign(f_wk - f_new) == sign(f_wk - f_wr):
                new_depth = (7 - f_new) if f_bk > f_new else f_new
                if new_depth < cur_depth:
                    tighten_moves.append((new_depth, m))
        if tighten_moves:
            min_d = min(d for d, _ in tighten_moves)
            return [
                Candidate(m, f"{prefix}FF1", MethodState("P3", "FF1", "file"))
                for d, m in tighten_moves
                if d == min_d
            ]

        # FF2 Tighten cage square attacked
        f_step = f_wr + sign(f_bk - f_wr)
        if sign(f_bk - f_step) == sign(f_bk - f_wr) and sign(f_wk - f_step) == sign(f_wk - f_wr):
            step_sq = chess.square(f_step, r_wr)
            if chess.Move(wr, step_sq) in board.legal_moves and chebyshev(step_sq, bk) == 1:
                evade_move = chess.Move(wr, chess.square(f_wr, far_rank))
                if evade_move in board.legal_moves:
                    return [
                        Candidate(evade_move, f"{prefix}FF2", MethodState("P3", "FF1", "file"))
                    ]

    # FF3 Evade rook
    if chebyshev(wr, bk) == 1:
        evade_move = chess.Move(wr, chess.square(f_wr, far_rank))
        if evade_move in board.legal_moves:
            return [
                Candidate(evade_move, f"{prefix}FF3", MethodState("P3", "FF1", "file"))
            ]

    # FF4 Check
    if r_wk == r_bk and abs(f_wk - f_bk) == 2:
        chk_move = chess.Move(wr, chess.square(f_bk, r_wr))
        if chk_move in board.legal_moves:
            next_state = (
                MethodState("DONE", None, "file")
                if f_bk in (0, 7)
                else MethodState("P3", "FF3", "file")
            )
            return [Candidate(chk_move, f"{prefix}FF4", next_state)]

    # FF5 King approach
    f_target = f_wr + sign(f_wk - f_wr)
    r_target = r_bk + (1 if r_bk <= 3 else -1)
    if (f_wk, r_wk) != (f_target, r_target):
        next_f = f_wk + sign(f_target - f_wk)
        next_r = r_wk + sign(r_target - r_wk)
        # Keep our king on its side of the rook's file, outside the cage
        if sign(next_f - f_wr) == sign(f_wk - f_wr):
            k_move = chess.Move(wk, chess.square(next_f, next_r))
            if k_move in board.legal_moves:
                return [
                    Candidate(k_move, f"{prefix}FF5", MethodState("P3", "FF1", "file"))
                ]

    # FF6 Wait
    wait_rank = far_rank if r_wr != far_rank else (6 if far_rank == 7 else 1)
    wait_move = chess.Move(wr, chess.square(f_wr, wait_rank))
    if wait_move in board.legal_moves:
        return [
            Candidate(wait_move, f"{prefix}FF6", MethodState("P3", "FF1", "file"))
        ]

    return []


def phase_two_candidates(
    board: chess.Board, strict_unattacked: bool = False
) -> List[Candidate]:
    """Phase Two: choose Rank Play or File Play based on existing cages, then execute FR1 or FF1."""
    rd = rank_cage_depth(board, white_to_move=True, strict_unattacked=strict_unattacked)
    fd = file_cage_depth(board, white_to_move=True, strict_unattacked=strict_unattacked)

    if rd is not None and (fd is None or rd < fd):
        return phase_three_rank_candidates(board, start_rule="FR1", prefix="P2->")
    if fd is not None and (rd is None or fd < rd):
        return phase_three_file_candidates(board, start_rule="FF1", prefix="P2->")
    if rd is not None and fd is not None and rd == fd:
        return (
            phase_three_rank_candidates(board, start_rule="FR1", prefix="P2->")
            + phase_three_file_candidates(board, start_rule="FF1", prefix="P2->")
        )
    return []


def get_candidates(
    board: chess.Board,
    state: MethodState = MethodState(),
    strict_unattacked: bool = False,
) -> List[Candidate]:
    """Return candidate White moves for the current board and remembered MethodState."""
    if board.is_game_over() or state.phase == "DONE":
        return []

    if state.phase == "INIT":
        p0 = phase_zero_initial(board)
        if p0:
            return p0
        return phase_one_candidates(board, strict_unattacked=strict_unattacked)

    if state.phase == "P0":
        return phase_zero_continuation(board, state)

    if state.phase == "P1":
        return phase_one_candidates(board, strict_unattacked=strict_unattacked)

    if state.phase == "P2":
        return phase_two_candidates(board, strict_unattacked=strict_unattacked)

    if state.phase == "P3":
        if state.play_mode == "rank":
            return phase_three_rank_candidates(
                board, start_rule=state.continuation or "FR1"
            )
        if state.play_mode == "file":
            return phase_three_file_candidates(
                board, start_rule=state.continuation or "FF1"
            )
        raise ValueError(f"Unknown play_mode in Phase Three: {state.play_mode}")

    raise ValueError(f"Unknown phase: {state.phase}")


def choose_black_move(board: chess.Board, policy: str = "center") -> chess.Move:
    """Deterministic Black defender policy for rollout simulations."""
    legal = list(board.legal_moves)
    if not legal:
        raise ValueError("No legal moves for Black.")

    _, wr, _ = get_pieces(board)
    for m in legal:
        if m.to_square == wr:
            return m

    if policy == "first":
        return legal[0]

    def center_score(m: chess.Move) -> Tuple[float, int, str]:
        f = chess.square_file(m.to_square)
        r = chess.square_rank(m.to_square)
        dist_center = abs(f - 3.5) + abs(r - 3.5)
        b2 = board.copy(stack=False)
        b2.push(m)
        return (dist_center, -b2.legal_moves.count(), m.uci())

    if policy == "mobility":
        def mobility_score(m: chess.Move) -> Tuple[int, float, str]:
            f = chess.square_file(m.to_square)
            r = chess.square_rank(m.to_square)
            dist_center = abs(f - 3.5) + abs(r - 3.5)
            b2 = board.copy(stack=False)
            b2.push(m)
            return (-b2.legal_moves.count(), dist_center, m.uci())
        return min(legal, key=mobility_score)

    return min(legal, key=center_score)


def simulate_game(
    fen: str,
    max_white_moves: int = 100,
    black_policy: str = "center",
    strict_unattacked: bool = False,
    show_boards: bool = False,
    initial_state: MethodState = MethodState(),
) -> Tuple[chess.Board, MethodState, List[Tuple[int, str, str, str, Optional[str]]]]:
    """Simulate a game from a starting FEN using the KRK half-board method."""
    board = chess.Board(fen)
    if board.turn != chess.WHITE:
        raise ValueError("Starting FEN must have White to move.")

    state = initial_state
    history: List[Tuple[int, str, str, str, Optional[str]]] = []

    for move_no in range(1, max_white_moves + 1):
        if board.is_game_over():
            break

        candidates = get_candidates(
            board, state=state, strict_unattacked=strict_unattacked
        )
        if not candidates:
            break

        chosen = candidates[0]
        w_san = board.san(chosen.move)
        w_uci = chosen.move.uci()
        board.push(chosen.move)
        state = chosen.next_state

        b_san: Optional[str] = None
        if not board.is_game_over():
            b_move = choose_black_move(board, policy=black_policy)
            b_san = board.san(b_move)
            board.push(b_move)

        history.append((move_no, chosen.rule, w_san, w_uci, b_san))

        if show_boards:
            print(f"\nAfter {move_no}. {w_san} [{chosen.rule}] {b_san or ''}:")
            print(board)

        if board.is_game_over() or state.phase == "DONE":
            break

    return board, state, history


def run_examples(
    black_policy: str = "center",
    strict_unattacked: bool = False,
    show_boards: bool = False,
) -> None:
    """Run built-in test positions covering Q1, Q2, and full Phase 1->2->3 play."""
    examples = [
        ("Q1 Corner Mate (Rank)", "7k/R7/8/8/8/8/8/5K2 w - - 0 1" if False else "5K1k/R7/8/8/8/8/8/8 w - - 0 1"),
        ("Q2 Corner Mate (File)", "7k/8/7K/8/8/8/8/6R1 w - - 0 1"),
        ("General Position (Central BK)", "8/8/8/3k4/8/8/8/R3K3 w - - 0 1"),
        ("Rook Initially in Corner", "8/8/2k5/8/8/2K5/8/7R w - - 0 1"),
    ]

    for title, fen in examples:
        print(f"=== {title} ===")
        print(f"FEN: {fen}")
        board, final_state, history = simulate_game(
            fen=fen,
            black_policy=black_policy,
            strict_unattacked=strict_unattacked,
            show_boards=show_boards,
        )
        for move_no, rule, w_san, w_uci, b_san in history:
            b_str = f" {b_san}" if b_san else ""
            print(f"  {move_no:2d}. {w_san:<6} ({w_uci}) [{rule:<7}]{b_str}")
        print(
            f"Result: {board.result()} | Checkmate: {board.is_checkmate()} "
            f"| Final State: {final_state}\n"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="KRK half-board literal method runner and simulator."
    )
    parser.add_argument(
        "fen_pos",
        nargs="?",
        help="Optional positional FEN string (White to move).",
    )
    parser.add_argument(
        "--fen",
        dest="fen_opt",
        help="Starting FEN string (White to move).",
    )
    parser.add_argument(
        "--max-moves",
        type=int,
        default=100,
        help="Maximum White moves to simulate (default: 100).",
    )
    parser.add_argument(
        "--black-policy",
        choices=["center", "first", "mobility"],
        default="center",
        help="Black move selection policy during simulation (default: center).",
    )
    parser.add_argument(
        "--strict-unattacked",
        action="store_true",
        help="Require cage rook not to be adjacent to Black king even if defended.",
    )
    parser.add_argument(
        "--step",
        action="store_true",
        help="Only compute and print candidate White moves for the given FEN and state.",
    )
    parser.add_argument(
        "--phase",
        default="INIT",
        choices=["INIT", "P0", "P1", "P2", "P3", "DONE"],
        help="Initial MethodState phase when using --step or starting mid-method.",
    )
    parser.add_argument(
        "--continuation",
        default=None,
        help="Initial MethodState continuation (e.g., Q1_2, B1, FR1, FR3, FF1, FF3).",
    )
    parser.add_argument(
        "--play-mode",
        default=None,
        choices=["rank", "file"],
        help="Initial MethodState play_mode for Phase Three ('rank' or 'file').",
    )
    parser.add_argument(
        "--show-boards",
        action="store_true",
        help="Print ASCII board after each full move.",
    )
    parser.add_argument(
        "--examples",
        action="store_true",
        help="Run the built-in suite of example positions.",
    )

    args = parser.parse_args()
    fen = args.fen_opt or args.fen_pos

    if args.examples or not fen:
        run_examples(
            black_policy=args.black_policy,
            strict_unattacked=args.strict_unattacked,
            show_boards=args.show_boards,
        )
        return

    init_state = MethodState(
        phase=args.phase,
        continuation=args.continuation,
        play_mode=args.play_mode,
    )

    if args.step:
        board = chess.Board(fen)
        candidates = get_candidates(
            board, state=init_state, strict_unattacked=args.strict_unattacked
        )
        print(f"FEN: {fen}")
        print(f"State: {init_state}")
        if not candidates:
            print("No candidate moves returned.")
        else:
            for idx, cand in enumerate(candidates, 1):
                print(
                    f"  {idx}. {board.san(cand.move)} ({cand.move.uci()}) "
                    f"rule={cand.rule} -> next_state={cand.next_state}"
                )
        return

    board, final_state, history = simulate_game(
        fen=fen,
        max_white_moves=args.max_moves,
        black_policy=args.black_policy,
        strict_unattacked=args.strict_unattacked,
        show_boards=args.show_boards,
        initial_state=init_state,
    )
    print(f"Starting FEN: {fen}")
    for move_no, rule, w_san, w_uci, b_san in history:
        b_str = f" {b_san}" if b_san else ""
        print(f"  {move_no:2d}. {w_san:<6} ({w_uci}) [{rule:<7}]{b_str}")
    print(
        f"Result: {board.result()} | Checkmate: {board.is_checkmate()} "
        f"| Final State: {final_state}"
    )


if __name__ == "__main__":
    main()