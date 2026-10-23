#!/usr/bin/env python3
"""Literal implementation of the KRK quarter-board method from instructions.md."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
import random
from typing import Dict, List, Optional, Tuple
import chess


CORNERS: Tuple[chess.Square, ...] = (chess.A1, chess.H1, chess.A8, chess.H8)


def king_distance(sq1: chess.Square, sq2: chess.Square) -> int:
    """Chebyshev distance: larger of file difference and rank difference."""
    return max(
        abs(chess.square_file(sq1) - chess.square_file(sq2)),
        abs(chess.square_rank(sq1) - chess.square_rank(sq2)),
    )


def are_connected(white_king: chess.Square, white_rook: chess.Square) -> bool:
    """Connected means our king and rook stand next to each other, including diagonally."""
    return king_distance(white_king, white_rook) == 1


def is_guarded_square(white_king: chess.Square, sq: chess.Square) -> bool:
    """A guarded square is a square next to our king."""
    return king_distance(white_king, sq) == 1


@dataclass(frozen=True)
class CageInfo:
    """Represents a valid cage formed by the rook and a board corner."""
    rook_sq: chess.Square
    corner: chess.Square
    min_file: int
    max_file: int
    min_rank: int
    max_rank: int
    size: int
    is_rank_cage: bool
    is_file_cage: bool

    @property
    def is_one_line(self) -> bool:
        return self.is_rank_cage or self.is_file_cage

    def contains(self, sq: chess.Square) -> bool:
        f = chess.square_file(sq)
        r = chess.square_rank(sq)
        return self.min_file <= f <= self.max_file and self.min_rank <= r <= self.max_rank


def get_pieces(board: chess.Board) -> Tuple[chess.Square, Optional[chess.Square], chess.Square]:
    """Return (white_king, white_rook, black_king) squares from a legal position."""
    white_king = board.king(chess.WHITE)
    black_king = board.king(chess.BLACK)
    white_rook: Optional[chess.Square] = None
    for sq in chess.SQUARES:
        piece = board.piece_at(sq)
        if piece is not None and piece.color == chess.WHITE and piece.piece_type == chess.ROOK:
            white_rook = sq
            break
    if white_king is None or black_king is None:
        raise ValueError("Board must contain both kings.")
    return white_king, white_rook, black_king


def find_cage(
    white_king: chess.Square,
    white_rook: Optional[chess.Square],
    black_king: chess.Square,
) -> Optional[CageInfo]:
    """
    Determine whether the current piece placement forms a cage.

    A rectangular block with opposite corners at the rook's square and a board corner
    (including both) is a cage when:
      1. Black's king occupies a square of the block not on the rook's rank or file.
      2. Our king is outside the whole block.
    """
    if white_rook is None:
        return None
    rf, rr = chess.square_file(white_rook), chess.square_rank(white_rook)
    kf, kr = chess.square_file(black_king), chess.square_rank(black_king)
    if kf == rf or kr == rr:
        return None

    for corner in CORNERS:
        cf, cr = chess.square_file(corner), chess.square_rank(corner)
        min_f, max_f = min(rf, cf), max(rf, cf)
        min_r, max_r = min(rr, cr), max(rr, cr)
        if not (min_f <= kf <= max_f and min_r <= kr <= max_r):
            continue
        # Check that our king is outside the whole block
        wf, wr = chess.square_file(white_king), chess.square_rank(white_king)
        if min_f <= wf <= max_f and min_r <= wr <= max_r:
            return None

        size = (max_f - min_f + 1) * (max_r - min_r + 1)
        # Rank cage: one-line cage along rank 1 or rank 8, with rook on neighbouring rank
        is_rank_cage = (cr in (0, 7)) and (abs(rr - cr) == 1)
        # File cage: one-line cage along a-file or h-file, with rook on neighbouring file
        is_file_cage = (cf in (0, 7)) and (abs(rf - cf) == 1)
        return CageInfo(
            rook_sq=white_rook,
            corner=corner,
            min_file=min_f,
            max_file=max_f,
            min_rank=min_r,
            max_rank=max_r,
            size=size,
            is_rank_cage=is_rank_cage,
            is_file_cage=is_file_cage,
        )
    return None


def compute_final_targets(
    target_corner: chess.Square,
    orientation: str,
) -> Tuple[chess.Square, chess.Square]:
    """
    Compute (final_rook_target, final_king_target) from target_corner and cage orientation
    ('rank' or 'file').
    """
    cf, cr = chess.square_file(target_corner), chess.square_rank(target_corner)
    df = 1 if cf == 0 else -1
    dr = 1 if cr == 0 else -1
    if orientation == "rank":
        # Final rook target: knight-move square on the rook's rank (cr + dr)
        final_rook = chess.square(cf + 2 * df, cr + dr)
        # Final king target: the other knight-move square, outside the cage
        final_king = chess.square(cf + df, cr + 2 * dr)
    elif orientation == "file":
        # Final rook target: knight-move square on the rook's file (cf + df)
        final_rook = chess.square(cf + df, cr + 2 * dr)
        # Final king target: the other knight-move square, outside the cage
        final_king = chess.square(cf + 2 * df, cr + dr)
    else:
        raise ValueError(f"Unknown cage orientation: {orientation}")
    return final_rook, final_king


def has_final_cage(
    white_king: chess.Square,
    white_rook: Optional[chess.Square],
    black_king: chess.Square,
    fixed_corner: Optional[chess.Square] = None,
    fixed_orientation: Optional[str] = None,
    fixed_rook_target: Optional[chess.Square] = None,
    fixed_king_target: Optional[chess.Square] = None,
) -> bool:
    """
    Check if the position has the final cage:
    Our rook and king are on their final targets, and Black's king is confined to two
    neighbouring edge squares, one of them the target corner.
    """
    cage = find_cage(white_king, white_rook, black_king)
    if cage is None or not cage.is_one_line:
        return False

    if fixed_corner is not None and fixed_orientation is not None:
        corner = fixed_corner
        frt = fixed_rook_target
        fkt = fixed_king_target
    else:
        corner = cage.corner
        orientation = "rank" if cage.is_rank_cage else "file"
        frt, fkt = compute_final_targets(corner, orientation)

    if white_rook != frt or white_king != fkt:
        return False

    return cage.corner == corner and king_distance(black_king, corner) <= 1


def shrink_targets(white_rook: chess.Square, black_king: chess.Square) -> Tuple[chess.Square, chess.Square]:
    """
    The two squares next to the rook towards Black:
    one on the rook's file towards Black's rank, and one on the rook's rank towards Black's file.
    """
    rf, rr = chess.square_file(white_rook), chess.square_rank(white_rook)
    kf, kr = chess.square_file(black_king), chess.square_rank(black_king)
    df = 1 if kf > rf else -1
    dr = 1 if kr > rr else -1
    on_file = chess.square(rf, rr + dr)
    on_rank = chess.square(rf + df, rr)
    return on_file, on_rank


def check_q1_corner_opposition(white_king: chess.Square, black_king: chess.Square) -> bool:
    """
    Q1 Corner opposition: Black's king is in a corner and our king is in opposition
    along either bordering edge, with one square between the kings.
    """
    kf, kr = chess.square_file(black_king), chess.square_rank(black_king)
    wf, wr = chess.square_file(white_king), chess.square_rank(white_king)
    for corner in CORNERS:
        cf, cr = chess.square_file(corner), chess.square_rank(corner)
        if (kf, kr) != (cf, cr):
            continue
        df = 1 if cf == 0 else -1
        dr = 1 if cr == 0 else -1
        if (wf, wr) in ((cf + 2 * df, cr), (cf, cr + 2 * dr)):
            return True
    return False


def check_q2_corner_diagonal_and_knight(white_king: chess.Square, black_king: chess.Square) -> bool:
    """
    Q2 Corner diagonal and knight distance: Black's king is in a corner and our king is
    either two squares inward on the diagonal, with one diagonal square between the kings,
    or at one of the two inward knight-distance posts.
    """
    kf, kr = chess.square_file(black_king), chess.square_rank(black_king)
    wf, wr = chess.square_file(white_king), chess.square_rank(white_king)
    for corner in CORNERS:
        cf, cr = chess.square_file(corner), chess.square_rank(corner)
        if (kf, kr) != (cf, cr):
            continue
        df = 1 if cf == 0 else -1
        dr = 1 if cr == 0 else -1
        if (wf, wr) in (
            (cf + 2 * df, cr + 2 * dr),
            (cf + 2 * df, cr + dr),
            (cf + df, cr + 2 * dr),
        ):
            return True
    return False


def check_q3_beside_the_corner(white_king: chess.Square, black_king: chess.Square) -> bool:
    """
    Q3 Beside the corner: Black's king is one square from a corner along an edge and our
    king is either in opposition two squares inward from that edge or at knight distance
    (two squares inward and one square farther along the edge away from the corner).
    """
    kf, kr = chess.square_file(black_king), chess.square_rank(black_king)
    wf, wr = chess.square_file(white_king), chess.square_rank(white_king)
    for corner in CORNERS:
        cf, cr = chess.square_file(corner), chess.square_rank(corner)
        df = 1 if cf == 0 else -1
        dr = 1 if cr == 0 else -1
        # One square from corner along the file edge (f == cf)
        if (kf, kr) == (cf, cr + dr):
            if (wf, wr) in ((cf + 2 * df, cr + dr), (cf + 2 * df, cr + 2 * dr)):
                return True
        # One square from corner along the rank edge (r == cr)
        if (kf, kr) == (cf + df, cr):
            if (wf, wr) in ((cf + df, cr + 2 * dr), (cf + 2 * df, cr + 2 * dr)):
                return True
    return False


def move_forces_mate_in(board: chess.Board, move: chess.Move, max_white_moves: int) -> bool:
    """
    Return True iff playing `move` forces checkmate in at most `max_white_moves`
    White moves (including `move` itself) against all legal Black replies.
    """
    if max_white_moves <= 0:
        return False
    board.push(move)
    if board.is_checkmate():
        board.pop()
        return True
    if max_white_moves == 1 or board.is_game_over():
        board.pop()
        return False

    for reply in board.legal_moves:
        board.push(reply)
        has_forced_mate = any(
            move_forces_mate_in(board, next_move, max_white_moves - 1)
            for next_move in board.legal_moves
        )
        board.pop()
        if not has_forced_mate:
            board.pop()
            return False

    board.pop()
    return True


def find_mating_task_candidates(board: chess.Board, max_white_moves: int) -> List[chess.Move]:
    """Return all legal White moves that force mate in at most `max_white_moves` White moves."""
    return [m for m in board.legal_moves if move_forces_mate_in(board, m, max_white_moves)]


def is_segment_clear(sq1: chess.Square, sq2: chess.Square, occupied: Tuple[chess.Square, ...]) -> bool:
    """
    For two distinct squares sq1 and sq2 sharing a rank or file, check that every square
    after sq1 up to and including sq2 is unoccupied.
    """
    f1, r1 = chess.square_file(sq1), chess.square_rank(sq1)
    f2, r2 = chess.square_file(sq2), chess.square_rank(sq2)
    df = 0 if f1 == f2 else (1 if f2 > f1 else -1)
    dr = 0 if r1 == r2 else (1 if r2 > r1 else -1)
    f, r = f1 + df, r1 + dr
    while True:
        sq = chess.square(f, r)
        if sq in occupied:
            return False
        if f == f2 and r == r2:
            return True
        f += df
        r += dr


@dataclass(frozen=True)
class MethodState:
    """
    Preserves the remembered state required by the instructions across turns:
      - mode:
          'START'       : start of the method (begin at Phase 0)
          'PHASE'       : proceed to `target_phase`, checking entry conditions
          'RULE'        : continue directly at `target_rule` without rechecking phase entry condition
          'AFTER_B4'    : after Black's reply to B4, proceed to phase 3 if there is a cage else continue with B1
          'MATING_TASK' : continue an active mating task with `mating_moves_left` remaining White moves
      - target_phase: phase index (0..5) when mode == 'PHASE'
      - target_rule: rule label when mode == 'RULE' or 'MATING_TASK'
      - mating_moves_left: remaining White moves allowed in the mating task (3, 2, or 1)
      - cage_lost_in_phase3: True when R3 stepped onto a shrink target (losing the cage) prior to R2
      - target_corner, cage_orientation, final_rook_target, final_king_target:
          determined and kept fixed once king and rook are connected and the cage is one line.
    """
    mode: str = "START"
    target_phase: int = 0
    target_rule: Optional[str] = None
    mating_moves_left: int = 0
    cage_lost_in_phase3: bool = False
    target_corner: Optional[chess.Square] = None
    cage_orientation: Optional[str] = None
    final_rook_target: Optional[chess.Square] = None
    final_king_target: Optional[chess.Square] = None


@dataclass(frozen=True)
class SelectionResult:
    """Result of applying the KRK quarter-board method on a White turn."""
    phase: int
    rule: str
    candidates: List[chess.Move]
    next_state_by_move: Dict[chess.Move, MethodState]
    state_before: MethodState


def _ensure_final_targets_fixed(
    state: MethodState,
    white_king: chess.Square,
    white_rook: Optional[chess.Square],
    black_king: chess.Square,
) -> MethodState:
    """
    "Once king and rook are connected and the cage is one line, determine the
    target corner and the two final target squares. These stay fixed while
    building the final cage."
    """
    if state.target_corner is not None and state.cage_orientation is not None:
        return state
    if white_rook is None or not are_connected(white_king, white_rook):
        return state
    cage = find_cage(white_king, white_rook, black_king)
    if cage is None or not cage.is_one_line:
        return state
    orientation = "rank" if cage.is_rank_cage else "file"
    frt, fkt = compute_final_targets(cage.corner, orientation)
    return replace(
        state,
        target_corner=cage.corner,
        cage_orientation=orientation,
        final_rook_target=frt,
        final_king_target=fkt,
    )


def _phase_entry_holds(
    phase: int,
    white_king: chess.Square,
    white_rook: Optional[chess.Square],
    black_king: chess.Square,
    state: MethodState,
) -> bool:
    """Evaluate the `Enter if:` condition for the given phase (0..5)."""
    if phase == 0:
        return True
    if phase == 1:
        # Enter if: our king and rook are not connected.
        return white_rook is None or not are_connected(white_king, white_rook)
    if phase == 2:
        # Enter if: there is no cage.
        return find_cage(white_king, white_rook, black_king) is None
    if phase == 3:
        # Enter if: there is no one-line cage.
        cage = find_cage(white_king, white_rook, black_king)
        return cage is None or not cage.is_one_line
    if phase == 4:
        # Enter if: there is no final cage.
        return not has_final_cage(
            white_king,
            white_rook,
            black_king,
            state.target_corner,
            state.cage_orientation,
            state.final_rook_target,
            state.final_king_target,
        )
    if phase == 5:
        # Enter if: there is the final cage.
        return has_final_cage(
            white_king,
            white_rook,
            black_king,
            state.target_corner,
            state.cage_orientation,
            state.final_rook_target,
            state.final_king_target,
        )
    raise ValueError(f"Invalid phase: {phase}")


def _first_rule_of_phase(phase: int, state: MethodState, cage: Optional[CageInfo]) -> str:
    """Return the starting rule name when entering `phase` from its entry condition."""
    if phase == 0:
        return "Q1"
    if phase == 1:
        return "C1"
    if phase == 2:
        return "B1"
    if phase == 3:
        return "R1"
    if phase == 4:
        orientation = state.cage_orientation
        if orientation is None and cage is not None:
            orientation = "rank" if cage.is_rank_cage else "file"
        return "FR1" if orientation == "rank" else "FF1"
    if phase == 5:
        orientation = state.cage_orientation
        if orientation is None and cage is not None:
            orientation = "rank" if cage.is_rank_cage else "file"
        return "MR1" if orientation == "rank" else "MF1"
    raise ValueError(f"Invalid phase: {phase}")


def select_candidates(
    board: chess.Board,
    state: Optional[MethodState] = None,
) -> SelectionResult:
    """
    Determine the active rule and return all candidate moves allowed by the first
    applicable rule in `instructions.md`, along with the updated MethodState for each move.
    """
    if board.turn != chess.WHITE:
        raise ValueError("Method applies with White to move.")
    if board.is_game_over():
        raise ValueError("Game is already over.")

    if state is None:
        state = MethodState(mode="START")

    white_king, white_rook, black_king = get_pieces(board)
    if white_rook is None:
        raise ValueError("White rook is missing from the board.")

    state = _ensure_final_targets_fixed(state, white_king, white_rook, black_king)

    # 1. If a mating task is already in progress, complete it instead of continuing with another rule or phase.
    if state.mode == "MATING_TASK":
        rule_label = state.target_rule or "Q1"
        cands = find_mating_task_candidates(board, state.mating_moves_left)
        next_state = replace(state, mating_moves_left=state.mating_moves_left - 1)
        phase_num = 0 if rule_label.startswith("Q") else (1 if rule_label == "C1" else 2)
        return SelectionResult(
            phase=phase_num,
            rule=rule_label,
            candidates=cands,
            next_state_by_move={m: next_state for m in cands},
            state_before=state,
        )

    # 2. Resolve post-B4 conditional transition after Black's reply.
    if state.mode == "AFTER_B4":
        if find_cage(white_king, white_rook, black_king) is not None:
            state = replace(state, mode="PHASE", target_phase=3, target_rule=None)
        else:
            state = replace(state, mode="RULE", target_phase=2, target_rule="B1")

    # 3. Determine starting phase and rule.
    if state.mode == "START":
        active_phase = 0
        start_rule = "Q1"
    elif state.mode == "PHASE":
        active_phase = state.target_phase
        while active_phase <= 5:
            state = _ensure_final_targets_fixed(state, white_king, white_rook, black_king)
            if _phase_entry_holds(active_phase, white_king, white_rook, black_king, state):
                break
            active_phase += 1
        if active_phase > 5:
            raise RuntimeError("No phase entry condition held.")
        cage = find_cage(white_king, white_rook, black_king)
        start_rule = _first_rule_of_phase(active_phase, state, cage)
    elif state.mode == "RULE":
        assert state.target_rule is not None
        start_rule = state.target_rule
        active_phase = state.target_phase
        state = _ensure_final_targets_fixed(state, white_king, white_rook, black_king)
    else:
        raise ValueError(f"Unrecognized state mode: {state.mode}")

    # Phase 0 evaluation (if starting in Phase 0)
    if active_phase == 0:
        q_rules = ["Q1", "Q2", "Q3"]
        idx = q_rules.index(start_rule)
        for r_name in q_rules[idx:]:
            applies = (
                (r_name == "Q1" and check_q1_corner_opposition(white_king, black_king))
                or (r_name == "Q2" and check_q2_corner_diagonal_and_knight(white_king, black_king))
                or (r_name == "Q3" and check_q3_beside_the_corner(white_king, black_king))
            )
            if applies:
                cands = find_mating_task_candidates(board, 3)
                next_st = replace(
                    state,
                    mode="MATING_TASK",
                    target_phase=0,
                    target_rule=r_name,
                    mating_moves_left=2,
                )
                return SelectionResult(
                    phase=0,
                    rule=r_name,
                    candidates=cands,
                    next_state_by_move={m: next_st for m in cands},
                    state_before=state,
                )
        # "Otherwise proceed to phase one."
        active_phase = 1
        while active_phase <= 5:
            state = _ensure_final_targets_fixed(state, white_king, white_rook, black_king)
            if _phase_entry_holds(active_phase, white_king, white_rook, black_king, state):
                break
            active_phase += 1
        if active_phase > 5:
            raise RuntimeError("No phase entry condition held after Phase 0.")
        cage = find_cage(white_king, white_rook, black_king)
        start_rule = _first_rule_of_phase(active_phase, state, cage)

    # Evaluate rules within the active phase (1..5) starting at `start_rule`
    if active_phase == 1:
        return _eval_phase1(board, white_king, white_rook, black_king, state, start_rule)
    if active_phase == 2:
        return _eval_phase2(board, white_king, white_rook, black_king, state, start_rule)
    if active_phase == 3:
        return _eval_phase3(board, white_king, white_rook, black_king, state, start_rule)
    if active_phase == 4:
        return _eval_phase4(board, white_king, white_rook, black_king, state, start_rule)
    if active_phase == 5:
        return _eval_phase5(board, white_king, white_rook, black_king, state, start_rule)

    raise RuntimeError(f"Unexpected active_phase: {active_phase}")


def _eval_phase1(
    board: chess.Board,
    white_king: chess.Square,
    white_rook: chess.Square,
    black_king: chess.Square,
    state: MethodState,
    start_rule: str,
) -> SelectionResult:
    rules = ["C1", "C2", "C3", "C4"]
    for rule in rules[rules.index(start_rule) :]:
        if rule == "C1":
            if check_q1_corner_opposition(white_king, black_king):
                cands = find_mating_task_candidates(board, 3)
                if cands:
                    next_st = replace(
                        state,
                        mode="MATING_TASK",
                        target_phase=1,
                        target_rule="C1",
                        mating_moves_left=2,
                    )
                    return SelectionResult(1, "C1", cands, {m: next_st for m in cands}, state)

        elif rule == "C2":
            # If the rook can move to a guarded square, building a cage, do so -
            # Then after any Black move, proceed to phase three.
            cands = []
            next_map: Dict[chess.Move, MethodState] = {}
            for m in board.legal_moves:
                if m.from_square != white_rook:
                    continue
                if not is_guarded_square(white_king, m.to_square):
                    continue
                if find_cage(white_king, m.to_square, black_king) is not None:
                    cands.append(m)
                    st_after = _ensure_final_targets_fixed(
                        replace(state, mode="PHASE", target_phase=3, target_rule=None),
                        white_king,
                        m.to_square,
                        black_king,
                    )
                    next_map[m] = st_after
            if cands:
                return SelectionResult(1, "C2", cands, next_map, state)

        elif rule == "C3":
            # Move the rook to a guarded square - Then after any Black move, proceed to phase two.
            cands = [
                m
                for m in board.legal_moves
                if m.from_square == white_rook and is_guarded_square(white_king, m.to_square)
            ]
            if cands:
                next_st = replace(state, mode="PHASE", target_phase=2, target_rule=None)
                return SelectionResult(1, "C3", cands, {m: next_st for m in cands}, state)

        elif rule == "C4":
            # If no guarded square is one rook move away, choose a guarded target that the rook
            # can reach in two moves: first along a file and then along a rank, or first along
            # a rank and then along a file. The first destination must not be attacked by the
            # black king. Play the first move only - Then after any Black move, continue with C1.
            legal_rook_moves = {m.to_square: m for m in board.legal_moves if m.from_square == white_rook}
            guarded_targets = [sq for sq in chess.SQUARES if is_guarded_square(white_king, sq)]
            rf, rr = chess.square_file(white_rook), chess.square_rank(white_rook)
            first_squares = set()
            for t in guarded_targets:
                tf, tr = chess.square_file(t), chess.square_rank(t)
                if tf == rf or tr == rr:
                    continue
                for mid in (chess.square(rf, tr), chess.square(tf, rr)):
                    if mid not in legal_rook_moves:
                        continue
                    if king_distance(black_king, mid) <= 1:
                        continue
                    if is_segment_clear(mid, t, (white_king, black_king)):
                        first_squares.add(mid)
            cands = [legal_rook_moves[sq] for sq in sorted(first_squares)]
            if cands:
                next_st = replace(state, mode="RULE", target_phase=1, target_rule="C1")
                return SelectionResult(1, "C4", cands, {m: next_st for m in cands}, state)

    raise RuntimeError("Phase 1 failed to produce any candidate move.")


def _eval_phase2(
    board: chess.Board,
    white_king: chess.Square,
    white_rook: chess.Square,
    black_king: chess.Square,
    state: MethodState,
    start_rule: str,
) -> SelectionResult:
    rules = ["B1", "B2", "B3", "B4"]
    for rule in rules[rules.index(start_rule) :]:
        if rule == "B1":
            if check_q1_corner_opposition(white_king, black_king):
                cands = find_mating_task_candidates(board, 3)
                if cands:
                    next_st = replace(
                        state,
                        mode="MATING_TASK",
                        target_phase=2,
                        target_rule="B1",
                        mating_moves_left=2,
                    )
                    return SelectionResult(2, "B1", cands, {m: next_st for m in cands}, state)

        elif rule == "B2":
            # If the rook can move to a guarded square which builds a cage, do so -
            # Then after any Black move, proceed to phase three.
            cands = []
            next_map: Dict[chess.Move, MethodState] = {}
            for m in board.legal_moves:
                if m.from_square != white_rook:
                    continue
                if not is_guarded_square(white_king, m.to_square):
                    continue
                if find_cage(white_king, m.to_square, black_king) is not None:
                    cands.append(m)
                    next_map[m] = _ensure_final_targets_fixed(
                        replace(state, mode="PHASE", target_phase=3, target_rule=None),
                        white_king,
                        m.to_square,
                        black_king,
                    )
            if cands:
                return SelectionResult(2, "B2", cands, next_map, state)

        elif rule == "B3":
            # If our king can move to a square where it guards the rook and creates a cage,
            # play it - Then after any Black move, proceed to phase three.
            cands = []
            next_map = {}
            for m in board.legal_moves:
                if m.from_square != white_king:
                    continue
                if not is_guarded_square(m.to_square, white_rook):
                    continue
                if find_cage(m.to_square, white_rook, black_king) is not None:
                    cands.append(m)
                    next_map[m] = _ensure_final_targets_fixed(
                        replace(state, mode="PHASE", target_phase=3, target_rule=None),
                        m.to_square,
                        white_rook,
                        black_king,
                    )
            if cands:
                return SelectionResult(2, "B3", cands, next_map, state)

        elif rule == "B4":
            # Move the rook one square perpendicular to the rank or file it shares with our king -
            # Then after any Black move, proceed to phase three if there is a cage; otherwise continue with B1.
            rf, rr = chess.square_file(white_rook), chess.square_rank(white_rook)
            wf, wr = chess.square_file(white_king), chess.square_rank(white_king)
            cands = []
            for m in board.legal_moves:
                if m.from_square != white_rook:
                    continue
                tf, tr = chess.square_file(m.to_square), chess.square_rank(m.to_square)
                if rf == wf and tr == rr and abs(tf - rf) == 1:
                    cands.append(m)
                elif rr == wr and tf == rf and abs(tr - rr) == 1:
                    cands.append(m)
            if cands:
                next_st = replace(state, mode="AFTER_B4", target_phase=2, target_rule=None)
                return SelectionResult(2, "B4", cands, {m: next_st for m in cands}, state)

    raise RuntimeError("Phase 2 failed to produce any candidate move.")


def _eval_phase3(
    board: chess.Board,
    white_king: chess.Square,
    white_rook: chess.Square,
    black_king: chess.Square,
    state: MethodState,
    start_rule: str,
) -> SelectionResult:
    rules = ["R1", "R2", "R3", "R4", "R5"]
    current_cage = find_cage(white_king, white_rook, black_king)

    for rule in rules[rules.index(start_rule) :]:
        if rule == "R1":
            # If the rook can move to a guarded square which creates a smaller cage without
            # crossing Black's rank or file, play the move creating the smallest such cage -
            # Then if there is a rank cage or a file cage, after any Black move, proceed to
            # phase four. Otherwise, after any Black move, continue with R1.
            if current_cage is not None:
                scored: List[Tuple[int, chess.Move, CageInfo]] = []
                for m in board.legal_moves:
                    if m.from_square != white_rook:
                        continue
                    if not is_guarded_square(white_king, m.to_square):
                        continue
                    new_cage = find_cage(white_king, m.to_square, black_king)
                    if new_cage is None:
                        continue
                    # Without crossing Black's rank or file -> same corner relative to Black's king
                    if new_cage.corner != current_cage.corner:
                        continue
                    if new_cage.size < current_cage.size:
                        scored.append((new_cage.size, m, new_cage))
                if scored:
                    min_size = min(item[0] for item in scored)
                    cands = [item[1] for item in scored if item[0] == min_size]
                    next_map: Dict[chess.Move, MethodState] = {}
                    for sz, m, nc in scored:
                        if sz != min_size:
                            continue
                        if nc.is_rank_cage or nc.is_file_cage:
                            st_next = _ensure_final_targets_fixed(
                                replace(
                                    state,
                                    mode="PHASE",
                                    target_phase=4,
                                    target_rule=None,
                                    cage_lost_in_phase3=False,
                                ),
                                white_king,
                                m.to_square,
                                black_king,
                            )
                        else:
                            st_next = replace(
                                state,
                                mode="RULE",
                                target_phase=3,
                                target_rule="R1",
                                cage_lost_in_phase3=False,
                            )
                        next_map[m] = st_next
                    return SelectionResult(3, "R1", cands, next_map, state)

        elif rule == "R2":
            # If the cage was lost, play the only rook move to a guarded square that
            # re-establishes it - Then if there is a rank cage or a file cage, after any
            # Black move, proceed to phase four. Otherwise, after any Black move, continue with R1.
            if current_cage is None:
                cands = []
                next_map = {}
                for m in board.legal_moves:
                    if m.from_square != white_rook:
                        continue
                    if not is_guarded_square(white_king, m.to_square):
                        continue
                    new_cage = find_cage(white_king, m.to_square, black_king)
                    if new_cage is not None:
                        cands.append(m)
                        if new_cage.is_rank_cage or new_cage.is_file_cage:
                            st_next = _ensure_final_targets_fixed(
                                replace(
                                    state,
                                    mode="PHASE",
                                    target_phase=4,
                                    target_rule=None,
                                    cage_lost_in_phase3=False,
                                ),
                                white_king,
                                m.to_square,
                                black_king,
                            )
                        else:
                            st_next = replace(
                                state,
                                mode="RULE",
                                target_phase=3,
                                target_rule="R1",
                                cage_lost_in_phase3=False,
                            )
                        next_map[m] = st_next
                if cands:
                    return SelectionResult(3, "R2", cands, next_map, state)

        elif rule == "R3":
            # If our king can move to a shrink target, play it -
            # Then after any Black move, continue with R2.
            targets = shrink_targets(white_rook, black_king)
            cands = [
                m
                for m in board.legal_moves
                if m.from_square == white_king and m.to_square in targets
            ]
            if cands:
                next_st = replace(
                    state,
                    mode="RULE",
                    target_phase=3,
                    target_rule="R2",
                    cage_lost_in_phase3=True,
                )
                return SelectionResult(3, "R3", cands, {m: next_st for m in cands}, state)

        elif rule == "R4":
            # If our king is at king distance one from a shrink target but cannot step onto it
            # because Black attacks it, move to the other square that guards the rook and is
            # also at king distance one from this target - Then after any Black move, continue with R1.
            targets = shrink_targets(white_rook, black_king)
            cands = []
            for st_sq in targets:
                if king_distance(white_king, st_sq) == 1 and king_distance(black_king, st_sq) == 1:
                    for m in board.legal_moves:
                        if m.from_square != white_king:
                            continue
                        if is_guarded_square(m.to_square, white_rook) and king_distance(m.to_square, st_sq) == 1:
                            if m not in cands:
                                cands.append(m)
            if cands:
                next_st = replace(
                    state,
                    mode="RULE",
                    target_phase=3,
                    target_rule="R1",
                    cage_lost_in_phase3=False,
                )
                return SelectionResult(3, "R4", cands, {m: next_st for m in cands}, state)

        elif rule == "R5":
            # Move our king orthogonally to a square that guards the rook -
            # Then after any Black move, continue with R1.
            wf, wr = chess.square_file(white_king), chess.square_rank(white_king)
            cands = [
                m
                for m in board.legal_moves
                if m.from_square == white_king
                and is_guarded_square(m.to_square, white_rook)
                and (chess.square_file(m.to_square) == wf or chess.square_rank(m.to_square) == wr)
            ]
            if cands:
                next_st = replace(
                    state,
                    mode="RULE",
                    target_phase=3,
                    target_rule="R1",
                    cage_lost_in_phase3=False,
                )
                return SelectionResult(3, "R5", cands, {m: next_st for m in cands}, state)

    raise RuntimeError("Phase 3 failed to produce any candidate move.")


def _eval_phase4(
    board: chess.Board,
    white_king: chess.Square,
    white_rook: chess.Square,
    black_king: chess.Square,
    state: MethodState,
    start_rule: str,
) -> SelectionResult:
    state = _ensure_final_targets_fixed(state, white_king, white_rook, black_king)
    current_cage = find_cage(white_king, white_rook, black_king)
    if current_cage is None:
        raise RuntimeError("Phase 4 requires an active one-line cage.")

    orientation = state.cage_orientation or ("rank" if current_cage.is_rank_cage else "file")
    corner = state.target_corner if state.target_corner is not None else current_cage.corner
    frt, fkt = (
        (state.final_rook_target, state.final_king_target)
        if state.final_rook_target is not None and state.final_king_target is not None
        else compute_final_targets(corner, orientation)
    )

    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    frtf, frtr = chess.square_file(frt), chess.square_rank(frt)
    rf, rr = chess.square_file(white_rook), chess.square_rank(white_rook)
    wf, wr = chess.square_file(white_king), chess.square_rank(white_king)
    kf, kr = chess.square_file(black_king), chess.square_rank(black_king)

    if orientation == "rank":
        rules = ["FR1", "FR2", "FR3", "FR4"]
        if start_rule not in rules:
            start_rule = "FR1"
        for rule in rules[rules.index(start_rule) :]:
            if rule == "FR1":
                # If the rook is not on the final rook target and can move along its rank to a
                # guarded square towards the black king, without crossing Black's file, making
                # the cage smaller, do so as far as possible without passing the final rook target -
                # Then after any Black move, continue with FR1.
                if white_rook != frt:
                    scored: List[Tuple[int, chess.Move]] = []
                    for m in board.legal_moves:
                        if m.from_square != white_rook:
                            continue
                        tf, tr = chess.square_file(m.to_square), chess.square_rank(m.to_square)
                        if tr != rr or not is_guarded_square(white_king, m.to_square):
                            continue
                        new_cage = find_cage(white_king, m.to_square, black_king)
                        if new_cage is None or new_cage.corner != corner:
                            continue
                        if new_cage.size < current_cage.size and abs(tf - cf) >= abs(frtf - cf):
                            scored.append((new_cage.size, m))
                    if scored:
                        min_sz = min(item[0] for item in scored)
                        cands = [item[1] for item in scored if item[0] == min_sz]
                        next_st = replace(state, mode="RULE", target_phase=4, target_rule="FR1")
                        return SelectionResult(4, "FR1", cands, {m: next_st for m in cands}, state)

            elif rule == "FR2":
                # If the rook is on the final rook target and our king can move onto the
                # final king target, do so - Then after any Black move, proceed to phase five.
                if white_rook == frt:
                    cands = [
                        m
                        for m in board.legal_moves
                        if m.from_square == white_king and m.to_square == fkt
                    ]
                    if cands:
                        next_st = replace(state, mode="PHASE", target_phase=5, target_rule=None)
                        return SelectionResult(4, "FR2", cands, {m: next_st for m in cands}, state)

            elif rule == "FR3":
                # If the kings share a file with one square between them, move our king onto
                # the rook's file, guarding the rook - Then after any Black move, continue with FR1.
                if wf == kf and abs(wr - kr) == 2:
                    cands = [
                        m
                        for m in board.legal_moves
                        if m.from_square == white_king
                        and chess.square_file(m.to_square) == rf
                        and is_guarded_square(m.to_square, white_rook)
                    ]
                    if cands:
                        next_st = replace(state, mode="RULE", target_phase=4, target_rule="FR1")
                        return SelectionResult(4, "FR3", cands, {m: next_st for m in cands}, state)

            elif rule == "FR4":
                # Among the squares our king can move to that guard the rook and are outside
                # the cage, move to the square nearest the final king target by king distance -
                # Then after any Black move, continue with FR1.
                scored_k: List[Tuple[int, chess.Move]] = []
                for m in board.legal_moves:
                    if m.from_square != white_king:
                        continue
                    if not is_guarded_square(m.to_square, white_rook):
                        continue
                    if current_cage.contains(m.to_square):
                        continue
                    scored_k.append((king_distance(m.to_square, fkt), m))
                if scored_k:
                    min_dist = min(item[0] for item in scored_k)
                    cands = [item[1] for item in scored_k if item[0] == min_dist]
                    next_st = replace(state, mode="RULE", target_phase=4, target_rule="FR1")
                    return SelectionResult(4, "FR4", cands, {m: next_st for m in cands}, state)

    else:
        rules = ["FF1", "FF2", "FF3", "FF4"]
        if start_rule not in rules:
            start_rule = "FF1"
        for rule in rules[rules.index(start_rule) :]:
            if rule == "FF1":
                # If the rook is not on the final rook target and can move along its file to a
                # guarded square towards the black king, without crossing Black's rank, making
                # the cage smaller, do so as far as possible without passing the final rook target -
                # Then after any Black move, continue with FF1.
                if white_rook != frt:
                    scored = []
                    for m in board.legal_moves:
                        if m.from_square != white_rook:
                            continue
                        tf, tr = chess.square_file(m.to_square), chess.square_rank(m.to_square)
                        if tf != rf or not is_guarded_square(white_king, m.to_square):
                            continue
                        new_cage = find_cage(white_king, m.to_square, black_king)
                        if new_cage is None or new_cage.corner != corner:
                            continue
                        if new_cage.size < current_cage.size and abs(tr - cr) >= abs(frtr - cr):
                            scored.append((new_cage.size, m))
                    if scored:
                        min_sz = min(item[0] for item in scored)
                        cands = [item[1] for item in scored if item[0] == min_sz]
                        next_st = replace(state, mode="RULE", target_phase=4, target_rule="FF1")
                        return SelectionResult(4, "FF1", cands, {m: next_st for m in cands}, state)

            elif rule == "FF2":
                # If the rook is on the final rook target and our king can move onto the
                # final king target, do so - Then after any Black move, proceed to phase five.
                if white_rook == frt:
                    cands = [
                        m
                        for m in board.legal_moves
                        if m.from_square == white_king and m.to_square == fkt
                    ]
                    if cands:
                        next_st = replace(state, mode="PHASE", target_phase=5, target_rule=None)
                        return SelectionResult(4, "FF2", cands, {m: next_st for m in cands}, state)

            elif rule == "FF3":
                # If the kings share a rank with one square between them, move our king onto
                # the rook's rank, guarding the rook - Then after any Black move, continue with FF1.
                if wr == kr and abs(wf - kf) == 2:
                    cands = [
                        m
                        for m in board.legal_moves
                        if m.from_square == white_king
                        and chess.square_rank(m.to_square) == rr
                        and is_guarded_square(m.to_square, white_rook)
                    ]
                    if cands:
                        next_st = replace(state, mode="RULE", target_phase=4, target_rule="FF1")
                        return SelectionResult(4, "FF3", cands, {m: next_st for m in cands}, state)

            elif rule == "FF4":
                # Among the squares our king can move to that guard the rook and are outside
                # the cage, move to the square nearest the final king target by king distance -
                # Then after any Black move, continue with FF1.
                scored_k = []
                for m in board.legal_moves:
                    if m.from_square != white_king:
                        continue
                    if not is_guarded_square(m.to_square, white_rook):
                        continue
                    if current_cage.contains(m.to_square):
                        continue
                    scored_k.append((king_distance(m.to_square, fkt), m))
                if scored_k:
                    min_dist = min(item[0] for item in scored_k)
                    cands = [item[1] for item in scored_k if item[0] == min_dist]
                    next_st = replace(state, mode="RULE", target_phase=4, target_rule="FF1")
                    return SelectionResult(4, "FF4", cands, {m: next_st for m in cands}, state)

    raise RuntimeError("Phase 4 failed to produce any candidate move.")


def _eval_phase5(
    board: chess.Board,
    white_king: chess.Square,
    white_rook: chess.Square,
    black_king: chess.Square,
    state: MethodState,
    start_rule: str,
) -> SelectionResult:
    state = _ensure_final_targets_fixed(state, white_king, white_rook, black_king)
    current_cage = find_cage(white_king, white_rook, black_king)
    orientation = state.cage_orientation
    corner = state.target_corner
    if (orientation is None or corner is None) and current_cage is not None:
        orientation = "rank" if current_cage.is_rank_cage else "file"
        corner = current_cage.corner
    if orientation is None or corner is None:
        raise RuntimeError("Phase 5 requires known target corner and cage orientation.")

    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    rf, rr = chess.square_file(white_rook), chess.square_rank(white_rook)
    kf, kr = chess.square_file(black_king), chess.square_rank(black_king)
    df = 1 if cf == 0 else -1
    dr = 1 if cr == 0 else -1

    if orientation == "rank":
        rules = ["MR1", "MR2"]
        if start_rule not in rules:
            start_rule = "MR1"
        for rule in rules[rules.index(start_rule) :]:
            if rule == "MR1":
                # The black king is in the target corner: move the rook along its file
                # onto the black king's edge rank. That is mate.
                if black_king == corner:
                    target_sq = chess.square(rf, kr)
                    cands = [
                        m
                        for m in board.legal_moves
                        if m.from_square == white_rook and m.to_square == target_sq
                    ]
                    if cands:
                        return SelectionResult(5, "MR1", cands, {m: state for m in cands}, state)
            elif rule == "MR2":
                # The black king is on the other square of the final cage: move the rook
                # one square along its file away from the edge - Then after any Black move, play MR1.
                other_sq = chess.square(cf + df, cr)
                if black_king == other_sq:
                    target_sq = chess.square(rf, rr + dr)
                    cands = [
                        m
                        for m in board.legal_moves
                        if m.from_square == white_rook and m.to_square == target_sq
                    ]
                    if cands:
                        next_st = replace(state, mode="RULE", target_phase=5, target_rule="MR1")
                        return SelectionResult(5, "MR2", cands, {m: next_st for m in cands}, state)
    else:
        rules = ["MF1", "MF2"]
        if start_rule not in rules:
            start_rule = "MF1"
        for rule in rules[rules.index(start_rule) :]:
            if rule == "MF1":
                # The black king is in the target corner: move the rook along its rank
                # onto the black king's edge file. That is mate.
                if black_king == corner:
                    target_sq = chess.square(kf, rr)
                    cands = [
                        m
                        for m in board.legal_moves
                        if m.from_square == white_rook and m.to_square == target_sq
                    ]
                    if cands:
                        return SelectionResult(5, "MF1", cands, {m: state for m in cands}, state)
            elif rule == "MF2":
                # The black king is on the other square of the final cage: move the rook
                # one square along its rank away from the edge - Then after any Black move, play MF1.
                other_sq = chess.square(cf, cr + dr)
                if black_king == other_sq:
                    target_sq = chess.square(rf + df, rr)
                    cands = [
                        m
                        for m in board.legal_moves
                        if m.from_square == white_rook and m.to_square == target_sq
                    ]
                    if cands:
                        next_st = replace(state, mode="RULE", target_phase=5, target_rule="MF1")
                        return SelectionResult(5, "MF2", cands, {m: next_st for m in cands}, state)

    raise RuntimeError("Phase 5 failed to produce any candidate move.")


def play_game(
    fen: str,
    seed: int = 0,
    max_white_moves: int = 50,
) -> List[Dict[str, object]]:
    """
    Play a complete game from `fen` using the KRK quarter-board method for White,
    recording the selecting rule and full candidate list on each White turn.
    """
    rng = random.Random(seed)
    board = chess.Board(fen)
    state = MethodState(mode="START")
    history: List[Dict[str, object]] = []
    move_number = 1

    while not board.is_game_over() and move_number <= max_white_moves:
        res = select_candidates(board, state)
        chosen_move = rng.choice(res.candidates)
        san_move = board.san(chosen_move)
        cand_sans = [board.san(m) for m in res.candidates]
        board.push(chosen_move)
        state = res.next_state_by_move[chosen_move]

        black_san: Optional[str] = None
        if not board.is_game_over():
            black_moves = list(board.legal_moves)
            black_choice = rng.choice(black_moves)
            black_san = board.san(black_choice)
            board.push(black_choice)

        history.append(
            {
                "move_number": move_number,
                "phase": res.phase,
                "rule": res.rule,
                "candidates_uci": [m.uci() for m in res.candidates],
                "candidates_san": cand_sans,
                "white_move_uci": chosen_move.uci(),
                "white_move_san": san_move,
                "black_move_san": black_san,
                "fen_after": board.fen(),
            }
        )
        move_number += 1

    return history


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the KRK quarter-board method on a chess position."
    )
    parser.add_argument(
        "--fen",
        type=str,
        default="8/8/8/4k3/8/8/8/R6K w - - 0 1",
        help="Starting FEN string (White to move, KR vs k).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=0,
        help="Random seed for breaking ties among permitted candidates and Black replies.",
    )
    parser.add_argument(
        "--candidates-only",
        action="store_true",
        help="Only print the selecting rule and permitted candidates for the given FEN.",
    )
    args = parser.parse_args()

    board = chess.Board(args.fen)
    if args.candidates_only:
        res = select_candidates(board)
        print(f"FEN: {args.fen}")
        print(f"Phase: {res.phase}")
        print(f"Selecting rule: {res.rule}")
        print(
            "Candidates: "
            + ", ".join(f"{board.san(m)} ({m.uci()})" for m in res.candidates)
        )
        return

    print(f"Starting FEN: {args.fen}\n")
    history = play_game(args.fen, seed=args.seed)
    for step in history:
        cands_str = ", ".join(step["candidates_san"])  # type: ignore[arg-type]
        black_str = f" {step['black_move_san']}" if step["black_move_san"] else ""
        print(
            f"{step['move_number']:2d}. {step['white_move_san']:<5} "
            f"[{step['rule']} (Phase {step['phase']}); candidates: {cands_str}]"
            f"{black_str}"
        )

    final_board = chess.Board(str(history[-1]["fen_after"])) if history else board
    print(f"\nResult: {final_board.result()} (checkmate={final_board.is_checkmate()})")


if __name__ == "__main__":
    main()
