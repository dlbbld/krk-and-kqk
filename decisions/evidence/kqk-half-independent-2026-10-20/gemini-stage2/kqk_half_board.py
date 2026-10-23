from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
from typing import Dict, List, Optional, Sequence, Tuple
import chess


CORNERS: Tuple[chess.Square, ...] = (chess.A8, chess.H8, chess.A1, chess.H1)

# Corner finish table from instructions.md:
# (cage_lock_square, support_mating_square, mating_square)
CORNER_TABLE: Dict[chess.Square, Tuple[Tuple[chess.Square, chess.Square, chess.Square], ...]] = {
    chess.A8: (
        (chess.D7, chess.B6, chess.B7),
        (chess.B5, chess.C7, chess.B7),
    ),
    chess.H8: (
        (chess.E7, chess.G6, chess.G7),
        (chess.G5, chess.F7, chess.G7),
    ),
    chess.A1: (
        (chess.D2, chess.B3, chess.B2),
        (chess.B4, chess.C2, chess.B2),
    ),
    chess.H1: (
        (chess.E2, chess.G3, chess.G2),
        (chess.G4, chess.F2, chess.G2),
    ),
}


def sign(x: int) -> int:
    if x > 0:
        return 1
    if x < 0:
        return -1
    return 0


def king_distance(s1: chess.Square, s2: chess.Square) -> int:
    return max(
        abs(chess.square_file(s1) - chess.square_file(s2)),
        abs(chess.square_rank(s1) - chess.square_rank(s2)),
    )


def is_knight_distance(s1: chess.Square, s2: chess.Square) -> bool:
    df = abs(chess.square_file(s1) - chess.square_file(s2))
    dr = abs(chess.square_rank(s1) - chess.square_rank(s2))
    return (df == 1 and dr == 2) or (df == 2 and dr == 1)


def is_opposition(
    wk: chess.Square, bk: chess.Square, direction: Optional[str] = None
) -> bool:
    same_file_opp = (
        chess.square_file(wk) == chess.square_file(bk)
        and abs(chess.square_rank(wk) - chess.square_rank(bk)) == 2
    )
    same_rank_opp = (
        chess.square_rank(wk) == chess.square_rank(bk)
        and abs(chess.square_file(wk) - chess.square_file(bk)) == 2
    )
    if direction == "rank":
        return same_file_opp
    if direction == "file":
        return same_rank_opp
    return same_file_opp or same_rank_opp


def rank_cage_depth(
    wk: chess.Square, wq: chess.Square, bk: chess.Square
) -> Optional[int]:
    r_wk = chess.square_rank(wk)
    r_wq = chess.square_rank(wq)
    r_bk = chess.square_rank(bk)
    if (r_bk - r_wq) * (r_wk - r_wq) < 0:
        return (7 - r_wq) if r_bk > r_wq else r_wq
    return None


def file_cage_depth(
    wk: chess.Square, wq: chess.Square, bk: chess.Square
) -> Optional[int]:
    f_wk = chess.square_file(wk)
    f_wq = chess.square_file(wq)
    f_bk = chess.square_file(bk)
    if (f_bk - f_wq) * (f_wk - f_wq) < 0:
        return (7 - f_wq) if f_bk > f_wq else f_wq
    return None


def has_cage(wk: chess.Square, wq: chess.Square, bk: chess.Square) -> bool:
    return (
        rank_cage_depth(wk, wq, bk) is not None
        or file_cage_depth(wk, wq, bk) is not None
    )


def is_empty_edge_rank(r: int, wk: chess.Square, bk: chess.Square) -> bool:
    return r in (0, 7) and chess.square_rank(wk) != r and chess.square_rank(bk) != r


def is_empty_edge_file(f: int, wk: chess.Square, bk: chess.Square) -> bool:
    return f in (0, 7) and chess.square_file(wk) != f and chess.square_file(bk) != f


def is_on_empty_edge_line(
    sq: chess.Square, wk: chess.Square, bk: chess.Square
) -> bool:
    return is_empty_edge_rank(chess.square_rank(sq), wk, bk) or is_empty_edge_file(
        chess.square_file(sq), wk, bk
    )


def is_outside_corner_rectangle(
    sq: chess.Square, wq: chess.Square, corner: chess.Square
) -> bool:
    f_sq, r_sq = chess.square_file(sq), chess.square_rank(sq)
    f_wq, r_wq = chess.square_file(wq), chess.square_rank(wq)
    f_c, r_c = chess.square_file(corner), chess.square_rank(corner)
    in_f = min(f_wq, f_c) <= f_sq <= max(f_wq, f_c)
    in_r = min(r_wq, r_c) <= r_sq <= max(r_wq, r_c)
    return not (in_f and in_r)


def get_pieces(board: chess.Board) -> Tuple[chess.Square, chess.Square, chess.Square]:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wq_squares = list(board.pieces(chess.QUEEN, chess.WHITE))
    if wk is None or bk is None or len(wq_squares) != 1:
        raise ValueError("Position must have exactly White K, White Q, and Black K.")
    return wk, wq_squares[0], bk


@dataclass(frozen=True)
class MethodState:
    """Remembered state required by the KQK half-board instructions."""

    # Next instruction/phase point to resume from on White's turn:
    # "START", "PHASE_2", "B2_AFTER", or a specific rule name ("Z4", "Z5", "Z6", "B1", "FR1", "FR6", "FF1", "FF6")
    continuation: str = "START"
    # Chosen play direction in Phase 2/3: "rank" or "file"
    direction: Optional[str] = None
    # Remembered corner where Black started Phase 0
    corner: Optional[chess.Square] = None
    # Active cage lock square in Phase 0 (when queen is on it)
    cage_lock_square: Optional[chess.Square] = None
    # Cage lock square where Z2 was blocked (used by Z4)
    blocked_lock_square: Optional[chess.Square] = None


@dataclass(frozen=True)
class Candidate:
    move: chess.Move
    rule: str
    trace: Tuple[str, ...]
    next_state: MethodState


def _phase_zero_rules(
    board: chess.Board,
    state: MethodState,
    start_rule: str,
    prefix_trace: Tuple[str, ...],
) -> List[Candidate]:
    wk, wq, bk = get_pieces(board)
    corner = state.corner
    if corner is None:
        raise ValueError("Phase zero requires a remembered corner.")

    order = ("Z1", "Z2", "Z3", "Z4", "Z5", "Z6")
    start_idx = order.index(start_rule)

    for rule in order[start_idx:]:
        if rule == "Z1":
            if is_opposition(wk, bk, direction=None):
                mates: List[Candidate] = []
                for m in board.legal_moves:
                    board.push(m)
                    is_mate = board.is_checkmate()
                    board.pop()
                    if is_mate:
                        mates.append(
                            Candidate(
                                move=m,
                                rule="Z1",
                                trace=prefix_trace + ("Z1",),
                                next_state=replace(state, continuation="DONE"),
                            )
                        )
                if mates:
                    return mates

        elif rule == "Z2":
            # Identify the cage lock square one square along Q's rank or file away from the corner
            f_wq, r_wq = chess.square_file(wq), chess.square_rank(wq)
            f_c, r_c = chess.square_file(corner), chess.square_rank(corner)
            step_f = sign(f_wq - f_c)
            step_r = sign(r_wq - r_c)
            for lock_sq, _support_sq, _mate_sq in CORNER_TABLE[corner]:
                df = chess.square_file(lock_sq) - f_wq
                dr = chess.square_rank(lock_sq) - r_wq
                if (df == step_f and dr == 0) or (df == 0 and dr == step_r):
                    # Found the target cage lock square for Z2
                    if wk != lock_sq and bk != lock_sq:
                        move = chess.Move(wq, lock_sq)
                        if move in board.legal_moves:
                            return [
                                Candidate(
                                    move=move,
                                    rule="Z2",
                                    trace=prefix_trace + ("Z2",),
                                    next_state=replace(
                                        state,
                                        continuation="Z5",
                                        cage_lock_square=lock_sq,
                                    ),
                                )
                            ]

        elif rule == "Z3":
            # Our king occupies Z2's destination. Move the queen one square perpendicularly away from the nearer board edge.
            f_wq, r_wq = chess.square_file(wq), chess.square_rank(wq)
            f_c, r_c = chess.square_file(corner), chess.square_rank(corner)
            step_f = sign(f_wq - f_c)
            step_r = sign(r_wq - r_c)
            blocked_lock: Optional[chess.Square] = None
            for lock_sq, _support_sq, _mate_sq in CORNER_TABLE[corner]:
                df = chess.square_file(lock_sq) - f_wq
                dr = chess.square_rank(lock_sq) - r_wq
                if (df == step_f and dr == 0) or (df == 0 and dr == step_r):
                    if wk == lock_sq:
                        blocked_lock = lock_sq
                        break
            if blocked_lock is not None:
                dist_f_edge = min(f_wq, 7 - f_wq)
                dist_r_edge = min(r_wq, 7 - r_wq)
                if dist_r_edge < dist_f_edge:
                    # Nearer board edge is rank edge; move perpendicularly along file away from it
                    target = chess.square(f_wq, r_wq + step_r)
                else:
                    # Nearer board edge is file edge; move perpendicularly along rank away from it
                    target = chess.square(f_wq + step_f, r_wq)
                move = chess.Move(wq, target)
                if move in board.legal_moves:
                    return [
                        Candidate(
                            move=move,
                            rule="Z3",
                            trace=prefix_trace + ("Z3",),
                            next_state=replace(
                                state,
                                continuation="Z4",
                                blocked_lock_square=blocked_lock,
                            ),
                        )
                    ]

        elif rule == "Z4":
            # Move the queen diagonally to the other cage lock square
            if state.blocked_lock_square is None:
                raise ValueError("Z4 requires remembering which cage lock square was blocked in Z2.")
            other_lock: Optional[chess.Square] = None
            for lock_sq, _support_sq, _mate_sq in CORNER_TABLE[corner]:
                if lock_sq != state.blocked_lock_square:
                    other_lock = lock_sq
                    break
            if other_lock is not None:
                df = abs(chess.square_file(other_lock) - chess.square_file(wq))
                dr = abs(chess.square_rank(other_lock) - chess.square_rank(wq))
                move = chess.Move(wq, other_lock)
                if df == dr and move in board.legal_moves:
                    return [
                        Candidate(
                            move=move,
                            rule="Z4",
                            trace=prefix_trace + ("Z4",),
                            next_state=replace(
                                state,
                                continuation="Z5",
                                cage_lock_square=other_lock,
                            ),
                        )
                    ]

        elif rule == "Z5":
            # Determine active row from cage_lock_square (where queen stays)
            lock_sq = state.cage_lock_square or wq
            support_sq: Optional[chess.Square] = None
            for l_sq, s_sq, _m_sq in CORNER_TABLE[corner]:
                if l_sq == lock_sq:
                    support_sq = s_sq
                    break
            if support_sq is None:
                raise ValueError(f"Queen on {chess.square_name(wq)} is not on a cage lock square for {chess.square_name(corner)}.")

            if wk == support_sq:
                # "If our king is already on the support mating square when entering this rule, continue with Z6 without making a move."
                return _phase_zero_rules(
                    board,
                    replace(state, cage_lock_square=lock_sq),
                    "Z6",
                    prefix_trace + ("Z5",),
                )

            king_moves: List[ Tuple[int, chess.Move] ] = []
            for m in board.legal_moves:
                if m.from_square == wk and is_outside_corner_rectangle(
                    m.to_square, wq, corner
                ):
                    king_moves.append((king_distance(m.to_square, support_sq), m))
            if king_moves:
                min_dist = min(d for d, _ in king_moves)
                best_moves = [m for d, m in king_moves if d == min_dist]
                return [
                    Candidate(
                        move=m,
                        rule="Z5",
                        trace=prefix_trace + ("Z5",),
                        next_state=replace(
                            state,
                            continuation="Z6" if m.to_square == support_sq else "Z5",
                            cage_lock_square=lock_sq,
                        ),
                    )
                    for m in best_moves
                ]

        elif rule == "Z6":
            lock_sq = state.cage_lock_square or wq
            mate_sq: Optional[chess.Square] = None
            for l_sq, _s_sq, m_sq in CORNER_TABLE[corner]:
                if l_sq == lock_sq:
                    mate_sq = m_sq
                    break
            if mate_sq is None:
                mate_sq = CORNER_TABLE[corner][0][2]
            move = chess.Move(wq, mate_sq)
            if move in board.legal_moves:
                return [
                    Candidate(
                        move=move,
                        rule="Z6",
                        trace=prefix_trace + ("Z6",),
                        next_state=replace(state, continuation="DONE"),
                    )
                ]

    raise RuntimeError(f"No Phase zero rule supplied a candidate from {start_rule} in {board.fen()}")


def _phase_one_rules(
    board: chess.Board,
    state: MethodState,
    start_rule: str,
    prefix_trace: Tuple[str, ...],
) -> List[Candidate]:
    wk, wq, bk = get_pieces(board)
    order = ("B1", "B2", "B3", "B4")
    start_idx = order.index(start_rule)

    for rule in order[start_idx:]:
        if rule == "B1":
            # "If the queen can make a cage by moving to a square that the black king does not attack or that our king guards, consider these moves."
            excluded_corners: List[chess.Square] = [
                c for c in CORNERS if king_distance(bk, c) in (0, 1)
            ]
            rank_moves: List[Tuple[int, chess.Move]] = []
            file_moves: List[Tuple[int, chess.Move]] = []

            for m in board.legal_moves:
                if m.from_square != wq:
                    continue
                dest = m.to_square
                # Safe if Black king does not attack dest or our king guards dest
                if not (king_distance(dest, bk) > 1 or king_distance(dest, wk) == 1):
                    continue
                # Corner knight-distance exclusions
                if any(is_knight_distance(dest, c) for c in excluded_corners):
                    continue

                r_depth = rank_cage_depth(wk, dest, bk)
                f_depth = file_cage_depth(wk, dest, bk)
                if r_depth is not None:
                    rank_moves.append((r_depth, m))
                if f_depth is not None:
                    file_moves.append((f_depth, m))

            chosen_moves: List[chess.Move] = []
            if rank_moves and not file_moves:
                min_r = min(d for d, _ in rank_moves)
                chosen_moves = [m for d, m in rank_moves if d == min_r]
            elif file_moves and not rank_moves:
                min_f = min(d for d, _ in file_moves)
                chosen_moves = [m for d, m in file_moves if d == min_f]
            elif rank_moves and file_moves:
                min_r = min(d for d, _ in rank_moves)
                min_f = min(d for d, _ in file_moves)
                best_r = [m for d, m in rank_moves if d == min_r]
                best_f = [m for d, m in file_moves if d == min_f]
                seen = set()
                for m in best_r + best_f:
                    if m not in seen:
                        seen.add(m)
                        chosen_moves.append(m)

            if chosen_moves:
                return [
                    Candidate(
                        move=m,
                        rule="B1",
                        trace=prefix_trace + ("B1",),
                        next_state=replace(state, continuation="PHASE_2"),
                    )
                    for m in chosen_moves
                ]

        elif rule == "B2":
            # "The queen is neither on an empty edge rank or file nor in a corner:
            # move it to any square on an empty edge rank or file where the black king does not attack it"
            if not is_on_empty_edge_line(wq, wk, bk) and wq not in CORNERS:
                b2_moves: List[chess.Move] = []
                for m in board.legal_moves:
                    if m.from_square != wq:
                        continue
                    dest = m.to_square
                    if is_on_empty_edge_line(dest, wk, bk) and king_distance(dest, bk) > 1:
                        b2_moves.append(m)
                if b2_moves:
                    return [
                        Candidate(
                            move=m,
                            rule="B2",
                            trace=prefix_trace + ("B2",),
                            next_state=replace(state, continuation="B2_AFTER"),
                        )
                        for m in b2_moves
                    ]

        elif rule == "B3":
            # "The queen is not in a corner: move it to a corner where the black king does not attack it"
            if wq not in CORNERS:
                b3_moves: List[chess.Move] = []
                for m in board.legal_moves:
                    if m.from_square == wq and m.to_square in CORNERS and king_distance(m.to_square, bk) > 1:
                        b3_moves.append(m)
                if b3_moves:
                    return [
                        Candidate(
                            move=m,
                            rule="B3",
                            trace=prefix_trace + ("B3",),
                            next_state=replace(state, continuation="B1"),
                        )
                        for m in b3_moves
                    ]

        elif rule == "B4":
            # "Move the queen to another corner where the black king does not attack it"
            b4_moves: List[chess.Move] = []
            for m in board.legal_moves:
                if (
                    m.from_square == wq
                    and m.to_square in CORNERS
                    and m.to_square != wq
                    and king_distance(m.to_square, bk) > 1
                ):
                    b4_moves.append(m)
            if b4_moves:
                return [
                    Candidate(
                        move=m,
                        rule="B4",
                        trace=prefix_trace + ("B4",),
                        next_state=replace(state, continuation="B1"),
                    )
                    for m in b4_moves
                ]

    raise RuntimeError(f"No Phase one rule supplied a candidate from {start_rule} in {board.fen()}")


def _phase_two_rules(
    board: chess.Board,
    state: MethodState,
    prefix_trace: Tuple[str, ...],
) -> List[Candidate]:
    wk, wq, bk = get_pieces(board)
    has_r = rank_cage_depth(wk, wq, bk) is not None
    has_f = file_cage_depth(wk, wq, bk) is not None

    if has_r and not has_f:
        next_st = replace(state, direction="rank", continuation="FR1")
        return _phase_three_rules(board, next_st, "FR1", prefix_trace + ("S1",))
    if has_f and not has_r:
        next_st = replace(state, direction="file", continuation="FF1")
        return _phase_three_rules(board, next_st, "FF1", prefix_trace + ("S2",))
    if has_r and has_f:
        rank_st = replace(state, direction="rank", continuation="FR1")
        file_st = replace(state, direction="file", continuation="FF1")
        cands_r = _phase_three_rules(board, rank_st, "FR1", prefix_trace + ("S3",))
        cands_f = _phase_three_rules(board, file_st, "FF1", prefix_trace + ("S3",))
        return cands_r + cands_f

    raise RuntimeError(f"Phase two entered without a cage in {board.fen()}")


def _king_approach_square(
    wk: chess.Square, wq: chess.Square, bk: chess.Square, direction: str
) -> chess.Square:
    f_wk, r_wk = chess.square_file(wk), chess.square_rank(wk)
    f_wq, r_wq = chess.square_file(wq), chess.square_rank(wq)
    f_bk, r_bk = chess.square_file(bk), chess.square_rank(bk)

    if direction == "rank":
        target_rank = r_wq + sign(r_wk - r_wq)
        target_file = (f_bk + 1) if f_bk <= 3 else (f_bk - 1)
        return chess.square(target_file, target_rank)
    elif direction == "file":
        target_file = f_wq + sign(f_wk - f_wq)
        target_rank = (r_bk + 1) if r_bk <= 3 else (r_bk - 1)
        return chess.square(target_file, target_rank)
    else:
        raise ValueError(f"Invalid direction: {direction}")


def _step_king_towards(
    wk: chess.Square,
    target: chess.Square,
    wq: chess.Square,
    direction: str,
) -> chess.Square:
    f_wk, r_wk = chess.square_file(wk), chess.square_rank(wk)
    f_t, r_t = chess.square_file(target), chess.square_rank(target)
    df = sign(f_t - f_wk)
    dr = sign(r_t - r_wk)
    dest = chess.square(f_wk + df, r_wk + dr)
    # "Remain on our king's side of the chosen queen boundary."
    if direction == "rank":
        r_wq = chess.square_rank(wq)
        if sign(chess.square_rank(dest) - r_wq) != sign(r_wk - r_wq):
            raise ValueError("King step crossed the queen's rank boundary.")
    else:
        f_wq = chess.square_file(wq)
        if sign(chess.square_file(dest) - f_wq) != sign(f_wk - f_wq):
            raise ValueError("King step crossed the queen's file boundary.")
    return dest


def _phase_three_rules(
    board: chess.Board,
    state: MethodState,
    start_rule: str,
    prefix_trace: Tuple[str, ...],
) -> List[Candidate]:
    wk, wq, bk = get_pieces(board)
    f_wk, r_wk = chess.square_file(wk), chess.square_rank(wk)
    f_wq, r_wq = chess.square_file(wq), chess.square_rank(wq)
    f_bk, r_bk = chess.square_file(bk), chess.square_rank(bk)

    if state.direction == "rank":
        order = ("FR1", "FR2", "FR4", "FR5", "FR6", "FR7")
        start_idx = order.index(start_rule)
        curr_depth = rank_cage_depth(wk, wq, bk)
        if curr_depth is None:
            raise RuntimeError(f"Rank play active but no rank cage exists in {board.fen()}")

        for rule in order[start_idx:]:
            if rule == "FR1":
                tighten_moves: List[Tuple[int, chess.Move]] = []
                for m in board.legal_moves:
                    if m.from_square != wq:
                        continue
                    dest = m.to_square
                    # Unattacked square
                    if king_distance(dest, bk) <= 1:
                        continue
                    # If Black's king is in a corner, exclude knight distance from it
                    if bk in CORNERS and is_knight_distance(dest, bk):
                        continue
                    new_depth = rank_cage_depth(wk, dest, bk)
                    if new_depth is not None and new_depth < curr_depth:
                        tighten_moves.append((new_depth, m))
                if tighten_moves:
                    min_d = min(d for d, _ in tighten_moves)
                    best = [m for d, m in tighten_moves if d == min_d]
                    return [
                        Candidate(
                            move=m,
                            rule="FR1",
                            trace=prefix_trace + ("FR1",),
                            next_state=replace(state, continuation="FR1"),
                        )
                        for m in best
                    ]

            elif rule == "FR2":
                # "Moving the queen one square along its file towards Black would tighten the cage,
                # but that square is attacked: move the queen along its rank to the end farther from Black"
                step_r = r_wq + sign(r_bk - r_wq)
                if 0 <= step_r <= 7:
                    one_step_sq = chess.square(f_wq, step_r)
                    one_step_depth = rank_cage_depth(wk, one_step_sq, bk)
                    if (
                        one_step_depth is not None
                        and one_step_depth < curr_depth
                        and king_distance(one_step_sq, bk) <= 1
                    ):
                        far_file = 7 if f_bk <= 3 else 0
                        target = chess.square(far_file, r_wq)
                        move = chess.Move(wq, target)
                        if move in board.legal_moves:
                            return [
                                Candidate(
                                    move=move,
                                    rule="FR2",
                                    trace=prefix_trace + ("FR2",),
                                    next_state=replace(state, continuation="FR1"),
                                )
                            ]

            elif rule == "FR4":
                # "If the kings stand in opposition, Black's king is on the board edge next to a corner,
                # and the queen is on that corner's diagonal, move the queen one square diagonally onto Black's rank,
                # away from Black's file"
                if is_opposition(wk, bk, direction="rank"):
                    on_edge = f_bk in (0, 7) or r_bk in (0, 7)
                    if on_edge:
                        for c in CORNERS:
                            if king_distance(bk, c) == 1:
                                df_c = abs(f_wq - chess.square_file(c))
                                dr_c = abs(r_wq - chess.square_rank(c))
                                if df_c == dr_c:
                                    away_f = f_wq + sign(f_wq - f_bk)
                                    if 0 <= away_f <= 7 and abs(r_bk - r_wq) == 1:
                                        target = chess.square(away_f, r_bk)
                                        move = chess.Move(wq, target)
                                        if move in board.legal_moves:
                                            return [
                                                Candidate(
                                                    move=move,
                                                    rule="FR4",
                                                    trace=prefix_trace + ("FR4",),
                                                    next_state=replace(
                                                        state, continuation="FR6"
                                                    ),
                                                )
                                            ]

            elif rule == "FR5":
                # "If the kings stand in opposition, move the queen one square along its file onto Black's rank to check.
                # A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with FR6."
                if is_opposition(wk, bk, direction="rank") and abs(r_bk - r_wq) == 1:
                    target = chess.square(f_wq, r_bk)
                    move = chess.Move(wq, target)
                    if move in board.legal_moves:
                        next_cont = "DONE" if r_bk in (0, 7) else "FR6"
                        return [
                            Candidate(
                                move=move,
                                rule="FR5",
                                trace=prefix_trace + ("FR5",),
                                next_state=replace(state, continuation=next_cont),
                            )
                        ]

            elif rule == "FR6":
                # "If our king is not on the king approach square, move it towards that square"
                app_sq = _king_approach_square(wk, wq, bk, "rank")
                if wk != app_sq:
                    dest = _step_king_towards(wk, app_sq, wq, "rank")
                    move = chess.Move(wk, dest)
                    if move in board.legal_moves:
                        return [
                            Candidate(
                                move=move,
                                rule="FR6",
                                trace=prefix_trace + ("FR6",),
                                next_state=replace(state, continuation="FR1"),
                            )
                        ]

            elif rule == "FR7":
                # "Move the queen along its rank to the edge file furthest from Black.
                # If already there, move it one square inward instead"
                far_file = 7 if f_bk <= 3 else 0
                if f_wq == far_file:
                    target_file = 6 if far_file == 7 else 1
                else:
                    target_file = far_file
                target = chess.square(target_file, r_wq)
                move = chess.Move(wq, target)
                if move in board.legal_moves:
                    return [
                        Candidate(
                            move=move,
                            rule="FR7",
                            trace=prefix_trace + ("FR7",),
                            next_state=replace(state, continuation="FR1"),
                        )
                    ]

        raise RuntimeError(f"No Rank instruction supplied a candidate from {start_rule} in {board.fen()}")

    elif state.direction == "file":
        order = ("FF1", "FF2", "FF4", "FF5", "FF6", "FF7")
        start_idx = order.index(start_rule)
        curr_depth = file_cage_depth(wk, wq, bk)
        if curr_depth is None:
            raise RuntimeError(f"File play active but no file cage exists in {board.fen()}")

        for rule in order[start_idx:]:
            if rule == "FF1":
                tighten_moves: List[Tuple[int, chess.Move]] = []
                for m in board.legal_moves:
                    if m.from_square != wq:
                        continue
                    dest = m.to_square
                    if king_distance(dest, bk) <= 1:
                        continue
                    if bk in CORNERS and is_knight_distance(dest, bk):
                        continue
                    new_depth = file_cage_depth(wk, dest, bk)
                    if new_depth is not None and new_depth < curr_depth:
                        tighten_moves.append((new_depth, m))
                if tighten_moves:
                    min_d = min(d for d, _ in tighten_moves)
                    best = [m for d, m in tighten_moves if d == min_d]
                    return [
                        Candidate(
                            move=m,
                            rule="FF1",
                            trace=prefix_trace + ("FF1",),
                            next_state=replace(state, continuation="FF1"),
                        )
                        for m in best
                    ]

            elif rule == "FF2":
                step_f = f_wq + sign(f_bk - f_wq)
                if 0 <= step_f <= 7:
                    one_step_sq = chess.square(step_f, r_wq)
                    one_step_depth = file_cage_depth(wk, one_step_sq, bk)
                    if (
                        one_step_depth is not None
                        and one_step_depth < curr_depth
                        and king_distance(one_step_sq, bk) <= 1
                    ):
                        far_rank = 7 if r_bk <= 3 else 0
                        target = chess.square(f_wq, far_rank)
                        move = chess.Move(wq, target)
                        if move in board.legal_moves:
                            return [
                                Candidate(
                                    move=move,
                                    rule="FF2",
                                    trace=prefix_trace + ("FF2",),
                                    next_state=replace(state, continuation="FF1"),
                                )
                            ]

            elif rule == "FF4":
                if is_opposition(wk, bk, direction="file"):
                    on_edge = f_bk in (0, 7) or r_bk in (0, 7)
                    if on_edge:
                        for c in CORNERS:
                            if king_distance(bk, c) == 1:
                                df_c = abs(f_wq - chess.square_file(c))
                                dr_c = abs(r_wq - chess.square_rank(c))
                                if df_c == dr_c:
                                    away_r = r_wq + sign(r_wq - r_bk)
                                    if 0 <= away_r <= 7 and abs(f_bk - f_wq) == 1:
                                        target = chess.square(f_bk, away_r)
                                        move = chess.Move(wq, target)
                                        if move in board.legal_moves:
                                            return [
                                                Candidate(
                                                    move=move,
                                                    rule="FF4",
                                                    trace=prefix_trace + ("FF4",),
                                                    next_state=replace(
                                                        state, continuation="FF6"
                                                    ),
                                                )
                                            ]

            elif rule == "FF5":
                if is_opposition(wk, bk, direction="file") and abs(f_bk - f_wq) == 1:
                    target = chess.square(f_bk, r_wq)
                    move = chess.Move(wq, target)
                    if move in board.legal_moves:
                        next_cont = "DONE" if f_bk in (0, 7) else "FF6"
                        return [
                            Candidate(
                                move=move,
                                rule="FF5",
                                trace=prefix_trace + ("FF5",),
                                next_state=replace(state, continuation=next_cont),
                            )
                        ]

            elif rule == "FF6":
                app_sq = _king_approach_square(wk, wq, bk, "file")
                if wk != app_sq:
                    dest = _step_king_towards(wk, app_sq, wq, "file")
                    move = chess.Move(wk, dest)
                    if move in board.legal_moves:
                        return [
                            Candidate(
                                move=move,
                                rule="FF6",
                                trace=prefix_trace + ("FF6",),
                                next_state=replace(state, continuation="FF1"),
                            )
                        ]

            elif rule == "FF7":
                far_rank = 7 if r_bk <= 3 else 0
                if r_wq == far_rank:
                    target_rank = 6 if far_rank == 7 else 1
                else:
                    target_rank = far_rank
                target = chess.square(f_wq, target_rank)
                move = chess.Move(wq, target)
                if move in board.legal_moves:
                    return [
                        Candidate(
                            move=move,
                            rule="FF7",
                            trace=prefix_trace + ("FF7",),
                            next_state=replace(state, continuation="FF1"),
                        )
                    ]

        raise RuntimeError(f"No File instruction supplied a candidate from {start_rule} in {board.fen()}")

    else:
        raise ValueError("Phase three requires rank or file play to be chosen.")


def select_candidates(
    board: chess.Board, state: Optional[MethodState] = None
) -> List[Candidate]:
    """Return every candidate allowed by the first applicable rule from the given state."""
    if board.turn != chess.WHITE:
        raise ValueError("Method requires White to move.")
    if state is None:
        state = MethodState()

    wk, wq, bk = get_pieces(board)
    cont = state.continuation

    if cont == "START":
        # Phase zero entry condition:
        # "Black's king is in a corner and either the kings stand in opposition or our queen is at knight distance from Black's king."
        if bk in CORNERS and (
            is_opposition(wk, bk, direction=None) or is_knight_distance(wq, bk)
        ):
            p0_state = replace(state, corner=bk, continuation="Z1")
            return _phase_zero_rules(board, p0_state, "Z1", ())

        # Phase one entry condition: "there is no cage."
        if not has_cage(wk, wq, bk):
            p1_state = replace(state, continuation="B1")
            return _phase_one_rules(board, p1_state, "B1", ())

        # Phase two entry condition: "there is a cage."
        return _phase_two_rules(board, state, ())

    if cont == "B2_AFTER":
        # "proceed to phase two if there is a cage; otherwise continue with B1."
        if has_cage(wk, wq, bk):
            return _phase_two_rules(board, state, ())
        return _phase_one_rules(board, replace(state, continuation="B1"), "B1", ())

    if cont == "PHASE_2":
        if not has_cage(wk, wq, bk):
            raise RuntimeError(f"Proceeded to Phase two, but no cage exists in {board.fen()}")
        return _phase_two_rules(board, state, ())

    if cont in ("Z1", "Z2", "Z3", "Z4", "Z5", "Z6"):
        return _phase_zero_rules(board, state, cont, ())

    if cont in ("B1", "B2", "B3", "B4"):
        return _phase_one_rules(board, state, cont, ())

    if cont in ("FR1", "FR2", "FR4", "FR5", "FR6", "FR7", "FF1", "FF2", "FF4", "FF5", "FF6", "FF7"):
        return _phase_three_rules(board, state, cont, ())

    raise ValueError(f"Unknown continuation state: {cont}")


def play_game(
    fen: str,
    max_white_moves: int = 50,
    seed: Optional[int] = None,
) -> List[str]:
    """Play a game from FEN using the method, labeling the selecting rule on each move."""
    import random

    rng = random.Random(seed) if seed is not None else None
    board = chess.Board(fen)
    state = MethodState()
    log: List[str] = []
    white_moves = 0

    while not board.is_game_over() and white_moves < max_white_moves:
        candidates = select_candidates(board, state)
        if not candidates:
            raise RuntimeError(f"No candidate moves returned in {board.fen()}")

        chosen = rng.choice(candidates) if rng is not None else candidates[0]
        white_moves += 1
        san = board.san(chosen.move)
        trace_str = " -> ".join(chosen.trace)
        tied_str = ", ".join(
            f"{board.san(c.move)} ({c.move.uci()})" for c in candidates
        )
        board.push(chosen.move)
        state = chosen.next_state

        if board.is_game_over():
            log.append(
                f"{white_moves}. {san} ({chosen.move.uci()}) [rule: {chosen.rule}; trace: {trace_str}; candidates: {tied_str}] -> {board.result()}"
            )
            break

        black_Replies = list(board.legal_moves)
        b_move = rng.choice(black_Replies) if rng is not None else black_Replies[0]
        b_san = board.san(b_move)
        board.push(b_move)
        log.append(
            f"{white_moves}. {san} ({chosen.move.uci()}) [rule: {chosen.rule}; trace: {trace_str}; state: dir={state.direction}, next={state.continuation}; candidates: {tied_str}] | {b_san} ({b_move.uci()})"
        )

    return log


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Literal implementation of the KQK half-board instructions."
    )
    parser.add_argument(
        "fen",
        nargs="?",
        default="8/8/8/3k4/8/8/8/K1Q5 w - - 0 1",
        help="Starting KQK FEN with White to move.",
    )
    parser.add_argument(
        "--candidates",
        action="store_true",
        help="Only list the candidate moves and selecting rules for the given FEN.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional random seed for breaking ties and choosing Black replies.",
    )
    args = parser.parse_args(argv)

    board = chess.Board(args.fen)
    if args.candidates:
        cands = select_candidates(board)
        for c in cands:
            print(
                f"move={board.san(c.move)} ({c.move.uci()})  rule={c.rule}  trace={' -> '.join(c.trace)}  next_state={c.next_state}"
            )
        return

    print(f"Start FEN: {board.fen()}")
    for line in play_game(board.fen(), seed=args.seed):
        print(line)


if __name__ == "__main__":
    main()

