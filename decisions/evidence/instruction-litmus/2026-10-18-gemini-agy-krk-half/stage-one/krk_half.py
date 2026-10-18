"""Literal implementation of the KRK half-board endgame method from instructions.md."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Literal, Optional, Sequence
import chess


Mode = Literal["rank", "file"]
CageCaptureReading = Literal["unattacked", "legal_capture"]
B1Reading = Literal["either_type_smallest", "global_smallest"]


@dataclass(frozen=True)
class MethodState:
    """Remembered state carried by the player from one White turn to the next.

    Attributes:
        phase: Current phase number (0, 1, 2, or 3), or None at game start.
        next_rule: The specific rule or sequence step to continue with on White's next turn
            (e.g. 'Q1.2', 'Q1.3', 'Q2.2', 'Q2.3', 'B1', 'PHASE2', 'FR1', 'FR3', 'FF1', 'FF3', 'DONE').
        mode: Chosen Phase 3 play mode ('rank' or 'file'), once selected in Phase 2.
    """

    phase: Optional[int] = None
    next_rule: Optional[str] = None
    mode: Optional[Mode] = None


@dataclass(frozen=True)
class Candidate:
    """A candidate White move produced by the first applicable rule, with its resulting state."""

    move: chess.Move
    rule: str
    next_state: MethodState
    phase2_rule: Optional[str] = None

    @property
    def full_label(self) -> str:
        if self.phase2_rule:
            return f"{self.phase2_rule}->{self.rule}"
        return self.rule


CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)


def king_distance(sq1: chess.Square, sq2: chess.Square) -> int:
    """King distance (Chebyshev distance): larger of file difference and rank difference."""
    return max(
        abs(chess.square_file(sq1) - chess.square_file(sq2)),
        abs(chess.square_rank(sq1) - chess.square_rank(sq2)),
    )


def get_pieces(board: chess.Board) -> tuple[chess.Square, chess.Square, chess.Square]:
    """Return (white_king_sq, white_rook_sq, black_king_sq)."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1:
        raise ValueError(f"Position is not a valid KRK position: {board.fen()}")
    return wk, rooks[0], bk


def rank_cage_depth_geometry(
    wk: chess.Square, wr: chess.Square, bk: chess.Square
) -> Optional[int]:
    """Return rank-cage depth if wk and bk are strictly on opposite sides of wr's rank, else None."""
    wk_r = chess.square_rank(wk)
    wr_r = chess.square_rank(wr)
    bk_r = chess.square_rank(bk)
    if wk_r < wr_r < bk_r:
        return 7 - wr_r
    if bk_r < wr_r < wk_r:
        return wr_r
    return None


def file_cage_depth_geometry(
    wk: chess.Square, wr: chess.Square, bk: chess.Square
) -> Optional[int]:
    """Return file-cage depth if wk and bk are strictly on opposite sides of wr's file, else None."""
    wk_f = chess.square_file(wk)
    wr_f = chess.square_file(wr)
    bk_f = chess.square_file(bk)
    if wk_f < wr_f < bk_f:
        return 7 - wr_f
    if bk_f < wr_f < wk_f:
        return wr_f
    return None


def black_can_capture_rook_after_move(
    board_after: chess.Board,
    wr_after: chess.Square,
    bk: chess.Square,
    reading: CageCaptureReading = "unattacked",
) -> bool:
    """Check whether the black king can capture the rook after White's move.

    Competing readings of lines 29-30 ('With Black to move, that is after our move,
    it is a cage only if the black king cannot capture the rook'):
    - 'unattacked': Black's king attacks the rook (Chebyshev distance == 1), matching
      the explicit wording in B2-B4, FR1, FF1 ('does not attack') and FR3, FF3
      ('it does not matter whether our own king guards it or not').
    - 'legal_capture': Black has a legal capture move k x r (so a rook defended by
      White's king is considered uncapturable).
    """
    if reading == "unattacked":
        return king_distance(wr_after, bk) <= 1
    elif reading == "legal_capture":
        capture_move = chess.Move(bk, wr_after)
        return capture_move in board_after.legal_moves
    else:
        raise ValueError(f"Unknown reading: {reading}")


def is_empty_edge_rank(rank_idx: int, wk: chess.Square, bk: chess.Square) -> bool:
    """True if rank_idx is rank 1 (0) or rank 8 (7) with neither king standing on it."""
    if rank_idx not in (0, 7):
        return False
    return chess.square_rank(wk) != rank_idx and chess.square_rank(bk) != rank_idx


def is_empty_edge_file(file_idx: int, wk: chess.Square, bk: chess.Square) -> bool:
    """True if file_idx is file a (0) or file h (7) with neither king standing on it."""
    if file_idx not in (0, 7):
        return False
    return chess.square_file(wk) != file_idx and chess.square_file(bk) != file_idx


def rook_is_on_empty_edge_line(
    wr: chess.Square, wk: chess.Square, bk: chess.Square
) -> bool:
    """True if the rook stands on an empty edge rank or an empty edge file."""
    return is_empty_edge_rank(chess.square_rank(wr), wk, bk) or is_empty_edge_file(
        chess.square_file(wr), wk, bk
    )


def king_target_square(
    wk: chess.Square, wr: chess.Square, bk: chess.Square, mode: Mode
) -> chess.Square:
    """Compute the king target square for rank play or file play.

    For rank play:
      - on the rank immediately next to the rook's rank on our king's side,
      - a knight's move from the black king, towards file h if Black is on files a-d,
        or towards file a if Black is on files e-h.
    For file play:
      - on the file immediately next to the rook's file on our king's side,
      - a knight's move from the black king, towards rank 8 if Black is on ranks 1-4,
        or towards rank 1 if Black is on ranks 5-8.
    """
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)

    if mode == "rank":
        side = 1 if wk_r > wr_r else -1
        target_r = wr_r + side
        target_f = bk_f + 1 if bk_f <= 3 else bk_f - 1
        return chess.square(target_f, target_r)
    else:
        side = 1 if wk_f > wr_f else -1
        target_f = wr_f + side
        target_r = bk_r + 1 if bk_r <= 3 else bk_r - 1
        return chess.square(target_f, target_r)


def move_king_towards_square(
    board: chess.Board,
    wk: chess.Square,
    wr: chess.Square,
    target: chess.Square,
    mode: Mode,
) -> list[chess.Move]:
    """Moving our king towards a square:
    Take one step towards it along the shared rank or file. If neither is shared,
    take a diagonal step that reduces both differences. This reduces the king distance.
    Keep our king on its side of the rook's rank or file, outside the cage.
    """
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    tf, tr = chess.square_file(target), chess.square_rank(target)

    if wk == target:
        return []

    df = 0 if tf == wk_f else (1 if tf > wk_f else -1)
    dr = 0 if tr == wk_r else (1 if tr > wk_r else -1)
    dest = chess.square(wk_f + df, wk_r + dr)

    # Check 'Keep our king on its side of the rook's rank or file, outside the cage.'
    if mode == "rank":
        if (wk_r - wr_r) * (chess.square_rank(dest) - wr_r) <= 0:
            return []
    else:
        if (wk_f - wr_f) * (chess.square_file(dest) - wr_f) <= 0:
            return []

    move = chess.Move(wk, dest)
    if move in board.legal_moves:
        return [move]
    return []


def evaluate_phase0_initial(board: chess.Board) -> list[Candidate]:
    """Check Q1 and Q2 at the start of Phase 0."""
    wk, wr, bk = get_pieces(board)
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)

    # Q1 Corner mate — kings sharing a rank.
    if bk in CORNERS and wk_r == bk_r and abs(wk_f - bk_f) == 2 and abs(wr_r - bk_r) == 1:
        # 1. Move the rook along its file one rank farther from the rank on which the two kings stand.
        step_r = 1 if wr_r > bk_r else -1
        dest_r = wr_r + step_r
        if 0 <= dest_r <= 7:
            move = chess.Move(wr, chess.square(wr_f, dest_r))
            if move in board.legal_moves:
                return [
                    Candidate(
                        move=move,
                        rule="Q1.1",
                        next_state=MethodState(phase=0, next_rule="Q1.2", mode=None),
                    )
                ]

    # Q2 Corner mate — kings sharing a file.
    if bk in CORNERS and wk_f == bk_f and abs(wk_r - bk_r) == 2 and abs(wr_f - bk_f) == 1:
        # 1. Move the rook along its rank one file farther from the file on which the two kings stand.
        step_f = 1 if wr_f > bk_f else -1
        dest_f = wr_f + step_f
        if 0 <= dest_f <= 7:
            move = chess.Move(wr, chess.square(dest_f, wr_r))
            if move in board.legal_moves:
                return [
                    Candidate(
                        move=move,
                        rule="Q2.1",
                        next_state=MethodState(phase=0, next_rule="Q2.2", mode=None),
                    )
                ]

    return []


def evaluate_phase0_continuation(board: chess.Board, state: MethodState) -> list[Candidate]:
    """Execute steps 2 and 3 of Q1 or Q2."""
    _, wr, bk = get_pieces(board)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)

    if state.next_rule == "Q1.2":
        # 2. Move the rook along its rank one file farther from the black king's file.
        # If that would leave the board, move it one file the other way instead.
        dir_f = 1 if wr_f > bk_f else -1
        dest_f = wr_f + dir_f
        if not (0 <= dest_f <= 7):
            dest_f = wr_f - dir_f
        move = chess.Move(wr, chess.square(dest_f, wr_r))
        if move in board.legal_moves:
            return [
                Candidate(
                    move=move,
                    rule="Q1.2",
                    next_state=MethodState(phase=0, next_rule="Q1.3", mode=None),
                )
            ]
        return []

    if state.next_rule == "Q1.3":
        # 3. Move the rook along its rank onto the black king's file. That is mate.
        move = chess.Move(wr, chess.square(bk_f, wr_r))
        if move in board.legal_moves:
            return [
                Candidate(
                    move=move,
                    rule="Q1.3",
                    next_state=MethodState(phase=0, next_rule="DONE", mode=None),
                )
            ]
        return []

    if state.next_rule == "Q2.2":
        # 2. Move the rook along its file one rank farther from the black king's rank.
        # If that would leave the board, move it one rank the other way instead.
        dir_r = 1 if wr_r > bk_r else -1
        dest_r = wr_r + dir_r
        if not (0 <= dest_r <= 7):
            dest_r = wr_r - dir_r
        move = chess.Move(wr, chess.square(wr_f, dest_r))
        if move in board.legal_moves:
            return [
                Candidate(
                    move=move,
                    rule="Q2.2",
                    next_state=MethodState(phase=0, next_rule="Q2.3", mode=None),
                )
            ]
        return []

    if state.next_rule == "Q2.3":
        # 3. Move the rook along its file onto the black king's rank. That is mate.
        move = chess.Move(wr, chess.square(wr_f, bk_r))
        if move in board.legal_moves:
            return [
                Candidate(
                    move=move,
                    rule="Q2.3",
                    next_state=MethodState(phase=0, next_rule="DONE", mode=None),
                )
            ]
        return []

    raise ValueError(f"Unexpected Phase 0 continuation state: {state}")


def evaluate_phase1(
    board: chess.Board,
    cage_reading: CageCaptureReading = "unattacked",
    b1_reading: B1Reading = "either_type_smallest",
) -> list[Candidate]:
    """Evaluate Phase 1 rules B1, B2, B3, B4 in order."""
    wk, wr, bk = get_pieces(board)

    # B1 Cage now. If the rook can make a cage, move it to make the smallest
    # rank cage or the smallest file cage; which of the two is free - Then after
    # any Black move, proceed to phase two.
    rank_cage_moves: list[tuple[int, chess.Move]] = []
    file_cage_moves: list[tuple[int, chess.Move]] = []

    for move in board.legal_moves:
        if move.from_square != wr:
            continue
        dest = move.to_square
        board_after = board.copy(stack=False)
        board_after.push(move)
        if black_can_capture_rook_after_move(board_after, dest, bk, reading=cage_reading):
            continue

        r_depth = rank_cage_depth_geometry(wk, dest, bk)
        if r_depth is not None:
            rank_cage_moves.append((r_depth, move))

        f_depth = file_cage_depth_geometry(wk, dest, bk)
        if f_depth is not None:
            file_cage_moves.append((f_depth, move))

    b1_candidates: list[Candidate] = []
    if rank_cage_moves or file_cage_moves:
        min_r = min((d for d, _ in rank_cage_moves), default=None)
        min_f = min((d for d, _ in file_cage_moves), default=None)

        if b1_reading == "either_type_smallest":
            chosen_moves: list[chess.Move] = []
            if min_r is not None:
                chosen_moves.extend(m for d, m in rank_cage_moves if d == min_r)
            if min_f is not None:
                for d, m in file_cage_moves:
                    if d == min_f and m not in chosen_moves:
                        chosen_moves.append(m)
        elif b1_reading == "global_smallest":
            avail = [x for x in (min_r, min_f) if x is not None]
            best = min(avail)
            chosen_moves = []
            if min_r == best:
                chosen_moves.extend(m for d, m in rank_cage_moves if d == best)
            if min_f == best:
                for d, m in file_cage_moves:
                    if d == best and m not in chosen_moves:
                        chosen_moves.append(m)
        else:
            raise ValueError(f"Unknown b1_reading: {b1_reading}")

        for m in chosen_moves:
            b1_candidates.append(
                Candidate(
                    move=m,
                    rule="B1",
                    next_state=MethodState(phase=2, next_rule="PHASE2", mode=None),
                )
            )
        return b1_candidates

    # B2 Enter an edge line. The rook is neither on an empty edge rank or file
    # nor in a corner: move it to any square on an empty edge rank or file where
    # the black king does not attack it - Then after any Black move, continue with B1.
    if not rook_is_on_empty_edge_line(wr, wk, bk) and wr not in CORNERS:
        b2_candidates: list[Candidate] = []
        for move in board.legal_moves:
            if move.from_square != wr:
                continue
            dest = move.to_square
            if king_distance(dest, bk) <= 1:
                continue
            if is_empty_edge_rank(chess.square_rank(dest), wk, bk) or is_empty_edge_file(
                chess.square_file(dest), wk, bk
            ):
                b2_candidates.append(
                    Candidate(
                        move=move,
                        rule="B2",
                        next_state=MethodState(phase=1, next_rule="B1", mode=None),
                    )
                )
        if b2_candidates:
            return b2_candidates

    # B3 Go to a corner. The rook is not in a corner: move it to a corner
    # where the black king does not attack it - Then after any Black move,
    # continue with B1.
    if wr not in CORNERS:
        b3_candidates: list[Candidate] = []
        for move in board.legal_moves:
            if move.from_square != wr:
                continue
            dest = move.to_square
            if dest in CORNERS and king_distance(dest, bk) > 1:
                b3_candidates.append(
                    Candidate(
                        move=move,
                        rule="B3",
                        next_state=MethodState(phase=1, next_rule="B1", mode=None),
                    )
                )
        if b3_candidates:
            return b3_candidates

    # B4 Go to another corner. Move the rook to another corner where the black
    # king does not attack it - Then after any Black move, continue with B1.
    b4_candidates: list[Candidate] = []
    for move in board.legal_moves:
        if move.from_square != wr:
            continue
        dest = move.to_square
        if dest in CORNERS and dest != wr and king_distance(dest, bk) > 1:
            b4_candidates.append(
                Candidate(
                    move=move,
                    rule="B4",
                    next_state=MethodState(phase=1, next_rule="B1", mode=None),
                )
            )
    return b4_candidates


def evaluate_phase3(
    board: chess.Board,
    mode: Mode,
    start_rule: Optional[str] = None,
    phase2_rule: Optional[str] = None,
) -> list[Candidate]:
    """Evaluate Phase 3 rules (FR1-FR6 for rank play, FF1-FF6 for file play)."""
    wk, wr, bk = get_pieces(board)
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)

    if mode == "rank":
        order = ["FR1", "FR2", "FR3", "FR4", "FR5", "FR6"]
        if start_rule in order:
            order = order[order.index(start_rule) :]

        curr_depth = rank_cage_depth_geometry(wk, wr, bk)

        for rule in order:
            if rule == "FR1":
                # FR1 Tighten cage. If you can tighten the rank cage by moving the rook to
                # a square the black king does not attack, do so as far as possible - Then
                # after any Black move, continue with FR1.
                if curr_depth is not None:
                    tightening: list[tuple[int, chess.Move]] = []
                    for move in board.legal_moves:
                        if move.from_square != wr:
                            continue
                        dest = move.to_square
                        if king_distance(dest, bk) <= 1:
                            continue
                        new_depth = rank_cage_depth_geometry(wk, dest, bk)
                        if new_depth is not None and new_depth < curr_depth:
                            tightening.append((new_depth, move))
                    if tightening:
                        min_d = min(d for d, _ in tightening)
                        return [
                            Candidate(
                                move=m,
                                rule="FR1",
                                next_state=MethodState(phase=3, next_rule="FR1", mode="rank"),
                                phase2_rule=phase2_rule,
                            )
                            for d, m in tightening
                            if d == min_d
                        ]

            elif rule == "FR2":
                # FR2 Tighten cage square attacked. The rook could move one square to
                # tighten the cage, but it would then be attacked. In this case, again move
                # the rook to the end of the rank farther from the black king - Then after
                # any Black move, continue with FR1.
                if curr_depth is not None:
                    step_r = 1 if bk_r > wr_r else -1
                    one_sq = chess.square(wr_f, wr_r + step_r)
                    one_move = chess.Move(wr, one_sq)
                    new_depth = rank_cage_depth_geometry(wk, one_sq, bk)
                    if (
                        one_move in board.legal_moves
                        and new_depth is not None
                        and new_depth < curr_depth
                        and king_distance(one_sq, bk) <= 1
                    ):
                        far_file = 7 if bk_f <= 3 else 0
                        dest = chess.square(far_file, wr_r)
                        evade_move = chess.Move(wr, dest)
                        if evade_move in board.legal_moves:
                            return [
                                Candidate(
                                    move=evade_move,
                                    rule="FR2",
                                    next_state=MethodState(phase=3, next_rule="FR1", mode="rank"),
                                    phase2_rule=phase2_rule,
                                )
                            ]

            elif rule == "FR3":
                # FR3 Evade rook. The black king attacks the rook (it does not matter
                # whether our own king guards it or not): the rook goes to the end of the rank
                # farther from the black king - Then after any Black move, continue with FR1.
                if king_distance(wr, bk) <= 1:
                    far_file = 7 if bk_f <= 3 else 0
                    dest = chess.square(far_file, wr_r)
                    evade_move = chess.Move(wr, dest)
                    if evade_move in board.legal_moves:
                        return [
                            Candidate(
                                move=evade_move,
                                rule="FR3",
                                next_state=MethodState(phase=3, next_rule="FR1", mode="rank"),
                                phase2_rule=phase2_rule,
                            )
                        ]

            elif rule == "FR4":
                # FR4 Check. If the kings stand in opposition, move the rook along its
                # file onto the black king's rank to check. A check on rank 1 or rank 8 is
                # mate. If the check is on another rank, then after any Black move,
                # continue with FR3.
                if wk_f == bk_f and abs(wk_r - bk_r) == 2:
                    dest = chess.square(wr_f, bk_r)
                    chk_move = chess.Move(wr, dest)
                    if chk_move in board.legal_moves:
                        next_r = "DONE" if bk_r in (0, 7) else "FR3"
                        return [
                            Candidate(
                                move=chk_move,
                                rule="FR4",
                                next_state=MethodState(phase=3, next_rule=next_r, mode="rank"),
                                phase2_rule=phase2_rule,
                            )
                        ]

            elif rule == "FR5":
                # FR5 King approach. If our king is not on the king target square, move
                # it towards that square - Then after any Black move, continue with FR1.
                target = king_target_square(wk, wr, bk, mode="rank")
                if wk != target:
                    k_moves = move_king_towards_square(board, wk, wr, target, mode="rank")
                    if k_moves:
                        return [
                            Candidate(
                                move=m,
                                rule="FR5",
                                next_state=MethodState(phase=3, next_rule="FR1", mode="rank"),
                                phase2_rule=phase2_rule,
                            )
                            for m in k_moves
                        ]

            elif rule == "FR6":
                # FR6 Wait. Move the rook along its rank to the edge file furthest from
                # the black king. If it is already on that file, move it one square inward
                # instead - Then after any Black move, continue with FR1.
                far_file = 7 if bk_f <= 3 else 0
                inward_file = 6 if far_file == 7 else 1
                dest_file = inward_file if wr_f == far_file else far_file
                wait_move = chess.Move(wr, chess.square(dest_file, wr_r))
                if wait_move in board.legal_moves:
                    return [
                        Candidate(
                            move=wait_move,
                            rule="FR6",
                            next_state=MethodState(phase=3, next_rule="FR1", mode="rank"),
                            phase2_rule=phase2_rule,
                        )
                    ]

        return []

    else:
        order = ["FF1", "FF2", "FF3", "FF4", "FF5", "FF6"]
        if start_rule in order:
            order = order[order.index(start_rule) :]

        curr_depth = file_cage_depth_geometry(wk, wr, bk)

        for rule in order:
            if rule == "FF1":
                # FF1 Tighten cage. If you can tighten the file cage by moving the rook to
                # a square the black king does not attack, do so as far as possible - Then
                # after any Black move, continue with FF1.
                if curr_depth is not None:
                    tightening = []
                    for move in board.legal_moves:
                        if move.from_square != wr:
                            continue
                        dest = move.to_square
                        if king_distance(dest, bk) <= 1:
                            continue
                        new_depth = file_cage_depth_geometry(wk, dest, bk)
                        if new_depth is not None and new_depth < curr_depth:
                            tightening.append((new_depth, move))
                    if tightening:
                        min_d = min(d for d, _ in tightening)
                        return [
                            Candidate(
                                move=m,
                                rule="FF1",
                                next_state=MethodState(phase=3, next_rule="FF1", mode="file"),
                                phase2_rule=phase2_rule,
                            )
                            for d, m in tightening
                            if d == min_d
                        ]

            elif rule == "FF2":
                # FF2 Tighten cage square attacked. The rook could move one square to
                # tighten the cage, but it would then be attacked. In this case, again move
                # the rook to the end of the file farther from the black king - Then after
                # any Black move, continue with FF1.
                if curr_depth is not None:
                    step_f = 1 if bk_f > wr_f else -1
                    one_sq = chess.square(wr_f + step_f, wr_r)
                    one_move = chess.Move(wr, one_sq)
                    new_depth = file_cage_depth_geometry(wk, one_sq, bk)
                    if (
                        one_move in board.legal_moves
                        and new_depth is not None
                        and new_depth < curr_depth
                        and king_distance(one_sq, bk) <= 1
                    ):
                        far_rank = 7 if bk_r <= 3 else 0
                        dest = chess.square(wr_f, far_rank)
                        evade_move = chess.Move(wr, dest)
                        if evade_move in board.legal_moves:
                            return [
                                Candidate(
                                    move=evade_move,
                                    rule="FF2",
                                    next_state=MethodState(phase=3, next_rule="FF1", mode="file"),
                                    phase2_rule=phase2_rule,
                                )
                            ]

            elif rule == "FF3":
                # FF3 Evade rook. The black king attacks the rook (it does not matter
                # whether our own king guards it or not): the rook goes to the end of the file
                # farther from the black king - Then after any Black move, continue with FF1.
                if king_distance(wr, bk) <= 1:
                    far_rank = 7 if bk_r <= 3 else 0
                    dest = chess.square(wr_f, far_rank)
                    evade_move = chess.Move(wr, dest)
                    if evade_move in board.legal_moves:
                        return [
                            Candidate(
                                move=evade_move,
                                rule="FF3",
                                next_state=MethodState(phase=3, next_rule="FF1", mode="file"),
                                phase2_rule=phase2_rule,
                            )
                        ]

            elif rule == "FF4":
                # FF4 Check. If the kings stand in opposition, move the rook along its
                # rank onto the black king's file to check. A check on the a-file or h-file
                # is mate. If the check is on another file, then after any Black move,
                # continue with FF3.
                if wk_r == bk_r and abs(wk_f - bk_f) == 2:
                    dest = chess.square(bk_f, wr_r)
                    chk_move = chess.Move(wr, dest)
                    if chk_move in board.legal_moves:
                        next_r = "DONE" if bk_f in (0, 7) else "FF3"
                        return [
                            Candidate(
                                move=chk_move,
                                rule="FF4",
                                next_state=MethodState(phase=3, next_rule=next_r, mode="file"),
                                phase2_rule=phase2_rule,
                            )
                        ]

            elif rule == "FF5":
                # FF5 King approach. If our king is not on the king target square, move
                # it towards that square - Then after any Black move, continue with FF1.
                target = king_target_square(wk, wr, bk, mode="file")
                if wk != target:
                    k_moves = move_king_towards_square(board, wk, wr, target, mode="file")
                    if k_moves:
                        return [
                            Candidate(
                                move=m,
                                rule="FF5",
                                next_state=MethodState(phase=3, next_rule="FF1", mode="file"),
                                phase2_rule=phase2_rule,
                            )
                            for m in k_moves
                        ]

            elif rule == "FF6":
                # FF6 Wait. Move the rook along its file to the edge rank furthest from
                # the black king. If it is already on that rank, move it one square inward
                # instead - Then after any Black move, continue with FF1.
                far_rank = 7 if bk_r <= 3 else 0
                inward_rank = 6 if far_rank == 7 else 1
                dest_rank = inward_rank if wr_r == far_rank else far_rank
                wait_move = chess.Move(wr, chess.square(wr_f, dest_rank))
                if wait_move in board.legal_moves:
                    return [
                        Candidate(
                            move=wait_move,
                            rule="FF6",
                            next_state=MethodState(phase=3, next_rule="FF1", mode="file"),
                            phase2_rule=phase2_rule,
                        )
                    ]

        return []


def evaluate_phase2_and_3(board: chess.Board) -> list[Candidate]:
    """Evaluate Phase 2 (S1, S2, S3) and immediately proceed to Phase 3 without making a move."""
    wk, wr, bk = get_pieces(board)
    has_rank_cage = rank_cage_depth_geometry(wk, wr, bk) is not None
    has_file_cage = file_cage_depth_geometry(wk, wr, bk) is not None

    if has_rank_cage and not has_file_cage:
        # S1 Choose rank.
        return evaluate_phase3(board, mode="rank", start_rule="FR1", phase2_rule="S1")
    if has_file_cage and not has_rank_cage:
        # S2 Choose file.
        return evaluate_phase3(board, mode="file", start_rule="FF1", phase2_rule="S2")
    if has_rank_cage and has_file_cage:
        # S3 Choose either.
        rank_cands = evaluate_phase3(board, mode="rank", start_rule="FR1", phase2_rule="S3")
        file_cands = evaluate_phase3(board, mode="file", start_rule="FF1", phase2_rule="S3")
        return rank_cands + file_cands

    return []


def select_candidates(
    board: chess.Board,
    state: Optional[MethodState] = None,
    cage_reading: CageCaptureReading = "unattacked",
    b1_reading: B1Reading = "either_type_smallest",
) -> list[Candidate]:
    """Return every candidate allowed by the first applicable rule from the current state."""
    if board.turn != chess.WHITE:
        raise ValueError("Method requires White to move.")
    if board.is_game_over():
        return []

    # Initial entry: start with Phase 0.
    if state is None or state.next_rule is None:
        p0 = evaluate_phase0_initial(board)
        if p0:
            return p0

        wk, wr, bk = get_pieces(board)
        has_cage = (
            rank_cage_depth_geometry(wk, wr, bk) is not None
            or file_cage_depth_geometry(wk, wr, bk) is not None
        )
        if not has_cage:
            return evaluate_phase1(board, cage_reading=cage_reading, b1_reading=b1_reading)
        return evaluate_phase2_and_3(board)

    # Continuation from remembered state:
    if state.next_rule in ("Q1.2", "Q1.3", "Q2.2", "Q2.3"):
        return evaluate_phase0_continuation(board, state)

    if state.next_rule == "B1":
        # Note: follows literal continuation 'continue with B1'.
        return evaluate_phase1(board, cage_reading=cage_reading, b1_reading=b1_reading)

    if state.next_rule == "PHASE2":
        return evaluate_phase2_and_3(board)

    if state.next_rule in ("FR1", "FR3"):
        return evaluate_phase3(board, mode="rank", start_rule=state.next_rule)

    if state.next_rule in ("FF1", "FF3"):
        return evaluate_phase3(board, mode="file", start_rule=state.next_rule)

    return []


def play_sample_game(
    fen: str,
    max_white_moves: int = 50,
    cage_reading: CageCaptureReading = "unattacked",
    b1_reading: B1Reading = "either_type_smallest",
) -> tuple[bool, list[str], chess.Board]:
    """Play a game from FEN using the first candidate for White and a deterministic reply for Black."""
    board = chess.Board(fen)
    state: Optional[MethodState] = None
    log: list[str] = []

    for move_num in range(1, max_white_moves + 1):
        if board.is_game_over():
            break
        candidates = select_candidates(
            board, state, cage_reading=cage_reading, b1_reading=b1_reading
        )
        if not candidates:
            log.append(f"{move_num}. <no candidate found> (state={state})")
            return False, log, board

        chosen = candidates[0]
        all_str = ", ".join(
            f"{board.san(c.move)} [{c.full_label}]" for c in candidates
        )
        san_w = board.san(chosen.move)
        board.push(chosen.move)
        state = chosen.next_state

        if board.is_checkmate():
            log.append(
                f"{move_num}. {san_w} ({chosen.full_label}; candidates: {all_str}) # MATE"
            )
            return True, log, board

        if board.is_game_over():
            log.append(
                f"{move_num}. {san_w} ({chosen.full_label}; candidates: {all_str}) -> GAME OVER ({board.result()})"
            )
            return False, log, board

        # Pick a Black reply (e.g. maximizing king mobility / distance from edges as a simple test policy)
        black_moves = list(board.legal_moves)
        bk_reply = black_moves[0]
        san_b = board.san(bk_reply)
        board.push(bk_reply)
        log.append(
            f"{move_num}. {san_w} ({chosen.full_label}; candidates: {all_str}) {san_b}"
        )

    return board.is_checkmate(), log, board


def main() -> None:
    parser = argparse.ArgumentParser(
        description="KRK half-board literal method implementation."
    )
    parser.add_argument(
        "--fen",
        type=str,
        default="8/8/8/4k3/8/8/8/R3K3 w - - 0 1",
        help="FEN string with White to move.",
    )
    parser.add_argument(
        "--candidates-only",
        action="store_true",
        help="Only print the candidates for the given FEN and exit.",
    )
    parser.add_argument(
        "--cage-reading",
        choices=["unattacked", "legal_capture"],
        default="unattacked",
        help="Reading of 'cannot capture the rook' in cage definition after White's move.",
    )
    parser.add_argument(
        "--b1-reading",
        choices=["either_type_smallest", "global_smallest"],
        default="either_type_smallest",
        help="Reading of B1 ('smallest rank cage or smallest file cage; which of the two is free').",
    )
    args = parser.parse_args()

    board = chess.Board(args.fen)
    if args.candidates_only:
        cands = select_candidates(
            board,
            state=None,
            cage_reading=args.cage_reading,
            b1_reading=args.b1_reading,
        )
        print(f"FEN: {args.fen}")
        for c in cands:
            print(
                f"  Move: {c.move.uci()} ({board.san(c.move)}) | Rule: {c.full_label} | Next state: {c.next_state}"
            )
    else:
        mated, log, final_board = play_sample_game(
            args.fen,
            cage_reading=args.cage_reading,
            b1_reading=args.b1_reading,
        )
        print(f"Start FEN: {args.fen}")
        for entry in log:
            print(" ", entry)
        print(f"Result: {'Checkmate' if mated else 'Not checkmated'} | Final FEN: {final_board.fen()}")


if __name__ == "__main__":
    main()
