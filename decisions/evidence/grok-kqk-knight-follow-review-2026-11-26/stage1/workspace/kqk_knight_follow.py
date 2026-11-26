#!/usr/bin/env python3
"""KQK knight follow.

Literal White move selection for king and queen versus king, from
instructions.md. python-chess supplies legality and terminal detection
only. It does not choose moves or add safety filters.

Run:
  python3 kqk_knight_follow.py selftest
  python3 kqk_knight_follow.py position '<FEN>' ['enter:0'|'resume:3.1']
  python3 kqk_knight_follow.py play '<FEN>' --black center --max 50
  python3 kqk_knight_follow.py probes
  python3 kqk_knight_follow.py games
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from typing import Callable, Iterable, Optional

import chess


# --- squares named in the instruction table ---------------------------------

CORNER_LIST = ("a1", "a8", "h1", "h8")
CORNERS = {chess.parse_square(name) for name in CORNER_LIST}

# Queen cage lock squares, support mating square, mating square.
LOCKS: dict[str, tuple[int, int]] = {
    "a8": (chess.parse_square("d7"), chess.parse_square("b5")),
    "h8": (chess.parse_square("e7"), chess.parse_square("g5")),
    "a1": (chess.parse_square("d2"), chess.parse_square("b4")),
    "h1": (chess.parse_square("e2"), chess.parse_square("g4")),
}
SUPPORT: dict[str, int] = {
    "a8": chess.parse_square("c6"),
    "h8": chess.parse_square("f6"),
    "a1": chess.parse_square("c3"),
    "h1": chess.parse_square("f3"),
}
MATING: dict[str, int] = {
    "a8": chess.parse_square("b7"),
    "h8": chess.parse_square("g7"),
    "a1": chess.parse_square("b2"),
    "h1": chess.parse_square("g2"),
}

STAR_RULES = {"0.1", "3.1", "3.2", "3.3", "4.1", "4.2"}

PHASE_RULES: dict[int, tuple[str, ...]] = {
    0: ("0.1",),
    1: ("1.1", "1.2", "1.3"),
    2: ("2.1", "2.2"),
    3: ("3.1", "3.2", "3.3", "3.4", "3.5"),
    4: ("4.1", "4.2"),
}

RULE_HEADING = {
    "0.1": "Corner mate",
    "1.1": "Build a valid quarter cage",
    "1.2": "Reach a king-free edge line",
    "1.3": "Reach a corner",
    "2.1": "Move to knight distance",
    "2.2": "Move to an adjacent rank or file",
    "3.1": "Corner finish",
    "3.2": "Invert from edge rank",
    "3.3": "Invert from edge file",
    "3.4": "Follow",
    "3.5": "King waiting move",
    "4.1": "Reach the support mating square",
    "4.2": "Mate",
}

RULE_QUOTE = {
    "0.1": (
        "Move the queen to the square diagonally next to the corner of "
        "Black's king. This is mate."
    ),
    "1.1": (
        "If a queen move to a square guarded by our king or a square not "
        "attacked by Black's king can build a valid quarter cage, play it - "
        "Then after any Black move, proceed to phase two."
    ),
    "1.2": (
        "If the queen is neither in a corner nor on a king-free edge line, "
        "move it to any king-free edge line, to a square not attacked by "
        "Black's king, including a corner - Then after Black's move, if "
        "there is a valid quarter cage, proceed to phase two. Otherwise, "
        "continue with 1.1."
    ),
    "1.3": (
        "Move the queen to any free corner not attacked by Black's king - "
        "Then after any Black move, continue with 1.1."
    ),
    "2.1": (
        "If you can move the queen to a square at knight distance, keeping "
        "a valid quarter cage with the same quarter cage corner, play it - "
        "Then after any Black move, proceed to phase three."
    ),
    "2.2": (
        "Move the queen to a rank or file next to that of Black's king, to "
        "a square guarded by our king or a square not attacked by Black's "
        "king, keeping a valid quarter cage with the same quarter cage "
        "corner - Then after any Black move, if the queen is at knight "
        "distance, proceed to phase three. Otherwise, continue with 2.1."
    ),
    "3.1": (
        "If Black's king is in a corner, move the queen to a queen cage "
        "lock square of that corner - Then after any Black move, continue "
        "with 4.1."
    ),
    "3.2": (
        "If the queen stands on an edge rank and the queen is at knight "
        "distance, move the queen along its file to knight distance from "
        "Black's king - Then after any Black move, continue with 3.1."
    ),
    "3.3": (
        "If the queen stands on an edge file and the queen is at knight "
        "distance, move the queen along its rank to knight distance from "
        "Black's king - Then after any Black move, continue with 3.1."
    ),
    "3.4": (
        "If you can move the queen to a square at knight distance, keeping "
        "a valid quarter cage with the same quarter cage corner, play it "
        "(also if the queen is already at knight distance) - Then if after "
        "White's move there is a target cage, after any Black move, "
        "continue with 4.1. Otherwise, after any Black move, continue with 3.1."
    ),
    "3.5": (
        "Move our king to any square outside the valid quarter cage - Then "
        "after any Black move, continue with 3.1."
    ),
    "4.1": (
        "If our king is not on the support mating square, move it one square. "
        "If our king shares the support mating square's rank or file, step "
        "along that line towards it. Otherwise, step diagonally towards the "
        "support mating square. If that step would enter the valid quarter "
        "cage, take a straight step towards the support mating square along "
        "a rank or file, staying outside the valid quarter cage. Then after "
        "any Black move, continue with 4.1."
    ),
    "4.2": "Move the queen to the mating square. This is mate.",
}

CONTINUATION_QUOTE = {
    "0.1": "This is mate.",
    "1.1": "Then after any Black move, proceed to phase two.",
    "1.2": (
        "Then after Black's move, if there is a valid quarter cage, proceed "
        "to phase two. Otherwise, continue with 1.1."
    ),
    "1.3": "Then after any Black move, continue with 1.1.",
    "2.1": "Then after any Black move, proceed to phase three.",
    "2.2": (
        "Then after any Black move, if the queen is at knight distance, "
        "proceed to phase three. Otherwise, continue with 2.1."
    ),
    "3.1": "Then after any Black move, continue with 4.1.",
    "3.2": "Then after any Black move, continue with 3.1.",
    "3.3": "Then after any Black move, continue with 3.1.",
    "3.4": (
        "Then if after White's move there is a target cage, after any Black "
        "move, continue with 4.1. Otherwise, after any Black move, continue "
        "with 3.1."
    ),
    "3.5": "Then after any Black move, continue with 3.1.",
    "4.1": "Then after any Black move, continue with 4.1.",
    "4.2": "This is mate.",
}


def sq_name(sq: int) -> str:
    return chess.square_name(sq)


def file_of(sq: int) -> int:
    return chess.square_file(sq)


def rank_of(sq: int) -> int:
    return chess.square_rank(sq)


def adjacent(a: int, b: int) -> bool:
    """King-neighbour, including diagonally. Not a square next to itself."""
    return a != b and max(abs(file_of(a) - file_of(b)), abs(rank_of(a) - rank_of(b))) == 1


def chebyshev(a: int, b: int) -> int:
    return max(abs(file_of(a) - file_of(b)), abs(rank_of(a) - rank_of(b)))


def knight_distance(a: int, b: int) -> bool:
    df = abs(file_of(a) - file_of(b))
    dr = abs(rank_of(a) - rank_of(b))
    return (df, dr) in ((1, 2), (2, 1))


def knight_targets(origin: int) -> list[int]:
    out = []
    f, r = file_of(origin), rank_of(origin)
    for df, dr in ((1, 2), (1, -2), (-1, 2), (-1, -2), (2, 1), (2, -1), (-2, 1), (-2, -1)):
        nf, nr = f + df, r + dr
        if 0 <= nf < 8 and 0 <= nr < 8:
            out.append(chess.square(nf, nr))
    return out


def too_close_to_corner(queen: int, corner: int) -> bool:
    """Diagonally next to the corner, or a knight's move from it."""
    df = abs(file_of(queen) - file_of(corner))
    dr = abs(rank_of(queen) - rank_of(corner))
    return (df, dr) == (1, 1) or (df, dr) in ((1, 2), (2, 1))


# --- position facts ---------------------------------------------------------

@dataclass(frozen=True)
class Cage:
    corner: int
    file_min: int
    file_max: int
    rank_min: int
    rank_max: int
    valid: bool

    def contains(self, sq: int) -> bool:
        f, r = file_of(sq), rank_of(sq)
        return self.file_min <= f <= self.file_max and self.rank_min <= r <= self.rank_max

    def label(self) -> str:
        kind = "valid" if self.valid else "invalid"
        return f"{kind} quarter cage corner {sq_name(self.corner)}"


def white_king(board: chess.Board) -> Optional[int]:
    return board.king(chess.WHITE)


def black_king(board: chess.Board) -> Optional[int]:
    return board.king(chess.BLACK)


def white_queen(board: chess.Board) -> Optional[int]:
    queens = board.pieces(chess.QUEEN, chess.WHITE)
    if len(queens) != 1:
        return None
    return next(iter(queens))


def domain_problem(board: chess.Board) -> Optional[str]:
    """The method is stated for legal White-to-move KQ vs K."""
    if board.turn != chess.WHITE:
        return "Black is to move; the method chooses White's moves"
    pieces = list(board.piece_map().values())
    expected = sorted(p.symbol() for p in pieces)
    if expected != ["K", "Q", "k"]:
        return (
            "position is not White king and queen versus Black king "
            f"(pieces: {''.join(expected) or 'none'})"
        )
    if not board.is_valid():
        return f"position is not legal ({board.status()})"
    return None


def quarter_cages(board: chess.Board) -> list[Cage]:
    """Every quarter cage, valid or not. At most one by the quadrant argument."""
    queen = white_queen(board)
    bk = black_king(board)
    wk = white_king(board)
    if queen is None or bk is None or wk is None:
        return []
    found: list[Cage] = []
    qf, qr = file_of(queen), rank_of(queen)
    bf, br = file_of(bk), rank_of(bk)
    wf, wr = file_of(wk), rank_of(wk)
    for corner in CORNERS:
        cf, cr = file_of(corner), rank_of(corner)
        file_min, file_max = min(qf, cf), max(qf, cf)
        rank_min, rank_max = min(qr, cr), max(qr, cr)
        if not (file_min <= bf <= file_max and rank_min <= br <= rank_max):
            continue
        if bf == qf or br == qr:
            continue
        if file_min <= wf <= file_max and rank_min <= wr <= rank_max:
            continue
        found.append(
            Cage(
                corner=corner,
                file_min=file_min,
                file_max=file_max,
                rank_min=rank_min,
                rank_max=rank_max,
                valid=not too_close_to_corner(queen, corner),
            )
        )
    return found


def valid_cages(board: chess.Board) -> list[Cage]:
    return [c for c in quarter_cages(board) if c.valid]


def target_cages(board: chess.Board) -> list[Cage]:
    queen = white_queen(board)
    if queen is None:
        return []
    out = []
    for cage in valid_cages(board):
        if queen in LOCKS[sq_name(cage.corner)]:
            out.append(cage)
    return out


def king_free_edge_lines(board: chess.Board) -> list[tuple[str, int]]:
    """Outer lines with neither king. ('rank'|'file', index 0..7)."""
    wk = white_king(board)
    bk = black_king(board)
    assert wk is not None and bk is not None
    occupied_ranks = {rank_of(wk), rank_of(bk)}
    occupied_files = {file_of(wk), file_of(bk)}
    lines = []
    if 0 not in occupied_ranks:
        lines.append(("rank", 0))
    if 7 not in occupied_ranks:
        lines.append(("rank", 7))
    if 0 not in occupied_files:
        lines.append(("file", 0))
    if 7 not in occupied_files:
        lines.append(("file", 7))
    return lines


def on_line(sq: int, line: tuple[str, int]) -> bool:
    kind, idx = line
    if kind == "rank":
        return rank_of(sq) == idx
    return file_of(sq) == idx


def on_king_free_edge(board: chess.Board, sq: int) -> bool:
    return any(on_line(sq, line) for line in king_free_edge_lines(board))


def position_facts(board: chess.Board) -> str:
    cages = valid_cages(board)
    targets = target_cages(board)
    queen = white_queen(board)
    bk = black_king(board)
    parts = []
    if not cages:
        parts.append("no valid quarter cage")
    else:
        parts.append(
            "valid quarter cage corner "
            + ",".join(sq_name(c.corner) for c in cages)
        )
    parts.append("target cage " + ("yes" if targets else "no"))
    if queen is not None and bk is not None:
        parts.append(
            "knight distance " + ("yes" if knight_distance(queen, bk) else "no")
        )
        if sq_name(queen) in CORNER_LIST:
            parts.append("queen in corner " + sq_name(queen))
        elif on_king_free_edge(board, queen):
            parts.append("queen on a king-free edge line")
        elif rank_of(queen) in (0, 7) or file_of(queen) in (0, 7):
            parts.append("queen on an edge that is not king-free")
    return "; ".join(parts)


# --- memory and results -----------------------------------------------------

@dataclass(frozen=True)
class Memory:
    """Where the next White decision starts. This is method memory."""

    mode: str  # "enter" or "resume"
    phase: int = 0
    rule: str = ""

    @staticmethod
    def enter(phase: int) -> "Memory":
        return Memory("enter", phase, "")

    @staticmethod
    def resume(rule: str) -> "Memory":
        return Memory("resume", 0, rule)

    def label(self) -> str:
        if self.mode == "enter":
            return f"enter phase {self.phase}"
        return f"resume at {self.rule}"


def parse_memory(text: str) -> Memory:
    text = text.strip()
    if text.startswith("enter:"):
        return Memory.enter(int(text.split(":")[1]))
    if text.startswith("resume:"):
        return Memory.resume(text.split(":", 1)[1])
    raise ValueError(f"bad memory {text!r}; use enter:0 or resume:3.1")


@dataclass(frozen=True)
class Cont:
    """Continuation recorded by the selecting rule, for the chosen move."""

    kind: str  # enter, resume, if_cage, if_knight, terminal
    phase: int = 0
    rule: str = ""
    else_rule: str = ""

    def requires_black_reply(self) -> bool:
        return self.kind != "terminal"

    def label(self) -> str:
        if self.kind == "terminal":
            return "terminal: this move is claimed to be mate"
        if self.kind == "enter":
            return f"after Black, enter phase {self.phase} (check its entry)"
        if self.kind == "resume":
            return f"after Black, resume at {self.rule}"
        if self.kind == "if_cage":
            return (
                f"after Black, if a valid quarter cage exists then enter "
                f"phase {self.phase}, else resume at {self.else_rule}"
            )
        if self.kind == "if_knight":
            return (
                f"after Black, if the queen is at knight distance then enter "
                f"phase {self.phase}, else resume at {self.else_rule}"
            )
        return self.kind

    def resolve_after_black(self, board: chess.Board) -> Memory:
        if self.kind == "enter":
            return Memory.enter(self.phase)
        if self.kind == "resume":
            return Memory.resume(self.rule)
        if self.kind == "if_cage":
            if valid_cages(board):
                return Memory.enter(self.phase)
            return Memory.resume(self.else_rule)
        if self.kind == "if_knight":
            queen = white_queen(board)
            bk = black_king(board)
            if queen is not None and bk is not None and knight_distance(queen, bk):
                return Memory.enter(self.phase)
            return Memory.resume(self.else_rule)
        raise RuntimeError("terminal continuation has no next White turn")


@dataclass(frozen=True)
class Candidate:
    move: chess.Move
    rule: str
    continuation: Cont

    def uci(self) -> str:
        return self.move.uci()


@dataclass(frozen=True)
class Decision:
    rule: str
    candidates: tuple[Candidate, ...]
    trace: tuple[str, ...] = ()


@dataclass(frozen=True)
class InstructionGap:
    """Labelled failure. The method does not fall through or invent a move."""

    rule: str
    detail: str
    trace: tuple[str, ...] = ()

    def label(self) -> str:
        return f"instruction-gap:{self.rule}"


@dataclass(frozen=True)
class Skip:
    reason: str


# --- move helpers -----------------------------------------------------------

def queen_legal_moves(board: chess.Board) -> list[chess.Move]:
    queen = white_queen(board)
    if queen is None:
        return []
    return [mv for mv in board.legal_moves if mv.from_square == queen]


def king_legal_moves(board: chess.Board) -> list[chess.Move]:
    wk = white_king(board)
    if wk is None:
        return []
    return [mv for mv in board.legal_moves if mv.from_square == wk]


def queen_move_to(board: chess.Board, dest: int) -> Optional[chess.Move]:
    for mv in queen_legal_moves(board):
        if mv.to_square == dest:
            return mv
    return None


def king_move_to(board: chess.Board, dest: int) -> Optional[chess.Move]:
    for mv in king_legal_moves(board):
        if mv.to_square == dest:
            return mv
    return None


def sort_moves(moves: Iterable[chess.Move]) -> list[chess.Move]:
    return sorted(moves, key=lambda mv: mv.uci())


def safe_queen_destination(dest: int, wk: int, bk: int) -> bool:
    """Guarded by our king, or not attacked by Black's king."""
    return adjacent(dest, wk) or not adjacent(dest, bk)


def keeps_corner(board: chess.Board, move: chess.Move, corner: int) -> bool:
    after = board.copy(stack=False)
    after.push(move)
    return any(c.corner == corner for c in valid_cages(after))


def builds_valid_cage(board: chess.Board, move: chess.Move) -> bool:
    after = board.copy(stack=False)
    after.push(move)
    return bool(valid_cages(after))


def one_step_along_line(src: int, dst: int) -> int:
    sf, sr = file_of(src), rank_of(src)
    df, dr = file_of(dst), rank_of(dst)
    if sr == dr:
        step = 1 if df > sf else -1
        return chess.square(sf + step, sr)
    if sf == df:
        step = 1 if dr > sr else -1
        return chess.square(sf, sr + step)
    raise ValueError("squares do not share a rank or file")


def diagonal_step_toward(src: int, dst: int) -> int:
    sf, sr = file_of(src), rank_of(src)
    df, dr = file_of(dst), rank_of(dst)
    step_f = 1 if df > sf else -1
    step_r = 1 if dr > sr else -1
    return chess.square(sf + step_f, sr + step_r)


def orthogonal_steps_toward(src: int, dst: int) -> list[int]:
    sf, sr = file_of(src), rank_of(src)
    df, dr = file_of(dst), rank_of(dst)
    steps = []
    if df != sf:
        steps.append(chess.square(sf + (1 if df > sf else -1), sr))
    if dr != sr:
        steps.append(chess.square(sf, sr + (1 if dr > sr else -1)))
    return steps


def on_adjacent_rank_or_file(dest: int, bk: int) -> bool:
    """Square lies on a rank next to Black's rank or a file next to Black's file."""
    return abs(rank_of(dest) - rank_of(bk)) == 1 or abs(file_of(dest) - file_of(bk)) == 1


def candidate(rule: str, move: chess.Move, cont: Cont) -> Candidate:
    return Candidate(move=move, rule=rule, continuation=cont)


def pack(rule: str, pairs: list[tuple[chess.Move, Cont]]) -> Optional[Decision]:
    if not pairs:
        return None
    pairs = sorted(pairs, key=lambda item: item[0].uci())
    return Decision(
        rule=rule,
        candidates=tuple(candidate(rule, mv, cont) for mv, cont in pairs),
    )


# --- rules ------------------------------------------------------------------

def rule_0_1(board: chess.Board) -> Decision | Skip | InstructionGap:
    bk = black_king(board)
    assert bk is not None
    if bk not in CORNERS:
        return InstructionGap(
            "0.1",
            "Black's king is not in a corner; the square diagonally next to that corner is undefined",
        )
    dest = MATING[sq_name(bk)]
    mv = queen_move_to(board, dest)
    if mv is None:
        return InstructionGap(
            "0.1",
            "no legal queen move to the square diagonally next to the corner "
            f"({sq_name(dest)})",
        )
    return pack("0.1", [(mv, Cont("terminal", rule="0.1"))])


def rule_1_1(board: chess.Board) -> Decision | Skip | InstructionGap:
    wk = white_king(board)
    bk = black_king(board)
    assert wk is not None and bk is not None
    pairs = []
    cont = Cont("enter", phase=2)
    for mv in queen_legal_moves(board):
        if not safe_queen_destination(mv.to_square, wk, bk):
            continue
        if builds_valid_cage(board, mv):
            pairs.append((mv, cont))
    made = pack("1.1", pairs)
    if made is None:
        return Skip("no queen move to a guarded or unattacked square builds a valid quarter cage")
    return made


def rule_1_2(board: chess.Board) -> Decision | Skip | InstructionGap:
    queen = white_queen(board)
    bk = black_king(board)
    assert queen is not None and bk is not None
    if queen in CORNERS:
        return Skip("queen is in a corner")
    if on_king_free_edge(board, queen):
        return Skip("queen is on a king-free edge line")
    cont = Cont("if_cage", phase=2, else_rule="1.1")
    pairs = []
    for mv in queen_legal_moves(board):
        if not on_king_free_edge(board, mv.to_square):
            continue
        if adjacent(mv.to_square, bk):
            continue
        pairs.append((mv, cont))
    made = pack("1.2", pairs)
    if made is None:
        return InstructionGap(
            "1.2",
            "condition holds (queen is neither in a corner nor on a king-free "
            "edge line) but there is no legal queen move to a square on a "
            "king-free edge line that is not attacked by Black's king",
        )
    return made


def rule_1_3(board: chess.Board) -> Decision | Skip | InstructionGap:
    bk = black_king(board)
    assert bk is not None
    cont = Cont("resume", rule="1.1")
    pairs = []
    for corner in sorted(CORNERS, key=sq_name):
        if board.piece_at(corner) is not None:
            continue
        if adjacent(corner, bk):
            continue
        mv = queen_move_to(board, corner)
        if mv is not None:
            pairs.append((mv, cont))
    made = pack("1.3", pairs)
    if made is None:
        return InstructionGap(
            "1.3",
            "no legal queen move to a free corner not attacked by Black's king",
        )
    return made


def _unique_corner(board: chess.Board, rule: str, if_you_can: bool) -> Cage | Skip | InstructionGap:
    """Resolve 'the same quarter cage corner' / 'the valid quarter cage'.

    Zero cages on an 'if you can keep' rule: the player cannot, so the rule
    does not apply. Zero cages on an unconditional rule, or more than one
    cage in either case: the corner is undetermined and the result is a gap.
    """
    cages = valid_cages(board)
    if len(cages) == 1:
        return cages[0]
    if len(cages) == 0 and if_you_can:
        return Skip("no valid quarter cage to keep")
    return InstructionGap(
        rule,
        "the quarter cage corner is undetermined "
        f"({len(cages)} valid quarter cages)",
    )


def rule_2_1(board: chess.Board) -> Decision | Skip | InstructionGap:
    bk = black_king(board)
    assert bk is not None
    corner_ref = _unique_corner(board, "2.1", if_you_can=True)
    if isinstance(corner_ref, (Skip, InstructionGap)):
        return corner_ref
    cont = Cont("enter", phase=3)
    pairs = []
    for mv in queen_legal_moves(board):
        if not knight_distance(mv.to_square, bk):
            continue
        if keeps_corner(board, mv, corner_ref.corner):
            pairs.append((mv, cont))
    made = pack("2.1", pairs)
    if made is None:
        return Skip("no queen move to knight distance keeps the same quarter cage corner")
    return made


def rule_2_2(board: chess.Board) -> Decision | Skip | InstructionGap:
    wk = white_king(board)
    bk = black_king(board)
    assert wk is not None and bk is not None
    corner_ref = _unique_corner(board, "2.2", if_you_can=False)
    if isinstance(corner_ref, (Skip, InstructionGap)):
        return corner_ref
    cont = Cont("if_knight", phase=3, else_rule="2.1")
    pairs = []
    for mv in queen_legal_moves(board):
        if not on_adjacent_rank_or_file(mv.to_square, bk):
            continue
        if not safe_queen_destination(mv.to_square, wk, bk):
            continue
        if keeps_corner(board, mv, corner_ref.corner):
            pairs.append((mv, cont))
    made = pack("2.2", pairs)
    if made is None:
        return InstructionGap(
            "2.2",
            "no queen move to a rank or file next to Black's king, on a "
            "guarded or unattacked square, keeps the same quarter cage corner",
        )
    return made


def rule_3_1(board: chess.Board) -> Decision | Skip | InstructionGap:
    bk = black_king(board)
    assert bk is not None
    if bk not in CORNERS:
        return Skip("Black's king is not in a corner")
    locks = LOCKS[sq_name(bk)]
    cont = Cont("resume", rule="4.1")
    pairs = []
    for dest in locks:
        mv = queen_move_to(board, dest)
        if mv is not None:
            pairs.append((mv, cont))
    made = pack("3.1", pairs)
    if made is None:
        return InstructionGap(
            "3.1",
            "Black's king is in a corner but the queen has no legal move to "
            f"a queen cage lock square of {sq_name(bk)} "
            f"({sq_name(locks[0])}, {sq_name(locks[1])})",
        )
    return made


def _invert(board: chess.Board, rule: str, along_file: bool) -> Decision | Skip | InstructionGap:
    queen = white_queen(board)
    bk = black_king(board)
    assert queen is not None and bk is not None
    if along_file:
        on_edge = rank_of(queen) in (0, 7)
        edge_reason = "queen is not on an edge rank"
    else:
        on_edge = file_of(queen) in (0, 7)
        edge_reason = "queen is not on an edge file"
    if not on_edge:
        return Skip(edge_reason)
    if not knight_distance(queen, bk):
        return Skip("queen is not at knight distance")
    targets = []
    for sq in knight_targets(bk):
        if sq == queen:
            continue
        if along_file and file_of(sq) == file_of(queen):
            targets.append(sq)
        if not along_file and rank_of(sq) == rank_of(queen):
            targets.append(sq)
    cont = Cont("resume", rule="3.1")
    pairs = []
    for dest in targets:
        mv = queen_move_to(board, dest)
        if mv is not None:
            pairs.append((mv, cont))
    made = pack(rule, pairs)
    if made is None:
        where = "file" if along_file else "rank"
        listed = ", ".join(sq_name(t) for t in targets) or "none"
        return InstructionGap(
            rule,
            "condition holds but the queen has no legal move along its "
            f"{where} to knight distance (geometric squares: {listed})",
        )
    return made


def rule_3_2(board: chess.Board) -> Decision | Skip | InstructionGap:
    return _invert(board, "3.2", along_file=True)


def rule_3_3(board: chess.Board) -> Decision | Skip | InstructionGap:
    return _invert(board, "3.3", along_file=False)


def rule_3_4(board: chess.Board) -> Decision | Skip | InstructionGap:
    bk = black_king(board)
    assert bk is not None
    corner_ref = _unique_corner(board, "3.4", if_you_can=True)
    if isinstance(corner_ref, (Skip, InstructionGap)):
        return corner_ref
    pairs = []
    for mv in queen_legal_moves(board):
        if not knight_distance(mv.to_square, bk):
            continue
        if not keeps_corner(board, mv, corner_ref.corner):
            continue
        after = board.copy(stack=False)
        after.push(mv)
        if target_cages(after):
            cont = Cont("resume", rule="4.1")
        else:
            cont = Cont("resume", rule="3.1")
        pairs.append((mv, cont))
    made = pack("3.4", pairs)
    if made is None:
        return Skip(
            "no queen move to knight distance keeps the same quarter cage corner"
        )
    return made


def rule_3_5(board: chess.Board) -> Decision | Skip | InstructionGap:
    corner_ref = _unique_corner(board, "3.5", if_you_can=False)
    if isinstance(corner_ref, (Skip, InstructionGap)):
        return corner_ref
    cont = Cont("resume", rule="3.1")
    pairs = []
    for mv in king_legal_moves(board):
        if corner_ref.contains(mv.to_square):
            continue
        pairs.append((mv, cont))
    made = pack("3.5", pairs)
    if made is None:
        return InstructionGap(
            "3.5",
            "no legal king move to a square outside the valid quarter cage "
            f"(corner {sq_name(corner_ref.corner)})",
        )
    return made


def rule_4_1(board: chess.Board) -> Decision | Skip | InstructionGap:
    targets = target_cages(board)
    if len(targets) != 1:
        return InstructionGap(
            "4.1",
            "the support mating square of the target cage is undefined "
            f"({len(targets)} target cages)",
        )
    cage = targets[0]
    support = SUPPORT[sq_name(cage.corner)]
    wk = white_king(board)
    assert wk is not None
    if wk == support:
        return Skip("our king is already on the support mating square")
    same_line = rank_of(wk) == rank_of(support) or file_of(wk) == file_of(support)
    if same_line:
        prescribed = [one_step_along_line(wk, support)]
        how = "along the shared rank or file"
    else:
        diag = diagonal_step_toward(wk, support)
        if cage.contains(diag):
            prescribed = [sq for sq in orthogonal_steps_toward(wk, support) if not cage.contains(sq)]
            how = "straight step staying outside the cage, because the diagonal step enters it"
        else:
            prescribed = [diag]
            how = "diagonally toward the support mating square"
    cont = Cont("resume", rule="4.1")
    pairs = []
    for dest in prescribed:
        mv = king_move_to(board, dest)
        if mv is not None:
            pairs.append((mv, cont))
    made = pack("4.1", pairs)
    if made is None:
        shown = ", ".join(sq_name(d) for d in prescribed) or "none"
        return InstructionGap(
            "4.1",
            "our king is not on the support mating square "
            f"({sq_name(support)}) but no legal prescribed step ({how}; "
            f"squares considered: {shown})",
        )
    return made


def rule_4_2(board: chess.Board) -> Decision | Skip | InstructionGap:
    targets = target_cages(board)
    if len(targets) != 1:
        return InstructionGap(
            "4.2",
            "the mating square of the target cage is undefined "
            f"({len(targets)} target cages)",
        )
    dest = MATING[sq_name(targets[0].corner)]
    mv = queen_move_to(board, dest)
    if mv is None:
        return InstructionGap(
            "4.2",
            f"no legal queen move to the mating square {sq_name(dest)}",
        )
    made = pack("4.2", [(mv, Cont("terminal", rule="4.2"))])
    assert made is not None
    return made


RULES: dict[str, Callable[[chess.Board], Decision | Skip | InstructionGap]] = {
    "0.1": rule_0_1,
    "1.1": rule_1_1,
    "1.2": rule_1_2,
    "1.3": rule_1_3,
    "2.1": rule_2_1,
    "2.2": rule_2_2,
    "3.1": rule_3_1,
    "3.2": rule_3_2,
    "3.3": rule_3_3,
    "3.4": rule_3_4,
    "3.5": rule_3_5,
    "4.1": rule_4_1,
    "4.2": rule_4_2,
}


def rules_from(start: str) -> tuple[str, ...]:
    phase = int(start.split(".")[0])
    rules = PHASE_RULES[phase]
    idx = rules.index(start)
    return rules[idx:]


def phase_entry(board: chess.Board, phase: int) -> tuple[bool, str]:
    cages = valid_cages(board)
    targets = target_cages(board)
    queen = white_queen(board)
    bk = black_king(board)
    wk = white_king(board)
    assert queen is not None and bk is not None and wk is not None
    if phase == 0:
        if bk not in CORNERS:
            return False, "Black's king is not in a corner"
        mating = MATING[sq_name(bk)]
        if not adjacent(wk, mating):
            return False, (
                f"our king does not guard {sq_name(mating)}, the square "
                "diagonally next to the corner"
            )
        if queen_move_to(board, mating) is None:
            return False, f"the queen cannot move to {sq_name(mating)}"
        return True, "corner mate entry holds"
    if phase == 1:
        if cages:
            return False, "a valid quarter cage already exists"
        return True, "there is no valid quarter cage"
    if phase == 2:
        if not cages:
            return False, "there is no valid quarter cage"
        if targets:
            return False, "a target cage is present"
        if knight_distance(queen, bk):
            return False, "the queen is already at knight distance"
        return True, "valid quarter cage, no target cage, queen not at knight distance"
    if phase == 3:
        if targets:
            return False, "a target cage is present"
        return True, "there is no target cage"
    if phase == 4:
        if not targets:
            return False, "the target cage is not present"
        return True, "the target cage is present"
    return False, "unknown phase"


def walk(board: chess.Board, start_rule: str) -> Decision | InstructionGap:
    trace: list[str] = []
    for rule_id in rules_from(start_rule):
        result = RULES[rule_id](board)
        if isinstance(result, Skip):
            trace.append(f"{rule_id} does not apply: {result.reason}")
            continue
        if isinstance(result, InstructionGap):
            trace.append(f"{rule_id} instruction-gap: {result.detail}")
            return InstructionGap(result.rule, result.detail, tuple(trace))
        trace.append(
            f"{rule_id} supplies {len(result.candidates)} candidate(s): "
            + ", ".join(c.uci() for c in result.candidates)
        )
        return Decision(result.rule, result.candidates, tuple(trace))
    return InstructionGap(
        start_rule,
        "one pass from this rule supplied no move",
        tuple(trace),
    )


def select(board: chess.Board, memory: Memory) -> Decision | InstructionGap:
    problem = domain_problem(board)
    if problem:
        return InstructionGap("position", problem, (problem,))
    trace: list[str] = [f"memory: {memory.label()}", f"facts: {position_facts(board)}"]
    if memory.mode == "resume":
        result = walk(board, memory.rule)
    else:
        result = None
        phase = memory.phase
        while phase <= 4:
            holds, why = phase_entry(board, phase)
            if not holds:
                trace.append(f"phase {phase} entry fails: {why}")
                phase += 1
                continue
            trace.append(f"phase {phase} entry holds: {why}")
            result = walk(board, PHASE_RULES[phase][0])
            break
        if result is None:
            result = InstructionGap(
                "entry",
                "no phase entry condition holds",
                (),
            )
    if isinstance(result, InstructionGap):
        return InstructionGap(result.rule, result.detail, tuple(trace) + result.trace)
    return Decision(result.rule, result.candidates, tuple(trace) + result.trace)


def competing_from_next_rule(board: chess.Board, failed_rule: str) -> Optional[str]:
    """What the next rule would offer. Not a method result."""
    phase = int(failed_rule.split(".")[0])
    rules = PHASE_RULES[phase]
    idx = rules.index(failed_rule)
    if idx + 1 >= len(rules):
        return None
    nxt = rules[idx + 1]
    result = walk(board, nxt)
    if isinstance(result, InstructionGap):
        return f"competing fall-through to {nxt} also stops: {result.label()}: {result.detail}"
    moves = ", ".join(c.uci() for c in result.candidates)
    return (
        f"competing fall-through would use {result.rule} and allow {moves} "
        "(not played; the implemented reading stops at the gap)"
    )


# --- outcomes ---------------------------------------------------------------

def classify_after_move(board: chess.Board, move: chess.Move) -> tuple[str, str]:
    """Return (outcome, fen after the move). Outcome is from the opponent's turn."""
    after = board.copy(stack=False)
    after.push(move)
    if after.is_checkmate():
        outcome = "checkmate"
    elif after.is_stalemate():
        outcome = "stalemate"
    elif after.is_insufficient_material():
        outcome = "insufficient material"
    elif after.is_seventyfive_moves():
        outcome = "seventy-five-move draw"
    else:
        outcome = "ongoing"
    return outcome, after.fen()


def san(board: chess.Board, move: chess.Move) -> str:
    return board.san(move)


# --- explanations and play --------------------------------------------------

def explain(board: chess.Board, memory: Memory) -> str:
    result = select(board, memory)
    lines = [f"FEN: {board.fen()}", f"memory: {memory.label()}", f"facts: {position_facts(board)}"]
    if isinstance(result, InstructionGap):
        lines.append(f"RESULT {result.label()}")
        lines.append(f"detail: {result.detail}")
        lines.append(f"quote: {RULE_QUOTE.get(result.rule, '')}")
        preview = None
        if result.rule in RULES:
            preview = competing_from_next_rule(board, result.rule)
        if preview:
            lines.append(preview)
    else:
        lines.append(
            f"RESULT rule {result.rule} {RULE_HEADING[result.rule]} "
            f"({len(result.candidates)} candidate(s))"
        )
        lines.append(f"quote: {RULE_QUOTE[result.rule]}")
        for cand in result.candidates:
            outcome, fen_after = classify_after_move(board, cand.move)
            lines.append(
                f"  {san(board, cand.move)} ({cand.uci()}) -> {outcome}; "
                f"continuation: {cand.continuation.label()}"
            )
            if outcome != "ongoing":
                lines.append(f"    after: {fen_after}")
    lines.append("trace:")
    trace = result.trace
    for row in trace:
        lines.append(f"  {row}")
    return "\n".join(lines)


@dataclass
class Finding:
    kind: str
    fen: str
    memory: str
    rule: str
    quote: str
    line: str
    detail: str


@dataclass
class WhiteRecord:
    fen_before: str
    memory: str
    facts: str
    rule: str
    move_uci: str
    move_san: str
    candidates: tuple[str, ...]
    continuation: str
    outcome: str


@dataclass
class GameLog:
    title: str
    start_fen: str
    black_policy: str
    white_policy: str
    records: list[WhiteRecord] = field(default_factory=list)
    black_moves: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    stop_reason: str = ""
    final_fen: str = ""


def policy_lex(cands: tuple[Candidate, ...]) -> Candidate:
    """Harness tie-break only. Not part of the method."""
    return min(cands, key=lambda c: c.uci())


def choose_black(board: chess.Board, policy: str) -> chess.Move:
    moves = list(board.legal_moves)
    if not moves:
        raise RuntimeError("Black has no move")

    def metrics(mv: chess.Move) -> tuple[int, int, int, int, str]:
        after = board.copy(stack=False)
        after.push(mv)
        bk = after.king(chess.BLACK)
        wk = after.king(chess.WHITE)
        queen = white_queen(after)
        assert bk is not None and wk is not None
        f, r = file_of(bk), rank_of(bk)
        center = min(f, 7 - f, r, 7 - r)
        corner = min(
            max(f, r),
            max(f, 7 - r),
            max(7 - f, r),
            max(7 - f, 7 - r),
        )
        dq = chebyshev(bk, queen) if queen is not None else 0
        dw = chebyshev(bk, wk)
        return center, dq, dw, corner, mv.uci()

    if policy == "center":
        # Prefer the centre, then distance from the queen, then from the white king.
        picked = max(moves, key=lambda mv: metrics(mv))
    elif policy == "flee":
        picked = max(moves, key=lambda mv: (metrics(mv)[1], metrics(mv)[2], metrics(mv)[0], metrics(mv)[4]))
    elif policy == "corner":
        picked = min(moves, key=lambda mv: (metrics(mv)[3], -metrics(mv)[1], metrics(mv)[4]))
    elif policy == "edge":
        picked = min(moves, key=lambda mv: (metrics(mv)[0], -metrics(mv)[1], metrics(mv)[4]))
    else:
        raise ValueError(policy)
    return picked


def make_scripted(uci_list: list[str], fallback: str) -> Callable[[chess.Board], chess.Move]:
    pending = list(uci_list)

    def policy(board: chess.Board) -> chess.Move:
        if pending:
            uci = pending.pop(0)
            mv = chess.Move.from_uci(uci)
            if mv not in board.legal_moves:
                raise RuntimeError(f"scripted {uci} illegal in {board.fen()}")
            return mv
        return choose_black(board, fallback)

    return policy


def audit_decision(
    board: chess.Board,
    memory: Memory,
    decision: Decision,
    findings: list[Finding],
) -> None:
    fen = board.fen()
    mem = memory.label()
    if decision.rule in STAR_RULES and len(decision.candidates) != 1:
        moves = ", ".join(
            f"{san(board, c.move)} ({c.uci()})" for c in decision.candidates
        )
        findings.append(
            Finding(
                kind="star-claim",
                fen=fen,
                memory=mem,
                rule=decision.rule,
                quote="An instruction marked (*) allows exactly one move when it applies.",
                line=f"Rule {decision.rule} returns {len(decision.candidates)} moves: {moves}.",
                detail=(
                    "The wording's candidate set has several moves. "
                    "All are retained. No move was discarded to honour (*)."
                ),
            )
        )
    for cand in decision.candidates:
        outcome, fen_after = classify_after_move(board, cand.move)
        if outcome != "ongoing" and cand.continuation.requires_black_reply():
            findings.append(
                Finding(
                    kind="deep-red",
                    fen=fen,
                    memory=mem,
                    rule=decision.rule,
                    quote=CONTINUATION_QUOTE[decision.rule],
                    line=(
                        f"From {fen}, {decision.rule} allows {san(board, cand.move)} "
                        f"({cand.uci()}). After that move the game is {outcome} "
                        f"({fen_after}). Black has no reply, so the continuation "
                        "cannot be carried out."
                    ),
                    detail=(
                        "The candidate is kept. Phase exit text does not cancel "
                        "a continuation that demands a Black move, unless that "
                        "rule itself says the move is mate."
                    ),
                )
            )
        if outcome == "ongoing" and cand.continuation.kind == "terminal":
            findings.append(
                Finding(
                    kind="mate-claim",
                    fen=fen,
                    memory=mem,
                    rule=decision.rule,
                    quote=CONTINUATION_QUOTE[decision.rule],
                    line=(
                        f"{san(board, cand.move)} ({cand.uci()}) leaves "
                        f"{fen_after}, which is not checkmate."
                    ),
                    detail="The rule says this move is mate.",
                )
            )
        if outcome not in ("ongoing", "checkmate") and cand.continuation.kind == "terminal":
            findings.append(
                Finding(
                    kind="mate-claim",
                    fen=fen,
                    memory=mem,
                    rule=decision.rule,
                    quote=CONTINUATION_QUOTE[decision.rule],
                    line=(
                        f"{san(board, cand.move)} ({cand.uci()}) ends the game by "
                        f"{outcome}, not by checkmate ({fen_after})."
                    ),
                    detail="The rule says this move is mate.",
                )
            )


def phase_of(rule: str) -> int:
    return int(rule.split(".")[0])


def check_exit_state(
    board_after_black: chess.Board,
    white_rule: str,
    white_move_to_knight: bool,
    next_memory: Memory,
    fen_before: str,
    memory_before: str,
    findings: list[Finding],
) -> None:
    """Check the phase exit claim when this reply actually leaves the phase."""
    left_phase: Optional[int] = None
    if next_memory.mode == "enter" and next_memory.phase != phase_of(white_rule):
        left_phase = phase_of(white_rule)
    elif next_memory.mode == "resume" and phase_of(next_memory.rule) != phase_of(white_rule):
        left_phase = phase_of(white_rule)
    if left_phase is None:
        return
    fen = board_after_black.fen()
    if left_phase == 1:
        if not valid_cages(board_after_black):
            findings.append(
                Finding(
                    kind="exit-state",
                    fen=fen_before,
                    memory=memory_before,
                    rule=white_rule,
                    quote="Exit state: a valid quarter cage.",
                    line=(
                        f"Phase one is left by {white_rule}. After Black's reply "
                        f"the position is {fen}, which has no valid quarter cage."
                    ),
                    detail=(
                        "Play still follows the written continuation. The exit "
                        "sentence is not used as a filter."
                    ),
                )
            )
    elif left_phase == 2:
        has_cage = bool(valid_cages(board_after_black))
        queen = white_queen(board_after_black)
        bk = black_king(board_after_black)
        at_knight = (
            queen is not None and bk is not None and knight_distance(queen, bk)
        )
        # Reading kept in the report: both clauses modify "a valid quarter cage".
        ok = has_cage and (at_knight or white_move_to_knight)
        if not ok:
            findings.append(
                Finding(
                    kind="exit-state",
                    fen=fen_before,
                    memory=memory_before,
                    rule=white_rule,
                    quote=(
                        "Exit state: a valid quarter cage in which the queen is "
                        "at knight distance after Black's move, or in which the "
                        "queen's last move went to knight distance."
                    ),
                    line=(
                        f"Phase two is left by {white_rule}. After Black's reply "
                        f"{fen}: valid cage={has_cage}, knight distance now="
                        f"{at_knight}, White's move went to knight distance="
                        f"{white_move_to_knight}."
                    ),
                    detail=(
                        "Checked under the reading that both 'in which' clauses "
                        "still require a valid quarter cage. Play is unchanged."
                    ),
                )
            )
    elif left_phase == 3:
        if not target_cages(board_after_black):
            findings.append(
                Finding(
                    kind="exit-state",
                    fen=fen_before,
                    memory=memory_before,
                    rule=white_rule,
                    quote="Exit state: the target cage.",
                    line=(
                        f"Phase three is left by {white_rule} toward rule "
                        f"{next_memory.label()}. After Black's reply {fen} "
                        "has no target cage."
                    ),
                    detail=(
                        "The continuation is still taken. If rule 4.1 then "
                        "cannot name a support square, that is a separate gap."
                    ),
                )
            )


def play_game(
    title: str,
    fen: str,
    black_policy: str,
    black_fn: Optional[Callable[[chess.Board], chess.Move]] = None,
    max_white: int = 50,
    white_fn: Callable[[tuple[Candidate, ...]], Candidate] = policy_lex,
) -> GameLog:
    board = chess.Board(fen)
    log = GameLog(
        title=title,
        start_fen=board.fen(),
        black_policy=black_policy,
        white_policy="lexicographically smallest UCI among the method's candidates (harness only)",
    )
    memory = Memory.enter(0)
    seen: dict[tuple[str, str], int] = {}
    for white_index in range(1, max_white + 1):
        if board.is_checkmate() or board.is_stalemate() or board.is_insufficient_material():
            log.stop_reason = "game already over before White's move"
            break
        result = select(board, memory)
        if isinstance(result, InstructionGap):
            preview = ""
            if result.rule in RULES:
                extra = competing_from_next_rule(board, result.rule)
                preview = (" " + extra) if extra else ""
            log.findings.append(
                Finding(
                    kind="instruction-gap",
                    fen=board.fen(),
                    memory=memory.label(),
                    rule=result.rule,
                    quote=RULE_QUOTE.get(result.rule, ""),
                    line=f"{result.label()}: {result.detail}.{preview}",
                    detail="The game stops. No later rule is played.",
                )
            )
            log.stop_reason = f"instruction-gap at White move {white_index}: {result.label()}"
            log.final_fen = board.fen()
            return log
        audit_decision(board, memory, result, log.findings)
        chosen = white_fn(result.candidates)
        outcome, _fen_after = classify_after_move(board, chosen.move)
        queen_sq = white_queen(board)
        bk_sq = black_king(board)
        went_to_knight = (
            queen_sq is not None
            and bk_sq is not None
            and chosen.move.from_square == queen_sq
            and knight_distance(chosen.move.to_square, bk_sq)
        )
        log.records.append(
            WhiteRecord(
                fen_before=board.fen(),
                memory=memory.label(),
                facts=position_facts(board),
                rule=chosen.rule,
                move_uci=chosen.uci(),
                move_san=san(board, chosen.move),
                candidates=tuple(
                    f"{san(board, c.move)} ({c.uci()})"
                    + (
                        ""
                        if all(
                            other.continuation.label() == result.candidates[0].continuation.label()
                            for other in result.candidates
                        )
                        else f" — {c.continuation.label()}"
                    )
                    for c in result.candidates
                ),
                continuation=chosen.continuation.label(),
                outcome=outcome,
            )
        )
        board.push(chosen.move)
        if outcome != "ongoing":
            if chosen.continuation.kind == "terminal" and outcome == "checkmate":
                log.stop_reason = f"checkmate on White move {white_index} by {chosen.rule}"
            elif chosen.continuation.requires_black_reply():
                log.stop_reason = (
                    f"White move {white_index} by {chosen.rule} ended the game "
                    f"({outcome}) although the continuation requires a Black reply"
                )
            else:
                log.stop_reason = (
                    f"White move {white_index} by {chosen.rule} ended as {outcome}"
                )
            log.final_fen = board.fen()
            return log
        if black_fn is not None:
            bmv = black_fn(board)
        else:
            bmv = choose_black(board, black_policy)
        bsan = san(board, bmv)
        log.black_moves.append(bsan)
        board.push(bmv)
        if board.is_checkmate() or board.is_stalemate() or board.is_insufficient_material():
            how = (
                "checkmate"
                if board.is_checkmate()
                else "stalemate"
                if board.is_stalemate()
                else "insufficient material"
            )
            log.findings.append(
                Finding(
                    kind="black-ended",
                    fen=log.records[-1].fen_before,
                    memory=memory.label(),
                    rule=chosen.rule,
                    quote=CONTINUATION_QUOTE[chosen.rule],
                    line=(
                        f"After {chosen.move_san}, Black plays {bsan} and the "
                        f"game ends by {how} ({board.fen()}). The continuation "
                        f"'{chosen.continuation.label()}' does not occur."
                    ),
                    detail="Black's reply ended the game.",
                )
            )
            log.stop_reason = f"Black's reply {bsan} ended the game by {how}"
            log.final_fen = board.fen()
            return log
        next_memory = chosen.continuation.resolve_after_black(board)
        check_exit_state(
            board,
            chosen.rule,
            went_to_knight,
            next_memory,
            log.records[-1].fen_before,
            memory.label(),
            log.findings,
        )
        memory = next_memory
        key = (board.board_fen(), memory.label())
        seen[key] = seen.get(key, 0) + 1
        if seen[key] >= 3:
            log.findings.append(
                Finding(
                    kind="repetition",
                    fen=board.fen(),
                    memory=memory.label(),
                    rule=chosen.rule,
                    quote=(
                        "Following the instructions leads to checkmate within "
                        "50 White moves, whichever permitted moves White chooses "
                        "and however Black replies."
                    ),
                    line=(
                        "The same piece placement and method memory occurred "
                        f"three times, latest FEN {board.fen()} with {memory.label()}."
                    ),
                    detail=(
                        "The harness stops so the sample cannot loop forever. "
                        "The method has no anti-repetition rule. A threefold "
                        "draw is claimable under ordinary chess rules."
                    ),
                )
            )
            log.stop_reason = "repeated piece placement and memory three times"
            log.final_fen = board.fen()
            return log
    else:
        log.stop_reason = f"stopped after {max_white} White moves without mate"
        log.findings.append(
            Finding(
                kind="fifty-move-claim",
                fen=board.fen(),
                memory=memory.label(),
                rule=log.records[-1].rule if log.records else "",
                quote=(
                    "Following the instructions leads to checkmate within "
                    "50 White moves, whichever permitted moves White chooses "
                    "and however Black replies."
                ),
                line=(
                    f"This line played {max_white} White moves from {fen} "
                    f"and has not mated. Final FEN {board.fen()}."
                ),
                detail=(
                    "Halfmove clock started at 0. No capture or pawn move "
                    "occurred. This is one permitted line, not a survey."
                ),
            )
        )
    log.final_fen = board.fen()
    return log


def format_game(log: GameLog) -> str:
    lines = [
        f"## {log.title}",
        "",
        f"Start: `{log.start_fen}`",
        "",
        f"Black's replies: {log.black_policy}",
        "",
        f"White's tied choices in this line: {log.white_policy}",
        "",
        f"Stop: {log.stop_reason}",
        "",
        f"Final: `{log.final_fen}`",
        "",
    ]
    for i, rec in enumerate(log.records, start=1):
        lines.append(f"### White move {i}: {rec.move_san} by {rec.rule}")
        lines.append("")
        lines.append(f"- FEN before: `{rec.fen_before}`")
        lines.append(f"- Remembered state: {rec.memory}")
        lines.append(f"- Position facts (derived, not stored): {rec.facts}")
        lines.append(f"- Selecting rule: **{rec.rule} {RULE_HEADING[rec.rule]}**")
        lines.append(f"- Move: {rec.move_san} (`{rec.move_uci}`)")
        if len(rec.candidates) == 1:
            lines.append(f"- Candidates allowed here: {rec.candidates[0]}")
        else:
            lines.append(
                f"- Candidates allowed here ({len(rec.candidates)}): "
                + "; ".join(rec.candidates)
            )
        lines.append(f"- Continuation recorded: {rec.continuation}")
        lines.append(f"- Immediate result of this White move: {rec.outcome}")
        if i <= len(log.black_moves):
            lines.append(f"- Black reply chosen by the harness: {log.black_moves[i - 1]}")
        lines.append("")
    if log.findings:
        lines.append("Findings on this line:")
        lines.append("")
        seen = set()
        for finding in log.findings:
            key = (finding.kind, finding.rule, finding.fen, finding.line)
            if key in seen:
                continue
            seen.add(key)
            lines.append(
                f"- **{finding.kind}** rule {finding.rule}. {finding.line}"
            )
        lines.append("")
    return "\n".join(lines)


# --- self tests -------------------------------------------------------------

def expect(cond: bool, message: str) -> None:
    if not cond:
        raise AssertionError(message)


def run_selftest() -> None:
    # Geometry of 3.2 / 3.3: exactly one other knight square on the line.
    for queen in chess.SQUARES:
        for bk in chess.SQUARES:
            if not knight_distance(queen, bk):
                continue
            if rank_of(queen) in (0, 7):
                targets = [
                    s
                    for s in knight_targets(bk)
                    if s != queen and file_of(s) == file_of(queen)
                ]
                expect(len(targets) == 1, f"3.2 geometry {sq_name(queen)} {sq_name(bk)} {targets}")
            if file_of(queen) in (0, 7):
                targets = [
                    s
                    for s in knight_targets(bk)
                    if s != queen and rank_of(s) == rank_of(queen)
                ]
                expect(len(targets) == 1, f"3.3 geometry {sq_name(queen)} {sq_name(bk)} {targets}")

    # Phase 0 mate.
    board = chess.Board.empty()
    board.set_piece_at(chess.parse_square("a8"), chess.Piece.from_symbol("k"))
    board.set_piece_at(chess.parse_square("c6"), chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.parse_square("b2"), chess.Piece.from_symbol("Q"))
    board.turn = chess.WHITE
    result = select(board, Memory.enter(0))
    expect(isinstance(result, Decision) and result.rule == "0.1", "phase 0 rule")
    assert isinstance(result, Decision)
    expect(len(result.candidates) == 1, "phase 0 one move")
    expect(result.candidates[0].uci() == "b2b7", result.candidates[0].uci())
    outcome, _ = classify_after_move(board, result.candidates[0].move)
    expect(outcome == "checkmate", outcome)

    # 3.1 wording allows two lock squares in a legal position.
    board = chess.Board.empty()
    board.set_piece_at(chess.parse_square("a8"), chess.Piece.from_symbol("k"))
    board.set_piece_at(chess.parse_square("c6"), chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.parse_square("d5"), chess.Piece.from_symbol("Q"))
    expect(board.is_valid(), "two-lock position should be legal")
    result = select(board, Memory.resume("3.1"))
    expect(isinstance(result, Decision) and result.rule == "3.1", explain(board, Memory.resume("3.1")))
    assert isinstance(result, Decision)
    expect({c.uci() for c in result.candidates} == {"d5d7", "d5b5"}, str(result.candidates))

    # 3.2 blocked destination is a gap, not a different queen move.
    board = chess.Board.empty()
    board.set_piece_at(chess.parse_square("b6"), chess.Piece.from_symbol("k"))
    board.set_piece_at(chess.parse_square("a4"), chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.parse_square("a8"), chess.Piece.from_symbol("Q"))
    expect(board.is_valid(), "blocked invert should be a legal position")
    result = select(board, Memory.resume("3.2"))
    expect(isinstance(result, InstructionGap) and result.rule == "3.2", explain(board, Memory.resume("3.2")))

    # Target cage with the king already in the corner and the white king on the
    # support square also satisfies phase zero, which is checked first. The
    # queen move is the same square phase four would use.
    board = chess.Board.empty()
    board.set_piece_at(chess.parse_square("a8"), chess.Piece.from_symbol("k"))
    board.set_piece_at(chess.parse_square("c6"), chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.parse_square("d7"), chess.Piece.from_symbol("Q"))
    expect(bool(target_cages(board)), "target cage d7")
    result = select(board, Memory.enter(0))
    expect(isinstance(result, Decision) and result.rule == "0.1", explain(board, Memory.enter(0)))
    assert isinstance(result, Decision)
    expect(result.candidates[0].uci() == "d7b7", result.candidates[0].uci())
    outcome, _ = classify_after_move(board, result.candidates[0].move)
    expect(outcome == "checkmate", outcome)

    # Black's king on b8 is inside the d7 target cage and not in a corner,
    # so phase zero does not apply. The white king is already on c6.
    board = chess.Board.empty()
    board.set_piece_at(chess.parse_square("b8"), chess.Piece.from_symbol("k"))
    board.set_piece_at(chess.parse_square("c6"), chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.parse_square("d7"), chess.Piece.from_symbol("Q"))
    expect(board.is_valid(), "b8 target cage should be legal")
    expect(bool(target_cages(board)), "target cage with king on b8")
    result = select(board, Memory.enter(0))
    expect(isinstance(result, Decision) and result.rule == "4.2", explain(board, Memory.enter(0)))
    assert isinstance(result, Decision)
    expect(len(result.candidates) == 1 and result.candidates[0].uci() == "d7b7", result.candidates[0].uci())
    outcome, _ = classify_after_move(board, result.candidates[0].move)
    expect(outcome == "checkmate", outcome)

    # At most one quarter cage on a fixed sample of piece placements.
    import random

    rng = random.Random(0)
    for _ in range(200):
        squares = rng.sample(list(chess.SQUARES), 3)
        board = chess.Board.empty()
        board.set_piece_at(squares[0], chess.Piece.from_symbol("K"))
        board.set_piece_at(squares[1], chess.Piece.from_symbol("Q"))
        board.set_piece_at(squares[2], chess.Piece.from_symbol("k"))
        if not board.is_valid():
            continue
        expect(len(quarter_cages(board)) <= 1, board.fen())

    for title, fen, policy in SAMPLE_GAMES:
        log = play_game(title, fen, policy, max_white=50)
        expect(log.stop_reason.startswith("checkmate"), f"{title} {log.stop_reason}")
        expect(not log.findings, f"{title} findings {[f.kind for f in log.findings]}")

    print("selftest ok")


# --- probes -----------------------------------------------------------------

def empty_kq(wk: str, wq: str, bk: str) -> chess.Board:
    board = chess.Board.empty()
    board.set_piece_at(chess.parse_square(wk), chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.parse_square(wq), chess.Piece.from_symbol("Q"))
    board.set_piece_at(chess.parse_square(bk), chess.Piece.from_symbol("k"))
    board.turn = chess.WHITE
    return board


def run_probes() -> None:
    print("=== probe: phase-4 family (every legal target cage) ===")
    star_multi = []
    star_zero = []
    terminal_41 = []
    mate_fail_42 = []
    not_one_42 = []
    n_target = 0
    n_41 = 0
    n_42 = 0
    for corner_name, locks in LOCKS.items():
        for queen_sq in locks:
            for bk in chess.SQUARES:
                for wk in chess.SQUARES:
                    if len({queen_sq, bk, wk}) < 3:
                        continue
                    board = chess.Board.empty()
                    board.set_piece_at(wk, chess.Piece.from_symbol("K"))
                    board.set_piece_at(queen_sq, chess.Piece.from_symbol("Q"))
                    board.set_piece_at(bk, chess.Piece.from_symbol("k"))
                    if not board.is_valid():
                        continue
                    cages = target_cages(board)
                    if len(cages) != 1 or sq_name(cages[0].corner) != corner_name:
                        continue
                    n_target += 1
                    result = select(board, Memory.enter(0))
                    if isinstance(result, InstructionGap):
                        if result.rule == "4.1":
                            star_zero.append((board.fen(), result.detail))
                        continue
                    if result.rule == "4.1":
                        n_41 += 1
                        if len(result.candidates) != 1:
                            star_multi.append(
                                (
                                    board.fen(),
                                    tuple(c.uci() for c in result.candidates),
                                    position_facts(board),
                                )
                            )
                        for cand in result.candidates:
                            outcome, fen_after = classify_after_move(board, cand.move)
                            if outcome != "ongoing":
                                terminal_41.append((board.fen(), cand.uci(), outcome, fen_after))
                    elif result.rule == "4.2":
                        n_42 += 1
                        if len(result.candidates) != 1:
                            not_one_42.append(board.fen())
                        outcome, fen_after = classify_after_move(board, result.candidates[0].move)
                        if outcome != "checkmate":
                            mate_fail_42.append((board.fen(), outcome, fen_after))
                    else:
                        print("unexpected rule in target cage", result.rule, board.fen())
    print(f"legal target-cage positions: {n_target}")
    print(f"decided by 4.1: {n_41}; by 4.2: {n_42}")
    print(f"4.1 gaps (zero prescribed legal steps): {len(star_zero)}")
    print(f"4.1 positions with several moves: {len(star_multi)}")
    print(f"4.1 terminal candidates: {len(terminal_41)}")
    print(f"4.2 not exactly one move: {len(not_one_42)}")
    print(f"4.2 not checkmate: {len(mate_fail_42)}")
    for row in star_multi[:30]:
        print("  4.1 multi", row[0], row[1])
    if len(star_multi) > 30:
        print(f"  ... {len(star_multi) - 30} more")
    for row in star_zero[:20]:
        print("  4.1 gap", row[0], row[1])
    for row in terminal_41[:20]:
        print("  4.1 terminal", row)
    for row in mate_fail_42[:10]:
        print("  4.2 not mate", row)

    print("=== probe: 3.1 with two or zero moves, legal positions, BK in a corner ===")
    multi_31 = []
    zero_31 = []
    for corner_name in CORNER_LIST:
        bk = chess.parse_square(corner_name)
        locks = LOCKS[corner_name]
        for queen_sq in chess.SQUARES:
            if queen_sq == bk:
                continue
            for wk in chess.SQUARES:
                if wk in (queen_sq, bk):
                    continue
                board = chess.Board.empty()
                board.set_piece_at(wk, chess.Piece.from_symbol("K"))
                board.set_piece_at(queen_sq, chess.Piece.from_symbol("Q"))
                board.set_piece_at(bk, chess.Piece.from_symbol("k"))
                if not board.is_valid():
                    continue
                # Only ask 3.1 itself.
                result = rule_3_1(board)
                if isinstance(result, Decision) and len(result.candidates) > 1:
                    multi_31.append((board.fen(), tuple(c.uci() for c in result.candidates)))
                elif isinstance(result, InstructionGap):
                    zero_31.append(board.fen())
    print(f"3.1 several moves: {len(multi_31)}")
    print(f"3.1 condition holds but zero moves: {len(zero_31)}")
    for row in multi_31[:15]:
        print("  3.1 multi", row[0], row[1])

    print("=== probe: opposite-corner kings, method from phase entry ===")
    gaps = []
    for wk_name, bk_name in (("a1", "h8"), ("h8", "a1"), ("a8", "h1"), ("h1", "a8")):
        for queen_sq in chess.SQUARES:
            if sq_name(queen_sq) in (wk_name, bk_name):
                continue
            board = empty_kq(wk_name, sq_name(queen_sq), bk_name)
            if not board.is_valid():
                continue
            result = select(board, Memory.enter(0))
            if isinstance(result, InstructionGap):
                gaps.append((result.rule, board.fen(), result.detail))
    print(f"gaps with kings on opposite corners: {len(gaps)}")
    by_rule: dict[str, int] = {}
    for rule, fen, detail in gaps:
        by_rule[rule] = by_rule.get(rule, 0) + 1
    print("  by rule", by_rule)
    for row in gaps[:12]:
        print(" ", row[0], row[1])

    print("=== probe: random one-ply terminal candidates (partial, seed 1) ===")
    import random

    rng = random.Random(1)
    checked = 0
    terminal_hits = []
    while checked < 400:
        squares = rng.sample(list(chess.SQUARES), 3)
        board = chess.Board.empty()
        board.set_piece_at(squares[0], chess.Piece.from_symbol("K"))
        board.set_piece_at(squares[1], chess.Piece.from_symbol("Q"))
        board.set_piece_at(squares[2], chess.Piece.from_symbol("k"))
        if not board.is_valid():
            continue
        checked += 1
        result = select(board, Memory.enter(0))
        if isinstance(result, InstructionGap):
            continue
        for cand in result.candidates:
            outcome, fen_after = classify_after_move(board, cand.move)
            if outcome != "ongoing" and cand.continuation.requires_black_reply():
                terminal_hits.append((result.rule, cand.uci(), outcome, board.fen(), fen_after))
            if cand.continuation.kind == "terminal" and outcome != "checkmate":
                terminal_hits.append((result.rule, cand.uci(), "claimed-mate-but-" + outcome, board.fen(), fen_after))
    print(f"random legal positions checked: {checked}")
    print(f"terminal-candidate hits: {len(terminal_hits)}")
    for row in terminal_hits[:25]:
        print(" ", row)


SAMPLE_GAMES = (
    (
        "Game 1 — phase zero corner mate",
        "k7/8/2K5/8/8/8/1Q6/8 w - - 0 1",
        "flee",
    ),
    (
        "Game 2 — queen on an edge that is not king-free",
        "8/8/8/8/Q7/K7/8/k7 w - - 0 1",
        "flee",
    ),
    (
        "Game 3 — queen on a king-free file, black heads for a corner",
        "8/8/8/7Q/2k5/K7/8/8 w - - 0 1",
        "corner",
    ),
    (
        "Game 4 — king waiting move beside a tight cage",
        "8/1k6/3K4/2Q5/8/8/8/8 w - - 0 1",
        "edge",
    ),
    (
        "Game 5 — queen starts in a corner and black heads for a corner",
        "8/8/8/2k5/8/8/6K1/Q7 w - - 0 1",
        "corner",
    ),
)


def run_games() -> None:
    for title, fen, policy in SAMPLE_GAMES:
        log = play_game(title, fen, policy, max_white=50)
        print(format_game(log))
        print("\n---\n")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="KQK knight follow")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("selftest")
    sub.add_parser("probes")
    sub.add_parser("games")

    p_pos = sub.add_parser("position")
    p_pos.add_argument("fen")
    p_pos.add_argument("memory", nargs="?", default="enter:0")

    p_play = sub.add_parser("play")
    p_play.add_argument("fen")
    p_play.add_argument("--black", default="center", choices=("center", "flee", "corner", "edge"))
    p_play.add_argument("--max", type=int, default=50)
    p_play.add_argument("--memory", default="enter:0")

    args = parser.parse_args(argv)
    if args.cmd == "selftest":
        run_selftest()
        return 0
    if args.cmd == "probes":
        run_probes()
        return 0
    if args.cmd == "games":
        run_games()
        return 0
    if args.cmd == "position":
        board = chess.Board(args.fen)
        print(explain(board, parse_memory(args.memory)))
        return 0
    if args.cmd == "play":
        # Allow a non-initial memory only by playing from the selector once
        # and then the normal driver. The driver always starts at phase 0,
        # which is what the instructions say. Use `position` to inspect a resume.
        log = play_game("play", args.fen, args.black, max_white=args.max)
        print(format_game(log))
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
