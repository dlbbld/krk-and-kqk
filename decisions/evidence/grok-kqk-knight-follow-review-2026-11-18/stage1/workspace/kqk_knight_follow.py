#!/usr/bin/env python3
"""KQK knight-follow: White's king and queen versus Black's king.

Playing rules are taken literally from instructions.md. python-chess supplies
legality and terminal detection only. It does not choose moves or add safety
filters the text does not state.

Run:
  python3 kqk_knight_follow.py check
  python3 kqk_knight_follow.py candidates --fen FEN [--memory SPEC]
  python3 kqk_knight_follow.py games

Memory SPEC:
  phase:1 | phase:2 | phase:3 | phase:4
  rule:1.1 | rule:3.1 | rule:4.1 | ...
  after:1.2
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from typing import Callable, Iterable, Optional

import chess

# --- squares and tables -------------------------------------------------------

CORNERS = (chess.A1, chess.A8, chess.H1, chess.H8)

EDGE_LINES: tuple[tuple[str, frozenset[int]], ...] = (
    ("rank 1", frozenset(chess.square(f, 0) for f in range(8))),
    ("rank 8", frozenset(chess.square(f, 7) for f in range(8))),
    ("a-file", frozenset(chess.square(0, r) for r in range(8))),
    ("h-file", frozenset(chess.square(7, r) for r in range(8))),
)

# Quarter-cage corner, queen cage lock square, support mating square, mating square.
# The note that a support square is a knight's move from the corner is not used
# as a filter; the table is the instruction.
_LOCK_ROWS = (
    ("a8", "d7", "b6", "b7"),
    ("a8", "b5", "c7", "b7"),
    ("h8", "e7", "g6", "g7"),
    ("h8", "g5", "f7", "g7"),
    ("a1", "d2", "b3", "b2"),
    ("a1", "b4", "c2", "b2"),
    ("h1", "e2", "g3", "g2"),
    ("h1", "g4", "f2", "g2"),
)

LOCK_TABLE: dict[tuple[int, int], tuple[int, int]] = {}
LOCKS_OF_CORNER: dict[int, tuple[int, int]] = {}
for _corner, _lock, _support, _mating in _LOCK_ROWS:
    c = chess.parse_square(_corner)
    lock = chess.parse_square(_lock)
    LOCK_TABLE[(c, lock)] = (chess.parse_square(_support), chess.parse_square(_mating))
    LOCKS_OF_CORNER.setdefault(c, ())
    LOCKS_OF_CORNER[c] = LOCKS_OF_CORNER[c] + (lock,)

PHASE_RULES = {
    1: ("1.1", "1.2", "1.3"),
    2: ("2.1",),
    3: ("3.1", "3.2", "3.3", "3.4", "3.5", "3.6"),
    4: ("4.1", "4.2"),
}

STAR_RULES = frozenset({"3.1", "3.2", "3.3", "3.5", "4.1", "4.2"})


# --- result objects -----------------------------------------------------------

class InputError(Exception):
    """The position is outside the stated KQK, White-to-move domain."""


@dataclass(frozen=True)
class Memory:
    """Continuation the instructions tell White to remember.

    This is the method's only stored fact. Cages and squares are re-derived
    from the position when a rule asks for them.
    """

    kind: str  # enter_phase | at_rule | after_1_2 | finished | unspecified
    phase: Optional[int] = None
    rule: Optional[str] = None
    detail: str = ""

    @staticmethod
    def enter_phase(phase: int) -> "Memory":
        return Memory("enter_phase", phase=phase)

    @staticmethod
    def at_rule(rule: str) -> "Memory":
        return Memory("at_rule", rule=rule)

    @staticmethod
    def after_1_2() -> "Memory":
        return Memory("after_1_2")

    @staticmethod
    def finished() -> "Memory":
        return Memory("finished")

    @staticmethod
    def unspecified(detail: str) -> "Memory":
        return Memory("unspecified", detail=detail)

    def label(self) -> str:
        if self.kind == "enter_phase":
            return f"enter phase {self.phase} (check its entry, then later phases)"
        if self.kind == "at_rule":
            return f"continue at rule {self.rule} (do not recheck the phase entry)"
        if self.kind == "after_1_2":
            return (
                "after 1.2: if there is a valid quarter cage, enter phase 2; "
                "otherwise continue at 1.1"
            )
        if self.kind == "finished":
            return "finished"
        return f"no continuation stated ({self.detail})"


@dataclass(frozen=True)
class Gap:
    """Labelled instruction-gap. Selection stops; it does not fall through."""

    rule: str
    message: str

    def label(self) -> str:
        return f"instruction-gap [{self.rule}]: {self.message}"


@dataclass(frozen=True)
class Candidate:
    rule: str
    move: chess.Move
    uci: str
    san: str
    continuation: Memory
    # none | if_mate_finished | claimed_mate
    authorization: str
    star: bool

    def continuation_label(self) -> str:
        if self.authorization == "if_mate_finished":
            return (
                "if this move produces mate, finished; otherwise "
                + self.continuation.label()
            )
        if self.authorization == "claimed_mate":
            return "claimed mate (the rule states 'This is mate.')"
        return self.continuation.label()


@dataclass
class Selection:
    candidates: list[Candidate]
    traces: list[str]
    memory: Memory


# --- geometry -----------------------------------------------------------------

def knight_distance(a: int, b: int) -> bool:
    df = abs(chess.square_file(a) - chess.square_file(b))
    dr = abs(chess.square_rank(a) - chess.square_rank(b))
    return (df, dr) in ((1, 2), (2, 1))


def chebyshev(a: int, b: int) -> int:
    return max(
        abs(chess.square_file(a) - chess.square_file(b)),
        abs(chess.square_rank(a) - chess.square_rank(b)),
    )


def rectangle(a: int, b: int) -> frozenset[int]:
    f1, r1 = chess.square_file(a), chess.square_rank(a)
    f2, r2 = chess.square_file(b), chess.square_rank(b)
    squares = [
        chess.square(f, r)
        for f in range(min(f1, f2), max(f1, f2) + 1)
        for r in range(min(r1, r2), max(r1, r2) + 1)
    ]
    return frozenset(squares)


def king_guards(king_sq: int, square: int) -> bool:
    """Square next to our king, including diagonally. Not the king's own square."""
    return chebyshev(king_sq, square) == 1


def black_king_attacks(bk: int, square: int) -> bool:
    return chebyshev(bk, square) == 1


def on_edge_rank(square: int) -> bool:
    # "Edge rank" is not formally defined. Ordinary meaning, matching the
    # outer ranks named under king-free edge lines: rank 1 or rank 8.
    return chess.square_rank(square) in (0, 7)


def on_edge_file(square: int) -> bool:
    return chess.square_file(square) in (0, 7)


@dataclass(frozen=True)
class Cage:
    corner: int
    queen: int
    squares: frozenset[int]
    valid: bool

    @property
    def size(self) -> int:
        return len(self.squares)

    @property
    def one_rank(self) -> bool:
        ranks = {chess.square_rank(s) for s in self.squares}
        return self.valid and len(ranks) == 2

    @property
    def one_file(self) -> bool:
        files = {chess.square_file(s) for s in self.squares}
        return self.valid and len(files) == 2

    @property
    def is_target(self) -> bool:
        return self.valid and (self.corner, self.queen) in LOCK_TABLE

    def support_and_mating(self) -> Optional[tuple[int, int]]:
        return LOCK_TABLE.get((self.corner, self.queen))

    def describe(self) -> str:
        kind = "valid" if self.valid else "invalid"
        extra = []
        if self.one_rank and self.one_file:
            extra.append("one-rank and one-file")
        elif self.one_rank:
            extra.append("one-rank")
        elif self.one_file:
            extra.append("one-file")
        if self.is_target:
            support, mating = LOCK_TABLE[(self.corner, self.queen)]
            extra.append(
                f"target support {chess.square_name(support)} "
                f"mating {chess.square_name(mating)}"
            )
        suffix = f" ({', '.join(extra)})" if extra else ""
        return (
            f"{kind} quarter cage corner {chess.square_name(self.corner)} "
            f"size {self.size}{suffix}"
        )


def queen_square(board: chess.Board) -> int:
    queens = board.pieces(chess.QUEEN, chess.WHITE)
    if len(queens) != 1:
        raise InputError("White does not have exactly one queen")
    return next(iter(queens))


def validate_kqk(board: chess.Board) -> None:
    if board.turn != chess.WHITE:
        raise InputError("the method is specified with White to move")
    if not board.is_valid():
        raise InputError("position is not a legal chess position")
    white_queens = board.pieces(chess.QUEEN, chess.WHITE)
    other = (
        board.pieces(chess.QUEEN, chess.BLACK)
        or board.pawns
        or board.rooks
        or board.bishops
        or board.knights
    )
    if len(white_queens) != 1 or other:
        raise InputError("not a bare white king and queen versus a black king")


def quarter_cages(board: chess.Board) -> list[Cage]:
    """Every block the definitions call a quarter cage, valid or invalid."""
    queen = queen_square(board)
    bk = board.king(chess.BLACK)
    wk = board.king(chess.WHITE)
    found: list[Cage] = []
    for corner in CORNERS:
        squares = rectangle(queen, corner)
        if bk not in squares:
            continue
        if chess.square_rank(bk) == chess.square_rank(queen):
            continue
        if chess.square_file(bk) == chess.square_file(queen):
            continue
        if wk in squares:
            continue
        found.append(
            Cage(
                corner=corner,
                queen=queen,
                squares=squares,
                valid=not knight_distance(queen, corner),
            )
        )
    return found


def valid_cages(board: chess.Board) -> list[Cage]:
    return [c for c in quarter_cages(board) if c.valid]


def target_cages(board: chess.Board) -> list[Cage]:
    return [c for c in valid_cages(board) if c.is_target]


def king_free_edge_lines(board: chess.Board) -> list[tuple[str, frozenset[int]]]:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    return [
        (name, squares)
        for name, squares in EDGE_LINES
        if wk not in squares and bk not in squares
    ]


def queen_on_king_free_edge(board: chess.Board, queen: int) -> bool:
    return any(queen in squares for _, squares in king_free_edge_lines(board))


def describe_position(board: chess.Board) -> str:
    cages = quarter_cages(board)
    parts = [c.describe() for c in cages] or ["no quarter cage"]
    queen = queen_square(board)
    bk = board.king(chess.BLACK)
    parts.append(
        "queen at knight distance" if knight_distance(queen, bk) else "queen not at knight distance"
    )
    free = [name for name, _ in king_free_edge_lines(board)]
    parts.append("king-free edges: " + (", ".join(free) if free else "none"))
    if chess.square_name(queen) and queen in CORNERS:
        parts.append("queen is in a corner")
    return "; ".join(parts)


# --- move helpers -------------------------------------------------------------

def legal_queen_moves(board: chess.Board) -> list[chess.Move]:
    queen = queen_square(board)
    return [m for m in board.legal_moves if m.from_square == queen]


def legal_king_moves(board: chess.Board) -> list[chess.Move]:
    king = board.king(chess.WHITE)
    return [m for m in board.legal_moves if m.from_square == king]


def safe_for_cage_build(board: chess.Board, square: int) -> bool:
    """Guarded by our king, or not attacked by Black's king."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    return king_guards(wk, square) or not black_king_attacks(bk, square)


def candidate(
    board: chess.Board,
    rule: str,
    move: chess.Move,
    continuation: Memory,
    authorization: str,
) -> Candidate:
    return Candidate(
        rule=rule,
        move=move,
        uci=move.uci(),
        san=board.san(move),
        continuation=continuation,
        authorization=authorization,
        star=rule in STAR_RULES,
    )


def _push_cage_with_corner(board: chess.Board, move: chess.Move, corner: int) -> Optional[Cage]:
    board.push(move)
    try:
        for cage in valid_cages(board):
            if cage.corner == corner:
                return cage
        return None
    finally:
        board.pop()


def shrink_moves(board: chess.Board, cage: Cage, smallest_only: bool) -> list[tuple[int, chess.Move]]:
    """Queen moves to a safe square that make a smaller valid cage, same corner.

    'Along its rank, file or diagonal' is the queen's ordinary move. python-chess
    legal moves already are exactly those slides. No further filter is applied.
    """
    found: list[tuple[int, chess.Move]] = []
    for move in legal_queen_moves(board):
        if not safe_for_cage_build(board, move.to_square):
            continue
        new_cage = _push_cage_with_corner(board, move, cage.corner)
        if new_cage is not None and new_cage.size < cage.size:
            found.append((new_cage.size, move))
    if not found or not smallest_only:
        return found
    best = min(size for size, _ in found)
    return [(size, move) for size, move in found if size == best]


def _keeps_valid_same_corner(board: chess.Board, move: chess.Move, corner: int) -> bool:
    return _push_cage_with_corner(board, move, corner) is not None


def _target_after(board: chess.Board, move: chess.Move) -> bool:
    board.push(move)
    try:
        return len(target_cages(board)) > 0
    finally:
        board.pop()


def knight_distance_squares(origin_file_or_none: Optional[int], bk: int, *, file_fixed: Optional[int] = None, rank_fixed: Optional[int] = None) -> list[int]:
    squares = []
    for df, dr in ((1, 2), (1, -2), (-1, 2), (-1, -2), (2, 1), (2, -1), (-2, 1), (-2, -1)):
        f = chess.square_file(bk) + df
        r = chess.square_rank(bk) + dr
        if not (0 <= f < 8 and 0 <= r < 8):
            continue
        if file_fixed is not None and f != file_fixed:
            continue
        if rank_fixed is not None and r != rank_fixed:
            continue
        squares.append(chess.square(f, r))
    return squares


# --- rules --------------------------------------------------------------------
# Each rule returns:
#   None  — condition false, try the next rule
#   Gap   — condition holds (or the rule is unconditional) but the required
#           move is undefined or absent. Do not try a later rule.
#   list  — candidates, possibly more than one

def rule_1_1(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    moves = []
    for move in legal_queen_moves(board):
        if not safe_for_cage_build(board, move.to_square):
            continue
        board.push(move)
        try:
            built = bool(valid_cages(board))
        finally:
            board.pop()
        if built:
            moves.append(
                candidate(
                    board,
                    "1.1",
                    move,
                    Memory.enter_phase(2),
                    "if_mate_finished",
                )
            )
    # The condition is existential ("if a queen move ... can"). Empty means
    # the rule does not apply.
    return moves or None


def rule_1_2(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    queen = queen_square(board)
    if queen in CORNERS or queen_on_king_free_edge(board, queen):
        return None
    free_squares: set[int] = set()
    for _, squares in king_free_edge_lines(board):
        free_squares |= set(squares)
    bk = board.king(chess.BLACK)
    moves = []
    for move in legal_queen_moves(board):
        if move.to_square not in free_squares:
            continue
        if black_king_attacks(bk, move.to_square):
            continue
        moves.append(
            candidate(board, "1.2", move, Memory.after_1_2(), "none")
        )
    if moves:
        return moves
    if not free_squares:
        why = "no king-free edge line exists"
    else:
        why = (
            "no legal queen move reaches a square of a king-free edge line "
            "that is not attacked by Black's king"
        )
    return Gap(
        "1.2",
        "the queen is neither in a corner nor on a king-free edge line, but " + why,
    )


def rule_1_3(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    bk = board.king(chess.BLACK)
    free = {
        sq
        for sq in CORNERS
        if board.piece_at(sq) is None and not black_king_attacks(bk, sq)
    }
    moves = [
        candidate(board, "1.3", move, Memory.at_rule("1.1"), "none")
        for move in legal_queen_moves(board)
        if move.to_square in free
    ]
    if moves:
        return moves
    return Gap(
        "1.3",
        "no legal queen move reaches a free corner not attacked by Black's king",
    )


def _unique_valid_cage(board: chess.Board, rule: str) -> Cage | Gap | None:
    cages = valid_cages(board)
    if len(cages) > 1:
        return Gap(
            rule,
            f"{len(cages)} valid quarter cages; 'the' quarter cage corner is undefined",
        )
    if not cages:
        return None
    return cages[0]


def rule_2_1(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    cage = _unique_valid_cage(board, "2.1")
    if isinstance(cage, Gap):
        return cage
    if cage is None:
        return Gap("2.1", "no valid quarter cage; there is no corner to keep")
    moves = shrink_moves(board, cage, smallest_only=True)
    if not moves:
        return Gap(
            "2.1",
            "no safe queen move makes a smaller valid quarter cage with the same corner",
        )
    return [
        candidate(board, "2.1", move, Memory.enter_phase(3), "if_mate_finished")
        for _, move in moves
    ]


def rule_3_1(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    bk = board.king(chess.BLACK)
    if bk not in CORNERS:
        return None
    locks = set(LOCKS_OF_CORNER[bk])
    moves = [
        candidate(board, "3.1", move, Memory.at_rule("4.1"), "none")
        for move in legal_queen_moves(board)
        if move.to_square in locks
    ]
    if moves:
        return moves
    names = ", ".join(chess.square_name(sq) for sq in LOCKS_OF_CORNER[bk])
    return Gap(
        "3.1",
        "Black's king is in a corner but no legal queen move reaches a queen "
        f"cage lock square of that corner ({names})",
    )


def _invert(board: chess.Board, rule: str, *, along_file: bool) -> Optional[list[Candidate] | Gap]:
    queen = queen_square(board)
    bk = board.king(chess.BLACK)
    if along_file:
        if not on_edge_rank(queen) or not knight_distance(queen, bk):
            return None
        targets = knight_distance_squares(None, bk, file_fixed=chess.square_file(queen))
        where = "along its file"
    else:
        if not on_edge_file(queen) or not knight_distance(queen, bk):
            return None
        targets = knight_distance_squares(None, bk, rank_fixed=chess.square_rank(queen))
        where = "along its rank"
    target_set = set(targets)
    moves = [
        candidate(board, rule, move, Memory.at_rule("3.1"), "none")
        for move in legal_queen_moves(board)
        if move.to_square in target_set and move.to_square != queen
    ]
    if moves:
        return moves
    return Gap(
        rule,
        "the queen is at knight distance on the stated edge, but no legal queen "
        f"move {where} ends at knight distance from Black's king",
    )


def rule_3_2(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    return _invert(board, "3.2", along_file=True)


def rule_3_3(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    return _invert(board, "3.3", along_file=False)


def _follow_or_restore(board: chess.Board, rule: str, *, must_be_at: bool) -> Optional[list[Candidate] | Gap]:
    queen = queen_square(board)
    bk = board.king(chess.BLACK)
    at = knight_distance(queen, bk)
    if must_be_at != at:
        return None
    cage = _unique_valid_cage(board, rule)
    if isinstance(cage, Gap):
        return cage
    # "You can move it ... keeping a valid quarter cage" is part of the
    # condition. No cage, or no such move, means the rule does not apply.
    if cage is None:
        return None
    targets = set(knight_distance_squares(None, bk))
    moves = []
    for move in legal_queen_moves(board):
        if move.to_square not in targets:
            continue
        if not _keeps_valid_same_corner(board, move, cage.corner):
            continue
        if _target_after(board, move):
            cont = Memory.at_rule("4.1")
        else:
            cont = Memory.at_rule("3.1")
        moves.append(candidate(board, rule, move, cont, "none"))
    return moves or None


def rule_3_4(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    return _follow_or_restore(board, "3.4", must_be_at=False)


def rule_3_5(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    return _follow_or_restore(board, "3.5", must_be_at=True)


def rule_3_6(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    cage = _unique_valid_cage(board, "3.6")
    if isinstance(cage, Gap):
        return cage
    if cage is None:
        return Gap(
            "3.6",
            "no valid quarter cage; 'outside the valid quarter cage' is undefined",
        )
    moves = [
        candidate(board, "3.6", move, Memory.at_rule("3.1"), "none")
        for move in legal_king_moves(board)
        if move.to_square not in cage.squares
    ]
    if moves:
        return moves
    return Gap(
        "3.6",
        "no legal king move ends outside the valid quarter cage",
    )


def rule_4_1(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    targets = target_cages(board)
    if len(targets) == 0:
        return Gap(
            "4.1",
            "no target cage; the support mating square of the target cage is undefined",
        )
    if len(targets) > 1:
        return Gap(
            "4.1",
            f"{len(targets)} target cages; 'the' support mating square is undefined",
        )
    cage = targets[0]
    pair = cage.support_and_mating()
    assert pair is not None
    support, _mating = pair
    wk = board.king(chess.WHITE)
    if wk == support:
        return None
    if wk in cage.squares:
        return Gap(
            "4.1",
            "our king is inside the valid quarter cage, so it cannot move one "
            "square staying outside it",
        )
    dests = _support_steps(wk, support, cage.squares)
    if isinstance(dests, Gap):
        return dests
    legal = {m.to_square: m for m in legal_king_moves(board)}
    moves = []
    illegal = []
    for dest in dests:
        move = legal.get(dest)
        if move is None:
            illegal.append(chess.square_name(dest))
            continue
        moves.append(candidate(board, "4.1", move, Memory.at_rule("4.1"), "none"))
    if moves:
        return moves
    if illegal and not dests:
        pass
    return Gap(
        "4.1",
        "the prescribed king step "
        f"({', '.join(chess.square_name(d) for d in dests) or 'none'}) "
        "is not a legal move that stays outside the valid quarter cage"
        + (f"; not legal: {', '.join(illegal)}" if illegal else ""),
    )


def _support_steps(wk: int, support: int, cage: frozenset[int]) -> list[int] | Gap:
    kf, kr = chess.square_file(wk), chess.square_rank(wk)
    sf, sr = chess.square_file(support), chess.square_rank(support)
    if kf == sf and kr == sr:
        return Gap("4.1", "internal: king is already on the support square")
    if kf == sf or kr == sr:
        f, r = kf, kr
        if kf == sf:
            r += 1 if sr > kr else -1
        else:
            f += 1 if sf > kf else -1
        dest = chess.square(f, r)
        if dest in cage:
            return Gap(
                "4.1",
                "our king shares the support mating square's rank or file, but "
                f"the step towards it ({chess.square_name(dest)}) enters the "
                "valid quarter cage, and that branch states no alternative",
            )
        return [dest]
    df = 1 if sf > kf else -1
    dr = 1 if sr > kr else -1
    diag = chess.square(kf + df, kr + dr)
    if diag not in cage:
        # The straight-step alternative is authorized only when the diagonal
        # step would enter the cage. If this square is illegal, that is a gap
        # in the caller, not a licence to step orthogonally instead.
        return [diag]
    straight = []
    for dest in (chess.square(kf + df, kr), chess.square(kf, kr + dr)):
        if dest not in cage:
            straight.append(dest)
    return straight


def rule_4_2(board: chess.Board) -> Optional[list[Candidate] | Gap]:
    targets = target_cages(board)
    if len(targets) == 0:
        return Gap(
            "4.2",
            "no target cage; the mating square of the target cage is undefined",
        )
    if len(targets) > 1:
        return Gap("4.2", f"{len(targets)} target cages; 'the' mating square is undefined")
    _support, mating = targets[0].support_and_mating()  # type: ignore[misc]
    moves = [
        candidate(board, "4.2", move, Memory.unspecified("4.2 claimed mate"), "claimed_mate")
        for move in legal_queen_moves(board)
        if move.to_square == mating
    ]
    if moves:
        return moves
    return Gap(
        "4.2",
        f"no legal queen move to the mating square {chess.square_name(mating)}",
    )


RULES = {
    "1.1": rule_1_1,
    "1.2": rule_1_2,
    "1.3": rule_1_3,
    "2.1": rule_2_1,
    "3.1": rule_3_1,
    "3.2": rule_3_2,
    "3.3": rule_3_3,
    "3.4": rule_3_4,
    "3.5": rule_3_5,
    "3.6": rule_3_6,
    "4.1": rule_4_1,
    "4.2": rule_4_2,
}


def phase_entry(board: chess.Board, phase: int) -> bool | Gap:
    cages = quarter_cages(board)
    valid = [c for c in cages if c.valid]
    invalid = [c for c in cages if not c.valid]
    if phase == 1:
        # "there is no quarter cage or there is an invalid quarter cage"
        return len(cages) == 0 or len(invalid) > 0
    if phase == 2:
        if len(valid) == 0:
            return False
        if len(valid) > 1:
            return Gap(
                "phase 2",
                "more than one valid quarter cage; 'the same quarter cage corner' is undefined",
            )
        return bool(shrink_moves(board, valid[0], smallest_only=False))
    if phase == 3:
        return len(target_cages(board)) == 0
    if phase == 4:
        n = len(target_cages(board))
        if n == 0:
            return False
        if n > 1:
            return Gap("phase 4", "more than one target cage")
        return True
    return Gap("phase-entry", f"unknown phase {phase}")


def rules_to_apply(board: chess.Board, memory: Memory) -> list[str] | Gap:
    if memory.kind == "finished":
        return Gap("finished", "the method has already finished")
    if memory.kind == "unspecified":
        return Gap(
            memory.detail or "continuation",
            "no continuation is stated: " + (memory.detail or memory.label()),
        )
    if memory.kind == "after_1_2":
        if valid_cages(board):
            return rules_to_apply(board, Memory.enter_phase(2))
        return rules_to_apply(board, Memory.at_rule("1.1"))
    if memory.kind == "enter_phase":
        phase = memory.phase or 1
        while phase <= 4:
            entry = phase_entry(board, phase)
            if isinstance(entry, Gap):
                return entry
            if entry:
                return list(PHASE_RULES[phase])
            phase += 1
        return Gap("phase-entry", "no phase entry condition holds")
    if memory.kind == "at_rule":
        rule = memory.rule or ""
        phase = int(rule.split(".")[0])
        rules = PHASE_RULES[phase]
        if rule not in rules:
            return Gap(rule, f"unknown rule {rule}")
        idx = rules.index(rule)
        return list(rules[idx:])
    return Gap("memory", f"unknown remembered state {memory.kind}")


def select(board: chess.Board, memory: Memory) -> Selection | Gap:
    """Return every candidate of the first rule that supplies one, or a gap."""
    validate_kqk(board)
    rule_ids = rules_to_apply(board, memory)
    if isinstance(rule_ids, Gap):
        return rule_ids
    traces: list[str] = []
    for rule_id in rule_ids:
        result = RULES[rule_id](board)
        if result is None:
            traces.append(f"{rule_id}: condition false")
            continue
        if isinstance(result, Gap):
            traces.append(result.label())
            return result
        traces.append(f"{rule_id}: {len(result)} candidate(s)")
        return Selection(candidates=result, traces=traces, memory=memory)
    return Gap(
        rule_ids[-1] if rule_ids else "phase-entry",
        "no rule supplied a move; "
        + ("; ".join(traces) if traces else "no rules were checked"),
    )


def parse_memory(spec: str) -> Memory:
    spec = spec.strip()
    if spec.startswith("phase:"):
        return Memory.enter_phase(int(spec.split(":")[1]))
    if spec.startswith("rule:"):
        return Memory.at_rule(spec.split(":")[1])
    if spec == "after:1.2":
        return Memory.after_1_2()
    raise InputError(f"cannot read memory spec {spec!r}")


# --- terminals ----------------------------------------------------------------

def terminal_kind(board: chess.Board) -> Optional[str]:
    """Automatic game ends, plus claimable fifty-move and threefold draws.

    Checkmate is reported ahead of the fifty-move clock, matching python-chess
    and the precedence of mate over the fifty-move rule.
    """
    if board.is_checkmate():
        return "checkmate"
    if board.is_stalemate():
        return "stalemate"
    if board.is_insufficient_material():
        return "insufficient_material"
    if board.is_seventyfive_moves():
        return "seventyfive_moves"
    if board.is_fivefold_repetition():
        return "fivefold_repetition"
    if board.is_fifty_moves():
        return "fifty_moves"
    if board.is_repetition(3):
        return "threefold_repetition"
    return None


def white_move_finding(cand: Candidate, kind: Optional[str]) -> Optional[str]:
    """Continuation / claim check after White's move, before Black replies."""
    if kind is None:
        if cand.authorization == "claimed_mate":
            return (
                "DEEP RED / false mate claim. Rule 4.2 says 'This is mate.' "
                "The move is legal and the game is not over, and the rule "
                "states no continuation."
            )
        return None
    if kind == "checkmate" and cand.authorization in ("if_mate_finished", "claimed_mate"):
        return None
    if cand.authorization == "claimed_mate":
        return (
            f"Rule 4.2 says 'This is mate.' The move ended the game by {kind} instead."
        )
    if cand.authorization == "if_mate_finished":
        return (
            "DEEP RED continuation mismatch. The rule ends the game only "
            f"'if this move produces mate'. It produced {kind}, so neither "
            "'we are finished' nor 'after any Black move' can be followed."
        )
    return (
        "DEEP RED continuation mismatch. The rule says to continue after "
        f"Black's reply, but White's move ended the game by {kind}. "
        "The instruction does not authorize termination here."
    )


# --- policies -----------------------------------------------------------------

def choose_white_first(cands: list[Candidate]) -> Candidate:
    """Smallest UCI. A demonstration choice among moves the rule treats as tied."""
    return min(cands, key=lambda c: c.uci)


def choose_white_last(cands: list[Candidate]) -> Candidate:
    return max(cands, key=lambda c: c.uci)


def _black_key_central(board: chess.Board, move: chess.Move) -> tuple:
    board.push(move)
    try:
        bk = board.king(chess.BLACK)
        wk = board.king(chess.WHITE)
        f, r = chess.square_file(bk), chess.square_rank(bk)
        centrality = min(f, 7 - f, r, 7 - r)
        dist = chebyshev(bk, wk)
        return (-centrality, -dist, move.uci())
    finally:
        board.pop()


def policy_central(board: chess.Board) -> chess.Move:
    moves = list(board.legal_moves)
    return min(moves, key=lambda m: _black_key_central(board, m))


def policy_capture(board: chess.Board) -> chess.Move:
    captures = [
        m
        for m in board.legal_moves
        if board.piece_at(m.to_square) is not None
        and board.piece_at(m.to_square).piece_type == chess.QUEEN
    ]
    if captures:
        return min(captures, key=lambda m: m.uci())
    return policy_central(board)


def policy_destroy(board: chess.Board) -> chess.Move:
    """Prefer a legal reply that leaves no valid quarter cage; else capture; else central."""
    destroyers = []
    for move in board.legal_moves:
        board.push(move)
        try:
            if not valid_cages(board):
                destroyers.append(move)
        finally:
            board.pop()
    if destroyers:
        return min(destroyers, key=lambda m: _black_key_central(board, m))
    return policy_capture(board)


def policy_stay(board: chess.Board) -> chess.Move:
    """Prefer a reply that keeps some valid quarter cage, delaying the corner.

    Tie-break: farther from that cage's corner, then more central, then UCI.
    """
    stayers = []
    for move in board.legal_moves:
        board.push(move)
        try:
            cages = valid_cages(board)
            if cages:
                bk = board.king(chess.BLACK)
                corner_dist = max(chebyshev(bk, c.corner) for c in cages)
                f, r = chess.square_file(bk), chess.square_rank(bk)
                centrality = min(f, 7 - f, r, 7 - r)
                stayers.append((-corner_dist, -centrality, move.uci(), move))
        finally:
            board.pop()
    if stayers:
        stayers.sort()
        return stayers[0][3]
    return policy_central(board)


POLICIES = {
    "central": policy_central,
    "capture": policy_capture,
    "destroy": policy_destroy,
    "stay": policy_stay,
}


# --- games --------------------------------------------------------------------

@dataclass
class WhiteRecord:
    number: int
    fen: str
    memory: str
    derived: str
    traces: list[str]
    candidates: list[Candidate]
    chosen: Candidate
    finding: Optional[str] = None
    exit_note: Optional[str] = None


@dataclass
class GameResult:
    name: str
    start_fen: str
    white_policy: str
    black_policy: str
    records: list[WhiteRecord] = field(default_factory=list)
    black_moves: list[str] = field(default_factory=list)
    stop_reason: str = ""
    final_fen: str = ""
    findings: list[str] = field(default_factory=list)


def _exit_note(board_before_white: chess.Board, cand: Candidate, board_after_black: chess.Board) -> Optional[str]:
    """Compare the phase exit wording with the position after Black's reply.

    The move's own continuation is not changed to force the exit wording.
    """
    rule = cand.rule
    if rule == "1.1" and cand.authorization == "if_mate_finished":
        if valid_cages(board_after_black):
            return "Phase 1 exit holds after Black: a valid quarter cage is present."
        return (
            "Phase 1 exit does not hold. Exit state says 'a valid quarter cage, "
            "or checkmate'. White's move was not checkmate, and after Black's "
            "reply there is no valid quarter cage. The move instruction still "
            "says to proceed to phase two."
        )
    if rule == "2.1":
        before = valid_cages(board_before_white)
        after = valid_cages(board_after_black)
        if before and after and after[0].size < before[0].size:
            return (
                "Phase 2 exit holds after Black: a valid quarter cage smaller "
                f"than the pre-move size {before[0].size} is present "
                f"(size {after[0].size})."
            )
        if after:
            return (
                "Phase 2 exit is doubtful after Black: a valid quarter cage "
                f"remains (size {after[0].size}) but the exit wording asks for "
                "a smaller one than the cage White shrunk. The continuation "
                "still enters phase three."
            )
        return (
            "Phase 2 exit does not hold. Exit state says 'a smaller valid "
            "quarter cage, or checkmate'. White's move was not checkmate, and "
            "after Black's reply there is no valid quarter cage. The move "
            "instruction still says to proceed to phase three."
        )
    if rule in ("3.1", "3.4", "3.5") and cand.continuation.kind == "at_rule" and cand.continuation.rule == "4.1":
        if target_cages(board_after_black):
            return "Phase 3 exit holds after Black: the target cage is present."
        return (
            "Phase 3 exit does not hold. Exit state says 'the target cage'. "
            "After Black's reply it is absent. The move instruction still says "
            "to continue with 4.1, without rechecking phase entry."
        )
    return None


def play_game(
    name: str,
    fen: str,
    white_policy: str,
    black_policy: str,
    max_white: int = 50,
) -> GameResult:
    board = chess.Board(fen)
    validate_kqk(board)
    result = GameResult(
        name=name,
        start_fen=board.fen(),
        white_policy=white_policy,
        black_policy=black_policy,
    )
    memory = Memory.enter_phase(1)
    choose_w = {"first": choose_white_first, "last": choose_white_last}[white_policy]
    choose_b = POLICIES[black_policy]
    for n in range(1, max_white + 1):
        kind_now = terminal_kind(board)
        if kind_now:
            result.stop_reason = f"game already over before White's move ({kind_now})"
            result.final_fen = board.fen()
            return result
        sel = select(board, memory)
        if isinstance(sel, Gap):
            msg = (
                f"After {n - 1} White move(s), remembered state [{memory.label()}], "
                f"FEN {board.fen()}: {sel.label()}"
            )
            result.findings.append(msg)
            result.stop_reason = sel.label()
            result.final_fen = board.fen()
            result.records.append(
                WhiteRecord(
                    number=n,
                    fen=board.fen(),
                    memory=memory.label(),
                    derived=describe_position(board),
                    traces=sel.message and [sel.label()] or [sel.label()],
                    candidates=[],
                    chosen=Candidate("—", chess.Move.null(), "", "", memory, "none", False),
                    finding=sel.label(),
                )
            )
            # The null chosen is only a placeholder so the gap row has a FEN.
            # games.md prints the finding instead of a move.
            return result
        chosen = choose_w(sel.candidates)
        record = WhiteRecord(
            number=n,
            fen=board.fen(),
            memory=memory.label(),
            derived=describe_position(board),
            traces=list(sel.traces),
            candidates=list(sel.candidates),
            chosen=chosen,
        )
        before = board.copy()
        board.push(chosen.move)
        kind = terminal_kind(board)
        finding = white_move_finding(chosen, kind)
        if finding:
            record.finding = finding
            result.findings.append(f"White move {n} {chosen.san} from {record.fen}: {finding}")
            result.records.append(record)
            result.stop_reason = finding
            result.final_fen = board.fen()
            return result
        if kind == "checkmate":
            record.exit_note = (
                "Checkmate. The rule authorizes finishing here, so there is no "
                "Black reply and no further continuation."
            )
            result.records.append(record)
            result.stop_reason = f"checkmate in {n} White moves by {chosen.rule} {chosen.san}"
            result.final_fen = board.fen()
            return result
        if board.is_game_over(claim_draw=True) or kind in ("fifty_moves", "threefold_repetition"):
            # Claimable draw on Black's turn, or an automatic draw that was not
            # a checkmate. Stop: the mate promise has already failed.
            claim = kind or "claimable draw"
            note = (
                f"After {chosen.san} the position allows a draw result ({claim}). "
                "No rule authorizes stopping in a draw, and a further Black reply "
                "is not forced."
            )
            record.finding = note
            result.findings.append(f"White move {n}: {note} FEN {board.fen()}")
            result.records.append(record)
            result.stop_reason = note
            result.final_fen = board.fen()
            return result
        # Black replies.
        bmove = choose_b(board)
        bsan = board.san(bmove)
        board.push(bmove)
        result.black_moves.append(bsan)
        bkind = terminal_kind(board)
        if bkind:
            note = (
                f"Black's reply {bsan} ended the game by {bkind}. "
                f"Rule {chosen.rule} told White to {chosen.continuation_label()}. "
                "That continuation cannot be played. Termination at this point "
                "is not authorized by the rule."
            )
            record.exit_note = note
            record.finding = note
            result.findings.append(
                f"White move {n} {chosen.san}, Black {bsan}: {note} FEN {board.fen()}"
            )
            result.records.append(record)
            result.stop_reason = note
            result.final_fen = board.fen()
            return result
        exit_note = _exit_note(before, chosen, board)
        record.exit_note = exit_note
        if exit_note and "does not hold" in exit_note:
            result.findings.append(
                f"White move {n} {chosen.san}, Black {bsan}: {exit_note} "
                f"FEN after Black {board.fen()}"
            )
        memory = chosen.continuation
        result.records.append(record)
    result.stop_reason = f"stopped after {max_white} White moves without mate (demonstration cap)"
    result.final_fen = board.fen()
    result.findings.append(result.stop_reason + f" FEN {board.fen()}")
    return result


def format_game(game: GameResult) -> str:
    lines = [
        f"## {game.name}",
        "",
        f"Start: `{game.start_fen}`",
        "",
        f"White tie-break: `{game.white_policy}` "
        "(smallest UCI if first, largest UCI if last). "
        "Every tied candidate is listed; the tie-break is not a rule of the method.",
        "",
        f"Black replies: `{game.black_policy}`.",
        "",
    ]
    policy_blurb = {
        "central": "Among legal replies, maximize the black king's distance from the edge, then its distance from the white king. Tie-break: smallest UCI.",
        "capture": "Capture the queen when that capture is legal; otherwise use the central policy.",
        "destroy": "If a legal reply leaves no valid quarter cage, play the one preferred by the central policy among those replies. Otherwise capture the queen if legal, otherwise central.",
        "stay": "If a legal reply keeps a valid quarter cage, play the one that maximizes the black king's distance from that cage's corner, then centrality, then smallest UCI. Otherwise central.",
    }
    lines.append(policy_blurb[game.black_policy])
    lines.append("")
    lines.append(
        "Derived cage facts are recomputed from the position. "
        "They are not stored method memory. The remembered state is the continuation."
    )
    lines.append("")
    for rec in game.records:
        lines.append(f"### White move {rec.number}")
        lines.append("")
        lines.append(f"FEN: `{rec.fen}`")
        lines.append("")
        lines.append(f"Remembered state: {rec.memory}")
        lines.append("")
        lines.append(f"Derived: {rec.derived}")
        lines.append("")
        if rec.traces:
            lines.append("Rules checked: " + "; ".join(rec.traces) + ".")
            lines.append("")
        if not rec.candidates:
            lines.append(rec.finding or "No move.")
            lines.append("")
            continue
        if len(rec.candidates) == 1:
            only = rec.candidates[0]
            lines.append(
                f"Candidates: {only.san} ({only.uci}) by rule {only.rule}."
            )
        else:
            bits = [
                f"{c.san} ({c.uci}) → {c.continuation_label()}"
                for c in rec.candidates
            ]
            lines.append(
                f"Candidates ({len(rec.candidates)}, rule {rec.chosen.rule}"
                f"{'; (*) claims exactly one' if rec.chosen.star else ''}): "
                + "; ".join(bits)
                + "."
            )
        lines.append("")
        lines.append(
            f"Played: **{rec.chosen.san}** ({rec.chosen.uci}), "
            f"rule **{rec.chosen.rule}**."
        )
        lines.append("")
        lines.append(f"Continuation stored: {rec.chosen.continuation_label()}.")
        lines.append("")
        if rec.finding:
            lines.append(f"Finding: {rec.finding}")
            lines.append("")
        if rec.exit_note and rec.exit_note != rec.finding:
            lines.append(f"Exit check: {rec.exit_note}")
            lines.append("")
        if rec.number - 1 < len(game.black_moves):
            lines.append(f"Black played: {game.black_moves[rec.number - 1]}.")
            lines.append("")
    lines.append(f"Stop: {game.stop_reason}")
    lines.append("")
    lines.append(f"Final FEN: `{game.final_fen}`")
    lines.append("")
    return "\n".join(lines)


# --- checks -------------------------------------------------------------------

def _expect(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def check_definitions() -> list[str]:
    notes = []
    # Invalid 3x2: queen c7, corner a8, BK a8, WK b5 outside.
    b = chess.Board("k7/2Q5/8/1K6/8/8/8/8 w - - 0 1")
    validate_kqk(b)
    cages = quarter_cages(b)
    _expect(len(cages) == 1, f"expected one cage, got {cages}")
    _expect(not cages[0].valid and cages[0].size == 6, cages[0].describe())
    notes.append("invalid cage c7/a8 is size 6, as the note describes")

    # Queen in a corner does not form a quarter cage (whole-board block contains the white king).
    b = chess.Board("k7/8/8/8/8/8/8/Q3K3 w - - 0 1")
    _expect(quarter_cages(b) == [], describe_position(b))
    notes.append("queen in the corner yields no quarter cage in the sample")

    # Guarded-by-king is not 'attacked by White'. Queen attacks d4; king on h1 does not guard it.
    b = chess.Board("8/8/8/8/3k4/8/8/4K2Q w - - 0 1")
    _expect(not king_guards(b.king(chess.WHITE), chess.parse_square("d4")), "king should not guard d4")
    notes.append("king-guard uses neighbourhood, not the queen's attack")
    return notes


def check_scripted_positions() -> list[str]:
    """Concrete positions. Each line is a verified result, not a success rate."""
    notes = []

    # Already the mating net, BK in the corner, king on the support square.
    # Phase 2 can shrink to b7 and that is mate, so phase 4 is not reached.
    fen = "k7/3Q4/1K6/8/8/8/8/8 w - - 0 1"
    sel = select(chess.Board(fen), Memory.enter_phase(1))
    _expect(isinstance(sel, Selection), sel)
    _expect({c.rule for c in sel.candidates} == {"2.1"}, [c.rule for c in sel.candidates])
    _expect({c.uci for c in sel.candidates} == {"d7b7"}, [c.uci for c in sel.candidates])
    b = chess.Board(fen)
    b.push(sel.candidates[0].move)
    _expect(b.is_checkmate(), b.fen())
    notes.append(
        f"{fen}: fresh scan selects 2.1 Qb7, which is checkmate. "
        "Rule 2.1 authorizes finishing. Phase 4 is not entered."
    )

    # Legal target cage, black king on b8, white king already on the support square.
    fen = "1k6/3Q4/1K6/8/8/8/8/8 w - - 0 1"
    sel = select(chess.Board(fen), Memory.enter_phase(1))
    _expect(isinstance(sel, Selection) and sel.candidates[0].rule == "4.2", sel)
    _expect(sel.candidates[0].uci == "d7b7", sel.candidates[0].uci)
    b = chess.Board(fen)
    b.push(chess.Move.from_uci("d7b7"))
    _expect(b.is_checkmate(), b.fen())
    notes.append(f"{fen}: fresh scan selects 4.2 Qb7 and it is checkmate.")

    # Far king, target cage, BK in the corner: 4.1's first step is unique.
    fen = "k7/3Q4/8/8/8/8/8/6K1 w - - 0 1"
    sel = select(chess.Board(fen), Memory.enter_phase(1))
    _expect(isinstance(sel, Selection) and len(sel.candidates) == 1, sel)
    _expect(sel.candidates[0].rule == "4.1" and sel.candidates[0].uci == "g1f2", sel.candidates[0])
    notes.append(f"{fen}: 4.1's only candidate is Kf2.")

    # 1.1 does not ask for the smallest cage. These five moves are all legal.
    fen = "8/8/8/4k3/8/8/8/4K2Q w - - 0 1"
    sel = select(chess.Board(fen), Memory.enter_phase(1))
    _expect(isinstance(sel, Selection) and sel.candidates[0].rule == "1.1", sel)
    sizes = []
    board = chess.Board(fen)
    for cand in sel.candidates:
        board.push(cand.move)
        sizes.append(valid_cages(board)[0].size)
        board.pop()
    _expect(sizes == [40, 48, 36, 56, 49] or sorted(sizes) == sorted([40, 48, 36, 56, 49]), sizes)
    _expect(min(sizes) != max(sizes), sizes)
    notes.append(
        f"{fen}: 1.1 returns {len(sel.candidates)} moves, building cages of sizes {sizes}. "
        "The rule does not say to take the smallest."
    )

    # Diagonal step from e8 would land on the queen. The straight step is Ke7.
    fen = "k3K3/3Q4/8/8/8/8/8/8 w - - 0 1"
    sel = select(chess.Board(fen), Memory.enter_phase(1))
    _expect(
        isinstance(sel, Selection)
        and len(sel.candidates) == 1
        and sel.candidates[0].rule == "4.1"
        and sel.candidates[0].uci == "e8e7",
        sel,
    )
    notes.append(
        f"{fen}: the diagonal step from e8 toward b6 is d7, inside the cage. "
        "The only straight step that stays outside is Ke7."
    )

    # 1.2 condition holds and no destination exists, but only if 1.2 is the
    # rule being checked. A fresh scan is reported separately.
    fen = "Q7/8/1k6/8/K7/8/8/8 w - - 0 1"
    # queen a8, BK b6, WK a4. Destination of 3.2 would be a4, occupied by the white king.
    b = chess.Board(fen)
    _expect(b.is_valid(), b.status())
    isolated = rule_3_2(b)
    _expect(isinstance(isolated, Gap), isolated)
    fresh = select(b, Memory.enter_phase(1))
    notes.append(
        f"{fen}: rule 3.2's own condition holds and it has no legal move "
        f"({isolated.label()}). A fresh phase scan does not ask 3.2; it returns "
        f"{fresh.candidates[0].rule if isinstance(fresh, Selection) else fresh.label()}."
    )
    return notes


def enumerate_target_patterns() -> list[str]:
    """Every target-cage geometry in the table, every black-king square in it,
    white king on the support square and on every other outside square.

    This is the finite mating pattern, not a census of KQK.
    """
    lines = []
    non_mates = []
    multi_41 = []
    gaps_41 = []
    en_prise_examples = []
    for (corner, lock), (support, mating) in LOCK_TABLE.items():
        # Reconstruct a cage by placing the queen and testing BK squares.
        for bk in range(64):
            if bk in (lock, support):
                continue
            trial = chess.Board(None)
            trial.set_piece_at(lock, chess.Piece(chess.QUEEN, chess.WHITE))
            trial.set_piece_at(support, chess.Piece(chess.KING, chess.WHITE))
            trial.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
            trial.turn = chess.WHITE
            if not trial.is_valid():
                continue
            cages = [c for c in quarter_cages(trial) if c.corner == corner and c.is_target]
            if not cages:
                continue
            cage = cages[0]
            queen_attacked = black_king_attacks(bk, lock)
            support_defends = king_guards(support, lock)
            sel = select(trial, Memory.enter_phase(1))
            rule = sel.candidates[0].rule if isinstance(sel, Selection) else sel.rule
            # Force 4.2's move when the king is on the support square and see if it mates,
            # even when an earlier phase steals the move.
            forced = chess.Board(trial.fen())
            qmoves = [m for m in legal_queen_moves(forced) if m.to_square == mating]
            if not qmoves:
                non_mates.append(
                    f"corner {chess.square_name(corner)} queen {chess.square_name(lock)} "
                    f"BK {chess.square_name(bk)}: no legal queen move to "
                    f"{chess.square_name(mating)}"
                )
                continue
            forced.push(qmoves[0])
            mates = forced.is_checkmate()
            record = (
                f"corner {chess.square_name(corner)} queen {chess.square_name(lock)} "
                f"BK {chess.square_name(bk)} support {chess.square_name(support)}: "
                f"fresh rule {rule}; queen-to-{chess.square_name(mating)} "
                f"{'is mate' if mates else 'is NOT mate'}"
                f"{'; queen en prise' if queen_attacked else ''}"
                f"{'; support does not defend the queen' if not support_defends else ''}"
            )
            if not mates:
                non_mates.append(record)
            if queen_attacked and not support_defends:
                en_prise_examples.append(record)
        # 4.1 uniqueness: king anywhere outside, this BK placement reused via cage squares.
        # Done once per lock below.
    # 4.1 scan over white-king squares for one representative BK in each cage:
    # the corner itself, and every other legal BK square.
    for (corner, lock), (support, mating) in LOCK_TABLE.items():
        # Collect BK squares that form a target with WK on support (already known legal).
        bk_squares = []
        for bk in range(64):
            if bk in (lock, support):
                continue
            trial = chess.Board(None)
            trial.set_piece_at(lock, chess.Piece(chess.QUEEN, chess.WHITE))
            trial.set_piece_at(support, chess.Piece(chess.KING, chess.WHITE))
            trial.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
            trial.turn = chess.WHITE
            if trial.is_valid() and any(
                c.corner == corner and c.is_target for c in quarter_cages(trial)
            ):
                bk_squares.append(bk)
        for bk in bk_squares:
            for wk in range(64):
                if wk in (lock, bk):
                    continue
                trial = chess.Board(None)
                trial.set_piece_at(lock, chess.Piece(chess.QUEEN, chess.WHITE))
                trial.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                trial.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                trial.turn = chess.WHITE
                if not trial.is_valid():
                    continue
                cages = [c for c in quarter_cages(trial) if c.is_target and c.corner == corner]
                if not cages:
                    continue
                if wk == support:
                    continue
                # Ask 4.1 directly so phase 2 shrinking does not hide it.
                result = rule_4_1(trial)
                if isinstance(result, Gap):
                    gaps_41.append(
                        f"{trial.fen()} {result.label()}"
                    )
                elif result is None:
                    gaps_41.append(f"{trial.fen()} 4.1 unexpectedly inapplicable")
                elif len(result) != 1:
                    multi_41.append(
                        f"{trial.fen()} candidates {[c.uci for c in result]}"
                    )
    lines.append(
        f"Target-pattern 4.2 non-mates: {len(non_mates)}. "
        f"4.1 gaps with king off the support square: {len(gaps_41)}. "
        f"4.1 multiple candidates: {len(multi_41)}. "
        f"En prise queen while the support square does not defend it: {len(en_prise_examples)}."
    )
    lines.extend(non_mates)
    lines.extend(en_prise_examples[:16])
    lines.extend(multi_41[:10])
    lines.extend(gaps_41[:10])
    return lines


def scan_corner_terminals() -> list[str]:
    """One-ply scan: Black king fixed in a corner. Look for a selected White
    move that mates or stalemates, and for selector gaps.

    Used to test continuation clauses. Not a success-rate measurement.
    """
    examples: list[str] = []
    seen: set[tuple[str, str]] = set()
    gap_examples: list[str] = []
    star_multi: list[str] = []
    star_seen: set[str] = set()
    for corner_name in ("a8", "a1", "h8", "h1"):
        bk = chess.parse_square(corner_name)
        for q in range(64):
            if q == bk:
                continue
            for wk in range(64):
                if wk in (q, bk):
                    continue
                board = chess.Board(None)
                board.set_piece_at(q, chess.Piece(chess.QUEEN, chess.WHITE))
                board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                board.turn = chess.WHITE
                if not board.is_valid():
                    continue
                sel = select(board, Memory.enter_phase(1))
                if isinstance(sel, Gap):
                    if len(gap_examples) < 8:
                        gap_examples.append(f"{board.fen()} {sel.label()}")
                    continue
                rule = sel.candidates[0].rule
                if rule in STAR_RULES and len(sel.candidates) != 1 and rule not in star_seen:
                    star_seen.add(rule)
                    star_multi.append(
                        f"{board.fen()} {rule} supplies {len(sel.candidates)}: "
                        f"{[c.uci for c in sel.candidates]}"
                    )
                for cand in sel.candidates:
                    trial = board.copy()
                    trial.push(cand.move)
                    if trial.is_checkmate():
                        key = (cand.rule, "checkmate")
                        if key not in seen:
                            seen.add(key)
                            examples.append(
                                f"{board.fen()} {cand.rule} {cand.san} checkmate "
                                f"authorization={cand.authorization}"
                            )
                    elif trial.is_stalemate():
                        key = (cand.rule, "stalemate")
                        if key not in seen:
                            seen.add(key)
                            examples.append(
                                f"{board.fen()} {cand.rule} {cand.san} STALEMATE "
                                f"authorization={cand.authorization}"
                            )
    return star_multi + examples + gap_examples


def run_checks() -> int:
    print("Definition checks")
    for line in check_definitions():
        print(" ", line)
    print("Scripted positions")
    for line in check_scripted_positions():
        print(" ", line)
    print("Target patterns")
    for line in enumerate_target_patterns():
        print(" ", line)
    print("Corner one-ply terminals (examples, not a census)")
    for line in scan_corner_terminals():
        print(" ", line)
    print("checks passed")
    return 0


def demo_games() -> list[GameResult]:
    specs = [
        (
            "Game 1 — phases under a black king that stays in the cage when it can",
            "8/8/8/4k3/8/8/8/4K2Q w - - 0 1",
            "first",
            "stay",
        ),
        (
            "Game 2 — the target cage is already present, and the white king starts on g1",
            "k7/3Q4/8/8/8/8/8/6K1 w - - 0 1",
            "first",
            "stay",
        ),
        (
            "Game 3 — invalid quarter cage, black king in the corner",
            "k7/2Q5/8/1K6/8/8/8/8 w - - 0 1",
            "first",
            "stay",
        ),
        (
            "Game 4 — three tied moves to a king-free edge, smallest UCI",
            "k7/8/K7/Q7/8/8/8/8 w - - 0 1",
            "first",
            "stay",
        ),
        (
            "Game 5 — the same edge tie, largest UCI",
            "k7/8/K7/Q7/8/8/8/8 w - - 0 1",
            "last",
            "stay",
        ),
    ]
    return [play_game(*spec) for spec in specs]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="KQK knight-follow method")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check", help="run local position checks")
    p_check.set_defaults(func=lambda _a: run_checks())

    p_cand = sub.add_parser("candidates", help="list every candidate for a position")
    p_cand.add_argument("--fen", required=True)
    p_cand.add_argument("--memory", default="phase:1")

    def do_cand(a: argparse.Namespace) -> int:
        board = chess.Board(a.fen)
        memory = parse_memory(a.memory)
        print(describe_position(board))
        print("Remembered:", memory.label())
        sel = select(board, memory)
        if isinstance(sel, Gap):
            print(sel.label())
            return 2
        for line in sel.traces:
            print(" ", line)
        for cand in sel.candidates:
            mark = " (*)" if cand.star else ""
            print(
                f"{cand.rule}{mark} {cand.san} {cand.uci} | {cand.continuation_label()}"
            )
        if sel.candidates and sel.candidates[0].star and len(sel.candidates) != 1:
            print(
                f"finding: rule {sel.candidates[0].rule} is marked (*) "
                f"but supplies {len(sel.candidates)} moves"
            )
        return 0

    p_cand.set_defaults(func=do_cand)

    p_games = sub.add_parser("games", help="play the demonstration games")
    p_games.add_argument("--out", default="")

    def do_games(a: argparse.Namespace) -> int:
        chunks = [format_game(g) for g in demo_games()]
        text = "\n".join(chunks)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as fh:
                fh.write(text)
        print(text)
        return 0

    p_games.set_defaults(func=do_games)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
