"""Literal implementation of the KQK cage-knight endgame method.

Implements the definitions and phased playing instructions from instructions.md
using python-chess only for legal move generation and terminal position checks.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import List, Optional, Tuple
import chess


CORNERS: Tuple[chess.Square, ...] = (chess.A1, chess.H1, chess.A8, chess.H8)

# Table from "Edges and finishing squares":
# Maps (corner, cage_lock_square) -> (support_mating_square, mating_square, confined_black_squares)
FINAL_CAGE_TABLE = {
    (chess.A8, chess.D7): (chess.B6, chess.B7, frozenset({chess.A8, chess.B8})),
    (chess.A8, chess.B5): (chess.C7, chess.B7, frozenset({chess.A8, chess.A7})),
    (chess.H8, chess.E7): (chess.G6, chess.G7, frozenset({chess.H8, chess.G8})),
    (chess.H8, chess.G5): (chess.F7, chess.G7, frozenset({chess.H8, chess.H7})),
    (chess.A1, chess.D2): (chess.B3, chess.B2, frozenset({chess.A1, chess.B1})),
    (chess.A1, chess.B4): (chess.C2, chess.B2, frozenset({chess.A1, chess.A2})),
    (chess.H1, chess.E2): (chess.G3, chess.G2, frozenset({chess.H1, chess.G1})),
    (chess.H1, chess.G4): (chess.F2, chess.G2, frozenset({chess.H1, chess.H2})),
}


@dataclass(frozen=True)
class MethodState:
    """Remembered continuation/transition state between White turns.

    mode values:
      - 'START': initial turn of the method; start with phase zero (Z1).
      - 'PROCEED_P1': check phase one entry condition (and skip forward if false).
      - 'PROCEED_P2': check phase two entry condition (and skip forward if false).
      - 'PROCEED_P3': check phase three entry condition (and skip forward if false).
      - 'PROCEED_P4': check phase four entry condition.
      - 'AFTER_C2': after Black's reply to C2, proceed to phase two if there is
                    a cage; otherwise continue with C1.
      - 'CONT_C1': continue at rule C1 (phase one) without rechecking phase entry.
      - 'CONT_K1': continue at rule K1 (phase two) without rechecking phase entry.
      - 'CONT_F1': continue at rule F1 (phase three) without rechecking phase entry.
      - 'CONT_M1': continue at rule M1 (phase four) without rechecking phase entry.
      - 'TERMINAL': game ended in checkmate (after Z1 or M2).
    """

    mode: str = "START"


@dataclass(frozen=True)
class SelectionResult:
    """Result of applying the method on a White-to-move position."""

    phase: int
    rule: str
    candidates: List[chess.Move]
    post_white_mode: str


def king_distance(sq1: chess.Square, sq2: chess.Square) -> int:
    """King distance (Chebyshev distance): larger of file diff and rank diff."""
    return max(
        abs(chess.square_file(sq1) - chess.square_file(sq2)),
        abs(chess.square_rank(sq1) - chess.square_rank(sq2)),
    )


def is_queen_knight_distance(queen_sq: chess.Square, bk_sq: chess.Square) -> bool:
    """Queen knight distance: 2 along rank and 1 along file, or 2 along file and 1 along rank."""
    df = abs(chess.square_file(queen_sq) - chess.square_file(bk_sq))
    dr = abs(chess.square_rank(queen_sq) - chess.square_rank(bk_sq))
    return (df == 1 and dr == 2) or (df == 2 and dr == 1)


def in_rectangle(
    sq: chess.Square, corner1: chess.Square, corner2: chess.Square
) -> bool:
    """Return True if sq lies in the rectangular block with opposite corners corner1 and corner2."""
    f, r = chess.square_file(sq), chess.square_rank(sq)
    f1, r1 = chess.square_file(corner1), chess.square_rank(corner1)
    f2, r2 = chess.square_file(corner2), chess.square_rank(corner2)
    return min(f1, f2) <= f <= max(f1, f2) and min(r1, r2) <= r <= max(r1, r2)


def rectangle_size(corner1: chess.Square, corner2: chess.Square) -> int:
    """Return the number of squares in the rectangular block with opposite corners corner1 and corner2."""
    width = abs(chess.square_file(corner1) - chess.square_file(corner2)) + 1
    height = abs(chess.square_rank(corner1) - chess.square_rank(corner2)) + 1
    return width * height


def get_cage(
    wk_sq: chess.Square, wq_sq: chess.Square, bk_sq: chess.Square
) -> Optional[Tuple[chess.Square, int]]:
    """Return (corner, cage_size) if a cage exists, or None.

    A rectangular block with opposite corners wq_sq and a board corner is a cage when:
    - Black's king occupies a square of the block not on the queen's rank or file, and
    - Our king is outside the whole block.
    """
    qf, qr = chess.square_file(wq_sq), chess.square_rank(wq_sq)
    bf, br = chess.square_file(bk_sq), chess.square_rank(bk_sq)
    if bf == qf or br == qr:
        return None
    for corner in CORNERS:
        if in_rectangle(bk_sq, wq_sq, corner) and not in_rectangle(wk_sq, wq_sq, corner):
            return (corner, rectangle_size(wq_sq, corner))
    return None


def has_cage(wk_sq: chess.Square, wq_sq: chess.Square, bk_sq: chess.Square) -> bool:
    """Return True if any cage is present."""
    return get_cage(wk_sq, wq_sq, bk_sq) is not None


def has_valid_cage(
    wk_sq: chess.Square, wq_sq: chess.Square, bk_sq: chess.Square
) -> bool:
    """Valid cage: a cage with a cage size greater than six."""
    cage = get_cage(wk_sq, wq_sq, bk_sq)
    return cage is not None and cage[1] > 6


def has_final_cage(
    wk_sq: chess.Square, wq_sq: chess.Square, bk_sq: chess.Square
) -> bool:
    """Final cage: a valid cage confining Black to a corner and the edge square next to it."""
    cage = get_cage(wk_sq, wq_sq, bk_sq)
    if cage is None or cage[1] <= 6:
        return False
    corner = cage[0]
    entry = FINAL_CAGE_TABLE.get((corner, wq_sq))
    if entry is None:
        return False
    _, _, confined_squares = entry
    return bk_sq in confined_squares


def get_empty_edge_lines(
    wk_sq: chess.Square, bk_sq: chess.Square
) -> List[Tuple[str, int]]:
    """Empty edge line: a board-edge rank or file occupied by neither king (including corners)."""
    kf, kr = chess.square_file(wk_sq), chess.square_rank(wk_sq)
    bf, br = chess.square_file(bk_sq), chess.square_rank(bk_sq)
    lines: List[Tuple[str, int]] = []
    for f in (0, 7):
        if kf != f and bf != f:
            lines.append(("file", f))
    for r in (0, 7):
        if kr != r and br != r:
            lines.append(("rank", r))
    return lines


def is_on_edge_lines(sq: chess.Square, lines: List[Tuple[str, int]]) -> bool:
    """Return True if sq lies on any of the given edge lines."""
    f, r = chess.square_file(sq), chess.square_rank(sq)
    for kind, index in lines:
        if kind == "file" and f == index:
            return True
        if kind == "rank" and r == index:
            return True
    return False


def is_guarded_or_unattacked(
    to_sq: chess.Square, wk_sq: chess.Square, bk_sq: chess.Square
) -> bool:
    """Return True if to_sq is guarded by our king or not attacked by the black king."""
    return king_distance(wk_sq, to_sq) == 1 or king_distance(bk_sq, to_sq) > 1


def without_crossing_black_rank_or_file(
    from_sq: chess.Square, to_sq: chess.Square, bk_sq: chess.Square
) -> bool:
    """Return True if moving from from_sq to to_sq does not cross or land on Black's rank or file."""
    qf, qr = chess.square_file(from_sq), chess.square_rank(from_sq)
    tf, tr = chess.square_file(to_sq), chess.square_rank(to_sq)
    bf, br = chess.square_file(bk_sq), chess.square_rank(bk_sq)
    return (tf - bf) * (qf - bf) > 0 and (tr - br) * (qr - br) > 0


def extract_pieces(
    board: chess.Board,
) -> Tuple[chess.Square, chess.Square, chess.Square]:
    """Return (wk_sq, wq_sq, bk_sq) from a KQK board."""
    wk_sq = board.king(chess.WHITE)
    bk_sq = board.king(chess.BLACK)
    queens = list(board.pieces(chess.QUEEN, chess.WHITE))
    if wk_sq is None or bk_sq is None or len(queens) != 1:
        raise ValueError("Board must contain White king, one White queen, and Black king.")
    return wk_sq, queens[0], bk_sq


def resolve_phase_from_proceed(
    wk_sq: chess.Square, wq_sq: chess.Square, bk_sq: chess.Square, start_phase: int
) -> int:
    """Check phase entry conditions starting at start_phase, skipping phases whose entry condition is false."""
    if start_phase <= 1:
        if not has_valid_cage(wk_sq, wq_sq, bk_sq):
            return 1
    if start_phase <= 2:
        if not has_final_cage(wk_sq, wq_sq, bk_sq) and not is_queen_knight_distance(
            wq_sq, bk_sq
        ):
            return 2
    if start_phase <= 3:
        if not has_final_cage(wk_sq, wq_sq, bk_sq):
            return 3
    if has_final_cage(wk_sq, wq_sq, bk_sq):
        return 4
    raise RuntimeError("No phase entry condition held.")


def resolve_active_phase_and_rule(
    wk_sq: chess.Square,
    wq_sq: chess.Square,
    bk_sq: chess.Square,
    state: MethodState,
) -> Tuple[int, str]:
    """Determine (phase_number, starting_rule_name) on White's turn from the remembered MethodState."""
    mode = state.mode
    if mode == "START":
        return (0, "Z1")
    if mode == "CONT_C1":
        return (1, "C1")
    if mode == "CONT_K1":
        return (2, "K1")
    if mode == "CONT_F1":
        return (3, "F1")
    if mode == "CONT_M1":
        return (4, "M1")
    if mode == "AFTER_C2":
        if has_cage(wk_sq, wq_sq, bk_sq):
            phase = resolve_phase_from_proceed(wk_sq, wq_sq, bk_sq, 2)
        else:
            phase = 1
    elif mode == "PROCEED_P1":
        phase = resolve_phase_from_proceed(wk_sq, wq_sq, bk_sq, 1)
    elif mode == "PROCEED_P2":
        phase = resolve_phase_from_proceed(wk_sq, wq_sq, bk_sq, 2)
    elif mode == "PROCEED_P3":
        phase = resolve_phase_from_proceed(wk_sq, wq_sq, bk_sq, 3)
    elif mode == "PROCEED_P4":
        phase = resolve_phase_from_proceed(wk_sq, wq_sq, bk_sq, 4)
    else:
        raise ValueError(f"Unknown or terminal MethodState mode: {mode}")

    first_rule = {1: "C1", 2: "K1", 3: "F1", 4: "M1"}[phase]
    return (phase, first_rule)


def select_candidates(
    board: chess.Board, state: Optional[MethodState] = None
) -> SelectionResult:
    """Return every candidate move allowed by the first applicable rule, plus rule label and transition mode."""
    if state is None:
        state = MethodState("START")

    wk_sq, wq_sq, bk_sq = extract_pieces(board)
    qf, qr = chess.square_file(wq_sq), chess.square_rank(wq_sq)
    bf, br = chess.square_file(bk_sq), chess.square_rank(bk_sq)
    kf, kr = chess.square_file(wk_sq), chess.square_rank(wk_sq)

    phase, _ = resolve_active_phase_and_rule(wk_sq, wq_sq, bk_sq, state)

    # Phase zero: quick check
    if phase == 0:
        # Z1 Corner opposition:
        # If Black is in a corner and our king stands on a bordering edge with one square
        # between the kings, play the mate in one. Otherwise proceed to phase one.
        if bk_sq in CORNERS and (
            (kf == bf and abs(kr - br) == 2) or (kr == br and abs(kf - bf) == 2)
        ):
            mates: List[chess.Move] = []
            for move in board.legal_moves:
                board.push(move)
                if board.is_checkmate():
                    mates.append(move)
                board.pop()
            if mates:
                return SelectionResult(0, "Z1", mates, "TERMINAL")
        phase = resolve_phase_from_proceed(wk_sq, wq_sq, bk_sq, 1)

    # Phase one: build a valid cage
    if phase == 1:
        # C1 Build a valid cage.
        c1_moves: List[chess.Move] = []
        for move in board.legal_moves:
            if move.from_square != wq_sq:
                continue
            to_sq = move.to_square
            if is_guarded_or_unattacked(to_sq, wk_sq, bk_sq) and has_valid_cage(
                wk_sq, to_sq, bk_sq
            ):
                c1_moves.append(move)
        if c1_moves:
            return SelectionResult(1, "C1", c1_moves, "PROCEED_P2")

        # C2 Reach an empty edge line.
        empty_lines = get_empty_edge_lines(wk_sq, bk_sq)
        if wq_sq not in CORNERS and not is_on_edge_lines(wq_sq, empty_lines):
            c2_moves: List[chess.Move] = []
            for move in board.legal_moves:
                if move.from_square != wq_sq:
                    continue
                to_sq = move.to_square
                if is_on_edge_lines(to_sq, empty_lines) and king_distance(bk_sq, to_sq) > 1:
                    c2_moves.append(move)
            if c2_moves:
                return SelectionResult(1, "C2", c2_moves, "AFTER_C2")

        # C3 Reach a corner.
        c3_moves: List[chess.Move] = []
        for move in board.legal_moves:
            if move.from_square != wq_sq:
                continue
            to_sq = move.to_square
            if to_sq in CORNERS and king_distance(bk_sq, to_sq) > 1:
                c3_moves.append(move)
        if c3_moves:
            return SelectionResult(1, "C3", c3_moves, "CONT_C1")

        raise RuntimeError(f"No rule applicable in Phase 1 for FEN: {board.fen()}")

    # Phase two: bring the queen to knight distance
    if phase == 2:
        # K1 Bring the queen to knight distance.
        k1_moves: List[chess.Move] = []
        for move in board.legal_moves:
            if move.from_square != wq_sq:
                continue
            to_sq = move.to_square
            if (
                without_crossing_black_rank_or_file(wq_sq, to_sq, bk_sq)
                and is_queen_knight_distance(to_sq, bk_sq)
                and has_valid_cage(wk_sq, to_sq, bk_sq)
            ):
                k1_moves.append(move)
        if k1_moves:
            return SelectionResult(2, "K1", k1_moves, "PROCEED_P3")

        # K2 Move a wall next to Black.
        if abs(qf - bf) != 1 and abs(qr - br) != 1:
            k2_moves: List[chess.Move] = []
            for move in board.legal_moves:
                if move.from_square != wq_sq:
                    continue
                to_sq = move.to_square
                tf, tr = chess.square_file(to_sq), chess.square_rank(to_sq)
                if (
                    without_crossing_black_rank_or_file(wq_sq, to_sq, bk_sq)
                    and is_guarded_or_unattacked(to_sq, wk_sq, bk_sq)
                    and has_valid_cage(wk_sq, to_sq, bk_sq)
                    and (abs(tf - bf) == 1 or abs(tr - br) == 1)
                ):
                    k2_moves.append(move)
            if k2_moves:
                return SelectionResult(2, "K2", k2_moves, "AFTER_K2")

        # K3 Create the final cage.
        k3_moves: List[chess.Move] = []
        for move in board.legal_moves:
            if move.from_square != wq_sq:
                continue
            to_sq = move.to_square
            if has_final_cage(wk_sq, to_sq, bk_sq):
                k3_moves.append(move)
        if k3_moves:
            return SelectionResult(2, "K3", k3_moves, "PROCEED_P4")

        raise RuntimeError(f"No rule applicable in Phase 2 for FEN: {board.fen()}")

    # Phase three: reach the final cage
    if phase == 3:
        # F1 Corner finish.
        if bk_sq in CORNERS:
            edge_Steps = [
                (qf, -1, 0),
                (7 - qf, 1, 0),
                (qr, 0, -1),
                (7 - qr, 0, 1),
            ]
            min_edge_dist = min(d for d, _, _ in edge_Steps)
            f1_moves: List[chess.Move] = []
            for d, df, dr in edge_Steps:
                if d == min_edge_dist and 0 <= qf + df <= 7 and 0 <= qr + dr <= 7:
                    candidate = chess.Move(wq_sq, chess.square(qf + df, qr + dr))
                    if candidate in board.legal_moves:
                        f1_moves.append(candidate)
            if f1_moves:
                return SelectionResult(3, "F1", f1_moves, "PROCEED_P4")

        # F2 Invert.
        if (qf in (0, 7) or qr in (0, 7)) and is_queen_knight_distance(wq_sq, bk_sq):
            f2_moves: List[chess.Move] = []
            for move in board.legal_moves:
                if move.from_square != wq_sq:
                    continue
                to_sq = move.to_square
                tf, tr = chess.square_file(to_sq), chess.square_rank(to_sq)
                orthogonally_inward = (
                    (qf == 0 and tr == qr and tf > 0)
                    or (qf == 7 and tr == qr and tf < 7)
                    or (qr == 0 and tf == qf and tr > 0)
                    or (qr == 7 and tf == qf and tr < 7)
                )
                if orthogonally_inward and is_queen_knight_distance(to_sq, bk_sq):
                    f2_moves.append(move)
            if f2_moves:
                return SelectionResult(3, "F2", f2_moves, "CONT_F1")

        # F3 Follow.
        f3_moves: List[chess.Move] = []
        for move in board.legal_moves:
            if move.from_square != wq_sq:
                continue
            to_sq = move.to_square
            if (
                without_crossing_black_rank_or_file(wq_sq, to_sq, bk_sq)
                and is_queen_knight_distance(to_sq, bk_sq)
                and has_valid_cage(wk_sq, to_sq, bk_sq)
            ):
                f3_moves.append(move)
        if f3_moves:
            return SelectionResult(3, "F3", f3_moves, "AFTER_F3")

        # F4 King march.
        cage = get_cage(wk_sq, wq_sq, bk_sq)
        if cage is not None:
            corner = cage[0]
            f4_moves: List[chess.Move] = []
            for move in board.legal_moves:
                if move.from_square != wk_sq:
                    continue
                if not in_rectangle(move.to_square, wq_sq, corner):
                    f4_moves.append(move)
            if f4_moves:
                return SelectionResult(3, "F4", f4_moves, "CONT_F1")

        raise RuntimeError(f"No rule applicable in Phase 3 for FEN: {board.fen()}")

    # Phase four: mate
    if phase == 4:
        cage = get_cage(wk_sq, wq_sq, bk_sq)
        if cage is None:
            raise RuntimeError(f"Expected final cage in Phase 4 for FEN: {board.fen()}")
        corner = cage[0]
        support_sq, mating_sq, _ = FINAL_CAGE_TABLE[(corner, wq_sq)]

        # M1 Reach the support mating square.
        if wk_sq != support_sq:
            best_dist = 99
            m1_moves: List[chess.Move] = []
            for move in board.legal_moves:
                if move.from_square != wk_sq:
                    continue
                to_sq = move.to_square
                if not in_rectangle(to_sq, wq_sq, corner):
                    d = king_distance(to_sq, support_sq)
                    if d < best_dist:
                        best_dist = d
                        m1_moves = [move]
                    elif d == best_dist:
                        m1_moves.append(move)
            if m1_moves:
                return SelectionResult(4, "M1", m1_moves, "CONT_M1")

        # M2 Mate.
        mate_move = chess.Move(wq_sq, mating_sq)
        if mate_move in board.legal_moves:
            return SelectionResult(4, "M2", [mate_move], "TERMINAL")

        raise RuntimeError(f"No rule applicable in Phase 4 for FEN: {board.fen()}")

    raise RuntimeError(f"Invalid phase: {phase}")


def next_state_after_white_move(
    board_after_white: chess.Board, post_white_mode: str
) -> MethodState:
    """Resolve the state transition after White's move is played (before Black's reply)."""
    if post_white_mode in ("AFTER_K2", "AFTER_F3"):
        wk_sq, wq_sq, bk_sq = extract_pieces(board_after_white)
        if has_final_cage(wk_sq, wq_sq, bk_sq):
            return MethodState("PROCEED_P4")
        return MethodState("CONT_K1" if post_white_mode == "AFTER_K2" else "CONT_F1")
    return MethodState(post_white_mode)


def play_game(
    fen: str, white_choice_index: int = 0, black_choice_index: int = 0
) -> List[Tuple[int, str, str, List[str], Optional[str]]]:
    """Play a game from FEN using the method and return a move-by-move log.

    Returns a list of tuples:
      (move_number, rule_label, chosen_white_san, all_candidate_sans, black_reply_san)
    """
    board = chess.Board(fen)
    state = MethodState("START")
    history: List[Tuple[int, str, str, List[str], Optional[str]]] = []
    move_no = 1

    while not board.is_game_over() and move_no <= 60:
        result = select_candidates(board, state)
        cand_sans = [board.san(m) for m in result.candidates]
        chosen_move = result.candidates[white_choice_index % len(result.candidates)]
        chosen_san = board.san(chosen_move)

        board.push(chosen_move)
        state = next_state_after_white_move(board, result.post_white_mode)

        if board.is_game_over():
            history.append((move_no, result.rule, chosen_san, cand_sans, None))
            break

        black_moves = list(board.legal_moves)
        black_move = black_moves[black_choice_index % len(black_moves)]
        black_san = board.san(black_move)
        board.push(black_move)

        history.append((move_no, result.rule, chosen_san, cand_sans, black_san))
        move_no += 1

    return history


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the KQK cage-knight method from a FEN position."
    )
    parser.add_argument(
        "--fen",
        type=str,
        default="8/8/8/4k3/8/8/1Q6/4K3 w - - 0 1",
        help="Starting KQK FEN with White to move.",
    )
    args = parser.parse_args()

    board = chess.Board(args.fen)
    print(f"Starting FEN: {args.fen}")
    history = play_game(args.fen)
    for move_no, rule, w_san, cand_sans, b_san in history:
        cands_str = ", ".join(cand_sans)
        if b_san is not None:
            print(f"{move_no:2d}. [{rule}] {w_san:<6} (candidates: {cands_str})  ... {b_san}")
        else:
            print(f"{move_no:2d}. [{rule}] {w_san:<6} (candidates: {cands_str})")


if __name__ == "__main__":
    main()
