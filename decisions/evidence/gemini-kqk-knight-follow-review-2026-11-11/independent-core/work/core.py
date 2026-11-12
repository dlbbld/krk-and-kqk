"""Shared chess/geometry helpers, candidate/continuation types, and Phases 1-2 selector.

Implements the definitions and Phase 1-2 rules of `/review/instructions.md` literally
using `python-chess` (1.11.2) for legal move generation and terminal detection only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
import chess


# ---------------------------------------------------------------------------
# Board constants and finishing table (`## The words`)
# ---------------------------------------------------------------------------

CORNERS: tuple[chess.Square, ...] = (
    chess.A8,
    chess.H8,
    chess.A1,
    chess.H1,
)


@dataclass(frozen=True)
class FinishingRow:
    """Single row of the finishing squares table in `instructions.md` (lines 65-74)."""

    corner: chess.Square
    cage_lock_square: chess.Square
    support_mating_square: chess.Square
    mating_square: chess.Square

    @property
    def corner_name(self) -> str:
        return chess.square_name(self.corner)

    @property
    def cage_lock_name(self) -> str:
        return chess.square_name(self.cage_lock_square)

    @property
    def support_mating_name(self) -> str:
        return chess.square_name(self.support_mating_square)

    @property
    def mating_name(self) -> str:
        return chess.square_name(self.mating_square)


FINISHING_TABLE: tuple[FinishingRow, ...] = (
    FinishingRow(chess.A8, chess.D7, chess.B6, chess.B7),
    FinishingRow(chess.A8, chess.B5, chess.C7, chess.B7),
    FinishingRow(chess.H8, chess.E7, chess.G6, chess.G7),
    FinishingRow(chess.H8, chess.G5, chess.F7, chess.G7),
    FinishingRow(chess.A1, chess.D2, chess.B3, chess.B2),
    FinishingRow(chess.A1, chess.B4, chess.C2, chess.B2),
    FinishingRow(chess.H1, chess.E2, chess.G3, chess.G2),
    FinishingRow(chess.H1, chess.G4, chess.F2, chess.G2),
)

CAGE_LOCK_SQUARES_BY_CORNER: dict[chess.Square, tuple[chess.Square, chess.Square]] = {
    chess.A8: (chess.D7, chess.B5),
    chess.H8: (chess.E7, chess.G5),
    chess.A1: (chess.D2, chess.B4),
    chess.H1: (chess.E2, chess.G4),
}

FINISHING_ROW_BY_CORNER_AND_LOCK: dict[tuple[chess.Square, chess.Square], FinishingRow] = {
    (row.corner, row.cage_lock_square): row for row in FINISHING_TABLE
}


class EdgeLineId(str, Enum):
    """Identifier for the four outer board lines (`### Edges`)."""

    RANK_1 = "rank_1"
    RANK_8 = "rank_8"
    FILE_A = "file_a"
    FILE_H = "file_h"


@dataclass(frozen=True)
class EdgeLine:
    """An outer board line (rank 1, rank 8, a-file, or h-file)."""

    line_id: EdgeLineId
    squares: frozenset[chess.Square]


EDGE_LINES: tuple[EdgeLine, ...] = (
    EdgeLine(
        EdgeLineId.RANK_1,
        frozenset(chess.square(f, 0) for f in range(8)),
    ),
    EdgeLine(
        EdgeLineId.RANK_8,
        frozenset(chess.square(f, 7) for f in range(8)),
    ),
    EdgeLine(
        EdgeLineId.FILE_A,
        frozenset(chess.square(0, r) for r in range(8)),
    ),
    EdgeLine(
        EdgeLineId.FILE_H,
        frozenset(chess.square(7, r) for r in range(8)),
    ),
)


# ---------------------------------------------------------------------------
# Exceptions and gap / finding records
# ---------------------------------------------------------------------------


class GapKind(str, Enum):
    """Categories of instruction gaps, uniqueness violations, and mismatches."""

    INSTRUCTION_GAP = "instruction_gap"
    CONTINUATION_MISMATCH = "continuation_mismatch"
    STAR_UNIQUENESS_VIOLATION = "star_uniqueness_violation"
    AMBIGUOUS_DEFINITION = "ambiguous_definition"
    INVALID_POSITION = "invalid_position"


@dataclass(frozen=True)
class GapReport:
    """Structured record of an instruction gap, `*` violation, or DEEP RED mismatch."""

    kind: GapKind
    fen: str
    phase: Optional[int]
    rule_id: Optional[str]
    message: str
    quotation: Optional[str] = None


class InstructionGapError(RuntimeError):
    """Raised when an instruction gap leaves required candidates or lookups undetermined."""

    def __init__(self, report: GapReport) -> None:
        super().__init__(report.message)
        self.report = report


# ---------------------------------------------------------------------------
# Piece location helpers
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class KQKSquares:
    """Squares of White's king, White's queen, and Black's king."""

    white_king: chess.Square
    white_queen: chess.Square
    black_king: chess.Square


def get_kqk_squares(board: chess.Board) -> KQKSquares:
    """Extract the unique WK, WQ, and BK squares, or raise `InstructionGapError`."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wq_Set = board.pieces(chess.QUEEN, chess.WHITE)
    if wk is None or bk is None or len(wq_Set) != 1:
        raise InstructionGapError(
            GapReport(
                kind=GapKind.INVALID_POSITION,
                fen=board.fen(),
                phase=None,
                rule_id=None,
                message=(
                    "Position does not have exactly White king, White queen, and Black king "
                    f"(wk={wk}, wq_count={len(wq_Set)}, bk={bk})."
                ),
            )
        )
    wq = next(iter(wq_Set))
    return KQKSquares(white_king=wk, white_queen=wq, black_king=bk)


# ---------------------------------------------------------------------------
# Distances, squares, and edges (`### Distances and squares`, `### Edges`)
# ---------------------------------------------------------------------------


def is_guarded_by_our_king(board: chess.Board, square: chess.Square) -> bool:
    """**Square guarded by our king.** A square next to our king, including diagonally."""
    wk = get_kqk_squares(board).white_king
    return chess.square_distance(wk, square) == 1


def is_attacked_by_black_king(board: chess.Board, square: chess.Square) -> bool:
    """Ordinary chess king attack: a square at Chebyshev distance 1 from Black's king."""
    bk = get_kqk_squares(board).black_king
    return chess.square_distance(bk, square) == 1


def is_queen_target_safe_or_guarded(board: chess.Board, square: chess.Square) -> bool:
    """Condition used in Rules 1.1 and 2.1: guarded by our king or not attacked by Black's king."""
    return is_guarded_by_our_king(board, square) or not is_attacked_by_black_king(board, square)


def is_corner(square: chess.Square) -> bool:
    """Return True if `square` is one of the four board corners (`a8`, `h8`, `a1`, `h1`)."""
    return square in CORNERS


def is_free_corner(board: chess.Board, square: chess.Square) -> bool:
    """**Free corner.** An unoccupied board corner."""
    return square in CORNERS and board.piece_at(square) is None


def get_free_corners(board: chess.Board) -> tuple[chess.Square, ...]:
    """Return all unoccupied board corners in canonical order."""
    return tuple(sq for sq in CORNERS if board.piece_at(sq) is None)


def is_knight_distance(sq1: chess.Square, sq2: chess.Square) -> bool:
    """**Knight distance.** Two squares along a rank and one along a file, or vice versa."""
    df = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dr = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return (df == 1 and dr == 2) or (df == 2 and dr == 1)


def is_queen_at_knight_distance(board: chess.Board) -> bool:
    """Return True if White's queen is at knight distance from Black's king."""
    pieces = get_kqk_squares(board)
    return is_knight_distance(pieces.white_queen, pieces.black_king)


def is_on_edge_rank(square: chess.Square) -> bool:
    """Return True if `square` lies on rank 1 or rank 8."""
    r = chess.square_rank(square)
    return r in (0, 7)


def is_on_edge_file(square: chess.Square) -> bool:
    """Return True if `square` lies on the a-file or h-file."""
    f = chess.square_file(square)
    return f in (0, 7)


def is_empty_edge_line(board: chess.Board, edge_line: EdgeLine) -> bool:
    """**Empty edge line.** One of the four outer lines with neither king standing on it."""
    pieces = get_kqk_squares(board)
    return pieces.white_king not in edge_line.squares and pieces.black_king not in edge_line.squares


def get_empty_edge_lines(board: chess.Board) -> tuple[EdgeLine, ...]:
    """Return all outer lines on which neither king stands."""
    return tuple(line for line in EDGE_LINES if is_empty_edge_line(board, line))


def is_on_empty_edge_line(board: chess.Board, square: chess.Square) -> bool:
    """Return True if `square` lies on at least one empty edge line."""
    return any(square in line.squares for line in get_empty_edge_lines(board))


def get_empty_edge_line_squares(board: chess.Board) -> frozenset[chess.Square]:
    """Return the union of squares belonging to any empty edge line (including its corners)."""
    squares: set[chess.Square] = set()
    for line in get_empty_edge_lines(board):
        squares.update(line.squares)
    return frozenset(squares)


# ---------------------------------------------------------------------------
# Quarter cages and finishing squares (`### Quarter cages`, `### Finishing squares`)
# ---------------------------------------------------------------------------


def rectangular_block(sq1: chess.Square, sq2: chess.Square) -> frozenset[chess.Square]:
    """Return the inclusive rectangular block of squares with opposite corners `sq1` and `sq2`."""
    f1, f2 = chess.square_file(sq1), chess.square_file(sq2)
    r1, r2 = chess.square_rank(sq1), chess.square_rank(sq2)
    min_f, max_f = min(f1, f2), max(f1, f2)
    min_r, max_r = min(r1, r2), max(r1, r2)
    return frozenset(
        chess.square(f, r)
        for f in range(min_f, max_f + 1)
        for r in range(min_r, max_r + 1)
    )


@dataclass(frozen=True)
class QuarterCage:
    """Representation of a quarter cage (`### Quarter cages`)."""

    corner: chess.Square
    queen_square: chess.Square
    min_file: int
    max_file: int
    min_rank: int
    max_rank: int
    squares: frozenset[chess.Square]

    @property
    def width(self) -> int:
        """Number of files spanned by the quarter cage."""
        return self.max_file - self.min_file + 1

    @property
    def height(self) -> int:
        """Number of ranks spanned by the quarter cage."""
        return self.max_rank - self.min_rank + 1

    @property
    def size(self) -> int:
        """**Quarter cage size.** The number of squares in the quarter cage."""
        return len(self.squares)

    @property
    def is_valid(self) -> bool:
        """**Valid quarter cage.** Queen is not a knight's move from its corner."""
        return not is_knight_distance(self.queen_square, self.corner)

    @property
    def is_invalid(self) -> bool:
        """**Invalid quarter cage.** Queen is a knight's move from its corner."""
        return is_knight_distance(self.queen_square, self.corner)

    @property
    def is_one_rank(self) -> bool:
        """**One-rank quarter cage.** A valid quarter cage whose squares lie on exactly two ranks."""
        return self.is_valid and self.height == 2

    @property
    def is_one_file(self) -> bool:
        """**One-file quarter cage.** A valid quarter cage whose squares lie on exactly two files."""
        return self.is_valid and self.width == 2

    @property
    def is_one_line(self) -> bool:
        """**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage."""
        return self.is_one_rank or self.is_one_file

    @property
    def is_final(self) -> bool:
        """**Final cage.** A valid quarter cage with our queen on a cage lock square of its corner."""
        return self.is_valid and self.queen_square in CAGE_LOCK_SQUARES_BY_CORNER[self.corner]


def get_quarter_cage_for_corner(
    board: chess.Board, corner: chess.Square
) -> Optional[QuarterCage]:
    """Return the `QuarterCage` for `corner` if one exists in `board`, else `None`."""
    if corner not in CORNERS:
        raise ValueError(f"Not a board corner: {chess.square_name(corner)}")
    pieces = get_kqk_squares(board)
    q_sq = pieces.white_queen
    bk_sq = pieces.black_king
    wk_sq = pieces.white_king

    qf, qr = chess.square_file(q_sq), chess.square_rank(q_sq)
    bkf, bkr = chess.square_file(bk_sq), chess.square_rank(bk_sq)

    # Black's king must not stand on the queen's rank or file.
    if bkf == qf or bkr == qr:
        return None

    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    min_f, max_f = min(cf, qf), max(cf, qf)
    min_r, max_r = min(cr, qr), max(cr, qr)

    # Black's king must occupy a square of the block.
    if not (min_f <= bkf <= max_f and min_r <= bkr <= max_r):
        return None

    # Our king must be outside the whole block.
    wkf, wkr = chess.square_file(wk_sq), chess.square_rank(wk_sq)
    if min_f <= wkf <= max_f and min_r <= wkr <= max_r:
        return None

    block = rectangular_block(corner, q_sq)
    return QuarterCage(
        corner=corner,
        queen_square=q_sq,
        min_file=min_f,
        max_file=max_f,
        min_rank=min_r,
        max_rank=max_r,
        squares=block,
    )


def get_quarter_cages(board: chess.Board) -> tuple[QuarterCage, ...]:
    """Return all quarter cages present in `board` (geometrically at most one)."""
    cages: list[QuarterCage] = []
    for corner in CORNERS:
        cage = get_quarter_cage_for_corner(board, corner)
        if cage is not None:
            cages.append(cage)
    return tuple(cages)


def get_quarter_cage(board: chess.Board) -> Optional[QuarterCage]:
    """Return the unique `QuarterCage` in `board`, or `None` if none exists."""
    cages = get_quarter_cages(board)
    if not cages:
        return None
    if len(cages) > 1:
        raise InstructionGapError(
            GapReport(
                kind=GapKind.AMBIGUOUS_DEFINITION,
                fen=board.fen(),
                phase=None,
                rule_id=None,
                message=f"Multiple quarter cages found in position: {cages}",
            )
        )
    return cages[0]


def get_valid_quarter_cage(board: chess.Board) -> Optional[QuarterCage]:
    """Return the position's valid quarter cage if one exists, else `None`."""
    cage = get_quarter_cage(board)
    if cage is not None and cage.is_valid:
        return cage
    return None


def get_final_cage(board: chess.Board) -> Optional[QuarterCage]:
    """Return the position's final cage if one exists, else `None`."""
    cage = get_quarter_cage(board)
    if cage is not None and cage.is_final:
        return cage
    return None


def has_quarter_cage(board: chess.Board) -> bool:
    """Return True if any quarter cage (valid or invalid) exists in `board`."""
    return get_quarter_cage(board) is not None


def has_valid_quarter_cage(board: chess.Board) -> bool:
    """Return True if a valid quarter cage exists in `board`."""
    return get_valid_quarter_cage(board) is not None


def has_invalid_quarter_cage(board: chess.Board) -> bool:
    """Return True if an invalid quarter cage exists in `board`."""
    cage = get_quarter_cage(board)
    return cage is not None and cage.is_invalid


def has_final_cage(board: chess.Board) -> bool:
    """Return True if a final cage exists in `board`."""
    return get_final_cage(board) is not None


def get_one_line_cage_lock_squares(cage: QuarterCage) -> tuple[chess.Square, ...]:
    """Return the cage lock square(s) of a one-line quarter cage.

    Note: A 2x2 valid quarter cage is simultaneously a one-rank and a one-file
    quarter cage, so both cage lock squares of its corner match the literal
    definition (one on the queen's rank, one on the queen's file).
    """
    if not cage.is_one_line:
        return ()
    qf = chess.square_file(cage.queen_square)
    qr = chess.square_rank(cage.queen_square)
    matches: list[chess.Square] = []
    for lock_sq in CAGE_LOCK_SQUARES_BY_CORNER[cage.corner]:
        if cage.is_one_rank and chess.square_rank(lock_sq) == qr:
            if lock_sq not in matches:
                matches.append(lock_sq)
        if cage.is_one_file and chess.square_file(lock_sq) == qf:
            if lock_sq not in matches:
                matches.append(lock_sq)
    return tuple(matches)


def get_finishing_row_for_one_line_cage(
    cage: QuarterCage, fen: str = ""
) -> FinishingRow:
    """Return the unique `FinishingRow` of a one-line quarter cage, or raise `InstructionGapError`."""
    lock_squares = get_one_line_cage_lock_squares(cage)
    if len(lock_squares) != 1:
        raise InstructionGapError(
            GapReport(
                kind=GapKind.AMBIGUOUS_DEFINITION,
                fen=fen,
                phase=None,
                rule_id=None,
                message=(
                    f"One-line quarter cage (corner={chess.square_name(cage.corner)}, "
                    f"queen={chess.square_name(cage.queen_square)}) has {len(lock_squares)} "
                    f"cage lock squares: {[chess.square_name(s) for s in lock_squares]}."
                ),
            )
        )
    return FINISHING_ROW_BY_CORNER_AND_LOCK[(cage.corner, lock_squares[0])]


def get_finishing_row_for_final_cage(
    cage: QuarterCage, fen: str = ""
) -> FinishingRow:
    """Return the table row corresponding to a final cage (`cage.is_final`)."""
    if not cage.is_final:
        raise InstructionGapError(
            GapReport(
                kind=GapKind.INSTRUCTION_GAP,
                fen=fen,
                phase=4,
                rule_id=None,
                message=(
                    f"Quarter cage (corner={chess.square_name(cage.corner)}, "
                    f"queen={chess.square_name(cage.queen_square)}) is not a final cage."
                ),
            )
        )
    return FINISHING_ROW_BY_CORNER_AND_LOCK[(cage.corner, cage.queen_square)]


# ---------------------------------------------------------------------------
# Continuation, memory state, and candidate types (`## How to play`)
# ---------------------------------------------------------------------------


class ContinuationKind(str, Enum):
    """How the method continues after White's move."""

    FINISHED_MATE = "finished_mate"
    PROCEED_PHASE = "proceed_phase"
    CONTINUE_RULE = "continue_rule"
    CONDITIONAL_VALID_CAGE_AFTER_BLACK = "conditional_valid_cage_after_black"


@dataclass(frozen=True)
class Continuation:
    """Continuation prescribed by the selecting rule after White's move."""

    kind: ContinuationKind
    target_phase: Optional[int] = None
    target_rule: Optional[str] = None
    fallback_rule: Optional[str] = None
    requires_black_move: bool = True
    authorizes_mate_termination: bool = False
    description: str = ""


class ResumeMode(str, Enum):
    """Remembered control-flow state at the start of White's turn."""

    START = "start"
    PROCEED_PHASE = "proceed_phase"
    CONTINUE_RULE = "continue_rule"
    FINISHED = "finished"


@dataclass(frozen=True)
class MethodState:
    """State remembered by the player between turns."""

    mode: ResumeMode = ResumeMode.START
    target_phase: Optional[int] = 1
    target_rule: Optional[str] = None
    last_rule_id: Optional[str] = None

    @staticmethod
    def initial() -> MethodState:
        """Return the initial method state at the start of a game."""
        return MethodState(mode=ResumeMode.START, target_phase=1)


def resolve_continuation_after_black_move(
    continuation: Continuation,
    board_after_black: chess.Board,
    selecting_rule_id: Optional[str] = None,
) -> MethodState:
    """Resolve `continuation` into the next White turn's `MethodState` after Black's reply."""
    if continuation.kind == ContinuationKind.FINISHED_MATE:
        return MethodState(
            mode=ResumeMode.FINISHED,
            target_phase=None,
            target_rule=None,
            last_rule_id=selecting_rule_id,
        )
    if continuation.kind == ContinuationKind.PROCEED_PHASE:
        return MethodState(
            mode=ResumeMode.PROCEED_PHASE,
            target_phase=continuation.target_phase,
            target_rule=None,
            last_rule_id=selecting_rule_id,
        )
    if continuation.kind == ContinuationKind.CONTINUE_RULE:
        return MethodState(
            mode=ResumeMode.CONTINUE_RULE,
            target_phase=None,
            target_rule=continuation.target_rule,
            last_rule_id=selecting_rule_id,
        )
    if continuation.kind == ContinuationKind.CONDITIONAL_VALID_CAGE_AFTER_BLACK:
        # Rule 1.2: "Then after Black's move, if there is a valid quarter cage,
        # proceed to phase two. Otherwise, continue with 1.1."
        if has_valid_quarter_cage(board_after_black):
            return MethodState(
                mode=ResumeMode.PROCEED_PHASE,
                target_phase=continuation.target_phase or 2,
                target_rule=None,
                last_rule_id=selecting_rule_id,
            )
        return MethodState(
            mode=ResumeMode.CONTINUE_RULE,
            target_phase=None,
            target_rule=continuation.fallback_rule or "1.1",
            last_rule_id=selecting_rule_id,
        )
    raise ValueError(f"Unsupported continuation kind: {continuation.kind}")


@dataclass(frozen=True)
class CandidateMove:
    """A single candidate White move allowed by a rule, with post-move analysis."""

    move: chess.Move
    san: str
    uci: str
    phase: int
    rule_id: str
    continuation: Continuation
    post_fen: str
    post_cage: Optional[QuarterCage]
    delivers_mate: bool
    delivers_stalemate: bool
    has_legal_black_reply: bool
    continuation_mismatch: Optional[GapReport] = None


@dataclass(frozen=True)
class SelectionResult:
    """Result of evaluating a rule, phase, or multi-phase selector on a position."""

    fen: str
    entered_phase: bool
    phase: Optional[int]
    rule_id: Optional[str]
    is_star_rule: bool
    candidates: tuple[CandidateMove, ...] = ()
    gaps: tuple[GapReport, ...] = ()
    skipped_to_phase: Optional[int] = None
    entry_reason: str = ""

    @property
    def star_violation(self) -> bool:
        """True if a `*`-marked rule supplied 0 or >1 candidates."""
        return self.is_star_rule and len(self.candidates) != 1

    @property
    def has_continuation_mismatch(self) -> bool:
        """True if any candidate triggers a DEEP RED instruction/continuation mismatch."""
        return any(c.continuation_mismatch is not None for c in self.candidates)


# ---------------------------------------------------------------------------
# Candidate builder helper
# ---------------------------------------------------------------------------


def _build_candidate(
    board: chess.Board,
    move: chess.Move,
    phase: int,
    rule_id: str,
    continuation: Continuation,
    rule_quotation: str,
) -> CandidateMove:
    """Construct a `CandidateMove` and check for DEEP RED continuation mismatches."""
    san = board.san(move)
    uci = move.uci()
    post_board = board.copy()
    post_board.push(move)

    post_cage = get_quarter_cage(post_board)
    delivers_mate = post_board.is_checkmate()
    delivers_stalemate = post_board.is_stalemate()
    has_black_reply = any(post_board.legal_moves)

    mismatch: Optional[GapReport] = None
    if continuation.requires_black_move and not has_black_reply:
        outcome_str = (
            "checkmate"
            if delivers_mate
            else ("stalemate" if delivers_stalemate else "no legal Black move")
        )
        mismatch = GapReport(
            kind=GapKind.CONTINUATION_MISMATCH,
            fen=board.fen(),
            phase=phase,
            rule_id=rule_id,
            message=(
                f"DEEP RED continuation mismatch in rule {rule_id}: move {san} ({uci}) "
                f"results in {outcome_str} ({post_board.fen()}), so the stated continuation "
                f"({continuation.description!r}) requiring a Black move cannot occur."
            ),
            quotation=rule_quotation,
        )

    return CandidateMove(
        move=move,
        san=san,
        uci=uci,
        phase=phase,
        rule_id=rule_id,
        continuation=continuation,
        post_fen=post_board.fen(),
        post_cage=post_cage,
        delivers_mate=delivers_mate,
        delivers_stalemate=delivers_stalemate,
        has_legal_black_reply=has_black_reply,
        continuation_mismatch=mismatch,
    )


# ---------------------------------------------------------------------------
# Phase One: build a quarter cage (`### Phase one: build a quarter cage`)
# ---------------------------------------------------------------------------

RULE_1_1_QUOTE = (
    "1.1 Build a quarter cage. If a queen move to a square guarded by our king "
    "or a square not attacked by the black king can build a valid quarter cage, "
    "play it - Then if this move produces mate, we are finished. Otherwise, "
    "after any Black move, proceed to phase two."
)

RULE_1_2_QUOTE = (
    "1.2 Reach an empty edge line. If the queen is neither in a corner nor on an "
    "empty edge line, move it to any empty edge line, to a square not attacked by "
    "the black king, including a corner of that line, whether the other edge line "
    "through the corner is empty or occupied by either king - Then after Black's "
    "move, if there is a valid quarter cage, proceed to phase two. Otherwise, "
    "continue with 1.1."
)

RULE_1_3_QUOTE = (
    "1.3 Reach a corner. Move the queen to any free corner not attacked by the "
    "black king - Then after any Black move, continue with 1.1."
)


def phase1_entry_condition(board: chess.Board) -> bool:
    """**Enter if:** there is no quarter cage or there is an invalid quarter cage."""
    cage = get_quarter_cage(board)
    return cage is None or cage.is_invalid


def rule_1_1_candidates(board: chess.Board) -> tuple[CandidateMove, ...]:
    """Evaluate Rule 1.1 (`Build a quarter cage`) and return all allowed candidates."""
    pieces = get_kqk_squares(board)
    q_sq = pieces.white_queen
    candidates: list[CandidateMove] = []

    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if not is_queen_target_safe_or_guarded(board, move.to_square):
            continue

        post_board = board.copy()
        post_board.push(move)
        if not has_valid_quarter_cage(post_board):
            continue

        if post_board.is_checkmate():
            continuation = Continuation(
                kind=ContinuationKind.FINISHED_MATE,
                requires_black_move=False,
                authorizes_mate_termination=True,
                description="if this move produces mate, we are finished",
            )
        else:
            continuation = Continuation(
                kind=ContinuationKind.PROCEED_PHASE,
                target_phase=2,
                requires_black_move=True,
                authorizes_mate_termination=True,
                description="after any Black move, proceed to phase two",
            )

        candidates.append(
            _build_candidate(
                board=board,
                move=move,
                phase=1,
                rule_id="1.1",
                continuation=continuation,
                rule_quotation=RULE_1_1_QUOTE,
            )
        )

    return tuple(candidates)


def rule_1_2_candidates(board: chess.Board) -> tuple[CandidateMove, ...]:
    """Evaluate Rule 1.2 (`Reach an empty edge line`) and return all allowed candidates.

    Note: Unlike Rules 1.1 and 2.1, Rule 1.2's literal text allows only a square
    "not attacked by the black king" (without "a square guarded by our king") and
    contains no mate-termination clause before "Then after Black's move...".
    """
    pieces = get_kqk_squares(board)
    q_sq = pieces.white_queen

    # Precondition: "If the queen is neither in a corner nor on an empty edge line"
    if is_corner(q_sq) or is_on_empty_edge_line(board, q_sq):
        return ()

    empty_edge_squares = get_empty_edge_line_squares(board)
    if not empty_edge_squares:
        return ()

    continuation = Continuation(
        kind=ContinuationKind.CONDITIONAL_VALID_CAGE_AFTER_BLACK,
        target_phase=2,
        fallback_rule="1.1",
        requires_black_move=True,
        authorizes_mate_termination=False,
        description=(
            "after Black's move, if there is a valid quarter cage, proceed to "
            "phase two; otherwise, continue with 1.1"
        ),
    )

    candidates: list[CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if move.to_square not in empty_edge_squares:
            continue
        if is_attacked_by_black_king(board, move.to_square):
            continue

        candidates.append(
            _build_candidate(
                board=board,
                move=move,
                phase=1,
                rule_id="1.2",
                continuation=continuation,
                rule_quotation=RULE_1_2_QUOTE,
            )
        )

    return tuple(candidates)


def rule_1_3_candidates(board: chess.Board) -> tuple[CandidateMove, ...]:
    """Evaluate Rule 1.3 (`Reach a corner`) and return all allowed candidates."""
    pieces = get_kqk_squares(board)
    q_sq = pieces.white_queen
    free_corners = set(get_free_corners(board))
    if not free_corners:
        return ()

    continuation = Continuation(
        kind=ContinuationKind.CONTINUE_RULE,
        target_rule="1.1",
        requires_black_move=True,
        authorizes_mate_termination=False,
        description="after any Black move, continue with 1.1",
    )

    candidates: list[CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if move.to_square not in free_corners:
            continue
        if is_attacked_by_black_king(board, move.to_square):
            continue

        candidates.append(
            _build_candidate(
                board=board,
                move=move,
                phase=1,
                rule_id="1.3",
                continuation=continuation,
                rule_quotation=RULE_1_3_QUOTE,
            )
        )

    return tuple(candidates)


PHASE_1_RULES = (
    ("1.1", False, rule_1_1_candidates),
    ("1.2", False, rule_1_2_candidates),
    ("1.3", False, rule_1_3_candidates),
)


def select_phase1(
    board: chess.Board,
    start_rule: str = "1.1",
    check_entry: bool = True,
) -> SelectionResult:
    """Run Phase 1 rule selection on `board`.

    If `check_entry` is True and Phase 1's entry condition does not hold, returns
    `entered_phase=False` and `skipped_to_phase=2`. When continuing directly at a
    named rule (`check_entry=False`), evaluates from `start_rule` without rechecking
    the phase entry condition.
    """
    if check_entry and not phase1_entry_condition(board):
        return SelectionResult(
            fen=board.fen(),
            entered_phase=False,
            phase=1,
            rule_id=None,
            is_star_rule=False,
            skipped_to_phase=2,
            entry_reason="Phase 1 skipped: a valid quarter cage is already present.",
        )

    rule_ids = [r[0] for r in PHASE_1_RULES]
    if start_rule not in rule_ids:
        raise ValueError(f"Unknown Phase 1 rule: {start_rule!r}")
    start_idx = rule_ids.index(start_rule)

    for rule_id, is_star, fn in PHASE_1_RULES[start_idx:]:
        candidates = fn(board)
        if candidates:
            gaps = tuple(
                c.continuation_mismatch
                for c in candidates
                if c.continuation_mismatch is not None
            )
            return SelectionResult(
                fen=board.fen(),
                entered_phase=True,
                phase=1,
                rule_id=rule_id,
                is_star_rule=is_star,
                candidates=candidates,
                gaps=gaps,
                entry_reason=(
                    "Entered Phase 1 via entry condition."
                    if check_entry
                    else f"Continued directly at rule {start_rule}."
                ),
            )

    gap = GapReport(
        kind=GapKind.INSTRUCTION_GAP,
        fen=board.fen(),
        phase=1,
        rule_id=start_rule,
        message=(
            f"Phase 1 exhausted starting from rule {start_rule}: none of rules "
            f"{rule_ids[start_idx:]} supplied a candidate move."
        ),
    )
    return SelectionResult(
        fen=board.fen(),
        entered_phase=True,
        phase=1,
        rule_id=None,
        is_star_rule=False,
        candidates=(),
        gaps=(gap,),
        entry_reason=(
            "Entered Phase 1 via entry condition, but no rule matched."
            if check_entry
            else f"Continued at rule {start_rule}, but no rule matched."
        ),
    )


# ---------------------------------------------------------------------------
# Phase Two: shrink the quarter cage as much as possible (`### Phase two`)
# ---------------------------------------------------------------------------

RULE_2_1_QUOTE = (
    "2.1 Shrink as much as possible. Move the queen along its rank, file or "
    "diagonal to a square guarded by our king or a square not attacked by Black "
    "to make the smallest valid quarter cage available with the same corner - "
    "Then if this move produces mate, we are finished. Otherwise, after any "
    "Black move, proceed to phase three."
)


def _shrinking_moves_with_same_corner(
    board: chess.Board,
) -> tuple[Optional[QuarterCage], list[tuple[chess.Move, QuarterCage, chess.Board]]]:
    """Return `(current_valid_cage, list_of_(move, new_valid_cage, post_board))`
    for all legal queen moves to a king-guarded or non-BK-attacked square that
    produce a strictly smaller valid quarter cage with the same corner.
    """
    current_cage = get_valid_quarter_cage(board)
    if current_cage is None:
        return None, []

    pieces = get_kqk_squares(board)
    q_sq = pieces.white_queen
    corner = current_cage.corner
    current_size = current_cage.size

    shrinking: list[tuple[chess.Move, QuarterCage, chess.Board]] = []
    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if not is_queen_target_safe_or_guarded(board, move.to_square):
            continue

        post_board = board.copy()
        post_board.push(move)
        new_cage = get_quarter_cage_for_corner(post_board, corner)
        if new_cage is None or not new_cage.is_valid:
            continue
        if new_cage.size < current_size:
            shrinking.append((move, new_cage, post_board))

    return current_cage, shrinking


def phase2_entry_condition(board: chess.Board) -> bool:
    """**Enter if:** there is a valid quarter cage and a queen move to a square
    guarded by our king or a square not attacked by Black can make a smaller
    valid quarter cage with the same corner.
    """
    current_cage, shrinking = _shrinking_moves_with_same_corner(board)
    return current_cage is not None and len(shrinking) > 0


def rule_2_1_candidates(board: chess.Board) -> tuple[CandidateMove, ...]:
    """Evaluate Rule 2.1 (`Shrink as much as possible`) and return all tied minimum-size moves."""
    current_cage, shrinking = _shrinking_moves_with_same_corner(board)
    if current_cage is None or not shrinking:
        return ()

    min_size = min(new_cage.size for _, new_cage, _ in shrinking)
    candidates: list[CandidateMove] = []

    for move, new_cage, post_board in shrinking:
        if new_cage.size != min_size:
            continue

        if post_board.is_checkmate():
            continuation = Continuation(
                kind=ContinuationKind.FINISHED_MATE,
                requires_black_move=False,
                authorizes_mate_termination=True,
                description="if this move produces mate, we are finished",
            )
        else:
            continuation = Continuation(
                kind=ContinuationKind.PROCEED_PHASE,
                target_phase=3,
                requires_black_move=True,
                authorizes_mate_termination=True,
                description="after any Black move, proceed to phase three",
            )

        candidates.append(
            _build_candidate(
                board=board,
                move=move,
                phase=2,
                rule_id="2.1",
                continuation=continuation,
                rule_quotation=RULE_2_1_QUOTE,
            )
        )

    return tuple(candidates)


def select_phase2(
    board: chess.Board,
    start_rule: str = "2.1",
    check_entry: bool = True,
) -> SelectionResult:
    """Run Phase 2 rule selection on `board`.

    If `check_entry` is True and Phase 2's entry condition does not hold, returns
    `entered_phase=False` and `skipped_to_phase=3`.
    """
    if start_rule != "2.1":
        raise ValueError(f"Unknown Phase 2 rule: {start_rule!r}")

    if check_entry and not phase2_entry_condition(board):
        return SelectionResult(
            fen=board.fen(),
            entered_phase=False,
            phase=2,
            rule_id=None,
            is_star_rule=False,
            skipped_to_phase=3,
            entry_reason=(
                "Phase 2 skipped: no valid quarter cage or no smaller valid "
                "quarter cage with the same corner is available."
            ),
        )

    candidates = rule_2_1_candidates(board)
    if candidates:
        gaps = tuple(
            c.continuation_mismatch
            for c in candidates
            if c.continuation_mismatch is not None
        )
        return SelectionResult(
            fen=board.fen(),
            entered_phase=True,
            phase=2,
            rule_id="2.1",
            is_star_rule=False,
            candidates=candidates,
            gaps=gaps,
            entry_reason=(
                "Entered Phase 2 via entry condition."
                if check_entry
                else "Continued directly at rule 2.1."
            ),
        )

    gap = GapReport(
        kind=GapKind.INSTRUCTION_GAP,
        fen=board.fen(),
        phase=2,
        rule_id="2.1",
        message="Rule 2.1 supplied no shrinking candidate move.",
    )
    return SelectionResult(
        fen=board.fen(),
        entered_phase=True,
        phase=2,
        rule_id=None,
        is_star_rule=False,
        candidates=(),
        gaps=(gap,),
        entry_reason="Phase 2 entered/continued, but rule 2.1 supplied no candidate.",
    )


# ---------------------------------------------------------------------------
# Combined Phases One and Two selector
# ---------------------------------------------------------------------------


def select_phases_one_and_two(
    board: chess.Board,
    state: Optional[MethodState] = None,
) -> SelectionResult:
    """Evaluate Phases 1 and 2 on `board` according to `state` (default: start of method).

    - When starting the method (`ResumeMode.START`) or proceeding to Phase 1:
      checks Phase 1's entry condition; if it holds, runs Phase 1. Otherwise
      cascades forward to Phase 2 and checks Phase 2's entry condition. If Phase 2's
      entry condition also does not hold, returns `entered_phase=False` with
      `skipped_to_phase=3` (leaving Phases 3 and 4 to the later turn).
    - When proceeding to Phase 2 (`ResumeMode.PROCEED_PHASE` with `target_phase=2`):
      checks Phase 2's entry condition; if false, returns `skipped_to_phase=3`.
    - When continuing at a named rule in Phase 1 or Phase 2 (`ResumeMode.CONTINUE_RULE`):
      jumps directly to that rule without rechecking the phase entry condition.
    """
    if state is None:
        state = MethodState.initial()

    if state.mode == ResumeMode.FINISHED:
        return SelectionResult(
            fen=board.fen(),
            entered_phase=False,
            phase=None,
            rule_id=None,
            is_star_rule=False,
            entry_reason="Method state is already finished.",
        )

    if state.mode == ResumeMode.CONTINUE_RULE:
        if state.target_rule in ("1.1", "1.2", "1.3"):
            return select_phase1(board, start_rule=state.target_rule, check_entry=False)
        if state.target_rule == "2.1":
            return select_phase2(board, start_rule="2.1", check_entry=False)
        return SelectionResult(
            fen=board.fen(),
            entered_phase=False,
            phase=None,
            rule_id=None,
            is_star_rule=False,
            skipped_to_phase=3 if state.target_rule and state.target_rule.startswith("3.") else 4,
            entry_reason=f"Rule {state.target_rule} belongs to a later phase (Phases 3-4).",
        )

    start_phase = state.target_phase or 1
    if start_phase <= 1:
        p1 = select_phase1(board, start_rule="1.1", check_entry=True)
        if p1.entered_phase:
            return p1
        start_phase = 2

    if start_phase == 2:
        return select_phase2(board, start_rule="2.1", check_entry=True)

    return SelectionResult(
        fen=board.fen(),
        entered_phase=False,
        phase=None,
        rule_id=None,
        is_star_rule=False,
        skipped_to_phase=start_phase,
        entry_reason=f"Target phase {start_phase} is beyond Phases 1-2.",
    )
