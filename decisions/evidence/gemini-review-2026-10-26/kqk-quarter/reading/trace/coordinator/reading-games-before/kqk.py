#!/usr/bin/env python3
"""Independent literal implementation of the KQK quarter-board method.

Uses `/work/chess` (python-chess 1.11.2) strictly for board representation,
legal move generation, and terminal state (checkmate/stalemate) detection.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import json
import os
import sys
from typing import Any, Callable, Dict, List, Optional, Tuple

# Ensure /work is on sys.path so /work/chess is importable.
_WORK_DIR = os.path.dirname(os.path.abspath(__file__))
if _WORK_DIR not in sys.path:
    sys.path.insert(0, _WORK_DIR)

import chess  # type: ignore


# ---------------------------------------------------------------------------
# Constants and Finishing Squares Table (from instructions.md lines 73-82)
# ---------------------------------------------------------------------------

CORNERS: Tuple[chess.Square, ...] = (
    chess.A8,
    chess.H8,
    chess.A1,
    chess.H1,
)

CORNER_NAMES: Dict[chess.Square, str] = {
    chess.A8: "a8",
    chess.H8: "h8",
    chess.A1: "a1",
    chess.H1: "h1",
}

NAME_TO_CORNER: Dict[str, chess.Square] = {v: k for k, v in CORNER_NAMES.items()}


@dataclass(frozen=True)
class FinishingRow:
    corner: chess.Square
    cage_lock_square: chess.Square
    support_mating_square: chess.Square
    mating_square: chess.Square


FINISHING_TABLE: Tuple[FinishingRow, ...] = (
    FinishingRow(chess.A8, chess.D7, chess.B6, chess.B7),
    FinishingRow(chess.A8, chess.B5, chess.C7, chess.B7),
    FinishingRow(chess.H8, chess.E7, chess.G6, chess.G7),
    FinishingRow(chess.H8, chess.G5, chess.F7, chess.G7),
    FinishingRow(chess.A1, chess.D2, chess.B3, chess.B2),
    FinishingRow(chess.A1, chess.B4, chess.C2, chess.B2),
    FinishingRow(chess.H1, chess.E2, chess.G3, chess.G2),
    FinishingRow(chess.H1, chess.G4, chess.F2, chess.G2),
)

PHASE_ORDER: Tuple[str, ...] = (
    "ZERO_A",
    "ZERO_B",
    "ONE",
    "TWO",
    "THREE",
    "FOUR",
    "FIVE",
)

PHASE_TITLES: Dict[str, str] = {
    "ZERO_A": "Phase zero A: corner opposition",
    "ZERO_B": "Phase zero B: corner finish",
    "ONE": "Phase one: build the queen quarter cage",
    "TWO": "Phase two: shrink the queen quarter cage as much as possible",
    "THREE": "Phase three: reduce the queen quarter cage to one line",
    "FOUR": "Phase four: reach the final cage",
    "FIVE": "Phase five: mate",
}

PHASE_RULES: Dict[str, Tuple[str, ...]] = {
    "ZERO_A": ("ZA1",),
    "ZERO_B": ("ZB1", "ZB2", "ZB3", "ZB4", "ZB5"),
    "ONE": ("B1", "B2", "B3", "B4"),
    "TWO": ("A1",),
    "THREE": ("R1", "R2", "R3", "R4"),
    "FOUR": ("L1", "L2", "L3"),
    "FIVE": ("M1", "M2"),
}

RULE_TO_PHASE: Dict[str, str] = {
    rule: phase for phase, rules in PHASE_RULES.items() for rule in rules
}

SINGLE_MOVE_CLAIMED_RULES: frozenset[str] = frozenset(
    {"ZB1", "ZB2", "ZB3", "ZB5", "R1", "L1", "L2", "M2"}
)


# ---------------------------------------------------------------------------
# Method Memory / State and Result Data Structures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MethodState:
    """Explicit method memory preserved across half-moves.

    mode:
      - 'initial': start of method; check phases in order starting from ZERO_A.
      - 'proceed_phase': check entry condition of `target_phase`, skipping forward
        through subsequent phases if false.
      - 'continue_rule': continue directly at `target_rule` without rechecking
        any phase entry condition, checking rules in order within that phase.
      - 'terminated': game/method ended according to rule text (e.g., ZA1, ZB5, A1 mate, M2).
    starting_corner:
      - Corner name ('a8', 'h8', 'a1', 'h1') remembered when Phase zero B begins
        (and explicitly noted in ZB2 for ZB3).
    """

    mode: str = "initial"
    target_phase: Optional[str] = None
    target_rule: Optional[str] = None
    starting_corner: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "target_phase": self.target_phase,
            "target_rule": self.target_rule,
            "starting_corner": self.starting_corner,
        }

    @staticmethod
    def from_dict(data: Optional[Dict[str, Any]]) -> "MethodState":
        if not data:
            return MethodState()
        return MethodState(
            mode=data.get("mode", "initial"),
            target_phase=data.get("target_phase"),
            target_rule=data.get("target_rule"),
            starting_corner=data.get("starting_corner"),
        )


@dataclass
class RuleDiagnostic:
    """Diagnostic record for each rule checked during move selection.

    Distinguishes:
      - 'condition_false': the rule's stated applicability condition does not hold.
      - 'condition_true_no_move': the rule's condition holds (or the rule is unconditional),
        but no legal move satisfies the move specification.
      - 'supplied_candidates': the rule matched and supplied >= 1 legal candidate move.
    """

    rule: str
    phase: str
    status: str  # 'condition_false' | 'condition_true_no_move' | 'supplied_candidates'
    condition_holds: bool
    candidate_ucis: List[str] = field(default_factory=list)
    detail: str = ""


@dataclass
class CandidateMove:
    """A single permitted candidate move and its continuation behavior."""

    uci: str
    san: str
    selecting_rule: str
    phase: str
    delivers_mate: bool
    delivers_stalemate: bool
    continuation_description: str
    # For fixed continuations, next_state is independent of Black's reply;
    # for B2 ("if there is a queen quarter cage, proceed to phase two. Otherwise, continue with B1"),
    # state_after_black_reply(board_after_black) computes the exact state after Black's move.
    continuation_type: str  # 'terminal' | 'proceed_phase' | 'continue_rule' | 'b2_conditional'
    continuation_target: Optional[str] = None
    starting_corner: Optional[str] = None
    deep_red_mismatch: bool = False
    deep_red_reason: Optional[str] = None


@dataclass
class SelectionResult:
    """Complete result of applying the method selector to a position + MethodState."""

    fen: str
    input_state: MethodState
    active_phase: Optional[str]
    selecting_rule: Optional[str]
    single_move_claimed: bool
    single_move_violation: Optional[str]
    is_instruction_gap: bool
    gap_type: Optional[str]
    gap_reason: Optional[str]
    candidates: List[CandidateMove]
    diagnostics: List[RuleDiagnostic]
    cage_info: Optional[Dict[str, Any]]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "fen": self.fen,
            "input_state": self.input_state.to_dict(),
            "active_phase": self.active_phase,
            "selecting_rule": self.selecting_rule,
            "single_move_claimed": self.single_move_claimed,
            "single_move_violation": self.single_move_violation,
            "is_instruction_gap": self.is_instruction_gap,
            "gap_type": self.gap_type,
            "gap_reason": self.gap_reason,
            "candidates": [asdict(c) for c in self.candidates],
            "diagnostics": [asdict(d) for d in self.diagnostics],
            "cage_info": self.cage_info,
        }


# ---------------------------------------------------------------------------
# Geometric and Terminology Helpers ("The words", instructions.md lines 9-88)
# ---------------------------------------------------------------------------

def get_pieces(board: chess.Board) -> Tuple[chess.Square, chess.Square, chess.Square]:
    """Return (wk, wq, bk) squares. Raises ValueError if not a KQK position."""
    wk_squares = list(board.pieces(chess.KING, chess.WHITE))
    wq_squares = list(board.pieces(chess.QUEEN, chess.WHITE))
    bk_squares = list(board.pieces(chess.KING, chess.BLACK))
    if len(wk_squares) != 1 or len(wq_squares) != 1 or len(bk_squares) != 1:
        raise ValueError(f"Expected exactly WK, WQ, BK; got FEN {board.fen()}")
    if len(board.piece_map()) != 3:
        raise ValueError(f"Expected 3 pieces total; got FEN {board.fen()}")
    return wk_squares[0], wq_squares[0], bk_squares[0]


def king_distance(sq1: chess.Square, sq2: chess.Square) -> int:
    """King distance (Chebyshev distance): max(|file1 - file2|, |rank1 - rank2|)."""
    f1, r1 = chess.square_file(sq1), chess.square_rank(sq1)
    f2, r2 = chess.square_file(sq2), chess.square_rank(sq2)
    return max(abs(f1 - f2), abs(r1 - r2))


def in_opposition(wk: chess.Square, bk: chess.Square) -> bool:
    """Opposition: The kings share a rank or file with one square between them."""
    f1, r1 = chess.square_file(wk), chess.square_rank(wk)
    f2, r2 = chess.square_file(bk), chess.square_rank(bk)
    return (f1 == f2 and abs(r1 - r2) == 2) or (r1 == r2 and abs(f1 - f2) == 2)


def guarded_by_wk(sq: chess.Square, wk: chess.Square) -> bool:
    """Square guarded by our king: A square next to our king, including diagonally."""
    return king_distance(sq, wk) == 1


def attacked_by_bk(sq: chess.Square, bk: chess.Square) -> bool:
    """Whether Black's king attacks `sq` (i.e. king_distance(sq, bk) == 1)."""
    return king_distance(sq, bk) == 1


def safe_queen_destination(sq: chess.Square, wk: chess.Square, bk: chess.Square) -> bool:
    """'a square guarded by our king or a square not attacked by Black'."""
    return guarded_by_wk(sq, wk) or (not attacked_by_bk(sq, bk))


def is_knight_distance(sq1: chess.Square, sq2: chess.Square) -> bool:
    """Queen knight distance: 2 along rank and 1 along file, or 2 along file and 1 along rank."""
    df = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dr = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return (df == 2 and dr == 1) or (df == 1 and dr == 2)


def is_queen_line_move(src: chess.Square, dst: chess.Square) -> bool:
    """Whether `dst` is along `src`'s rank, file, or diagonal (and dst != src)."""
    if src == dst:
        return False
    df = abs(chess.square_file(src) - chess.square_file(dst))
    dr = abs(chess.square_rank(src) - chess.square_rank(dst))
    return df == 0 or dr == 0 or df == dr


def is_orthogonal_move(src: chess.Square, dst: chess.Square) -> bool:
    """Whether `dst` is along `src`'s rank or file (and dst != src)."""
    if src == dst:
        return False
    df = abs(chess.square_file(src) - chess.square_file(dst))
    dr = abs(chess.square_rank(src) - chess.square_rank(dst))
    return df == 0 or dr == 0


def is_diagonal_move(src: chess.Square, dst: chess.Square) -> bool:
    """Whether `dst` is along a diagonal from `src` (and dst != src)."""
    if src == dst:
        return False
    df = abs(chess.square_file(src) - chess.square_file(dst))
    dr = abs(chess.square_rank(src) - chess.square_rank(dst))
    return df == dr


def square_in_block(sq: chess.Square, c1: chess.Square, c2: chess.Square) -> bool:
    """Whether `sq` lies inside the inclusive rectangular block with opposite corners c1, c2."""
    f, r = chess.square_file(sq), chess.square_rank(sq)
    f_min, f_max = min(chess.square_file(c1), chess.square_file(c2)), max(
        chess.square_file(c1), chess.square_file(c2)
    )
    r_min, r_max = min(chess.square_rank(c1), chess.square_rank(c2)), max(
        chess.square_rank(c1), chess.square_rank(c2)
    )
    return f_min <= f <= f_max and r_min <= r <= r_max


@dataclass(frozen=True)
class CageInfo:
    """Complete geometric and finishing-table attributes of a Queen quarter cage."""

    corner: chess.Square
    corner_name: str
    queen_sq: chess.Square
    queen_name: str
    size: int
    interior_files: int
    interior_ranks: int
    is_one_rank: bool
    is_one_file: bool
    is_one_line: bool
    is_final: bool
    shrink_targets: Tuple[chess.Square, ...]
    cage_lock_square: Optional[chess.Square]
    support_mating_square: Optional[chess.Square]
    mating_square: chess.Square

    def contains_square(self, sq: chess.Square) -> bool:
        return square_in_block(sq, self.corner, self.queen_sq)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "corner": self.corner_name,
            "queen": self.queen_name,
            "size": self.size,
            "interior_files": self.interior_files,
            "interior_ranks": self.interior_ranks,
            "is_one_rank": self.is_one_rank,
            "is_one_file": self.is_one_file,
            "is_one_line": self.is_one_line,
            "is_final": self.is_final,
            "shrink_targets": [chess.square_name(s) for s in self.shrink_targets],
            "cage_lock_square": (
                chess.square_name(self.cage_lock_square)
                if self.cage_lock_square is not None
                else None
            ),
            "support_mating_square": (
                chess.square_name(self.support_mating_square)
                if self.support_mating_square is not None
                else None
            ),
            "mating_square": chess.square_name(self.mating_square),
        }


def get_cage_for_corner(
    wk: chess.Square, wq: chess.Square, bk: chess.Square, corner: chess.Square
) -> Optional[CageInfo]:
    """Check if `corner` and `wq` form a queen quarter cage; return CageInfo if so."""
    fq, rq = chess.square_file(wq), chess.square_rank(wq)
    fbk, rbk = chess.square_file(bk), chess.square_rank(bk)
    fc, rc = chess.square_file(corner), chess.square_rank(corner)

    # 1. Black's king occupies a square of the block that is not on the queen's rank or file.
    if not square_in_block(bk, corner, wq):
        return None
    if fbk == fq or rbk == rq:
        return None

    # 2. Our king is outside the whole block.
    if square_in_block(wk, corner, wq):
        return None

    # 3. The queen is not a knight's move from the block's corner.
    if is_knight_distance(wq, corner):
        return None

    interior_files = abs(fq - fc)
    interior_ranks = abs(rq - rc)
    size = (interior_files + 1) * (interior_ranks + 1)

    is_one_rank = interior_ranks == 1
    is_one_file = interior_files == 1
    is_one_line = is_one_rank or is_one_file

    # Queen shrink targets:
    # "The squares next to the queen towards Black that reduce a dimension still larger than one:
    # the square on the queen's rank when more than one interior file remains, and the square on
    # its file when more than one interior rank remains. There may be one or two targets."
    step_f = 1 if fc > fq else -1
    step_r = 1 if rc > rq else -1
    targets: List[chess.Square] = []
    if interior_files > 1:
        targets.append(chess.square(fq + step_f, rq))
    if interior_ranks > 1:
        targets.append(chess.square(fq, rq + step_r))

    # Finishing squares:
    corner_rows = [row for row in FINISHING_TABLE if row.corner == corner]
    mating_sq = corner_rows[0].mating_square
    is_final = any(row.cage_lock_square == wq for row in corner_rows)

    cage_lock_sq: Optional[chess.Square] = None
    support_mating_sq: Optional[chess.Square] = None
    if is_final:
        for row in corner_rows:
            if row.cage_lock_square == wq:
                cage_lock_sq = row.cage_lock_square
                support_mating_sq = row.support_mating_square
                break
    elif is_one_line:
        # "Cage lock square of a one-line cage. For a one-rank cage, the cage lock square of its
        # corner on the queen's rank. For a one-file cage, the one on the queen's file."
        for row in corner_rows:
            if is_one_rank and chess.square_rank(row.cage_lock_square) == rq:
                cage_lock_sq = row.cage_lock_square
                support_mating_sq = row.support_mating_square
                break
            if is_one_file and chess.square_file(row.cage_lock_square) == fq:
                cage_lock_sq = row.cage_lock_square
                support_mating_sq = row.support_mating_square
                break

    return CageInfo(
        corner=corner,
        corner_name=CORNER_NAMES[corner],
        queen_sq=wq,
        queen_name=chess.square_name(wq),
        size=size,
        interior_files=interior_files,
        interior_ranks=interior_ranks,
        is_one_rank=is_one_rank,
        is_one_file=is_one_file,
        is_one_line=is_one_line,
        is_final=is_final,
        shrink_targets=tuple(targets),
        cage_lock_square=cage_lock_sq,
        support_mating_square=support_mating_sq,
        mating_square=mating_sq,
    )


def get_queen_quarter_cage(board: chess.Board) -> Optional[CageInfo]:
    """Return the current Queen quarter cage if one exists, else None.

    Because the four corner blocks from WQ only intersect on WQ's rank and file
    (where BK cannot stand in a cage), at most one corner can form a cage.
    """
    wk, wq, bk = get_pieces(board)
    for corner in CORNERS:
        cage = get_cage_for_corner(wk, wq, bk, corner)
        if cage is not None:
            return cage
    return None


def get_empty_edge_lines(wk: chess.Square, bk: chess.Square) -> List[Tuple[str, int]]:
    """Empty edge line: rank 1, rank 8, a-file, or h-file with neither king standing on it."""
    fwk, rwk = chess.square_file(wk), chess.square_rank(wk)
    fbk, rbk = chess.square_file(bk), chess.square_rank(bk)
    lines: List[Tuple[str, int]] = []
    if rwk != 0 and rbk != 0:
        lines.append(("rank", 0))  # rank 1
    if rwk != 7 and rbk != 7:
        lines.append(("rank", 7))  # rank 8
    if fwk != 0 and fbk != 0:
        lines.append(("file", 0))  # a-file
    if fwk != 7 and fbk != 7:
        lines.append(("file", 7))  # h-file
    return lines


def square_on_edge_lines(sq: chess.Square, lines: List[Tuple[str, int]]) -> bool:
    f, r = chess.square_file(sq), chess.square_rank(sq)
    for kind, idx in lines:
        if kind == "rank" and r == idx:
            return True
        if kind == "file" and f == idx:
            return True
    return False


# ---------------------------------------------------------------------------
# Phase Entry Conditions and Helper Builders
# ---------------------------------------------------------------------------

def make_candidate(
    board: chess.Board,
    move: chess.Move,
    rule: str,
    phase: str,
    continuation_description: str,
    continuation_type: str,
    continuation_target: Optional[str] = None,
    starting_corner: Optional[str] = None,
) -> CandidateMove:
    san = board.san(move)
    b2 = board.copy(stack=False)
    b2.push(move)
    delivers_mate = b2.is_checkmate()
    delivers_stalemate = b2.is_stalemate()

    # Check DEEP RED: if the rule states "Then after any Black move, continue/proceed..."
    # (i.e. continuation_type != 'terminal'), but White's move ends the game (mate or stalemate).
    deep_red_mismatch = False
    deep_red_reason: Optional[str] = None
    if continuation_type != "terminal" and (delivers_mate or delivers_stalemate):
        deep_red_mismatch = True
        outcome_str = "checkmate" if delivers_mate else "stalemate"
        deep_red_reason = (
            f"Rule {rule} specifies continuation '{continuation_description}', "
            f"but move {move.uci()} ({san}) terminates the game immediately by {outcome_str}."
        )
    elif continuation_type == "terminal" and not delivers_mate:
        deep_red_mismatch = True
        deep_red_reason = (
            f"Rule {rule} states terminal checkmate ('{continuation_description}'), "
            f"but move {move.uci()} ({san}) does not deliver checkmate."
        )

    return CandidateMove(
        uci=move.uci(),
        san=san,
        selecting_rule=rule,
        phase=phase,
        delivers_mate=delivers_mate,
        delivers_stalemate=delivers_stalemate,
        continuation_description=continuation_description,
        continuation_type=continuation_type,
        continuation_target=continuation_target,
        starting_corner=starting_corner,
        deep_red_mismatch=deep_red_mismatch,
        deep_red_reason=deep_red_reason,
    )


def can_shrink_cage_in_phase_two(board: chess.Board, cage: CageInfo) -> bool:
    """Phase two entry check: 'there is a queen quarter cage and a queen move to a square
    guarded by our king or a square not attacked by Black can make a smaller queen quarter
    cage with the same corner.'"""
    wk, wq, bk = get_pieces(board)
    for move in board.legal_moves:
        if move.from_square != wq:
            continue
        dst = move.to_square
        if not is_queen_line_move(wq, dst):
            continue
        if not safe_queen_destination(dst, wk, bk):
            continue
        new_cage = get_cage_for_corner(wk, dst, bk, cage.corner)
        if new_cage is not None and new_cage.size < cage.size:
            return True
    return False


def check_phase_entry(board: chess.Board, phase: str) -> Tuple[bool, str]:
    """Return (holds, explanation) for the entry condition of `phase`."""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)

    if phase == "ZERO_A":
        # "Enter if: Black's king is in a corner and the kings are in opposition."
        holds = (bk in CORNERS) and in_opposition(wk, bk)
        return holds, f"bk_in_corner={bk in CORNERS}, in_opposition={in_opposition(wk, bk)}"

    if phase == "ZERO_B":
        # "Enter if: Black's king is in a corner and our queen is at knight distance from Black."
        holds = (bk in CORNERS) and is_knight_distance(wq, bk)
        return holds, f"bk_in_corner={bk in CORNERS}, q_knight_dist={is_knight_distance(wq, bk)}"

    if phase == "ONE":
        # "Enter if: there is no queen quarter cage."
        holds = cage is None
        return holds, f"has_cage={cage is not None}"

    if phase == "TWO":
        # "Enter if: there is a queen quarter cage and a queen move to a square guarded by our
        # king or a square not attacked by Black can make a smaller queen quarter cage with the
        # same corner."
        if cage is None:
            return False, "has_cage=False"
        can_shrink = can_shrink_cage_in_phase_two(board, cage)
        return can_shrink, f"has_cage=True, can_shrink_same_corner={can_shrink}"

    if phase == "THREE":
        # "Enter if: there is no one-line cage."
        holds = (cage is None) or (not cage.is_one_line)
        return holds, f"has_one_line_cage={cage is not None and cage.is_one_line}"

    if phase == "FOUR":
        # "Enter if: there is a one-line cage that is not the final cage."
        holds = (cage is not None) and cage.is_one_line and (not cage.is_final)
        return (
            holds,
            f"is_one_line={cage is not None and cage.is_one_line}, "
            f"is_final={cage is not None and cage.is_final}",
        )

    if phase == "FIVE":
        # "Enter if: the final cage is present."
        holds = (cage is not None) and cage.is_final
        return holds, f"is_final={holds}"

    raise ValueError(f"Unknown phase: {phase}")


# ---------------------------------------------------------------------------
# Phase zero A and Phase zero B Rule Evaluators
# ---------------------------------------------------------------------------

def eval_ZA1(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """ZA1 Corner opposition mate: 'Play any mate in one.'"""
    cands: List[CandidateMove] = []
    for move in board.legal_moves:
        b2 = board.copy(stack=False)
        b2.push(move)
        if b2.is_checkmate():
            cands.append(
                make_candidate(
                    board,
                    move,
                    "ZA1",
                    "ZERO_A",
                    "Exit state: mate.",
                    "terminal",
                    None,
                    state.starting_corner,
                )
            )
    if cands:
        diag = RuleDiagnostic(
            "ZA1",
            "ZERO_A",
            "supplied_candidates",
            True,
            [c.uci for c in cands],
            "Unconditional rule in Phase zero A: mate in one.",
        )
    else:
        diag = RuleDiagnostic(
            "ZA1",
            "ZERO_A",
            "condition_true_no_move",
            True,
            [],
            "Phase zero A entered, but no legal move delivers mate in one.",
        )
    return diag, cands


def _zb_lock_and_edge_neighbour(
    corner: chess.Square, wq: chess.Square
) -> Optional[Tuple[chess.Square, chess.Square]]:
    """For ZB1/ZB2: find 'the cage lock square of Black's corner on the queen's rank or file'
    and 'its orthogonal neighbour on the board edge'."""
    fq, rq = chess.square_file(wq), chess.square_rank(wq)
    lock_sq: Optional[chess.Square] = None
    for row in FINISHING_TABLE:
        if row.corner != corner:
            continue
        fl, rl = chess.square_file(row.cage_lock_square), chess.square_rank(
            row.cage_lock_square
        )
        if fl == fq or rl == rq:
            lock_sq = row.cage_lock_square
            break
    if lock_sq is None:
        return None
    fl, rl = chess.square_file(lock_sq), chess.square_rank(lock_sq)
    # Orthogonal neighbours of lock_sq that lie on a board edge:
    edge_neighbours: List[chess.Square] = []
    for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nf, nr = fl + df, rl + dr
        if 0 <= nf <= 7 and 0 <= nr <= 7:
            if nf in (0, 7) or nr in (0, 7):
                edge_neighbours.append(chess.square(nf, nr))
    if len(edge_neighbours) != 1:
        return None
    return lock_sq, edge_neighbours[0]


def eval_ZB1(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """ZB1 Shift the queen. *
    'If the cage lock square of Black's corner on the queen's rank or file and its orthogonal
    neighbour on the board edge are both unoccupied, move the queen one square along its rank
    or file away from the corner, to that cage lock square - Then after any Black move,
    continue with ZB4.'"""
    wk, wq, bk = get_pieces(board)
    remembered_corner_name = state.starting_corner or (
        CORNER_NAMES[bk] if bk in CORNERS else None
    )
    if bk not in CORNERS:
        return (
            RuleDiagnostic(
                "ZB1",
                "ZERO_B",
                "condition_false",
                False,
                [],
                f"Black's king ({chess.square_name(bk)}) is not in a corner.",
            ),
            [],
        )
    pair = _zb_lock_and_edge_neighbour(bk, wq)
    if pair is None:
        return (
            RuleDiagnostic(
                "ZB1",
                "ZERO_B",
                "condition_false",
                False,
                [],
                "No cage lock square of Black's corner on the queen's rank or file.",
            ),
            [],
        )
    lock_sq, edge_sq = pair
    both_unoccupied = (board.piece_at(lock_sq) is None) and (
        board.piece_at(edge_sq) is None
    )
    if not both_unoccupied:
        return (
            RuleDiagnostic(
                "ZB1",
                "ZERO_B",
                "condition_false",
                False,
                [],
                f"lock_sq={chess.square_name(lock_sq)} or edge_sq={chess.square_name(edge_sq)} is occupied.",
            ),
            [],
        )

    # Condition holds: move the queen one square along its rank or file away from the corner, to lock_sq.
    cands: List[CandidateMove] = []
    fc, rc = chess.square_file(bk), chess.square_rank(bk)
    fq, rq = chess.square_file(wq), chess.square_rank(wq)
    fl, rl = chess.square_file(lock_sq), chess.square_rank(lock_sq)
    away_one_step = (
        king_distance(wq, lock_sq) == 1
        and is_orthogonal_move(wq, lock_sq)
        and (abs(fl - fc) + abs(rl - rc) == abs(fq - fc) + abs(rq - rc) + 1)
    )
    if away_one_step:
        move = chess.Move(wq, lock_sq)
        if move in board.legal_moves:
            cands.append(
                make_candidate(
                    board,
                    move,
                    "ZB1",
                    "ZERO_B",
                    "Then after any Black move, continue with ZB4.",
                    "continue_rule",
                    "ZB4",
                    remembered_corner_name,
                )
            )
    if cands:
        return (
            RuleDiagnostic(
                "ZB1",
                "ZERO_B",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"Both {chess.square_name(lock_sq)} and {chess.square_name(edge_sq)} unoccupied.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "ZB1",
            "ZERO_B",
            "condition_true_no_move",
            True,
            [],
            f"Condition held ({chess.square_name(lock_sq)}, {chess.square_name(edge_sq)} unoccupied), but move to {chess.square_name(lock_sq)} not legal.",
        ),
        [],
    )


def eval_ZB2(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """ZB2 Leave the blocked line. *
    'Our king occupies either the cage lock square of Black's corner on the queen's rank or file,
    or its orthogonal neighbour on the board edge. Move the queen one square perpendicularly away
    from the nearer board edge. Remember Black's starting corner for ZB3 - Then after any Black
    move, continue with ZB3.'"""
    wk, wq, bk = get_pieces(board)
    if bk not in CORNERS:
        return (
            RuleDiagnostic(
                "ZB2",
                "ZERO_B",
                "condition_false",
                False,
                [],
                f"Black's king ({chess.square_name(bk)}) is not in a corner.",
            ),
            [],
        )
    pair = _zb_lock_and_edge_neighbour(bk, wq)
    if pair is None:
        return (
            RuleDiagnostic(
                "ZB2",
                "ZERO_B",
                "condition_false",
                False,
                [],
                "No cage lock square of Black's corner on the queen's rank or file.",
            ),
            [],
        )
    lock_sq, edge_sq = pair
    cond = wk in (lock_sq, edge_sq)
    if not cond:
        return (
            RuleDiagnostic(
                "ZB2",
                "ZERO_B",
                "condition_false",
                False,
                [],
                f"WK ({chess.square_name(wk)}) does not occupy {chess.square_name(lock_sq)} or {chess.square_name(edge_sq)}.",
            ),
            [],
        )

    remembered_corner_name = state.starting_corner or CORNER_NAMES[bk]
    fq, rq = chess.square_file(wq), chess.square_rank(wq)
    # Distance to nearest vertical edge (a-file or h-file) vs nearest horizontal edge (rank 1 or 8):
    dist_file_edge = min(fq, 7 - fq)
    dist_rank_edge = min(rq, 7 - rq)
    target_squares: List[chess.Square] = []
    if dist_file_edge <= dist_rank_edge:
        # Nearer edge is file edge (a-file if fq < 4 else h-file); perpendicularly away changes file inward
        df = 1 if fq < (7 - fq) else -1
        if 0 <= fq + df <= 7:
            target_squares.append(chess.square(fq + df, rq))
    if dist_rank_edge <= dist_file_edge:
        # Nearer edge is rank edge (rank 1 if rq < 4 else rank 8); perpendicularly away changes rank inward
        dr = 1 if rq < (7 - rq) else -1
        if 0 <= rq + dr <= 7:
            target_squares.append(chess.square(fq, rq + dr))

    cands: List[CandidateMove] = []
    for dst in target_squares:
        move = chess.Move(wq, dst)
        if move in board.legal_moves:
            cands.append(
                make_candidate(
                    board,
                    move,
                    "ZB2",
                    "ZERO_B",
                    "Then after any Black move, continue with ZB3.",
                    "continue_rule",
                    "ZB3",
                    remembered_corner_name,
                )
            )
    if cands:
        return (
            RuleDiagnostic(
                "ZB2",
                "ZERO_B",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"WK occupies {chess.square_name(wk)}; remembering starting_corner={remembered_corner_name}.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "ZB2",
            "ZERO_B",
            "condition_true_no_move",
            True,
            [],
            "ZB2 condition held, but perpendicular step away from nearer board edge is not legal.",
        ),
        [],
    )


def eval_ZB3(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """ZB3 Create the final cage. *
    'Move diagonally to the other cage lock square of Black's starting corner - Then after any
    Black move, continue with ZB4.'"""
    wk, wq, bk = get_pieces(board)
    corner_name = state.starting_corner
    if corner_name is None or corner_name not in NAME_TO_CORNER:
        return (
            RuleDiagnostic(
                "ZB3",
                "ZERO_B",
                "condition_true_no_move",
                True,
                [],
                "ZB3 reached without a valid remembered Black's starting corner.",
            ),
            [],
        )
    corner = NAME_TO_CORNER[corner_name]
    # "the other cage lock square of Black's starting corner" is the cage lock square of
    # `corner` other than the one from ZB2 whose lock square or orthogonal board-edge
    # neighbour is occupied by our king.
    other_lock_squares: List[chess.Square] = []
    for row in FINISHING_TABLE:
        if row.corner != corner:
            continue
        lock_sq = row.cage_lock_square
        fl, rl = chess.square_file(lock_sq), chess.square_rank(lock_sq)
        edge_neighbours = [
            chess.square(fl + df, rl + dr)
            for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= fl + df <= 7
            and 0 <= rl + dr <= 7
            and ((fl + df) in (0, 7) or (rl + dr) in (0, 7))
        ]
        if wk == lock_sq or wk in edge_neighbours:
            continue
        other_lock_squares.append(lock_sq)

    cands: List[CandidateMove] = []
    for dst in other_lock_squares:
        if is_diagonal_move(wq, dst):
            move = chess.Move(wq, dst)
            if move in board.legal_moves:
                cands.append(
                    make_candidate(
                        board,
                        move,
                        "ZB3",
                        "ZERO_B",
                        "Then after any Black move, continue with ZB4.",
                        "continue_rule",
                        "ZB4",
                        corner_name,
                    )
                )
    if cands:
        return (
            RuleDiagnostic(
                "ZB3",
                "ZERO_B",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"Diagonal move to the other cage lock square of starting_corner={corner_name}.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "ZB3",
            "ZERO_B",
            "condition_true_no_move",
            True,
            [],
            f"No legal diagonal queen move to the other cage lock square of starting_corner={corner_name}.",
        ),
        [],
    )


def eval_ZB4(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """ZB4 Reach the support mating square.
    'Use the support mating square and mating square of the final cage.
    If our king is not on the support mating square, move it to an available square outside the
    queen quarter cage with the smallest king distance to the support mating square - Then after
    any Black move, continue with ZB4.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or not cage.is_final or cage.support_mating_square is None:
        return (
            RuleDiagnostic(
                "ZB4",
                "ZERO_B",
                "condition_true_no_move",
                True,
                [],
                "ZB4 requires the support mating square of the final cage, but no final cage is present.",
            ),
            [],
        )
    support_sq = cage.support_mating_square
    if wk == support_sq:
        return (
            RuleDiagnostic(
                "ZB4",
                "ZERO_B",
                "condition_false",
                False,
                [],
                f"WK is already on the support mating square ({chess.square_name(support_sq)}).",
            ),
            [],
        )
    scored_moves: List[Tuple[int, chess.Move]] = []
    for move in board.legal_moves:
        if move.from_square != wk:
            continue
        dst = move.to_square
        if cage.contains_square(dst):
            continue
        scored_moves.append((king_distance(dst, support_sq), move))
    if not scored_moves:
        return (
            RuleDiagnostic(
                "ZB4",
                "ZERO_B",
                "condition_true_no_move",
                True,
                [],
                "WK is not on support mating square, but no legal king move outside cage exists.",
            ),
            [],
        )
    min_dist = min(d for d, _ in scored_moves)
    cands = [
        make_candidate(
            board,
            m,
            "ZB4",
            "ZERO_B",
            "Then after any Black move, continue with ZB4.",
            "continue_rule",
            "ZB4",
            state.starting_corner,
        )
        for d, m in scored_moves
        if d == min_dist
    ]
    return (
        RuleDiagnostic(
            "ZB4",
            "ZERO_B",
            "supplied_candidates",
            True,
            [c.uci for c in cands],
            f"Smallest king distance to support mating square {chess.square_name(support_sq)} is {min_dist}.",
        ),
        cands,
    )


def eval_ZB5(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """ZB5 Mate. * 'Move the queen to the mating square. This is mate.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or not cage.is_final:
        return (
            RuleDiagnostic(
                "ZB5",
                "ZERO_B",
                "condition_true_no_move",
                True,
                [],
                "ZB5 requires the mating square of the final cage, but no final cage is present.",
            ),
            [],
        )
    mating_sq = cage.mating_square
    move = chess.Move(wq, mating_sq)
    if move in board.legal_moves:
        cand = make_candidate(
            board,
            move,
            "ZB5",
            "ZERO_B",
            "This is mate.",
            "terminal",
            None,
            state.starting_corner,
        )
        return (
            RuleDiagnostic(
                "ZB5",
                "ZERO_B",
                "supplied_candidates",
                True,
                [cand.uci],
                f"Move queen to mating square {chess.square_name(mating_sq)}.",
            ),
            [cand],
        )
    return (
        RuleDiagnostic(
            "ZB5",
            "ZERO_B",
            "condition_true_no_move",
            True,
            [],
            f"Move to mating square {chess.square_name(mating_sq)} is not legal.",
        ),
        [],
    )


# ---------------------------------------------------------------------------
# Phase one: build the queen quarter cage (B1, B2, B3, B4)
# ---------------------------------------------------------------------------

def eval_B1(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """B1 Build with the queen.
    'If the queen can move to a square guarded by our king or a square not attacked by Black,
    making a queen quarter cage, play it - Then after any Black move, proceed to phase two.'"""
    wk, wq, bk = get_pieces(board)
    cands: List[CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != wq:
            continue
        dst = move.to_square
        if not safe_queen_destination(dst, wk, bk):
            continue
        for corner in CORNERS:
            if get_cage_for_corner(wk, dst, bk, corner) is not None:
                cands.append(
                    make_candidate(
                        board,
                        move,
                        "B1",
                        "ONE",
                        "Then after any Black move, proceed to phase two.",
                        "proceed_phase",
                        "TWO",
                        state.starting_corner,
                    )
                )
                break
    if cands:
        return (
            RuleDiagnostic(
                "B1",
                "ONE",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"{len(cands)} queen move(s) make a queen quarter cage.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "B1",
            "ONE",
            "condition_false",
            False,
            [],
            "No safe legal queen move makes a queen quarter cage.",
        ),
        [],
    )


def eval_B2(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """B2 Enter an empty edge line.
    'If the queen is not on an empty edge line and can move to an empty edge line where the
    black king does not attack it, move it to any such square - Then after Black's move, if
    there is a queen quarter cage, proceed to phase two. Otherwise, continue with B1.'"""
    wk, wq, bk = get_pieces(board)
    empty_lines = get_empty_edge_lines(wk, bk)
    if square_on_edge_lines(wq, empty_lines):
        return (
            RuleDiagnostic(
                "B2",
                "ONE",
                "condition_false",
                False,
                [],
                f"Queen ({chess.square_name(wq)}) is already on an empty edge line.",
            ),
            [],
        )
    cands: List[CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != wq:
            continue
        dst = move.to_square
        if square_on_edge_lines(dst, empty_lines) and not attacked_by_bk(dst, bk):
            cands.append(
                make_candidate(
                    board,
                    move,
                    "B2",
                    "ONE",
                    "Then after Black's move, if there is a queen quarter cage, proceed to phase two. Otherwise, continue with B1.",
                    "b2_conditional",
                    "TWO_OR_B1",
                    state.starting_corner,
                )
            )
    if cands:
        return (
            RuleDiagnostic(
                "B2",
                "ONE",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"Queen not on empty edge line; {len(cands)} move(s) to unattacked empty edge line.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "B2",
            "ONE",
            "condition_false",
            False,
            [],
            "Queen is not on an empty edge line, but cannot move to an unattacked square on an empty edge line.",
        ),
        [],
    )


def eval_B3(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """B3 Go to a corner.
    'The queen is not in a corner: move it to a corner where the black king does not attack it
    - Then after any Black move, continue with B1.'"""
    wk, wq, bk = get_pieces(board)
    if wq in CORNERS:
        return (
            RuleDiagnostic(
                "B3",
                "ONE",
                "condition_false",
                False,
                [],
                f"Queen ({chess.square_name(wq)}) is already in a corner.",
            ),
            [],
        )
    cands: List[CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != wq:
            continue
        dst = move.to_square
        if dst in CORNERS and not attacked_by_bk(dst, bk):
            cands.append(
                make_candidate(
                    board,
                    move,
                    "B3",
                    "ONE",
                    "Then after any Black move, continue with B1.",
                    "continue_rule",
                    "B1",
                    state.starting_corner,
                )
            )
    if cands:
        return (
            RuleDiagnostic(
                "B3",
                "ONE",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"Queen not in corner; {len(cands)} unattacked corner move(s).",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "B3",
            "ONE",
            "condition_true_no_move",
            True,
            [],
            "Queen is not in a corner, but no legal queen move reaches an unattacked corner.",
        ),
        [],
    )


def eval_B4(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """B4 Go to another corner.
    'Move the queen to another corner where the black king does not attack it - Then after any
    Black move, continue with B1.'"""
    wk, wq, bk = get_pieces(board)
    cands: List[CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != wq:
            continue
        dst = move.to_square
        if dst in CORNERS and dst != wq and not attacked_by_bk(dst, bk):
            cands.append(
                make_candidate(
                    board,
                    move,
                    "B4",
                    "ONE",
                    "Then after any Black move, continue with B1.",
                    "continue_rule",
                    "B1",
                    state.starting_corner,
                )
            )
    if cands:
        return (
            RuleDiagnostic(
                "B4",
                "ONE",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"{len(cands)} move(s) to another unattacked corner.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "B4",
            "ONE",
            "condition_true_no_move",
            True,
            [],
            "No legal queen move reaches another unattacked corner.",
        ),
        [],
    )


# ---------------------------------------------------------------------------
# Phase two: shrink the queen quarter cage as much as possible (A1)
# ---------------------------------------------------------------------------

def eval_A1(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """A1 Shrink as much as possible.
    'Move the queen along its rank, file or diagonal to a square guarded by our king or a
    square not attacked by Black to make the smallest queen quarter cage available with the
    same corner - Then if this move produces mate, we are finished. Otherwise, after any Black
    move, proceed to phase three.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None:
        return (
            RuleDiagnostic(
                "A1",
                "TWO",
                "condition_true_no_move",
                True,
                [],
                "A1 reached when no queen quarter cage exists.",
            ),
            [],
        )
    scored: List[Tuple[int, chess.Move]] = []
    for move in board.legal_moves:
        if move.from_square != wq:
            continue
        dst = move.to_square
        if not is_queen_line_move(wq, dst):
            continue
        if not safe_queen_destination(dst, wk, bk):
            continue
        new_cage = get_cage_for_corner(wk, dst, bk, cage.corner)
        if new_cage is not None and new_cage.size < cage.size:
            scored.append((new_cage.size, move))

    if not scored:
        return (
            RuleDiagnostic(
                "A1",
                "TWO",
                "condition_true_no_move",
                True,
                [],
                "No legal safe queen move makes a smaller queen quarter cage with the same corner.",
            ),
            [],
        )
    min_size = min(s for s, _ in scored)
    cands: List[CandidateMove] = []
    for s, move in scored:
        if s != min_size:
            continue
        b2 = board.copy(stack=False)
        b2.push(move)
        is_mate = b2.is_checkmate()
        cands.append(
            make_candidate(
                board,
                move,
                "A1",
                "TWO",
                (
                    "Then if this move produces mate, we are finished."
                    if is_mate
                    else "Otherwise, after any Black move, proceed to phase three."
                ),
                "terminal" if is_mate else "proceed_phase",
                None if is_mate else "THREE",
                state.starting_corner,
            )
        )
    return (
        RuleDiagnostic(
            "A1",
            "TWO",
            "supplied_candidates",
            True,
            [c.uci for c in cands],
            f"Smallest available cage size with corner {cage.corner_name} is {min_size}.",
        ),
        cands,
    )


# ---------------------------------------------------------------------------
# Phase three: reduce the queen quarter cage to one line (R1, R2, R3, R4)
# ---------------------------------------------------------------------------

def eval_R1(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """R1 Make the one-line cage. *
    'If the queen can create a one-line cage by moving one square along its rank, file or
    diagonal to a square guarded by our king or a square not attacked by Black, create the
    smallest such queen quarter cage - Then after any Black move, continue with M1 if there
    is a final cage; otherwise continue with L1.'

    Note on continuation wording: 'Then after any Black move, continue with M1 if there is a
    final cage; otherwise continue with L1.' Note that whether a final cage is present is a
    property of the queen's square (cage lock square) and Black's king remaining inside the
    cage after Black's move (or already when the one-line cage is formed). We evaluate the
    check after Black's reply in `advance_after_black_move` (and also record the target based
    on the cage formed).
    """
    wk, wq, bk = get_pieces(board)
    scored: List[Tuple[int, chess.Move, CageInfo]] = []
    for move in board.legal_moves:
        if move.from_square != wq:
            continue
        dst = move.to_square
        if king_distance(wq, dst) != 1 or not is_queen_line_move(wq, dst):
            continue
        if not safe_queen_destination(dst, wk, bk):
            continue
        for corner in CORNERS:
            new_cage = get_cage_for_corner(wk, dst, bk, corner)
            if new_cage is not None and new_cage.is_one_line:
                scored.append((new_cage.size, move, new_cage))
                break

    if not scored:
        return (
            RuleDiagnostic(
                "R1",
                "THREE",
                "condition_false",
                False,
                [],
                "Queen cannot create a one-line cage in one safe step.",
            ),
            [],
        )
    min_size = min(s for s, _, _ in scored)
    cands: List[CandidateMove] = []
    for s, move, new_cage in scored:
        if s != min_size:
            continue
        next_rule = "M1" if new_cage.is_final else "L1"
        cands.append(
            make_candidate(
                board,
                move,
                "R1",
                "THREE",
                "Then after any Black move, continue with M1 if there is a final cage; otherwise continue with L1.",
                "r1_conditional",
                next_rule,
                state.starting_corner,
            )
        )
    return (
        RuleDiagnostic(
            "R1",
            "THREE",
            "supplied_candidates",
            True,
            [c.uci for c in cands],
            f"{len(cands)} 1-step queen move(s) create smallest one-line cage of size {min_size}.",
        ),
        cands,
    )


def eval_R2(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """R2 Shrink by one square.
    'If you can move the queen one square along its rank or file towards Black, to a square
    guarded by our king or a square not attacked by Black, retaining the queen quarter cage
    with the same corner, do so - Then after any Black move, continue with R1.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None:
        return (
            RuleDiagnostic(
                "R2",
                "THREE",
                "condition_false",
                False,
                [],
                "No current queen quarter cage.",
            ),
            [],
        )
    fq, rq = chess.square_file(wq), chess.square_rank(wq)
    fbk, rbk = chess.square_file(bk), chess.square_rank(bk)
    step_f = 1 if fbk > fq else -1
    step_r = 1 if rbk > rq else -1
    towards_squares = (
        chess.square(fq + step_f, rq),
        chess.square(fq, rq + step_r),
    )
    cands: List[CandidateMove] = []
    for dst in towards_squares:
        move = chess.Move(wq, dst)
        if move not in board.legal_moves:
            continue
        if not safe_queen_destination(dst, wk, bk):
            continue
        new_cage = get_cage_for_corner(wk, dst, bk, cage.corner)
        if new_cage is not None:
            cands.append(
                make_candidate(
                    board,
                    move,
                    "R2",
                    "THREE",
                    "Then after any Black move, continue with R1.",
                    "continue_rule",
                    "R1",
                    state.starting_corner,
                )
            )
    if cands:
        return (
            RuleDiagnostic(
                "R2",
                "THREE",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"{len(cands)} 1-step orthogonal shrink move(s) towards Black.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "R2",
            "THREE",
            "condition_false",
            False,
            [],
            "Cannot move queen 1 square along rank/file towards Black retaining cage on a safe square.",
        ),
        [],
    )


def eval_R3(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """R3 Approach a queen shrink target.
    'If our king is at king distance greater than one from a nearest queen shrink target, move
    our king to a square outside the queen quarter cage that reduces its king distance to that
    target - Then after any Black move, continue with R1.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or not cage.shrink_targets:
        return (
            RuleDiagnostic(
                "R3",
                "THREE",
                "condition_false",
                False,
                [],
                "No queen quarter cage or no queen shrink targets.",
            ),
            [],
        )
    dists = [(king_distance(wk, t), t) for t in cage.shrink_targets]
    min_dist = min(d for d, _ in dists)
    if min_dist <= 1:
        return (
            RuleDiagnostic(
                "R3",
                "THREE",
                "condition_false",
                False,
                [],
                f"King distance to nearest queen shrink target is {min_dist} (not > 1).",
            ),
            [],
        )
    nearest_targets = [t for d, t in dists if d == min_dist]
    cands: List[CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != wk:
            continue
        dst = move.to_square
        if cage.contains_square(dst):
            continue
        if any(king_distance(dst, t) < min_dist for t in nearest_targets):
            cands.append(
                make_candidate(
                    board,
                    move,
                    "R3",
                    "THREE",
                    "Then after any Black move, continue with R1.",
                    "continue_rule",
                    "R1",
                    state.starting_corner,
                )
            )
    if cands:
        return (
            RuleDiagnostic(
                "R3",
                "THREE",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"Nearest shrink target(s) {[chess.square_name(t) for t in nearest_targets]} at distance {min_dist} > 1.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "R3",
            "THREE",
            "condition_true_no_move",
            True,
            [],
            f"Nearest shrink target(s) {[chess.square_name(t) for t in nearest_targets]} at distance {min_dist} > 1, but no legal king move outside cage reduces distance.",
        ),
        [],
    )


def eval_R4(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """R4 Keep supporting a queen shrink target.
    'If our king is at king distance one from the nearest queen shrink target, move it to
    another square outside the queen quarter cage that continues to guard the same queen
    shrink target - Then after any Black move, continue with R1.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or not cage.shrink_targets:
        return (
            RuleDiagnostic(
                "R4",
                "THREE",
                "condition_false",
                False,
                [],
                "No queen quarter cage or no queen shrink targets.",
            ),
            [],
        )
    dists = [(king_distance(wk, t), t) for t in cage.shrink_targets]
    min_dist = min(d for d, _ in dists)
    if min_dist != 1:
        return (
            RuleDiagnostic(
                "R4",
                "THREE",
                "condition_false",
                False,
                [],
                f"King distance to nearest queen shrink target is {min_dist} (not 1).",
            ),
            [],
        )
    nearest_targets = [t for d, t in dists if d == 1]
    cands: List[CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != wk:
            continue
        dst = move.to_square
        if cage.contains_square(dst):
            continue
        if any(guarded_by_wk(t, dst) for t in nearest_targets):
            cands.append(
                make_candidate(
                    board,
                    move,
                    "R4",
                    "THREE",
                    "Then after any Black move, continue with R1.",
                    "continue_rule",
                    "R1",
                    state.starting_corner,
                )
            )
    if cands:
        return (
            RuleDiagnostic(
                "R4",
                "THREE",
                "supplied_candidates",
                True,
                [c.uci for c in cands],
                f"Continuing to guard nearest shrink target(s) {[chess.square_name(t) for t in nearest_targets]}.",
            ),
            cands,
        )
    return (
        RuleDiagnostic(
            "R4",
            "THREE",
            "condition_true_no_move",
            True,
            [],
            f"WK is at distance 1 from {[chess.square_name(t) for t in nearest_targets]}, but no legal move outside cage continues to guard it.",
        ),
        [],
    )


# ---------------------------------------------------------------------------
# Phase four: reach the final cage (L1, L2, L3)
# ---------------------------------------------------------------------------

def eval_L1(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """L1 Reach the cage lock square. *
    'If you can move the queen to a square guarded by our king or a square not attacked by
    Black, reaching the cage lock square of the one-line cage and retaining the one-line cage
    with the same corner, do so - Then after any Black move, continue with M1.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or not cage.is_one_line or cage.cage_lock_square is None:
        return (
            RuleDiagnostic(
                "L1",
                "FOUR",
                "condition_false",
                False,
                [],
                "No one-line cage with a defined cage lock square.",
            ),
            [],
        )
    lock_sq = cage.cage_lock_square
    move = chess.Move(wq, lock_sq)
    if (
        move in board.legal_moves
        and safe_queen_destination(lock_sq, wk, bk)
        and (
            (new_cage := get_cage_for_corner(wk, lock_sq, bk, cage.corner)) is not None
            and new_cage.is_one_line
        )
    ):
        cand = make_candidate(
            board,
            move,
            "L1",
            "FOUR",
            "Then after any Black move, continue with M1.",
            "continue_rule",
            "M1",
            state.starting_corner,
        )
        return (
            RuleDiagnostic(
                "L1",
                "FOUR",
                "supplied_candidates",
                True,
                [cand.uci],
                f"Queen reaches cage lock square {chess.square_name(lock_sq)}.",
            ),
            [cand],
        )
    return (
        RuleDiagnostic(
            "L1",
            "FOUR",
            "condition_false",
            False,
            [],
            f"Cannot safely move queen to cage lock square {chess.square_name(lock_sq)} retaining one-line cage.",
        ),
        [],
    )


def eval_L2(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """L2 Follow along the line. *
    'If you can move the queen along its rank or file to a square guarded by our king or a
    square not attacked by Black, reducing its king distance to the cage lock square of the
    one-line cage and retaining the one-line cage with the same corner, do so, reducing that
    distance as much as possible - Then after any Black move, continue with L1.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or not cage.is_one_line or cage.cage_lock_square is None:
        return (
            RuleDiagnostic(
                "L2",
                "FOUR",
                "condition_false",
                False,
                [],
                "No one-line cage with a defined cage lock square.",
            ),
            [],
        )
    lock_sq = cage.cage_lock_square
    cur_dist = king_distance(wq, lock_sq)
    scored: List[Tuple[int, chess.Move]] = []
    for move in board.legal_moves:
        if move.from_square != wq:
            continue
        dst = move.to_square
        if not is_orthogonal_move(wq, dst):
            continue
        if not safe_queen_destination(dst, wk, bk):
            continue
        new_dist = king_distance(dst, lock_sq)
        if new_dist >= cur_dist:
            continue
        new_cage = get_cage_for_corner(wk, dst, bk, cage.corner)
        if new_cage is not None and new_cage.is_one_line:
            scored.append((new_dist, move))

    if not scored:
        return (
            RuleDiagnostic(
                "L2",
                "FOUR",
                "condition_false",
                False,
                [],
                "No safe orthogonal queen move reduces distance to cage lock square while retaining one-line cage.",
            ),
            [],
        )
    min_dist = min(d for d, _ in scored)
    cands = [
        make_candidate(
            board,
            m,
            "L2",
            "FOUR",
            "Then after any Black move, continue with L1.",
            "continue_rule",
            "L1",
            state.starting_corner,
        )
        for d, m in scored
        if d == min_dist
    ]
    return (
        RuleDiagnostic(
            "L2",
            "FOUR",
            "supplied_candidates",
            True,
            [c.uci for c in cands],
            f"Reduced distance to cage lock square {chess.square_name(lock_sq)} from {cur_dist} to {min_dist}.",
        ),
        cands,
    )


def eval_L3(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """L3 Approach the support mating square.
    'Move our king to an available square outside the queen quarter cage with the smallest king
    distance to the support mating square. If our king is already on the support mating square,
    move it to an available square outside the queen quarter cage at king distance one from the
    support mating square - Then after any Black move, continue with L1.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or cage.support_mating_square is None:
        return (
            RuleDiagnostic(
                "L3",
                "FOUR",
                "condition_true_no_move",
                True,
                [],
                "L3 requires support mating square of one-line cage, but none is defined.",
            ),
            [],
        )
    support_sq = cage.support_mating_square
    if wk == support_sq:
        cands = [
            make_candidate(
                board,
                m,
                "L3",
                "FOUR",
                "Then after any Black move, continue with L1.",
                "continue_rule",
                "L1",
                state.starting_corner,
            )
            for m in board.legal_moves
            if m.from_square == wk
            and (not cage.contains_square(m.to_square))
            and king_distance(m.to_square, support_sq) == 1
        ]
        if cands:
            return (
                RuleDiagnostic(
                    "L3",
                    "FOUR",
                    "supplied_candidates",
                    True,
                    [c.uci for c in cands],
                    f"WK already on support mating square {chess.square_name(support_sq)}; moving to distance 1 outside cage.",
                ),
                cands,
            )
        return (
            RuleDiagnostic(
                "L3",
                "FOUR",
                "condition_true_no_move",
                True,
                [],
                f"WK on support mating square {chess.square_name(support_sq)}, but no available square outside cage at distance 1.",
            ),
            [],
        )

    scored: List[Tuple[int, chess.Move]] = []
    for move in board.legal_moves:
        if move.from_square != wk:
            continue
        dst = move.to_square
        if cage.contains_square(dst):
            continue
        scored.append((king_distance(dst, support_sq), move))
    if not scored:
        return (
            RuleDiagnostic(
                "L3",
                "FOUR",
                "condition_true_no_move",
                True,
                [],
                "No available king move outside the queen quarter cage.",
            ),
            [],
        )
    min_dist = min(d for d, _ in scored)
    cands = [
        make_candidate(
            board,
            m,
            "L3",
            "FOUR",
            "Then after any Black move, continue with L1.",
            "continue_rule",
            "L1",
            state.starting_corner,
        )
        for d, m in scored
        if d == min_dist
    ]
    return (
        RuleDiagnostic(
            "L3",
            "FOUR",
            "supplied_candidates",
            True,
            [c.uci for c in cands],
            f"Smallest king distance to support mating square {chess.square_name(support_sq)} is {min_dist}.",
        ),
        cands,
    )


# ---------------------------------------------------------------------------
# Phase five: mate (M1, M2)
# ---------------------------------------------------------------------------

def eval_M1(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """M1 Reach the support mating square.
    'Use the support mating square and mating square of the final cage.
    If our king is not on the support mating square, move it to an available square outside the
    queen quarter cage with the smallest king distance to the support mating square - Then after
    any Black move, continue with M1.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or not cage.is_final or cage.support_mating_square is None:
        return (
            RuleDiagnostic(
                "M1",
                "FIVE",
                "condition_true_no_move",
                True,
                [],
                "M1 requires the support mating square of the final cage, but no final cage is present.",
            ),
            [],
        )
    support_sq = cage.support_mating_square
    if wk == support_sq:
        return (
            RuleDiagnostic(
                "M1",
                "FIVE",
                "condition_false",
                False,
                [],
                f"WK is already on the support mating square ({chess.square_name(support_sq)}).",
            ),
            [],
        )
    scored: List[Tuple[int, chess.Move]] = []
    for move in board.legal_moves:
        if move.from_square != wk:
            continue
        dst = move.to_square
        if cage.contains_square(dst):
            continue
        scored.append((king_distance(dst, support_sq), move))
    if not scored:
        return (
            RuleDiagnostic(
                "M1",
                "FIVE",
                "condition_true_no_move",
                True,
                [],
                "WK not on support mating square, but no available square outside cage.",
            ),
            [],
        )
    min_dist = min(d for d, _ in scored)
    cands = [
        make_candidate(
            board,
            m,
            "M1",
            "FIVE",
            "Then after any Black move, continue with M1.",
            "continue_rule",
            "M1",
            state.starting_corner,
        )
        for d, m in scored
        if d == min_dist
    ]
    return (
        RuleDiagnostic(
            "M1",
            "FIVE",
            "supplied_candidates",
            True,
            [c.uci for c in cands],
            f"Smallest king distance to support mating square {chess.square_name(support_sq)} is {min_dist}.",
        ),
        cands,
    )


def eval_M2(
    board: chess.Board, state: MethodState
) -> Tuple[RuleDiagnostic, List[CandidateMove]]:
    """M2 Mate. * 'Move the queen to the mating square. This is mate.'"""
    wk, wq, bk = get_pieces(board)
    cage = get_queen_quarter_cage(board)
    if cage is None or not cage.is_final:
        return (
            RuleDiagnostic(
                "M2",
                "FIVE",
                "condition_true_no_move",
                True,
                [],
                "M2 requires the mating square of the final cage, but no final cage is present.",
            ),
            [],
        )
    mating_sq = cage.mating_square
    move = chess.Move(wq, mating_sq)
    if move in board.legal_moves:
        cand = make_candidate(
            board,
            move,
            "M2",
            "FIVE",
            "This is mate.",
            "terminal",
            None,
            state.starting_corner,
        )
        return (
            RuleDiagnostic(
                "M2",
                "FIVE",
                "supplied_candidates",
                True,
                [cand.uci],
                f"Move queen to mating square {chess.square_name(mating_sq)}.",
            ),
            [cand],
        )
    return (
        RuleDiagnostic(
            "M2",
            "FIVE",
            "condition_true_no_move",
            True,
            [],
            f"Move to mating square {chess.square_name(mating_sq)} is not legal.",
        ),
        [],
    )


# ---------------------------------------------------------------------------
# Rule Dispatch Table and Main Selector Engine
# ---------------------------------------------------------------------------

RuleEvalFn = Callable[
    [chess.Board, MethodState], Tuple[RuleDiagnostic, List[CandidateMove]]
]

RULE_EVALUATORS: Dict[str, RuleEvalFn] = {
    "ZA1": eval_ZA1,
    "ZB1": eval_ZB1,
    "ZB2": eval_ZB2,
    "ZB3": eval_ZB3,
    "ZB4": eval_ZB4,
    "ZB5": eval_ZB5,
    "B1": eval_B1,
    "B2": eval_B2,
    "B3": eval_B3,
    "B4": eval_B4,
    "A1": eval_A1,
    "R1": eval_R1,
    "R2": eval_R2,
    "R3": eval_R3,
    "R4": eval_R4,
    "L1": eval_L1,
    "L2": eval_L2,
    "L3": eval_L3,
    "M1": eval_M1,
    "M2": eval_M2,
}


class InstructionGapError(RuntimeError):
    """Raised when `raise_on_gap=True` and the method hits an instruction gap."""

    def __init__(self, result: SelectionResult) -> None:
        super().__init__(
            f"Instruction gap ({result.gap_type}) at rule={result.selecting_rule}, "
            f"phase={result.active_phase}, fen={result.fen}: {result.gap_reason}"
        )
        self.result = result


def _evaluate_rules_from(
    board: chess.Board,
    phase: str,
    start_rule: str,
    state: MethodState,
    diagnostics: List[RuleDiagnostic],
) -> SelectionResult:
    """Check rules in `phase` in order starting at `start_rule` and return SelectionResult."""
    cage = get_queen_quarter_cage(board)
    cage_dict = cage.to_dict() if cage is not None else None
    phase_rules = PHASE_RULES[phase]
    start_idx = phase_rules.index(start_rule)

    # Remember Black's starting corner when Phase zero B begins
    effective_state = state
    if phase == "ZERO_B" and effective_state.starting_corner is None:
        _, _, bk = get_pieces(board)
        if bk in CORNERS:
            effective_state = MethodState(
                mode=state.mode,
                target_phase=state.target_phase,
                target_rule=state.target_rule,
                starting_corner=CORNER_NAMES[bk],
            )

    for rule in phase_rules[start_idx:]:
        diag, cands = RULE_EVALUATORS[rule](board, effective_state)
        diagnostics.append(diag)

        if diag.status == "supplied_candidates":
            claimed = rule in SINGLE_MOVE_CLAIMED_RULES
            violation: Optional[str] = None
            if claimed and len(cands) != 1:
                violation = (
                    f"Rule {rule} is marked (*) as allowing exactly one move, "
                    f"but supplied {len(cands)} moves: {[c.uci for c in cands]}."
                )
            return SelectionResult(
                fen=board.fen(),
                input_state=state,
                active_phase=phase,
                selecting_rule=rule,
                single_move_claimed=claimed,
                single_move_violation=violation,
                is_instruction_gap=False,
                gap_type=None,
                gap_reason=None,
                candidates=cands,
                diagnostics=diagnostics,
                cage_info=cage_dict,
            )

        if diag.status == "condition_true_no_move":
            # Do NOT turn a true condition with no legal/valid move into ordinary rule
            # inapplicability and silently continue to a later rule.
            claimed = rule in SINGLE_MOVE_CLAIMED_RULES
            violation = (
                f"Rule {rule} is marked (*) as allowing exactly one move, "
                "but supplied 0 moves when its condition held."
                if claimed
                else None
            )
            return SelectionResult(
                fen=board.fen(),
                input_state=state,
                active_phase=phase,
                selecting_rule=rule,
                single_move_claimed=claimed,
                single_move_violation=violation,
                is_instruction_gap=True,
                gap_type="RULE_CONDITION_TRUE_NO_MOVE",
                gap_reason=f"Rule {rule} in {phase} had a true condition but supplied no legal move: {diag.detail}",
                candidates=[],
                diagnostics=diagnostics,
                cage_info=cage_dict,
            )

    # All checked rules in this phase had condition_false:
    return SelectionResult(
        fen=board.fen(),
        input_state=state,
        active_phase=phase,
        selecting_rule=start_rule,
        single_move_claimed=start_rule in SINGLE_MOVE_CLAIMED_RULES,
        single_move_violation=None,
        is_instruction_gap=True,
        gap_type="PHASE_EXHAUSTED_NO_CANDIDATE",
        gap_reason=(
            f"Entered/continued in phase {phase} starting at {start_rule}, "
            f"but all rules {list(phase_rules[start_idx:])} had false conditions."
        ),
        candidates=[],
        diagnostics=diagnostics,
        cage_info=cage_dict,
    )


def select_candidates(
    board: chess.Board,
    state: Optional[MethodState] = None,
    raise_on_gap: bool = False,
) -> SelectionResult:
    """Select all permitted candidate moves for `board` under `state`.

    Follows 'How to perform the instructions' (instructions.md lines 94-120):
      - If state.mode == 'initial' or 'proceed_phase': check phase entry conditions
        forward starting from ZERO_A (for 'initial') or state.target_phase (for 'proceed_phase').
        Enter the first phase whose entry condition holds and check its rules in order.
      - If state.mode == 'continue_rule': continue directly at state.target_rule without
        rechecking a phase's entry condition, and check rules in order within that phase.
    """
    if state is None:
        state = MethodState(mode="initial")

    diagnostics: List[RuleDiagnostic] = []
    cage = get_queen_quarter_cage(board)
    cage_dict = cage.to_dict() if cage is not None else None

    if state.mode == "terminated":
        res = SelectionResult(
            fen=board.fen(),
            input_state=state,
            active_phase=None,
            selecting_rule=None,
            single_move_claimed=False,
            single_move_violation=None,
            is_instruction_gap=True,
            gap_type="CALLED_AFTER_TERMINATION",
            gap_reason="MethodState is already marked 'terminated'.",
            candidates=[],
            diagnostics=diagnostics,
            cage_info=cage_dict,
        )
        if raise_on_gap:
            raise InstructionGapError(res)
        return res

    if state.mode == "continue_rule":
        if not state.target_rule or state.target_rule not in RULE_TO_PHASE:
            res = SelectionResult(
                fen=board.fen(),
                input_state=state,
                active_phase=None,
                selecting_rule=state.target_rule,
                single_move_claimed=False,
                single_move_violation=None,
                is_instruction_gap=True,
                gap_type="INVALID_TARGET_RULE",
                gap_reason=f"Unknown target_rule={state.target_rule!r} in MethodState.",
                candidates=[],
                diagnostics=diagnostics,
                cage_info=cage_dict,
            )
            if raise_on_gap:
                raise InstructionGapError(res)
            return res
        phase = RULE_TO_PHASE[state.target_rule]
        res = _evaluate_rules_from(
            board, phase, state.target_rule, state, diagnostics
        )
        if raise_on_gap and res.is_instruction_gap:
            raise InstructionGapError(res)
        return res

    # Otherwise mode is 'initial' or 'proceed_phase':
    start_phase = "ZERO_A" if state.mode == "initial" else state.target_phase
    if start_phase not in PHASE_ORDER:
        res = SelectionResult(
            fen=board.fen(),
            input_state=state,
            active_phase=None,
            selecting_rule=None,
            single_move_claimed=False,
            single_move_violation=None,
            is_instruction_gap=True,
            gap_type="INVALID_TARGET_PHASE",
            gap_reason=f"Unknown target_phase={start_phase!r} in MethodState.",
            candidates=[],
            diagnostics=diagnostics,
            cage_info=cage_dict,
        )
        if raise_on_gap:
            raise InstructionGapError(res)
        return res

    start_phase_idx = PHASE_ORDER.index(start_phase)
    for phase in PHASE_ORDER[start_phase_idx:]:
        holds, _ = check_phase_entry(board, phase)
        if holds:
            first_rule = PHASE_RULES[phase][0]
            res = _evaluate_rules_from(
                board, phase, first_rule, state, diagnostics
            )
            if raise_on_gap and res.is_instruction_gap:
                raise InstructionGapError(res)
            return res

    res = SelectionResult(
        fen=board.fen(),
        input_state=state,
        active_phase=None,
        selecting_rule=None,
        single_move_claimed=False,
        single_move_violation=None,
        is_instruction_gap=True,
        gap_type="NO_PHASE_ENTRY_HELD",
        gap_reason=(
            f"Checked phase entry conditions forward from {start_phase} "
            f"({list(PHASE_ORDER[start_phase_idx:])}), and none held."
        ),
        candidates=[],
        diagnostics=diagnostics,
        cage_info=cage_dict,
    )
    if raise_on_gap:
        raise InstructionGapError(res)
    return res


def advance_after_black_move(
    board_after_black: chess.Board,
    candidate: CandidateMove,
) -> MethodState:
    """Compute the MethodState after `candidate` was played by White and Black has replied
    reaching `board_after_black` (or immediately if `candidate.continuation_type == 'terminal'`).
    """
    if candidate.continuation_type == "terminal":
        return MethodState(
            mode="terminated",
            target_phase=None,
            target_rule=None,
            starting_corner=candidate.starting_corner,
        )

    if candidate.continuation_type == "proceed_phase":
        return MethodState(
            mode="proceed_phase",
            target_phase=candidate.continuation_target,
            target_rule=None,
            starting_corner=candidate.starting_corner,
        )

    if candidate.continuation_type == "continue_rule":
        return MethodState(
            mode="continue_rule",
            target_phase=None,
            target_rule=candidate.continuation_target,
            starting_corner=candidate.starting_corner,
        )

    if candidate.continuation_type == "b2_conditional":
        # B2: "Then after Black's move, if there is a queen quarter cage, proceed to phase two.
        # Otherwise, continue with B1."
        cage = get_queen_quarter_cage(board_after_black)
        if cage is not None:
            return MethodState(
                mode="proceed_phase",
                target_phase="TWO",
                target_rule=None,
                starting_corner=candidate.starting_corner,
            )
        return MethodState(
            mode="continue_rule",
            target_phase=None,
            target_rule="B1",
            starting_corner=candidate.starting_corner,
        )

    if candidate.continuation_type == "r1_conditional":
        # R1: "Then after any Black move, continue with M1 if there is a final cage;
        # otherwise continue with L1."
        cage = get_queen_quarter_cage(board_after_black)
        if cage is not None and cage.is_final:
            return MethodState(
                mode="continue_rule",
                target_phase=None,
                target_rule="M1",
                starting_corner=candidate.starting_corner,
            )
        return MethodState(
            mode="continue_rule",
            target_phase=None,
            target_rule="L1",
            starting_corner=candidate.starting_corner,
        )

    raise ValueError(f"Unknown continuation_type: {candidate.continuation_type}")


def inspect_position_with_continuations(
    fen: str, state: Optional[MethodState] = None
) -> Dict[str, Any]:
    """Return full JSON-serializable inspection of `fen` under `state`, including for each
    candidate move every legal Black reply and the resulting MethodState after that reply.
    """
    board = chess.Board(fen)
    res = select_candidates(board, state=state, raise_on_gap=False)
    out = res.to_dict()
    enriched_candidates: List[Dict[str, Any]] = []
    for cand in res.candidates:
        c_dict = asdict(cand)
        b_after_white = board.copy(stack=False)
        b_after_white.push(chess.Move.from_uci(cand.uci))
        black_replies: List[Dict[str, Any]] = []
        if b_after_white.is_game_over():
            c_dict["state_if_no_black_reply"] = advance_after_black_move(
                b_after_white, cand
            ).to_dict()
        else:
            for bmove in b_after_white.legal_moves:
                b_after_black = b_after_white.copy(stack=False)
                bsan = b_after_black.san(bmove)
                b_after_black.push(bmove)
                next_st = advance_after_black_move(b_after_black, cand)
                black_replies.append(
                    {
                        "black_uci": bmove.uci(),
                        "black_san": bsan,
                        "fen_after_black": b_after_black.fen(),
                        "next_state": next_st.to_dict(),
                    }
                )
        c_dict["after_black_replies"] = black_replies
        enriched_candidates.append(c_dict)
    out["candidates"] = enriched_candidates
    return out


# ---------------------------------------------------------------------------
# Command-Line Interface (JSON inspection & small game driver)
# ---------------------------------------------------------------------------

def _parse_state_args(args: argparse.Namespace) -> MethodState:
    if getattr(args, "state_json", None):
        return MethodState.from_dict(json.loads(args.state_json))
    return MethodState(
        mode=getattr(args, "mode", "initial"),
        target_phase=getattr(args, "target_phase", None),
        target_rule=getattr(args, "target_rule", None),
        starting_corner=getattr(args, "starting_corner", None),
    )


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Independent KQK quarter-board method selector and inspector."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    # 1. inspect command
    p_insp = sub.add_parser(
        "inspect",
        help="Inspect candidate moves, diagnostics, and continuations for a FEN and MethodState.",
    )
    p_insp.add_argument("fen", help="FEN string with White to move.")
    p_insp.add_argument(
        "--mode",
        default="initial",
        choices=["initial", "proceed_phase", "continue_rule", "terminated"],
        help="MethodState mode (default: initial).",
    )
    p_insp.add_argument(
        "--target-phase",
        default=None,
        help="Target phase when --mode=proceed_phase (ZERO_A, ZERO_B, ONE, TWO, THREE, FOUR, FIVE).",
    )
    p_insp.add_argument(
        "--target-rule",
        default=None,
        help="Target rule when --mode=continue_rule (e.g. ZB3, ZB4, B1, R1, L1, M1).",
    )
    p_insp.add_argument(
        "--starting-corner",
        default=None,
        help="Remembered Black's starting corner for Phase zero B (a8, h8, a1, h1).",
    )
    p_insp.add_argument(
        "--state-json",
        default=None,
        help="Full MethodState as a JSON object string (overrides individual state flags).",
    )

    # 2. play command (small game driver for self-checks and game generation)
    p_play = sub.add_parser(
        "play",
        help="Play a game from a starting FEN using the method selector for White.",
    )
    p_play.add_argument("fen", help="Starting FEN string with White to move.")
    p_play.add_argument(
        "--max-moves",
        type=int,
        default=50,
        help="Maximum White moves to play (default: 50).",
    )
    p_play.add_argument(
        "--white-choice",
        default="first",
        choices=["first", "last"],
        help="How to pick among tied White candidates when playing a single line.",
    )
    p_play.add_argument(
        "--black-policy",
        default="first",
        choices=["first", "last", "center"],
        help="Policy for choosing Black's reply in automated trace.",
    )

    args = parser.parse_args(argv)

    if args.cmd == "inspect":
        state = _parse_state_args(args)
        data = inspect_position_with_continuations(args.fen, state)
        print(json.dumps(data, indent=2))
        return 0

    if args.cmd == "play":
        board = chess.Board(args.fen)
        state = MethodState(mode="initial")
        steps: List[Dict[str, Any]] = []
        for move_num in range(1, args.max_moves + 1):
            res = select_candidates(board, state=state, raise_on_gap=False)
            if res.is_instruction_gap or not res.candidates:
                steps.append(
                    {
                        "move_number": move_num,
                        "fen_before_white": board.fen(),
                        "state_before_white": state.to_dict(),
                        "error": "instruction_gap",
                        "selection": res.to_dict(),
                    }
                )
                break
            cand = (
                res.candidates[0]
                if args.white_choice == "first"
                else res.candidates[-1]
            )
            wmove = chess.Move.from_uci(cand.uci)
            fen_before = board.fen()
            board.push(wmove)
            step_rec: Dict[str, Any] = {
                "move_number": move_num,
                "fen_before_white": fen_before,
                "state_before_white": state.to_dict(),
                "active_phase": res.active_phase,
                "selecting_rule": res.selecting_rule,
                "all_candidates": [c.uci for c in res.candidates],
                "all_candidates_san": [c.san for c in res.candidates],
                "single_move_violation": res.single_move_violation,
                "deep_red_mismatch": cand.deep_red_mismatch,
                "deep_red_reason": cand.deep_red_reason,
                "white_move_uci": cand.uci,
                "white_move_san": cand.san,
            }
            if board.is_game_over():
                state = advance_after_black_move(board, cand)
                step_rec["game_over_after_white"] = True
                step_rec["outcome"] = (
                    "checkmate" if board.is_checkmate() else "stalemate_or_draw"
                )
                step_rec["next_state"] = state.to_dict()
                steps.append(step_rec)
                break

            legal_black = list(board.legal_moves)
            if args.black_policy == "first":
                bmove = legal_black[0]
            elif args.black_policy == "last":
                bmove = legal_black[-1]
            else:
                # 'center': prefer moves closer to board center (files/ranks 3.5)
                bmove = min(
                    legal_black,
                    key=lambda m: abs(chess.square_file(m.to_square) - 3.5)
                    + abs(chess.square_rank(m.to_square) - 3.5),
                )
            bsan = board.san(bmove)
            board.push(bmove)
            state = advance_after_black_move(board, cand)
            step_rec["black_move_uci"] = bmove.uci()
            step_rec["black_move_san"] = bsan
            step_rec["fen_after_black"] = board.fen()
            step_rec["next_state"] = state.to_dict()
            steps.append(step_rec)

        print(
            json.dumps(
                {
                    "starting_fen": args.fen,
                    "final_fen": board.fen(),
                    "is_checkmate": board.is_checkmate(),
                    "is_stalemate": board.is_stalemate(),
                    "total_white_moves": len(steps),
                    "steps": steps,
                },
                indent=2,
            )
        )
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
