#!/usr/bin/env python3
"""Literal KRK quarter-board method.

White's moves come only from instructions.md. python-chess supplies piece
placement, legal-move generation and terminal-position detection. It does not
choose among method moves and it does not add a safety filter.

A starred rule is still allowed to return every move its wording describes.
An undefined lookup or a selected rule with no legal move is an instruction-gap
result. The selector does not fall through to a later rule or to a convenient
king or rook move.

Run:
  python3 krk_quarter.py --self-test
  python3 krk_quarter.py --games
  python3 krk_quarter.py --explain "FEN"
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional

import chess

WHITE = chess.WHITE
BLACK = chess.BLACK

CORNERS = (
    chess.A1,
    chess.A8,
    chess.H1,
    chess.H8,
)

# Continuations the instructions authorize to end the game.
AUTHORIZED_TERMINAL_RULES = {
    "A3",
    "A-immediate",
    "B3",
    "B-immediate",
    "5.R1",
    "5.R2/2",
    "5.F1",
    "5.F2/2",
}


def sq_name(sq: int) -> str:
    return chess.square_name(sq)


def chebyshev(a: int, b: int) -> int:
    return max(
        abs(chess.square_file(a) - chess.square_file(b)),
        abs(chess.square_rank(a) - chess.square_rank(b)),
    )


def sign(n: int) -> int:
    if n > 0:
        return 1
    if n < 0:
        return -1
    return 0


def on_board(file: int, rank: int) -> bool:
    return 0 <= file <= 7 and 0 <= rank <= 7


def square_at(file: int, rank: int) -> Optional[int]:
    if not on_board(file, rank):
        return None
    return chess.square(file, rank)


@dataclass
class Cage:
    corner: int
    rect_files: tuple[int, int]  # inclusive
    rect_ranks: tuple[int, int]
    width: int
    height: int

    @property
    def size(self) -> int:
        return self.width * self.height

    @property
    def valid(self) -> bool:
        return not (self.width == 2 and self.height == 2)

    @property
    def one_rank(self) -> bool:
        return self.valid and self.height == 2

    @property
    def one_file(self) -> bool:
        return self.valid and self.width == 2

    @property
    def one_line(self) -> bool:
        return self.one_rank or self.one_file

    def contains(self, sq: int) -> bool:
        f = chess.square_file(sq)
        r = chess.square_rank(sq)
        return (
            self.rect_files[0] <= f <= self.rect_files[1]
            and self.rect_ranks[0] <= r <= self.rect_ranks[1]
        )

    def describe(self) -> str:
        kind = "invalid" if not self.valid else (
            "one-rank" if self.one_rank else "one-file" if self.one_file else "area"
        )
        return (
            f"{kind} corner={sq_name(self.corner)} "
            f"size={self.size} {self.width}x{self.height}"
        )


@dataclass
class Finding:
    kind: str
    rule: str
    fen: str
    memory: str
    quotation: str
    detail: str

    def as_dict(self) -> dict:
        return {
            "kind": self.kind,
            "rule": self.rule,
            "fen": self.fen,
            "memory": self.memory,
            "quotation": self.quotation,
            "detail": self.detail,
        }


@dataclass
class InstructionGap(Exception):
    rule: str
    message: str
    fen: str = ""
    memory: str = ""
    quotation: str = ""

    def __str__(self) -> str:
        return f"instruction-gap [{self.rule}]: {self.message}"

    def finding(self) -> Finding:
        return Finding(
            kind="instruction-gap",
            rule=self.rule,
            fen=self.fen,
            memory=self.memory,
            quotation=self.quotation,
            detail=self.message,
        )


@dataclass
class Memory:
    """Facts the instructions tell the player to keep.

    mode:
      start     — begin at phase one
      enter     — proceed to `phase` and check its entry condition
      resume    — check rules from `rule` onward, no phase-entry check
      manoeuvre — play the numbered step of a manoeuvre
      cond23    — after Black, 2.3's conditional branch
      stop      — the line was authorized to end
    """

    mode: str = "start"
    phase: Optional[int] = None
    rule: Optional[str] = None
    manoeuvre: Optional[str] = None
    step: Optional[int] = None
    track: Optional[str] = None  # "R"/"F" or corner "A"/"B"
    three_move: bool = False
    invoker: Optional[str] = None
    rook_lock: Optional[str] = None
    king_lock: Optional[str] = None
    phase4: bool = False

    def show(self) -> str:
        parts = [f"mode={self.mode}"]
        if self.phase is not None:
            parts.append(f"phase={self.phase}")
        if self.rule:
            parts.append(f"rule={self.rule}")
        if self.manoeuvre:
            parts.append(f"manoeuvre={self.manoeuvre}")
            if self.step is not None:
                parts.append(f"step={self.step}")
        if self.track:
            parts.append(f"track={self.track}")
        if self.invoker:
            parts.append(f"invoker={self.invoker}")
        if self.phase4 or self.rook_lock or self.king_lock:
            parts.append(
                f"phase4={self.phase4} rook_lock={self.rook_lock} king_lock={self.king_lock}"
            )
        if self.three_move:
            parts.append("three_move=yes")
        return ", ".join(parts)

    def copy(self) -> "Memory":
        return copy.deepcopy(self)


@dataclass
class Candidate:
    rule: str
    move: chess.Move
    san: str
    continuation: Memory
    terminal_authorized: bool = False
    quotation: str = ""
    note: str = ""

    def uci(self) -> str:
        return self.move.uci()


@dataclass
class Decision:
    candidates: list[Candidate] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    gap: Optional[InstructionGap] = None


def white_king(board: chess.Board) -> int:
    sq = board.king(WHITE)
    if sq is None:
        raise InstructionGap("position", "White king is missing")
    return sq


def black_king(board: chess.Board) -> int:
    sq = board.king(BLACK)
    if sq is None:
        raise InstructionGap("position", "Black king is missing")
    return sq


def white_rook(board: chess.Board) -> int:
    rooks = list(board.pieces(chess.ROOK, WHITE))
    if len(rooks) != 1:
        raise InstructionGap(
            "position",
            f"expected one White rook, found {len(rooks)}",
        )
    return rooks[0]


def require_krk(board: chess.Board) -> None:
    """The method is stated for White king and rook against Black king."""
    pieces = list(board.piece_map().items())
    kinds = sorted((piece.color, piece.piece_type) for _, piece in pieces)
    expected = sorted(
        [
            (WHITE, chess.KING),
            (WHITE, chess.ROOK),
            (BLACK, chess.KING),
        ]
    )
    if kinds != expected:
        raise InstructionGap(
            "position",
            "position is not king and rook versus king",
        )
    if board.turn != WHITE:
        raise InstructionGap("position", "it is not White to move")


def guarded_by_our_king(board: chess.Board, sq: int) -> bool:
    """A square next to our king, including diagonally. Not the king's own square."""
    return chebyshev(white_king(board), sq) == 1


def connected(board: chess.Board) -> bool:
    return guarded_by_our_king(board, white_rook(board))


def kings_in_opposition(board: chess.Board) -> bool:
    """Share a rank or file with one square between them."""
    wk = white_king(board)
    bk = black_king(board)
    same_line = chess.square_file(wk) == chess.square_file(bk) or (
        chess.square_rank(wk) == chess.square_rank(bk)
    )
    return same_line and chebyshev(wk, bk) == 2


def black_in_corner(board: chess.Board) -> bool:
    return black_king(board) in CORNERS


def quarter_cages(board: chess.Board) -> list[Cage]:
    """Every block that meets the quarter-cage definition. At most one is expected."""
    rook = white_rook(board)
    bk = black_king(board)
    wk = white_king(board)
    rf = chess.square_file(rook)
    rr = chess.square_rank(rook)
    bf = chess.square_file(bk)
    br = chess.square_rank(bk)
    kf = chess.square_file(wk)
    kr = chess.square_rank(wk)
    found: list[Cage] = []
    for corner in CORNERS:
        if corner == rook:
            continue
        cf = chess.square_file(corner)
        cr = chess.square_rank(corner)
        file_lo, file_hi = min(rf, cf), max(rf, cf)
        rank_lo, rank_hi = min(rr, cr), max(rr, cr)
        if not (file_lo <= bf <= file_hi and rank_lo <= br <= rank_hi):
            continue
        # Not on the rook's rank or file.
        if bf == rf or br == rr:
            continue
        # Our king outside the whole block.
        if file_lo <= kf <= file_hi and rank_lo <= kr <= rank_hi:
            continue
        found.append(
            Cage(
                corner=corner,
                rect_files=(file_lo, file_hi),
                rect_ranks=(rank_lo, rank_hi),
                width=file_hi - file_lo + 1,
                height=rank_hi - rank_lo + 1,
            )
        )
    return found


def the_cage(board: chess.Board) -> Optional[Cage]:
    cages = quarter_cages(board)
    if len(cages) > 1:
        names = ", ".join(c.describe() for c in cages)
        raise InstructionGap(
            "quarter-cage",
            f"more than one quarter cage: {names}",
            quotation="We call such a block a quarter cage",
        )
    if not cages:
        return None
    return cages[0]


def has_valid_cage(board: chess.Board) -> bool:
    cage = the_cage(board)
    return cage is not None and cage.valid


def has_one_line(board: chess.Board) -> bool:
    cage = the_cage(board)
    return cage is not None and cage.one_line


def knight_squares_from_corner(corner: int) -> list[int]:
    """Both on-board knight moves from a board corner point into the board."""
    f = chess.square_file(corner)
    r = chess.square_rank(corner)
    sf = 1 if f == 0 else -1
    sr = 1 if r == 0 else -1
    return [
        chess.square(f + sf, r + 2 * sr),
        chess.square(f + 2 * sf, r + sr),
    ]


def lock_squares(cage: Cage) -> tuple[int, int]:
    """Return (rook cage lock, king cage lock) for a one-line quarter cage."""
    if not cage.one_line:
        raise InstructionGap(
            "lock-squares",
            "rook and king cage lock squares are defined for a one-line quarter cage",
            quotation=(
                "Rook cage lock square. For a one-line quarter cage, the square of "
                "the quarter cage a knight's move from the quarter cage's corner."
            ),
        )
    inside: list[int] = []
    outside: list[int] = []
    for sq in knight_squares_from_corner(cage.corner):
        if cage.contains(sq):
            inside.append(sq)
        else:
            outside.append(sq)
    if len(inside) != 1 or len(outside) != 1:
        raise InstructionGap(
            "lock-squares",
            "expected one knight-move square inside the one-line cage and one outside, "
            f"found inside={[sq_name(s) for s in inside]} "
            f"outside={[sq_name(s) for s in outside]}",
            quotation=(
                "Rook cage lock square. For a one-line quarter cage, the square of "
                "the quarter cage a knight's move from the quarter cage's corner."
            ),
        )
    return inside[0], outside[0]


def is_target_cage(board: chess.Board) -> bool:
    cage = the_cage(board)
    if cage is None or not cage.one_line:
        return False
    rook_lock, king_lock = lock_squares(cage)
    return white_rook(board) == rook_lock and white_king(board) == king_lock


def shrink_targets(cage: Optional[Cage]) -> list[int]:
    """Empty unless there is a valid quarter cage.

    Order: the square on the rook's file, then the square on the rook's rank.
    """
    if cage is None or not cage.valid:
        return []
    # The cage stores the rook only indirectly: the corner and the far edges.
    # Reconstruct the rook square as the rectangle corner opposite the board corner.
    cf = chess.square_file(cage.corner)
    cr = chess.square_rank(cage.corner)
    rook_file = cage.rect_files[1] if cf == cage.rect_files[0] else cage.rect_files[0]
    rook_rank = cage.rect_ranks[1] if cr == cage.rect_ranks[0] else cage.rect_ranks[0]
    fs = sign(cf - rook_file)
    rs = sign(cr - rook_rank)
    if fs == 0 or rs == 0:
        raise InstructionGap(
            "shrink-targets",
            "quarter cage rook shares a file or rank with its board corner",
        )
    on_file = square_at(rook_file, rook_rank + rs)
    on_rank = square_at(rook_file + fs, rook_rank)
    if on_file is None or on_rank is None:
        raise InstructionGap(
            "shrink-targets",
            "a shrink target fell off the board",
            quotation=(
                "They are the two squares next to the rook towards the quarter "
                "cage's corner: one on the rook's file and one on the rook's rank."
            ),
        )
    return [on_file, on_rank]


def legal_rook_to(board: chess.Board, dest: int) -> Optional[chess.Move]:
    move = chess.Move(white_rook(board), dest)
    if move in board.legal_moves:
        return move
    return None


def legal_king_to(board: chess.Board, dest: int) -> Optional[chess.Move]:
    if chebyshev(white_king(board), dest) != 1:
        return None
    move = chess.Move(white_king(board), dest)
    if move in board.legal_moves:
        return move
    return None


def attack_by_black_king(board: chess.Board, sq: int) -> bool:
    return board.is_attacked_by(BLACK, sq)


def finish_gap(gap: InstructionGap, board: chess.Board, memory: Memory) -> InstructionGap:
    gap.fen = board.fen()
    gap.memory = memory.show()
    return gap


def mem_resume(memory: Memory, rule: str, phase: int) -> Memory:
    m = memory.copy()
    m.mode = "resume"
    m.phase = phase
    m.rule = rule
    m.manoeuvre = None
    m.step = None
    m.three_move = False
    return m


def mem_enter(phase: int) -> Memory:
    return Memory(mode="enter", phase=phase)


def mem_manoeuvre(
    memory: Memory,
    name: str,
    step: int,
    phase: int,
    track: Optional[str] = None,
    invoker: Optional[str] = None,
    three_move: bool = False,
) -> Memory:
    m = memory.copy()
    m.mode = "manoeuvre"
    m.manoeuvre = name
    m.step = step
    m.phase = phase
    m.rule = None
    if track is not None:
        m.track = track
    if invoker is not None:
        m.invoker = invoker
    m.three_move = three_move
    return m


def mem_stop(memory: Memory, phase: int) -> Memory:
    m = memory.copy()
    m.mode = "stop"
    m.phase = phase
    m.manoeuvre = None
    m.step = None
    return m


def candidate(
    board: chess.Board,
    rule: str,
    move: chess.Move,
    continuation: Memory,
    quotation: str,
    terminal_authorized: bool = False,
    note: str = "",
) -> Candidate:
    return Candidate(
        rule=rule,
        move=move,
        san=board.san(move),
        continuation=continuation,
        terminal_authorized=terminal_authorized,
        quotation=quotation,
        note=note,
    )


def star_finding(board: chess.Board, memory: Memory, rule: str, quotation: str, moves: list[Candidate]) -> Finding:
    listed = ", ".join(f"{c.san} ({c.uci()})" for c in moves)
    return Finding(
        kind="star-multi",
        rule=rule,
        fen=board.fen(),
        memory=memory.show(),
        quotation=quotation,
        detail=(
            f"(*) rule {rule} supplies {len(moves)} moves: {listed}. "
            "All are returned. The star is not used to discard any of them."
        ),
    )


def pack(
    board: chess.Board,
    memory: Memory,
    rule: str,
    quotation: str,
    moves: list[Candidate],
    starred: bool,
) -> Decision:
    findings: list[Finding] = []
    if starred and len(moves) > 1:
        findings.append(star_finding(board, memory, rule, quotation, moves))
    moves_sorted = sorted(moves, key=lambda c: c.uci())
    return Decision(candidates=moves_sorted, findings=findings)


def gap_decision(gap: InstructionGap, board: chess.Board, memory: Memory) -> Decision:
    return Decision(gap=finish_gap(gap, board, memory))


# --- corner mating task ----------------------------------------------------

Q_CORNER_A1 = (
    "Prepare rook waiting move. Move the rook along its rank to the file "
    "two files away from the kings' edge file."
)
Q_CORNER_A2 = (
    "Rook waiting move. After Black's reply, move the rook one square along its "
    "file farther from Black's king's rank. If that would leave the board, move "
    "it one square the other way instead."
)
Q_CORNER_A3 = (
    "Rank mate. After Black's reply, move the rook along its file onto "
    "Black's king's rank. This is mate."
)
Q_CORNER_A_IMM = (
    "Rank mate. Move the rook along its file onto Black's king's rank. This is mate."
)
Q_CORNER_B1 = (
    "Prepare rook waiting move. Move the rook along its file to the rank two "
    "ranks away from the kings' edge rank."
)
Q_CORNER_B2 = (
    "Rook waiting move. After Black's reply, move the rook one square along its "
    "rank farther from Black's king's file. If that would leave the board, move "
    "it one square the other way instead."
)
Q_CORNER_B3 = (
    "File mate. After Black's reply, move the rook along its rank onto "
    "Black's king's file. This is mate."
)
Q_CORNER_B_IMM = (
    "File mate. Move the rook along its rank onto Black's king's file. This is mate."
)


def kings_edge_file(board: chess.Board) -> int:
    """Shared file of the two kings. Black is in a corner, so this file is a or h."""
    f = chess.square_file(white_king(board))
    bf = chess.square_file(black_king(board))
    if f != bf:
        raise InstructionGap(
            "corner",
            "branch A requires the kings to share a file",
            quotation="Follow A if the kings share a file",
        )
    if f not in (0, 7):
        raise InstructionGap(
            "corner",
            f"kings share file {chess.FILE_NAMES[f]}, which is not an edge file; "
            "'the kings' edge file' is not defined for that file",
            quotation="the file two files away from the kings' edge file",
        )
    return f


def kings_edge_rank(board: chess.Board) -> int:
    r = chess.square_rank(white_king(board))
    br = chess.square_rank(black_king(board))
    if r != br:
        raise InstructionGap(
            "corner",
            "branch B requires the kings to share a rank",
            quotation="follow B if the kings share a rank",
        )
    if r not in (0, 7):
        raise InstructionGap(
            "corner",
            f"kings share rank {r + 1}, which is not an edge rank; "
            "'the kings' edge rank' is not defined for that rank",
            quotation="the rank two ranks away from the kings' edge rank",
        )
    return r


def file_two_away_from_edge(edge_file: int) -> int:
    # File a -> c, file h -> f. The other direction leaves the board.
    return 2 if edge_file == 0 else 5


def rank_two_away_from_edge(edge_rank: int) -> int:
    return 2 if edge_rank == 0 else 5


def step_away_from(origin: int, away_from: int) -> Optional[int]:
    """One step from origin away from away_from. None if already equal."""
    delta = sign(origin - away_from)
    if delta == 0:
        return None
    return origin + delta


def rank_mate_move(board: chess.Board, rule: str, quote: str) -> chess.Move:
    rook = white_rook(board)
    dest = square_at(chess.square_file(rook), chess.square_rank(black_king(board)))
    if dest is None:
        raise InstructionGap(rule, "rank-mate destination is off the board", quotation=quote)
    move = legal_rook_to(board, dest)
    if move is None:
        raise InstructionGap(
            rule,
            f"rank mate {sq_name(rook)}-{sq_name(dest)} is not a legal rook move",
            quotation=quote,
        )
    return move


def file_mate_move(board: chess.Board, rule: str, quote: str) -> chess.Move:
    rook = white_rook(board)
    dest = square_at(chess.square_file(black_king(board)), chess.square_rank(rook))
    if dest is None:
        raise InstructionGap(rule, "file-mate destination is off the board", quotation=quote)
    move = legal_rook_to(board, dest)
    if move is None:
        raise InstructionGap(
            rule,
            f"file mate {sq_name(rook)}-{sq_name(dest)} is not a legal rook move",
            quotation=quote,
        )
    return move


def corner_prepare_A(board: chess.Board, memory: Memory) -> Decision:
    edge = kings_edge_file(board)
    dest_file = file_two_away_from_edge(edge)
    rook = white_rook(board)
    dest = chess.square(dest_file, chess.square_rank(rook))
    move = legal_rook_to(board, dest)
    rule = f"{memory.invoker}/A1"
    if move is None:
        raise InstructionGap(
            rule,
            f"prepare move to {sq_name(dest)} is not a legal rook move",
            quotation=Q_CORNER_A1,
        )
    cont = mem_manoeuvre(
        memory, "corner", 2, memory.phase or 1, track="A",
        invoker=memory.invoker, three_move=True,
    )
    cand = candidate(board, rule, move, cont, Q_CORNER_A1)
    return pack(board, memory, rule, Q_CORNER_A1, [cand], starred=True)


def corner_wait_A(board: chess.Board, memory: Memory) -> Decision:
    rook = white_rook(board)
    rf = chess.square_file(rook)
    rr = chess.square_rank(rook)
    br = chess.square_rank(black_king(board))
    away = step_away_from(rr, br)
    rule = f"{memory.invoker}/A2"
    if away is None:
        raise InstructionGap(
            rule,
            "Black's king is on the rook's rank, so 'farther from Black's king's rank' has no direction",
            quotation=Q_CORNER_A2,
        )
    dest_rank = away
    if not on_board(rf, dest_rank):
        dest_rank = rr - sign(rr - br)
    dest = square_at(rf, dest_rank)
    if dest is None:
        raise InstructionGap(
            rule,
            "both waiting squares along the file leave the board",
            quotation=Q_CORNER_A2,
        )
    move = legal_rook_to(board, dest)
    if move is None:
        raise InstructionGap(
            rule,
            f"waiting move to {sq_name(dest)} is not a legal rook move",
            quotation=Q_CORNER_A2,
        )
    cont = mem_manoeuvre(
        memory, "corner", 3, memory.phase or 1, track="A",
        invoker=memory.invoker, three_move=True,
    )
    cand = candidate(board, rule, move, cont, Q_CORNER_A2)
    return pack(board, memory, rule, Q_CORNER_A2, [cand], starred=True)


def corner_mate_A(board: chess.Board, memory: Memory, immediate: bool) -> Decision:
    rule = f"{memory.invoker}/{'A-immediate' if immediate else 'A3'}"
    quote = Q_CORNER_A_IMM if immediate else Q_CORNER_A3
    move = rank_mate_move(board, rule, quote)
    cont = mem_stop(memory, memory.phase or 1)
    cand = candidate(
        board, rule, move, cont, quote, terminal_authorized=True,
    )
    return pack(board, memory, rule, quote, [cand], starred=True)


def corner_prepare_B(board: chess.Board, memory: Memory) -> Decision:
    edge = kings_edge_rank(board)
    dest_rank = rank_two_away_from_edge(edge)
    rook = white_rook(board)
    dest = chess.square(chess.square_file(rook), dest_rank)
    move = legal_rook_to(board, dest)
    rule = f"{memory.invoker}/B1"
    if move is None:
        raise InstructionGap(
            rule,
            f"prepare move to {sq_name(dest)} is not a legal rook move",
            quotation=Q_CORNER_B1,
        )
    cont = mem_manoeuvre(
        memory, "corner", 2, memory.phase or 1, track="B",
        invoker=memory.invoker, three_move=True,
    )
    cand = candidate(board, rule, move, cont, Q_CORNER_B1)
    return pack(board, memory, rule, Q_CORNER_B1, [cand], starred=True)


def corner_wait_B(board: chess.Board, memory: Memory) -> Decision:
    rook = white_rook(board)
    rf = chess.square_file(rook)
    rr = chess.square_rank(rook)
    bf = chess.square_file(black_king(board))
    away = step_away_from(rf, bf)
    rule = f"{memory.invoker}/B2"
    if away is None:
        raise InstructionGap(
            rule,
            "Black's king is on the rook's file, so 'farther from Black's king's file' has no direction",
            quotation=Q_CORNER_B2,
        )
    dest_file = away
    if not on_board(dest_file, rr):
        dest_file = rf - sign(rf - bf)
    dest = square_at(dest_file, rr)
    if dest is None:
        raise InstructionGap(
            rule,
            "both waiting squares along the rank leave the board",
            quotation=Q_CORNER_B2,
        )
    move = legal_rook_to(board, dest)
    if move is None:
        raise InstructionGap(
            rule,
            f"waiting move to {sq_name(dest)} is not a legal rook move",
            quotation=Q_CORNER_B2,
        )
    cont = mem_manoeuvre(
        memory, "corner", 3, memory.phase or 1, track="B",
        invoker=memory.invoker, three_move=True,
    )
    cand = candidate(board, rule, move, cont, Q_CORNER_B2)
    return pack(board, memory, rule, Q_CORNER_B2, [cand], starred=True)


def corner_mate_B(board: chess.Board, memory: Memory, immediate: bool) -> Decision:
    rule = f"{memory.invoker}/{'B-immediate' if immediate else 'B3'}"
    quote = Q_CORNER_B_IMM if immediate else Q_CORNER_B3
    move = file_mate_move(board, rule, quote)
    cont = mem_stop(memory, memory.phase or 1)
    cand = candidate(
        board, rule, move, cont, quote, terminal_authorized=True,
    )
    return pack(board, memory, rule, quote, [cand], starred=True)


def corner_task_start(board: chess.Board, memory: Memory) -> Decision:
    """First move of the corner mating task. memory.invoker is 1.1 or 2.1."""
    wk = white_king(board)
    bk = black_king(board)
    rook = white_rook(board)
    if chess.square_file(wk) == chess.square_file(bk):
        edge = kings_edge_file(board)
        on_shared_or_adj = abs(chess.square_file(rook) - edge) <= 1
        if on_shared_or_adj:
            return corner_prepare_A(board, memory)
        return corner_mate_A(board, memory, immediate=True)
    if chess.square_rank(wk) == chess.square_rank(bk):
        edge = kings_edge_rank(board)
        on_shared_or_adj = abs(chess.square_rank(rook) - edge) <= 1
        if on_shared_or_adj:
            return corner_prepare_B(board, memory)
        return corner_mate_B(board, memory, immediate=True)
    raise InstructionGap(
        memory.invoker or "corner",
        "corner mating task applies only when the kings share a file or a rank",
        quotation="Follow A if the kings share a file; follow B if the kings share a rank.",
    )


def play_manoeuvre(board: chess.Board, memory: Memory) -> Decision:
    if memory.manoeuvre == "corner":
        if memory.track == "A" and memory.step == 2:
            return corner_wait_A(board, memory)
        if memory.track == "A" and memory.step == 3:
            return corner_mate_A(board, memory, immediate=False)
        if memory.track == "B" and memory.step == 2:
            return corner_wait_B(board, memory)
        if memory.track == "B" and memory.step == 3:
            return corner_mate_B(board, memory, immediate=False)
        raise InstructionGap(
            "corner",
            f"no corner manoeuvre step matches {memory.track} step {memory.step}",
        )
    if memory.manoeuvre == "3.2" and memory.step == 2:
        return rule_3_2_step2(board, memory)
    if memory.manoeuvre == "5.R2" and memory.step == 2:
        return mate_along_file(board, memory, "5.R2/2", Q_5R2_2)
    if memory.manoeuvre == "5.F2" and memory.step == 2:
        return mate_along_rank(board, memory, "5.F2/2", Q_5F2_2)
    raise InstructionGap(
        memory.manoeuvre or "manoeuvre",
        f"unknown manoeuvre state {memory.manoeuvre} step {memory.step}",
    )


# --- phase rules -----------------------------------------------------------

Q_11 = (
    "If Black's king is in a corner and the kings are in opposition, "
    "perform the corner mating task."
)
Q_12 = (
    "If the rook can move to a square guarded by our king so that there is a "
    "valid quarter cage, do so - Then after any Black move, proceed to phase three."
)
Q_13 = (
    "If the rook can move to a square guarded by our king, do so - Then after "
    "any Black move, proceed to phase two."
)
Q_14 = (
    "Move the rook to our king's file or an adjacent file, or to our king's rank "
    "or an adjacent rank, to a square not attacked by Black's king - Then after "
    "any Black move, continue with 1.1."
)
Q_22 = (
    "If the rook can move to a square guarded by our king which builds a valid "
    "quarter cage, do so - Then after any Black move, proceed to phase three."
)
Q_23 = (
    "If the rook is on our king's rank, move it one square along its file, in "
    "either direction. Otherwise the rook is on our king's file: move it one "
    "square along its rank, in either direction - Then after Black's move, if "
    "there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1."
)
Q_31 = (
    "If the rook can move to a square guarded by our king which creates a smaller "
    "valid quarter cage with the same quarter cage corner, play the move creating "
    "the smallest such valid quarter cage - Then if after White's move there is a "
    "one-rank quarter cage or a one-file quarter cage, after any Black move, proceed "
    "to phase four. Otherwise, after any Black move, continue with 3.1."
)
Q_32_1 = "King to shrink target. Move our king to the king shrink target."
Q_32_2 = (
    "After Black's reply, if our king is on the rook's rank, move the rook one "
    "square along its file towards Black's king's rank. Otherwise move the rook "
    "one square along its rank towards Black's king's file."
)
Q_33 = (
    "If our king is at king distance one from a king shrink target but cannot move "
    "onto it because Black's king attacks it"
)
Q_34 = (
    "Move our king along its rank onto the rook's file, or along its file onto "
    "the rook's rank. Either move may be chosen."
)
Q_4R1 = (
    "If the rook is not on the rook cage lock square and can move to a square "
    "guarded by our king which creates a smaller valid quarter cage with the same "
    "quarter cage corner, play the move creating the smallest such valid quarter cage"
)
Q_4R2 = (
    "If the rook is on the rook cage lock square and our king can move onto the "
    "king cage lock square, do so - Then after any Black move, continue with 5.R1."
)
Q_4R3 = (
    "If the kings share a file with one square between them, move our king onto "
    "the rook's file, guarding the rook"
)
Q_4R4 = "Approach the king cage lock square."
Q_4F3 = (
    "If the kings share a rank with one square between them, move our king onto "
    "the rook's rank, guarding the rook"
)
Q_5R1 = (
    "If Black's king is in the quarter cage's corner, move the rook along its "
    "file onto Black's king's rank. That is mate."
)
Q_5R2_1 = (
    "Rook waiting move. Move the rook one square along its file to the square "
    "guarded by our king."
)
Q_5R2_2 = (
    "Rank mate. After Black's reply, move the rook along its file onto Black's "
    "king's rank. That is mate."
)
Q_5F1 = (
    "If Black's king is in the quarter cage's corner, move the rook along its "
    "rank onto Black's king's file. That is mate."
)
Q_5F2_1 = (
    "Rook waiting move. Move the rook one square along its rank to the square "
    "guarded by our king."
)
Q_5F2_2 = (
    "File mate. After Black's reply, move the rook along its rank onto Black's "
    "king's file. That is mate."
)


def rule_stalemate_prevention(board: chess.Board, memory: Memory, rule: str, phase: int) -> Optional[Decision]:
    if not (black_in_corner(board) and kings_in_opposition(board)):
        return None
    memory = memory.copy()
    memory.invoker = rule
    memory.phase = phase
    return corner_task_start(board, memory)


def rook_moves_to_guarded(board: chess.Board) -> list[chess.Move]:
    rook = white_rook(board)
    moves = []
    for move in board.legal_moves:
        if move.from_square == rook and guarded_by_our_king(board, move.to_square):
            moves.append(move)
    return moves


def rule_1_2(board: chess.Board, memory: Memory) -> Optional[Decision]:
    good: list[Candidate] = []
    for move in rook_moves_to_guarded(board):
        board.push(move)
        try:
            cages = quarter_cages(board)
        finally:
            board.pop()
        if any(c.valid for c in cages):
            cont = mem_enter(3)
            good.append(candidate(board, "1.2", move, cont, Q_12))
    if not good:
        return None
    return pack(board, memory, "1.2", Q_12, good, starred=False)


def rule_1_3(board: chess.Board, memory: Memory) -> Optional[Decision]:
    moves = rook_moves_to_guarded(board)
    if not moves:
        return None
    cont = mem_enter(2)
    good = [candidate(board, "1.3", move, cont, Q_13) for move in moves]
    return pack(board, memory, "1.3", Q_13, good, starred=False)


def rule_1_4(board: chess.Board, memory: Memory) -> Decision:
    wk = white_king(board)
    kf = chess.square_file(wk)
    kr = chess.square_rank(wk)
    rook = white_rook(board)
    good: list[Candidate] = []
    cont = mem_resume(memory, "1.1", 1)
    # Drop phase-4 memory: this continuation stays in phase one.
    cont.phase4 = False
    cont.rook_lock = None
    cont.king_lock = None
    cont.track = None
    for move in board.legal_moves:
        if move.from_square != rook:
            continue
        dest = move.to_square
        df = abs(chess.square_file(dest) - kf)
        dr = abs(chess.square_rank(dest) - kr)
        # Destination is on the king's file or an adjacent file, or on the
        # king's rank or an adjacent rank.
        if not (df <= 1 or dr <= 1):
            continue
        if attack_by_black_king(board, dest):
            continue
        good.append(candidate(board, "1.4", move, cont, Q_14))
    if not good:
        raise InstructionGap(
            "1.4",
            "no legal rook move lands on the king's file or an adjacent file, "
            "or the king's rank or an adjacent rank, on a square not attacked by Black's king",
            quotation=Q_14,
        )
    return pack(board, memory, "1.4", Q_14, good, starred=False)


def rule_2_2(board: chess.Board, memory: Memory) -> Optional[Decision]:
    existing = the_cage(board)
    if existing is not None and existing.valid:
        raise InstructionGap(
            "2.2",
            "a valid quarter cage is already present, so 'builds a valid quarter cage' "
            "does not say whether preserving it, replacing it, or only a newly valid "
            "cage qualifies. The rule is not treated as inapplicable.",
            quotation=Q_22,
        )
    good: list[Candidate] = []
    for move in rook_moves_to_guarded(board):
        board.push(move)
        try:
            cages = quarter_cages(board)
        finally:
            board.pop()
        if any(c.valid for c in cages):
            cont = mem_enter(3)
            good.append(candidate(board, "2.2", move, cont, Q_22))
    if not good:
        return None
    return pack(board, memory, "2.2", Q_22, good, starred=False)


def rule_2_3(board: chess.Board, memory: Memory) -> Decision:
    rook = white_rook(board)
    king = white_king(board)
    rf = chess.square_file(rook)
    rr = chess.square_rank(rook)
    kf = chess.square_file(king)
    kr = chess.square_rank(king)
    if rr == kr:
        deltas = ((0, 1), (0, -1))
    elif rf == kf:
        deltas = ((1, 0), (-1, 0))
    else:
        raise InstructionGap(
            "2.3",
            "the rook shares neither the king's rank nor the king's file. "
            "The sentence 'Otherwise the rook is on our king's file' does not "
            "describe this position, and no other phase-two move is given.",
            quotation=Q_23,
        )
    cont = Memory(mode="cond23", phase=2)
    good: list[Candidate] = []
    for df, dr in deltas:
        dest = square_at(rf + df, rr + dr)
        if dest is None:
            continue
        move = legal_rook_to(board, dest)
        if move is None:
            continue
        good.append(candidate(board, "2.3", move, cont, Q_23))
    if not good:
        raise InstructionGap(
            "2.3",
            "neither one-square step off the shared line is a legal rook move",
            quotation=Q_23,
        )
    return pack(board, memory, "2.3", Q_23, good, starred=False)


def smaller_same_corner_moves(
    board: chess.Board,
    memory: Memory,
    rule: str,
    quotation: str,
    continuation_for,
) -> Optional[Decision]:
    """Shared body of 3.1, 4.R1 and 4.F1 once the rule's other ifs hold.

    `continuation_for(new_cage_is_one_line) -> Memory` is evaluated after the
    white move, on the position that move produces.
    """
    cage = the_cage(board)
    if cage is None:
        raise InstructionGap(
            rule,
            "there is no quarter cage, so 'the same quarter cage corner' has no referent. "
            "The condition is not treated as false and the selector does not continue "
            "to the next rule.",
            quotation=quotation,
        )
    found: list[tuple[chess.Move, int, bool]] = []
    for move in rook_moves_to_guarded(board):
        board.push(move)
        try:
            new_cages = quarter_cages(board)
        finally:
            board.pop()
        valid_same = [
            c for c in new_cages if c.valid and c.corner == cage.corner and c.size < cage.size
        ]
        if len(valid_same) > 1:
            raise InstructionGap(
                rule,
                f"after {board.san(move)} more than one smaller valid cage shares the corner",
                quotation=quotation,
            )
        if len(valid_same) == 1:
            found.append((move, valid_same[0].size, valid_same[0].one_line))
    if not found:
        return None
    smallest = min(size for _, size, _ in found)
    best = [(move, one_line) for move, size, one_line in found if size == smallest]
    cands = []
    for move, one_line in best:
        cands.append(
            candidate(board, rule, move, continuation_for(one_line), quotation)
        )
    return pack(board, memory, rule, quotation, cands, starred=True)


def rule_3_1(board: chess.Board, memory: Memory) -> Optional[Decision]:
    def cont_for(one_line: bool) -> Memory:
        if one_line:
            return mem_enter(4)
        return mem_resume(memory, "3.1", 3)

    return smaller_same_corner_moves(board, memory, "3.1", Q_31, cont_for)


def rule_3_2(board: chess.Board, memory: Memory) -> Optional[Decision]:
    cage = the_cage(board)
    targets = shrink_targets(cage)
    reachable = []
    for target in targets:
        move = legal_king_to(board, target)
        if move is not None:
            reachable.append((target, move))
    if not reachable:
        return None
    cont = mem_manoeuvre(memory, "3.2", 2, 3, invoker="3.2")
    # Phase 3 does not keep phase-4 locks.
    cont.phase4 = False
    cands = [
        candidate(board, "3.2/1", move, cont, Q_32_1, note=f"shrink target {sq_name(target)}")
        for target, move in reachable
    ]
    return pack(board, memory, "3.2/1", Q_32_1, cands, starred=True)


def rule_3_2_step2(board: chess.Board, memory: Memory) -> Decision:
    rook = white_rook(board)
    king = white_king(board)
    bk = black_king(board)
    rf = chess.square_file(rook)
    rr = chess.square_rank(rook)
    rule = "3.2/2"
    if chess.square_rank(king) == rr:
        delta = step_away_from(rr, chess.square_rank(bk))
        # "towards" is the opposite of "away".
        if chess.square_rank(bk) == rr:
            raise InstructionGap(
                rule,
                "Black's king is on the rook's rank, so there is no direction "
                "'towards Black's king's rank'",
                quotation=Q_32_2,
            )
        step = sign(chess.square_rank(bk) - rr)
        dest = square_at(rf, rr + step)
        axis = "file"
    else:
        if chess.square_file(bk) == rf:
            raise InstructionGap(
                rule,
                "our king is not on the rook's rank, and Black's king is on the rook's "
                "file, so there is no direction 'towards Black's king's file'",
                quotation=Q_32_2,
            )
        step = sign(chess.square_file(bk) - rf)
        dest = square_at(rf + step, rr)
        axis = "rank"
    if dest is None:
        raise InstructionGap(
            rule,
            f"the one-square rook step along its {axis} leaves the board",
            quotation=Q_32_2,
        )
    move = legal_rook_to(board, dest)
    if move is None:
        raise InstructionGap(
            rule,
            f"rook step to {sq_name(dest)} is not legal",
            quotation=Q_32_2,
        )
    board.push(move)
    try:
        one_line = has_one_line(board)
    finally:
        board.pop()
    if one_line:
        cont = mem_enter(4)
    else:
        cont = mem_resume(memory, "3.1", 3)
    cand = candidate(board, rule, move, cont, Q_32_2)
    return pack(board, memory, rule, Q_32_2, [cand], starred=True)


def king_distance_one_attacked_target(board: chess.Board) -> list[int]:
    cage = the_cage(board)
    hits = []
    for target in shrink_targets(cage):
        if chebyshev(white_king(board), target) != 1:
            continue
        if attack_by_black_king(board, target):
            hits.append(target)
    return hits


def rule_3_3(board: chess.Board, memory: Memory) -> Optional[Decision]:
    if not king_distance_one_attacked_target(board):
        return None
    wk = white_king(board)
    rook = white_rook(board)
    bk = black_king(board)
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    rf, rr = chess.square_file(rook), chess.square_rank(rook)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    # The bullets are a cascade. The destination is the named intersection.
    # A square that is not one king step away is not a legal realisation.
    if wf == rf:
        dest = square_at(bf, wr)
        bullet = "king on the rook's file: along its rank onto Black's king's file"
    elif wf == bf:
        dest = square_at(rf, wr)
        bullet = "kings share a file: along its rank onto the rook's file, guarding the rook"
    elif wr == rr:
        dest = square_at(wf, br)
        bullet = "king on the rook's rank: along its file onto Black's king's rank"
    else:
        dest = square_at(wf, rr)
        bullet = "along its file onto the rook's rank, guarding the rook"
    quote = Q_33 + " — " + bullet
    if dest is None:
        raise InstructionGap(
            "3.3",
            f"{bullet}: the named square is off the board",
            quotation=Q_33,
        )
    move = legal_king_to(board, dest)
    if move is None:
        raise InstructionGap(
            "3.3",
            f"{bullet}: {sq_name(wk)} to {sq_name(dest)} is not a legal king move. "
            "The wording names that square. No one-step-towards substitute is used.",
            quotation=Q_33,
        )
    note = ""
    guards = guarded_by_our_king_after(board, move, rook_after_same=True)
    if "guarding the rook" in bullet and not guards:
        note = (
            f"destination {sq_name(dest)} does not guard the rook; "
            "the move is still the named square"
        )
    cont = mem_resume(memory, "3.1", 3)
    cand = candidate(board, "3.3", move, cont, quote, note=note)
    dec = pack(board, memory, "3.3", Q_33, [cand], starred=True)
    if note:
        dec.findings.append(
            Finding(
                kind="description-mismatch",
                rule="3.3",
                fen=board.fen(),
                memory=memory.show(),
                quotation=bullet,
                detail=note,
            )
        )
    return dec


def guarded_by_our_king_after(board: chess.Board, move: chess.Move, rook_after_same: bool) -> bool:
    """Whether the king, after `move`, is adjacent to the rook (rook unmoved)."""
    board.push(move)
    try:
        return connected(board)
    finally:
        board.pop()


def rule_3_4(board: chess.Board, memory: Memory) -> Decision:
    wk = white_king(board)
    rook = white_rook(board)
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    rf, rr = chess.square_file(rook), chess.square_rank(rook)
    specs = []
    along_rank = square_at(rf, wr)
    if along_rank is not None and along_rank != wk:
        specs.append((along_rank, "along its rank onto the rook's file"))
    along_file = square_at(wf, rr)
    if along_file is not None and along_file != wk:
        specs.append((along_file, "along its file onto the rook's rank"))
    cont = mem_resume(memory, "3.1", 3)
    good: list[Candidate] = []
    for dest, note in specs:
        move = legal_king_to(board, dest)
        if move is None:
            continue
        good.append(candidate(board, "3.4", move, cont, Q_34, note=note))
    if not good:
        raise InstructionGap(
            "3.4",
            "neither named king destination is a legal one-square king move: "
            f"onto the rook's file at {sq_name(along_rank) if along_rank is not None else 'none'}, "
            f"onto the rook's rank at {sq_name(along_file) if along_file is not None else 'none'}. "
            "No one-step-towards substitute is used.",
            quotation=Q_34,
        )
    return pack(board, memory, "3.4", Q_34, good, starred=False)


def remembered_locks(memory: Memory) -> tuple[int, int]:
    if not memory.phase4 or memory.rook_lock is None or memory.king_lock is None:
        raise InstructionGap(
            "phase-4",
            "phase four lock squares were not determined on entry",
            quotation=(
                "On entering this phase, determine the rook cage lock square and "
                "the king cage lock square."
            ),
        )
    return chess.parse_square(memory.rook_lock), chess.parse_square(memory.king_lock)


def rule_4_shrink(board: chess.Board, memory: Memory, rule: str, again: str) -> Optional[Decision]:
    rook_lock, _king_lock = remembered_locks(memory)
    if white_rook(board) == rook_lock:
        return None

    def cont_for(_one_line: bool) -> Memory:
        # 4.R1 / 4.F1 always continue with themselves. One-line is already
        # the phase's setting; the text does not switch phase here.
        return mem_resume(memory, again, 4)

    return smaller_same_corner_moves(board, memory, rule, Q_4R1, cont_for)


def rule_4_build(board: chess.Board, memory: Memory, rule: str, next_rule: str, quote: str) -> Optional[Decision]:
    rook_lock, king_lock = remembered_locks(memory)
    if white_rook(board) != rook_lock:
        return None
    move = legal_king_to(board, king_lock)
    if move is None:
        return None
    cont = mem_resume(memory, next_rule, 5)
    cand = candidate(board, rule, move, cont, quote)
    return pack(board, memory, rule, quote, [cand], starred=True)


def squares_on_rook_line_guarding(board: chess.Board, along_file: bool) -> list[int]:
    """Squares next to the rook on its file (along_file True) or its rank."""
    rook = white_rook(board)
    rf = chess.square_file(rook)
    rr = chess.square_rank(rook)
    if along_file:
        deltas = ((0, 1), (0, -1))
    else:
        deltas = ((1, 0), (-1, 0))
    squares = []
    for df, dr in deltas:
        dest = square_at(rf + df, rr + dr)
        if dest is not None:
            squares.append(dest)
    return squares


def rule_4_backward(
    board: chess.Board,
    memory: Memory,
    rule: str,
    quote: str,
    file_opposition: bool,
) -> Optional[Decision]:
    wk = white_king(board)
    bk = black_king(board)
    if file_opposition:
        shares = chess.square_file(wk) == chess.square_file(bk) and chebyshev(wk, bk) == 2
    else:
        shares = chess.square_rank(wk) == chess.square_rank(bk) and chebyshev(wk, bk) == 2
    if not shares:
        return None
    # "onto the rook's file/rank, guarding the rook": legal king moves to a
    # square that is on that line and next to the rook.
    dests = squares_on_rook_line_guarding(board, along_file=file_opposition)
    good: list[Candidate] = []
    cont = mem_resume(memory, "4.R1" if file_opposition else "4.F1", 4)
    for dest in dests:
        move = legal_king_to(board, dest)
        if move is None:
            continue
        good.append(candidate(board, rule, move, cont, quote, note=f"to {sq_name(dest)}"))
    if not good:
        raise InstructionGap(
            rule,
            "the kings are in the stated opposition, but no legal king move lands on "
            "the rook's line and guards the rook",
            quotation=quote,
        )
    return pack(board, memory, rule, quote, good, starred=True)


def diagonal_outside_guards(board: chess.Board, cage: Cage) -> list[chess.Move]:
    wk = white_king(board)
    rook = white_rook(board)
    moves = []
    for move in board.legal_moves:
        if move.from_square != wk:
            continue
        dest = move.to_square
        df = abs(chess.square_file(dest) - chess.square_file(wk))
        dr = abs(chess.square_rank(dest) - chess.square_rank(wk))
        if df != 1 or dr != 1:
            continue
        if chebyshev(dest, rook) != 1:
            continue
        if cage.contains(dest):
            continue
        moves.append(move)
    return moves


def rule_4_approach_R(board: chess.Board, memory: Memory) -> Decision:
    _rook_lock, king_lock = remembered_locks(memory)
    wk = white_king(board)
    rook = white_rook(board)
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    lock_f = chess.square_file(king_lock)
    lock_r = chess.square_rank(king_lock)
    rr = chess.square_rank(rook)
    cont = mem_resume(memory, "4.R1", 4)
    if wr == lock_r:
        direction = sign(lock_f - wf)
        if direction == 0:
            raise InstructionGap(
                "4.R4",
                "our king is already on the king cage lock square, so 'one square "
                "along that rank towards the king cage lock square' has no direction",
                quotation=(
                    "If our king is on the king cage lock square's rank, move our king "
                    "one square along that rank towards the king cage lock square."
                ),
            )
        dest = square_at(wf + direction, wr)
        quote = (
            "If our king is on the king cage lock square's rank, move our king "
            "one square along that rank towards the king cage lock square."
        )
        if dest is None:
            raise InstructionGap("4.R4", "the toward-lock step leaves the board", quotation=quote)
        move = legal_king_to(board, dest)
        if move is None:
            raise InstructionGap(
                "4.R4",
                f"step to {sq_name(dest)} is not a legal king move",
                quotation=quote,
            )
        cand = candidate(board, "4.R4", move, cont, quote)
        return pack(board, memory, "4.R4", quote, [cand], starred=True)
    if wr == rr:
        cage = the_cage(board)
        quote = (
            "Otherwise, if our king is on the rook's rank, move our king diagonally "
            "to the square that guards the rook and is outside the valid quarter cage."
        )
        if cage is None or not cage.valid:
            raise InstructionGap(
                "4.R4",
                "our king is on the rook's rank, but there is no valid quarter cage, "
                "so 'outside the valid quarter cage' has no referent",
                quotation=quote,
            )
        moves = diagonal_outside_guards(board, cage)
        if not moves:
            raise InstructionGap(
                "4.R4",
                "no legal diagonal king move guards the rook and lands outside the valid quarter cage",
                quotation=quote,
            )
        cands = [candidate(board, "4.R4", move, cont, quote) for move in moves]
        return pack(board, memory, "4.R4", quote, cands, starred=True)
    quote = "Otherwise, move our king one square along its file onto the rook's rank."
    if abs(wr - rr) != 1:
        raise InstructionGap(
            "4.R4",
            f"king rank {wr + 1} is not one square from the rook's rank {rr + 1}, "
            "so no move is both 'one square along its file' and 'onto the rook's rank'",
            quotation=quote,
        )
    dest = square_at(wf, rr)
    if dest is None:
        raise InstructionGap("4.R4", "the named square is off the board", quotation=quote)
    move = legal_king_to(board, dest)
    if move is None:
        raise InstructionGap(
            "4.R4",
            f"step to {sq_name(dest)} is not a legal king move",
            quotation=quote,
        )
    cand = candidate(board, "4.R4", move, cont, quote)
    return pack(board, memory, "4.R4", quote, [cand], starred=True)


def rule_4_approach_F(board: chess.Board, memory: Memory) -> Decision:
    _rook_lock, king_lock = remembered_locks(memory)
    wk = white_king(board)
    rook = white_rook(board)
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    lock_f = chess.square_file(king_lock)
    lock_r = chess.square_rank(king_lock)
    rf = chess.square_file(rook)
    cont = mem_resume(memory, "4.F1", 4)
    if wf == lock_f:
        direction = sign(lock_r - wr)
        if direction == 0:
            raise InstructionGap(
                "4.F4",
                "our king is already on the king cage lock square, so 'one square "
                "along that file towards the king cage lock square' has no direction",
                quotation=(
                    "If our king is on the king cage lock square's file, move our king "
                    "one square along that file towards the king cage lock square."
                ),
            )
        dest = square_at(wf, wr + direction)
        quote = (
            "If our king is on the king cage lock square's file, move our king "
            "one square along that file towards the king cage lock square."
        )
        if dest is None:
            raise InstructionGap("4.F4", "the toward-lock step leaves the board", quotation=quote)
        move = legal_king_to(board, dest)
        if move is None:
            raise InstructionGap(
                "4.F4",
                f"step to {sq_name(dest)} is not a legal king move",
                quotation=quote,
            )
        cand = candidate(board, "4.F4", move, cont, quote)
        return pack(board, memory, "4.F4", quote, [cand], starred=True)
    if wf == rf:
        cage = the_cage(board)
        quote = (
            "Otherwise, if our king is on the rook's file, move our king diagonally "
            "to the square that guards the rook and is outside the valid quarter cage."
        )
        if cage is None or not cage.valid:
            raise InstructionGap(
                "4.F4",
                "our king is on the rook's file, but there is no valid quarter cage, "
                "so 'outside the valid quarter cage' has no referent",
                quotation=quote,
            )
        moves = diagonal_outside_guards(board, cage)
        if not moves:
            raise InstructionGap(
                "4.F4",
                "no legal diagonal king move guards the rook and lands outside the valid quarter cage",
                quotation=quote,
            )
        cands = [candidate(board, "4.F4", move, cont, quote) for move in moves]
        return pack(board, memory, "4.F4", quote, cands, starred=True)
    quote = "Otherwise, move our king one square along its rank onto the rook's file."
    if abs(wf - rf) != 1:
        raise InstructionGap(
            "4.F4",
            f"king file is not one square from the rook's file, so no move is both "
            "'one square along its rank' and 'onto the rook's file'",
            quotation=quote,
        )
    dest = square_at(rf, wr)
    if dest is None:
        raise InstructionGap("4.F4", "the named square is off the board", quotation=quote)
    move = legal_king_to(board, dest)
    if move is None:
        raise InstructionGap(
            "4.F4",
            f"step to {sq_name(dest)} is not a legal king move",
            quotation=quote,
        )
    cand = candidate(board, "4.F4", move, cont, quote)
    return pack(board, memory, "4.F4", quote, [cand], starred=True)


def mate_along_file(board: chess.Board, memory: Memory, rule: str, quote: str) -> Decision:
    move = rank_mate_move(board, rule, quote)
    cont = mem_stop(memory, 5)
    cand = candidate(board, rule, move, cont, quote, terminal_authorized=True)
    return pack(board, memory, rule, quote, [cand], starred=True)


def mate_along_rank(board: chess.Board, memory: Memory, rule: str, quote: str) -> Decision:
    move = file_mate_move(board, rule, quote)
    cont = mem_stop(memory, 5)
    cand = candidate(board, rule, move, cont, quote, terminal_authorized=True)
    return pack(board, memory, rule, quote, [cand], starred=True)


def black_in_current_corner(board: chess.Board) -> Optional[bool]:
    """True/False when a cage exists. None when 'the quarter cage' does not."""
    cage = the_cage(board)
    if cage is None:
        return None
    return black_king(board) == cage.corner


def rule_5_mate_if_corner(
    board: chess.Board,
    memory: Memory,
    rule: str,
    quote: str,
    along_file: bool,
) -> Optional[Decision]:
    flag = black_in_current_corner(board)
    if flag is None:
        raise InstructionGap(
            rule,
            "there is no quarter cage, so 'the quarter cage's corner' has no referent. "
            "The condition is not treated as false and the selector does not continue "
            "to the waiting manoeuvre.",
            quotation=quote,
        )
    if not flag:
        return None
    if along_file:
        return mate_along_file(board, memory, rule, quote)
    return mate_along_rank(board, memory, rule, quote)


def rule_5_wait(board: chess.Board, memory: Memory, rule: str, quote: str, along_file: bool, next_name: str) -> Decision:
    rook = white_rook(board)
    rf = chess.square_file(rook)
    rr = chess.square_rank(rook)
    dests = []
    if along_file:
        steps = ((0, 1), (0, -1))
    else:
        steps = ((1, 0), (-1, 0))
    for df, dr in steps:
        dest = square_at(rf + df, rr + dr)
        if dest is None:
            continue
        if not guarded_by_our_king(board, dest):
            continue
        move = legal_rook_to(board, dest)
        if move is not None:
            dests.append(move)
    if not dests:
        raise InstructionGap(
            rule,
            "no square one step along the stated line is guarded by our king and legally reachable",
            quotation=quote,
        )
    cont = mem_manoeuvre(memory, next_name, 2, 5, invoker=rule)
    cands = [candidate(board, rule, move, cont, quote) for move in dests]
    return pack(board, memory, rule, quote, cands, starred=True)


# --- dispatch --------------------------------------------------------------

PHASE1_RULES = ("1.1", "1.2", "1.3", "1.4")
PHASE2_RULES = ("2.1", "2.2", "2.3")
PHASE3_RULES = ("3.1", "3.2", "3.3", "3.4")
PHASE4R_RULES = ("4.R1", "4.R2", "4.R3", "4.R4")
PHASE4F_RULES = ("4.F1", "4.F2", "4.F3", "4.F4")
PHASE5R_RULES = ("5.R1", "5.R2")
PHASE5F_RULES = ("5.F1", "5.F2")


def rules_from(start: str) -> list[str]:
    table = {
        "1.1": PHASE1_RULES,
        "1.2": PHASE1_RULES,
        "1.3": PHASE1_RULES,
        "1.4": PHASE1_RULES,
        "2.1": PHASE2_RULES,
        "2.2": PHASE2_RULES,
        "2.3": PHASE2_RULES,
        "3.1": PHASE3_RULES,
        "3.2": PHASE3_RULES,
        "3.3": PHASE3_RULES,
        "3.4": PHASE3_RULES,
        "4.R1": PHASE4R_RULES,
        "4.R2": PHASE4R_RULES,
        "4.R3": PHASE4R_RULES,
        "4.R4": PHASE4R_RULES,
        "4.F1": PHASE4F_RULES,
        "4.F2": PHASE4F_RULES,
        "4.F3": PHASE4F_RULES,
        "4.F4": PHASE4F_RULES,
        "5.R1": PHASE5R_RULES,
        "5.R2": PHASE5R_RULES,
        "5.F1": PHASE5F_RULES,
        "5.F2": PHASE5F_RULES,
    }
    seq = table[start]
    return list(seq[seq.index(start):])


def apply_rule(board: chess.Board, memory: Memory, rule: str) -> Optional[Decision]:
    """Return a Decision if the rule supplies moves or gaps. None if it does not apply."""
    if rule == "1.1":
        return rule_stalemate_prevention(board, memory, "1.1", 1)
    if rule == "1.2":
        return rule_1_2(board, memory)
    if rule == "1.3":
        return rule_1_3(board, memory)
    if rule == "1.4":
        return rule_1_4(board, memory)
    if rule == "2.1":
        return rule_stalemate_prevention(board, memory, "2.1", 2)
    if rule == "2.2":
        return rule_2_2(board, memory)
    if rule == "2.3":
        return rule_2_3(board, memory)
    if rule == "3.1":
        return rule_3_1(board, memory)
    if rule == "3.2":
        return rule_3_2(board, memory)
    if rule == "3.3":
        return rule_3_3(board, memory)
    if rule == "3.4":
        return rule_3_4(board, memory)
    if rule == "4.R1":
        return rule_4_shrink(board, memory, "4.R1", "4.R1")
    if rule == "4.R2":
        return rule_4_build(board, memory, "4.R2", "5.R1", Q_4R2)
    if rule == "4.R3":
        return rule_4_backward(board, memory, "4.R3", Q_4R3, file_opposition=True)
    if rule == "4.R4":
        return rule_4_approach_R(board, memory)
    if rule == "4.F1":
        return rule_4_shrink(board, memory, "4.F1", "4.F1")
    if rule == "4.F2":
        return rule_4_build(board, memory, "4.F2", "5.F1", Q_4R2.replace("5.R1", "5.F1"))
    if rule == "4.F3":
        return rule_4_backward(board, memory, "4.F3", Q_4F3, file_opposition=False)
    if rule == "4.F4":
        return rule_4_approach_F(board, memory)
    if rule == "5.R1":
        return rule_5_mate_if_corner(board, memory, "5.R1", Q_5R1, along_file=True)
    if rule == "5.R2":
        return rule_5_wait(board, memory, "5.R2/1", Q_5R2_1, along_file=True, next_name="5.R2")
    if rule == "5.F1":
        return rule_5_mate_if_corner(board, memory, "5.F1", Q_5F1, along_file=False)
    if rule == "5.F2":
        return rule_5_wait(board, memory, "5.F2/1", Q_5F2_1, along_file=False, next_name="5.F2")
    raise InstructionGap("dispatch", f"unknown rule {rule}")


def check_from(board: chess.Board, memory: Memory, start_rule: str) -> Decision:
    memory = memory.copy()
    for rule in rules_from(start_rule):
        try:
            result = apply_rule(board, memory, rule)
        except InstructionGap as gap:
            return gap_decision(gap, board, memory)
        if result is not None:
            return result
    return gap_decision(
        InstructionGap(
            start_rule,
            f"one pass from {start_rule} supplied no move "
            f"(rules checked: {', '.join(rules_from(start_rule))})",
            quotation=(
                "The instructions guarantee that, whenever you enter a phase or "
                "resume checking at the rule you are referred to, one pass through "
                "the applicable rules supplies a move."
            ),
        ),
        board,
        memory,
    )


def enter_phase(board: chess.Board, memory: Memory, phase: int) -> Decision:
    if phase == 1:
        if not connected(board):
            memory = memory.copy()
            memory.phase = 1
            return check_from(board, memory, "1.1")
        return enter_phase(board, memory, 2)
    if phase == 2:
        cage = the_cage(board)
        if cage is None or not cage.valid:
            memory = memory.copy()
            memory.phase = 2
            return check_from(board, memory, "2.1")
        return enter_phase(board, memory, 3)
    if phase == 3:
        if not has_one_line(board):
            memory = memory.copy()
            memory.phase = 3
            memory.phase4 = False
            return check_from(board, memory, "3.1")
        return enter_phase(board, memory, 4)
    if phase == 4:
        if is_target_cage(board):
            return enter_phase(board, memory, 5)
        cage = the_cage(board)
        if cage is None or not cage.one_line:
            return gap_decision(
                InstructionGap(
                    "phase 4",
                    "phase four is entered because there is no target cage, but there is "
                    "no one-line quarter cage from which to determine the rook cage lock "
                    "square and the king cage lock square",
                    quotation=(
                        "On entering this phase, determine the rook cage lock square and "
                        "the king cage lock square. Together they define the target cage. "
                        "Use these same squares throughout the phase without recalculating them."
                    ),
                ),
                board,
                memory,
            )
        try:
            rook_lock, king_lock = lock_squares(cage)
        except InstructionGap as gap:
            return gap_decision(gap, board, memory)
        memory = memory.copy()
        memory.phase = 4
        memory.phase4 = True
        memory.rook_lock = sq_name(rook_lock)
        memory.king_lock = sq_name(king_lock)
        if cage.one_rank:
            memory.track = "R"
            return check_from(board, memory, "4.R1")
        if cage.one_file:
            memory.track = "F"
            return check_from(board, memory, "4.F1")
        return gap_decision(
            InstructionGap(
                "phase 4",
                "one-line cage is neither one-rank nor one-file",
            ),
            board,
            memory,
        )
    if phase == 5:
        if not is_target_cage(board):
            return gap_decision(
                InstructionGap(
                    "phase 5",
                    "phase five's entry condition does not hold and there is no later phase",
                    quotation="Enter if: there is the target cage.",
                ),
                board,
                memory,
            )
        cage = the_cage(board)
        memory = memory.copy()
        memory.phase = 5
        assert cage is not None
        if cage.one_rank:
            memory.track = "R"
            return check_from(board, memory, "5.R1")
        if cage.one_file:
            memory.track = "F"
            return check_from(board, memory, "5.F1")
        return gap_decision(
            InstructionGap("phase 5", "target cage is neither one-rank nor one-file"),
            board,
            memory,
        )
    return gap_decision(
        InstructionGap("phase", f"no phase {phase}"),
        board,
        memory,
    )


def resolve_memory(board: chess.Board, memory: Memory) -> Memory:
    """Resolve a conditional continuation using the position after Black's reply."""
    if memory.mode != "cond23":
        return memory
    if has_valid_cage(board):
        return mem_enter(3)
    return Memory(mode="resume", phase=2, rule="2.1")


def select_white(board: chess.Board, memory: Optional[Memory] = None) -> Decision:
    if memory is None:
        memory = Memory()
    try:
        require_krk(board)
        memory = resolve_memory(board, memory)
    except InstructionGap as gap:
        return gap_decision(gap, board, memory)
    try:
        if memory.mode == "stop":
            return gap_decision(
                InstructionGap(
                    "stop",
                    "the previous instruction ended the line and gave no further move",
                ),
                board,
                memory,
            )
        if memory.mode == "manoeuvre":
            return play_manoeuvre(board, memory)
        if memory.mode == "resume":
            if not memory.rule:
                return gap_decision(
                    InstructionGap("resume", "resume requested without a rule"),
                    board,
                    memory,
                )
            return check_from(board, memory, memory.rule)
        if memory.mode in ("start", "enter"):
            phase = 1 if memory.mode == "start" else (memory.phase or 1)
            return enter_phase(board, memory, phase)
        return gap_decision(
            InstructionGap("memory", f"unknown memory mode {memory.mode}"),
            board,
            memory,
        )
    except InstructionGap as gap:
        return gap_decision(gap, board, memory)


def terminal_kind(board: chess.Board) -> Optional[str]:
    if board.is_checkmate():
        return "checkmate"
    if board.is_stalemate():
        return "stalemate"
    if board.is_insufficient_material():
        return "insufficient material"
    return None


def position_summary(board: chess.Board) -> str:
    try:
        cage = the_cage(board)
        bits = [
            f"connected={connected(board)}",
            f"opposition={kings_in_opposition(board)}",
            f"black_corner={black_in_corner(board)}",
        ]
        if cage is None:
            bits.append("cage=none")
        else:
            bits.append(f"cage={cage.describe()}")
            if cage.valid:
                targets = shrink_targets(cage)
                bits.append("shrink=" + ",".join(sq_name(s) for s in targets))
            if cage.one_line:
                rl, kl = lock_squares(cage)
                bits.append(f"locks rook={sq_name(rl)} king={sq_name(kl)}")
        bits.append(f"target={is_target_cage(board)}")
        return "; ".join(bits)
    except InstructionGap as gap:
        return f"summary error: {gap.rule}: {gap.message}"


def explain(fen: str) -> str:
    board = chess.Board(fen)
    lines = [fen, position_summary(board), f"valid={board.is_valid()} turn={'w' if board.turn == WHITE else 'b'}"]
    if board.turn != WHITE:
        lines.append("not White to move")
        return "\n".join(lines)
    memory = Memory()
    dec = select_white(board, memory)
    lines.append(f"memory: {memory.show()}")
    if dec.gap:
        lines.append(f"GAP {dec.gap.rule}: {dec.gap.message}")
    else:
        for cand in dec.candidates:
            lines.append(
                f"  {cand.rule}: {cand.san} ({cand.uci()}) -> {cand.continuation.show()}"
                + (f" [{cand.note}]" if cand.note else "")
                + (" [terminal authorized]" if cand.terminal_authorized else "")
            )
    for finding in dec.findings:
        lines.append(f"FINDING {finding.kind} {finding.rule}: {finding.detail}")
    return "\n".join(lines)


# --- games -----------------------------------------------------------------

def choose_first_uci(candidates: list[Candidate]) -> Candidate:
    """Presentation choice only. The method returns every candidate."""
    return sorted(candidates, key=lambda c: c.uci())[0]


def black_adversarial(board: chess.Board) -> chess.Move:
    """Capture the rook when legal. Otherwise stay away from corners and from White's king."""
    rook_sq = white_rook(board)
    moves = list(board.legal_moves)
    captures = [m for m in moves if m.to_square == rook_sq]
    if captures:
        return sorted(captures, key=lambda m: m.uci())[0]

    def score(move: chess.Move) -> tuple:
        board.push(move)
        try:
            bk = black_king(board)
            wk = white_king(board)
            corner_dist = min(chebyshev(bk, c) for c in CORNERS)
            king_dist = chebyshev(bk, wk)
            return (corner_dist, king_dist, move.uci())
        finally:
            board.pop()

    return max(moves, key=score)


def black_edge(board: chess.Board) -> chess.Move:
    """Prefer a legal capture of the rook. Otherwise step toward the nearest corner."""
    rook_sq = white_rook(board)
    moves = list(board.legal_moves)

    def score(move: chess.Move) -> tuple:
        board.push(move)
        try:
            bk = black_king(board)
            corner_dist = min(chebyshev(bk, c) for c in CORNERS)
            captured = 0 if move.to_square == rook_sq else 1
            return (captured, corner_dist, move.uci())
        finally:
            board.pop()

    return min(moves, key=score)


def black_scripted(moves: list[str]) -> Callable[[chess.Board], chess.Move]:
    planned = list(moves)

    def policy(board: chess.Board) -> chess.Move:
        if not planned:
            return black_adversarial(board)
        uci = planned.pop(0)
        move = chess.Move.from_uci(uci)
        if move not in board.legal_moves:
            raise RuntimeError(f"scripted black move {uci} is illegal in {board.fen()}")
        return move

    return policy


def phase_of_rule(rule: str) -> Optional[int]:
    token = rule.split("/")[0]
    if token.startswith("4."):
        return 4
    if token.startswith("5."):
        return 5
    if token[:1].isdigit():
        return int(token[0])
    return None


def compliance_summary(game: "GameLog", headline: str) -> str:
    kinds = sorted({item["kind"] for item in game.findings})
    if not kinds:
        return (
            headline
            + " No instruction-gap, deep-red, exit mismatch, mate-claim failure, "
            "or starred multiplicity in this line."
        )
    return (
        headline
        + " Findings in this line: "
        + ", ".join(kinds)
        + ". Full instruction compliance is not claimed for the line."
    )


def exit_satisfied(phase: int, board: chess.Board, ended: Optional[str]) -> tuple[bool, str]:
    try:
        return _exit_satisfied(phase, board, ended)
    except InstructionGap as gap:
        return False, f"exit state could not be evaluated ({gap.rule}: {gap.message})"


def _exit_satisfied(phase: int, board: chess.Board, ended: Optional[str]) -> tuple[bool, str]:
    if phase == 1:
        if ended == "checkmate":
            return True, "checkmate, which phase one's exit state lists"
        if ended:
            return False, f"phase one exit state lists connected or checkmate; actual end is {ended}"
        if connected(board):
            return True, "king and rook are connected"
        return False, "after Black's reply the king and rook are not connected, and it is not checkmate"
    if phase == 2:
        if ended == "checkmate":
            return True, "checkmate, which phase two's exit state lists"
        if ended:
            return False, f"phase two exit state lists a valid quarter cage or checkmate; actual end is {ended}"
        if has_valid_cage(board):
            return True, "there is a valid quarter cage"
        return False, "after Black's reply there is no valid quarter cage, and it is not checkmate"
    if phase == 3:
        if ended:
            return False, (
                f"phase three exit state is 'a one-line quarter cage', observed after Black's reply; "
                f"the game ended by {ended} before that reply"
            )
        if has_one_line(board):
            return True, "there is a one-line quarter cage"
        return False, "after Black's reply there is no one-line quarter cage"
    if phase == 4:
        if ended:
            return False, (
                f"phase four exit state is 'the target cage'; the game ended by {ended}"
            )
        if is_target_cage(board):
            return True, "there is the target cage"
        return False, "after Black's reply there is not the target cage"
    if phase == 5:
        if ended == "checkmate":
            return True, "checkmate"
        return False, f"phase five exit state is checkmate; actual status is {ended or 'ongoing'}"
    return False, f"no exit predicate for phase {phase}"


@dataclass
class WhiteLog:
    fen_before: str
    memory: str
    summary: str
    candidates: list[dict]
    chosen_uci: str
    chosen_san: str
    rule: str
    quotation: str
    continuation: str
    terminal_authorized: bool
    fen_after_white: str
    ended_by_white: Optional[str]
    black_reply: Optional[str] = None
    fen_after_black: Optional[str] = None
    findings: list[dict] = field(default_factory=list)


@dataclass
class GameLog:
    title: str
    why: str
    black_policy: str
    start_fen: str
    whites: list[WhiteLog] = field(default_factory=list)
    findings: list[dict] = field(default_factory=list)
    result: str = ""
    compliance: str = ""
    white_moves: int = 0


def play_game(
    title: str,
    why: str,
    start_fen: str,
    black_policy: Callable[[chess.Board], chess.Move],
    black_policy_name: str,
    max_white_moves: int = 50,
) -> GameLog:
    board = chess.Board(start_fen)
    # Instructions: halfmove clock is zero in the starting position.
    board.halfmove_clock = 0
    memory = Memory()
    game = GameLog(
        title=title,
        why=why,
        black_policy=black_policy_name,
        start_fen=board.fen(),
    )
    if not board.is_valid():
        game.result = "starting position is illegal"
        game.compliance = "not played"
        game.findings.append(
            Finding(
                kind="illegal-start",
                rule="position",
                fen=board.fen(),
                memory=memory.show(),
                quotation="with White to move in any legal position",
                detail=f"python-chess status={board.status()}",
            ).as_dict()
        )
        return game

    while game.white_moves < max_white_moves:
        if board.turn != WHITE:
            game.result = "stopped: not White to move"
            break
        ended = terminal_kind(board)
        if ended:
            game.result = f"position already {ended} before White moved"
            break
        fen_before = board.fen()
        summary = position_summary(board)
        memory_text = memory.show()
        dec = select_white(board, memory)
        step_findings = [f.as_dict() for f in dec.findings]
        for f in dec.findings:
            game.findings.append(f.as_dict())
        if dec.gap:
            gap_f = dec.gap.finding().as_dict()
            game.findings.append(gap_f)
            game.whites.append(
                WhiteLog(
                    fen_before=fen_before,
                    memory=memory_text,
                    summary=summary,
                    candidates=[],
                    chosen_uci="",
                    chosen_san="",
                    rule=dec.gap.rule,
                    quotation=dec.gap.quotation,
                    continuation="instruction-gap",
                    terminal_authorized=False,
                    fen_after_white=fen_before,
                    ended_by_white=None,
                    findings=[gap_f],
                )
            )
            game.result = f"instruction-gap at {dec.gap.rule} after {game.white_moves} White moves"
            game.compliance = compliance_summary(game, "Stopped on an instruction-gap.")
            return game
        chosen = choose_first_uci(dec.candidates)
        board.push(chosen.move)
        game.white_moves += 1
        ended_now = terminal_kind(board)
        fen_after_white = board.fen()
        log = WhiteLog(
            fen_before=fen_before,
            memory=memory_text,
            summary=summary,
            candidates=[
                {
                    "rule": c.rule,
                    "san": c.san,
                    "uci": c.uci(),
                    "note": c.note,
                    "terminal_authorized": c.terminal_authorized,
                    "continuation": c.continuation.show(),
                }
                for c in dec.candidates
            ],
            chosen_uci=chosen.uci(),
            chosen_san=chosen.san,
            rule=chosen.rule,
            quotation=chosen.quotation,
            continuation=chosen.continuation.show(),
            terminal_authorized=chosen.terminal_authorized,
            fen_after_white=fen_after_white,
            ended_by_white=ended_now,
            findings=step_findings,
        )
        # Mate claim versus the board.
        if chosen.terminal_authorized:
            if ended_now != "checkmate":
                finding = Finding(
                    kind="mate-claim-failed",
                    rule=chosen.rule,
                    fen=fen_before,
                    memory=memory_text,
                    quotation=chosen.quotation,
                    detail=(
                        f"After {chosen.san} the position is {ended_now or 'not terminal'} "
                        f"({fen_after_white}). The rule says this move is mate and gives "
                        "no other continuation. No substitute continuation is invented."
                    ),
                )
                game.findings.append(finding.as_dict())
                log.findings.append(finding.as_dict())
                game.whites.append(log)
                game.result = f"mate claim failed on {chosen.rule} {chosen.san}"
                game.compliance = compliance_summary(game, "The mating sentence does not match the position.")
                return game
        elif ended_now is not None:
            finding = Finding(
                kind="deep-red",
                rule=chosen.rule,
                fen=fen_before,
                memory=memory_text,
                quotation=chosen.quotation,
                detail=(
                    f"White plays {chosen.san} and the game ends by {ended_now} "
                    f"({fen_after_white}). The rule's continuation requires a Black reply "
                    f"and then '{chosen.continuation.show()}'. That reply cannot occur. "
                    "The move is kept. Chess outcome and instruction compliance are separate: "
                    f"chess result={ended_now}; the written continuation is not fulfilled."
                ),
            )
            game.findings.append(finding.as_dict())
            log.findings.append(finding.as_dict())
            game.whites.append(log)
            acted = phase_of_rule(chosen.rule)
            if acted is not None:
                ok, why = exit_satisfied(acted, board, ended_now)
                if not ok:
                    exit_f = Finding(
                        kind="exit-mismatch",
                        rule=chosen.rule,
                        fen=fen_after_white,
                        memory=memory_text,
                        quotation=f"Phase {acted} exit state",
                        detail=why,
                    )
                    game.findings.append(exit_f.as_dict())
                    log.findings.append(exit_f.as_dict())
            game.result = f"{ended_now} by {chosen.rule} {chosen.san} on White move {game.white_moves}"
            game.compliance = compliance_summary(
                game,
                "Chess ended, and the rule still required a Black reply.",
            )
            return game

        if chosen.terminal_authorized and ended_now == "checkmate":
            game.whites.append(log)
            game.result = f"checkmate by {chosen.rule} {chosen.san} on White move {game.white_moves}"
            game.compliance = compliance_summary(
                game,
                "The mating move matches its own 'that is mate' sentence.",
            )
            return game

        # Black replies.
        if board.turn != BLACK:
            game.whites.append(log)
            game.result = "internal turn error"
            game.compliance = "failed"
            return game
        try:
            black_move = black_policy(board)
        except Exception as exc:  # scripted-move failure is a driver error, not a method move
            game.whites.append(log)
            game.result = f"black policy error: {exc}"
            game.compliance = "driver error"
            return game
        if black_move not in board.legal_moves:
            game.whites.append(log)
            game.result = f"black policy returned illegal move {black_move.uci()}"
            game.compliance = "driver error"
            return game
        black_san = board.san(black_move)
        board.push(black_move)
        log.black_reply = f"{black_san} ({black_move.uci()})"
        log.fen_after_black = board.fen()
        ended_after_black = terminal_kind(board)
        # Leaving a phase: the continuation's phase differs from the rule just played.
        # Rule 2.3's branch is decided only after Black has replied.
        acted = phase_of_rule(chosen.rule)
        next_memory = chosen.continuation
        if next_memory.mode == "cond23":
            resolved = resolve_memory(board, next_memory)
            if acted is not None and resolved.phase != acted:
                ok, why = exit_satisfied(acted, board, ended_after_black)
                if not ok:
                    exit_f = Finding(
                        kind="exit-mismatch",
                        rule=chosen.rule,
                        fen=log.fen_after_black or fen_after_white,
                        memory=memory_text,
                        quotation="Exit state: a valid quarter cage, or checkmate.",
                        detail=(
                            "Rule 2.3 sent the position onward. "
                            + why
                            + f" Position: {log.fen_after_black}."
                        ),
                    )
                    game.findings.append(exit_f.as_dict())
                    log.findings.append(exit_f.as_dict())
        elif (
            acted is not None
            and next_memory.phase is not None
            and next_memory.phase != acted
        ):
            ok, why = exit_satisfied(acted, board, ended_after_black)
            if not ok:
                quote = {
                    1: "Exit state: our king and rook connected, or checkmate.",
                    2: "Exit state: a valid quarter cage, or checkmate.",
                    3: "Exit state: a one-line quarter cage.",
                    4: "Exit state: the target cage.",
                    5: "Exit state: checkmate.",
                }.get(acted, f"Phase {acted} exit state")
                exit_f = Finding(
                    kind="exit-mismatch",
                    rule=chosen.rule,
                    fen=log.fen_after_black or fen_after_white,
                    memory=memory_text,
                    quotation=quote,
                    detail=(
                        f"After {chosen.san} and Black's {black_san}, phase {acted} is left "
                        f"toward phase {next_memory.phase}. {why} "
                        f"Position: {log.fen_after_black}. The written continuation is kept."
                    ),
                )
                game.findings.append(exit_f.as_dict())
                log.findings.append(exit_f.as_dict())
        game.whites.append(log)
        if ended_after_black:
            game.result = f"after Black's reply the game is {ended_after_black}"
            game.compliance = compliance_summary(game, "Black's reply ended the game.")
            return game
        # Rook captured: no longer KRK. Next select will gap, but record it here too.
        memory = chosen.continuation
        if game.white_moves >= max_white_moves:
            break

    if not game.result:
        game.result = (
            f"stopped after {game.white_moves} White moves without mate "
            f"(limit {max_white_moves})"
        )
        game.compliance = compliance_summary(game, "Stopped at the White-move limit.")
    return game


def make_fen(wk: str, rook: str, bk: str) -> str:
    board = chess.Board(None)
    board.set_piece_at(chess.parse_square(wk), chess.Piece(chess.KING, WHITE))
    board.set_piece_at(chess.parse_square(rook), chess.Piece(chess.ROOK, WHITE))
    board.set_piece_at(chess.parse_square(bk), chess.Piece(chess.KING, BLACK))
    board.turn = WHITE
    board.halfmove_clock = 0
    board.fullmove_number = 1
    return board.fen()


def game_to_dict(game: GameLog) -> dict:
    return {
        "title": game.title,
        "why": game.why,
        "black_policy": game.black_policy,
        "start_fen": game.start_fen,
        "result": game.result,
        "compliance": game.compliance,
        "white_moves": game.white_moves,
        "findings": game.findings,
        "moves": [
            {
                "fen_before": w.fen_before,
                "memory": w.memory,
                "summary": w.summary,
                "candidates": w.candidates,
                "chosen_uci": w.chosen_uci,
                "chosen_san": w.chosen_san,
                "rule": w.rule,
                "quotation": w.quotation,
                "continuation": w.continuation,
                "terminal_authorized": w.terminal_authorized,
                "fen_after_white": w.fen_after_white,
                "ended_by_white": w.ended_by_white,
                "black_reply": w.black_reply,
                "fen_after_black": w.fen_after_black,
                "findings": w.findings,
            }
            for w in game.whites
        ],
    }


# --- local checks ----------------------------------------------------------

def test_definitions() -> list[str]:
    errors: list[str] = []

    def check(cond: bool, msg: str) -> None:
        if not cond:
            errors.append(msg)

    # King distance.
    check(chebyshev(chess.A1, chess.B3) == 2, "distance a1 b3")
    check(chebyshev(chess.A1, chess.C2) == 2, "distance a1 c2")
    check(chebyshev(chess.D4, chess.D4) == 0, "distance same")

    # Invalid cage stalemate note, all four corners and every guarding king square.
    # Black to move, king in the corner, rook diagonally adjacent, White king guarding the rook.
    corner_specs = [
        (chess.A1, chess.B2),
        (chess.H1, chess.G2),
        (chess.A8, chess.B7),
        (chess.H8, chess.G7),
    ]
    for corner, rook in corner_specs:
        for df in (-1, 0, 1):
            for dr in (-1, 0, 1):
                if df == 0 and dr == 0:
                    continue
                ksq = square_at(chess.square_file(rook) + df, chess.square_rank(rook) + dr)
                if ksq is None or ksq == corner:
                    continue
                board = chess.Board(None)
                board.set_piece_at(ksq, chess.Piece(chess.KING, WHITE))
                board.set_piece_at(rook, chess.Piece(chess.ROOK, WHITE))
                board.set_piece_at(corner, chess.Piece(chess.KING, BLACK))
                board.turn = BLACK
                # King must be outside the 2x2 block.
                cages = quarter_cages(board)
                if not cages:
                    continue
                if not (len(cages) == 1 and not cages[0].valid):
                    continue
                if not board.is_stalemate():
                    errors.append(
                        f"note failed: not stalemate king={sq_name(ksq)} rook={sq_name(rook)} "
                        f"black={sq_name(corner)} fen={board.fen()}"
                    )

    # Target-cage confinement note.
    targets = [
        ("a1", "c2", "b3", ("a1", "b1")),
        ("h1", "f2", "g3", ("h1", "g1")),
        ("a8", "c7", "b6", ("a8", "b8")),
        ("h8", "f7", "g6", ("h8", "g8")),
        # One-file target cages. Corner a1: rook b3, king c2; black on a1 or a2.
        ("a1", "b3", "c2", ("a1", "a2")),
        ("h1", "g3", "f2", ("h1", "h2")),
        ("a8", "b6", "c7", ("a8", "a7")),
        ("h8", "g6", "f7", ("h8", "h7")),
    ]
    for corner, rook, king, blacks in targets:
        for bk in blacks:
            fen = make_fen(king, rook, bk)
            board = chess.Board(fen)
            check(board.is_valid(), f"target fen invalid {fen}")
            check(is_target_cage(board), f"not target {fen} {position_summary(board)}")
            # Black to move: only the other cage square, or no illegal extras.
            board.turn = BLACK
            legal_dests = sorted(sq_name(m.to_square) for m in board.legal_moves)
            other = [s for s in blacks if s != bk]
            if legal_dests != other:
                errors.append(
                    f"confinement note: black {bk} in target can go to {legal_dests}, "
                    f"expected {other}"
                )

    # Lock squares on a wide one-rank cage.
    fen = make_fen("e4", "h2", "a1")
    board = chess.Board(fen)
    # King e4 is outside ranks 1-2. Rook h2, black a1. Cage corner a1, 8x2.
    cage = the_cage(board)
    check(cage is not None and cage.one_rank and cage.corner == chess.A1, f"wide cage {position_summary(board)}")
    if cage:
        rl, kl = lock_squares(cage)
        check(rl == chess.C2 and kl == chess.B3, f"locks {sq_name(rl)} {sq_name(kl)}")

    # Diagonal connection is connected. Black on a8 still sits in the a8 block.
    fen = make_fen("e4", "f5", "a8")
    board = chess.Board(fen)
    check(connected(board), "diagonal should be connected")
    cage = the_cage(board)
    check(
        cage is not None and cage.corner == chess.A8 and cage.valid,
        f"a8 cage expected, got {None if cage is None else cage.describe()}",
    )

    # Opposition definition is orthogonal only.
    fen = make_fen("c3", "h8", "a1")
    board = chess.Board(fen)
    # a1 and c3 differ by two files and two ranks. That is not this text's opposition.
    check(not kings_in_opposition(board), "diagonal is not opposition")
    fen = make_fen("a3", "h8", "a1")
    board = chess.Board(fen)
    check(kings_in_opposition(board) and black_in_corner(board), "a1/a3 opposition")

    return errors


def sweep_corner_note(limit_report: int = 12) -> dict:
    """Local check of the note that each three-move waiting reply is unique.

    Not a search of full games. Rook squares are those for which the task's
    first step is the three-move manoeuvre.
    """
    checked = 0
    violations = []
    immediate_mates = 0
    immediate_not_mate = []
    gaps = []
    for corner in CORNERS:
        cf = chess.square_file(corner)
        cr = chess.square_rank(corner)
        # Opposition squares: two steps along the edge file, and two steps along the edge rank.
        file_opp = square_at(cf, cr + (2 if cr == 0 else -2))
        rank_opp = square_at(cf + (2 if cf == 0 else -2), cr)
        assert file_opp is not None and rank_opp is not None
        for king_sq, branch in ((file_opp, "A"), (rank_opp, "B")):
            for rook in chess.SQUARES:
                if rook in (corner, king_sq):
                    continue
                board = chess.Board(None)
                board.set_piece_at(king_sq, chess.Piece(chess.KING, WHITE))
                board.set_piece_at(rook, chess.Piece(chess.ROOK, WHITE))
                board.set_piece_at(corner, chess.Piece(chess.KING, BLACK))
                board.turn = WHITE
                if not board.is_valid():
                    continue
                memory = Memory(phase=1, invoker="1.1")
                try:
                    dec = corner_task_start(board, memory)
                except InstructionGap as gap:
                    gaps.append({"fen": board.fen(), "message": gap.message, "branch": branch})
                    continue
                if dec.gap:
                    gaps.append({"fen": board.fen(), "message": dec.gap.message, "branch": branch})
                    continue
                checked += 1
                if len(dec.candidates) != 1:
                    violations.append(
                        {
                            "fen": board.fen(),
                            "issue": f"step 1 supplies {len(dec.candidates)} moves",
                            "branch": branch,
                        }
                    )
                    continue
                cand = dec.candidates[0]
                if cand.terminal_authorized:
                    board.push(cand.move)
                    if board.is_checkmate():
                        immediate_mates += 1
                    else:
                        immediate_not_mate.append(board.fen())
                    continue
                # Three-move: count Black replies, play each, count replies after step 2.
                board.push(cand.move)
                replies1 = list(board.legal_moves)
                if len(replies1) != 1:
                    violations.append(
                        {
                            "fen": board.fen(),
                            "issue": f"after step 1 Black has {len(replies1)} legal replies",
                            "branch": branch,
                            "white": cand.uci(),
                        }
                    )
                for reply in replies1[:1]:
                    board.push(reply)
                    try:
                        dec2 = select_white(board, cand.continuation)
                    except InstructionGap as gap:
                        gaps.append({"fen": board.fen(), "message": str(gap)})
                        board.pop()
                        continue
                    if dec2.gap or len(dec2.candidates) != 1:
                        gaps.append(
                            {
                                "fen": board.fen(),
                                "message": dec2.gap.message if dec2.gap else "step 2 not unique",
                            }
                        )
                        board.pop()
                        continue
                    board.push(dec2.candidates[0].move)
                    replies2 = list(board.legal_moves)
                    if len(replies2) != 1:
                        violations.append(
                            {
                                "fen": board.fen(),
                                "issue": f"after step 2 Black has {len(replies2)} legal replies",
                                "branch": branch,
                            }
                        )
                    board.pop()
                    board.pop()
                board.pop()
    return {
        "checked": checked,
        "immediate_mates": immediate_mates,
        "immediate_not_mate": immediate_not_mate[:limit_report],
        "violations": violations[:limit_report],
        "violation_count": len(violations),
        "gaps": gaps[:limit_report],
        "gap_count": len(gaps),
    }


def search_shrink_ties() -> list[dict]:
    """Local geometry check: do 3.1 / 4.R1 ever have two smallest cages?

    Loops over piece squares. This is not a game search and is not a claim
    about all legal starts. It only asks whether the starred 'smallest' wording
    can describe two moves.
    """
    hits = []
    for rook in chess.SQUARES:
        for king in chess.SQUARES:
            if king == rook:
                continue
            # 3.1 moves the rook onto a king-neighbour, so the king must stand
            # within one square of the rook's rank or the rook's file.
            if (
                abs(chess.square_rank(king) - chess.square_rank(rook)) > 1
                and abs(chess.square_file(king) - chess.square_file(rook)) > 1
            ):
                continue
            for bk in chess.SQUARES:
                if bk in (rook, king):
                    continue
                board = chess.Board(None)
                board.set_piece_at(king, chess.Piece(chess.KING, WHITE))
                board.set_piece_at(rook, chess.Piece(chess.ROOK, WHITE))
                board.set_piece_at(bk, chess.Piece(chess.KING, BLACK))
                board.turn = WHITE
                if not board.is_valid():
                    continue
                try:
                    cage = the_cage(board)
                except InstructionGap:
                    continue
                if cage is None or not cage.valid or cage.one_line:
                    continue
                try:
                    dec = rule_3_1(board, Memory(phase=3))
                except InstructionGap:
                    continue
                if dec is None or dec.gap:
                    continue
                if len(dec.candidates) > 1:
                    hits.append(
                        {
                            "fen": board.fen(),
                            "moves": [c.uci() for c in dec.candidates],
                            "summary": position_summary(board),
                        }
                    )
                    if len(hits) >= 8:
                        return hits
    return hits


def run_self_test() -> dict:
    errors = test_definitions()
    corner = sweep_corner_note()
    # Shrink-tie search can be a few million inner iterations but each is tiny.
    # Keep it; it finishes quickly because king must be within distance 2 of the rook.
    ties = search_shrink_ties()
    return {"definition_errors": errors, "corner_note": corner, "shrink_ties": ties}


def demo_games() -> list[GameLog]:
    games = []

    # 1. Corner, file opposition, rook far: immediate mate or three-move task.
    games.append(
        play_game(
            title="Corner file opposition, rook not adjacent to the edge",
            why=(
                "Phase one, rule 1.1, Black's king already in the corner and the kings "
                "in opposition. The rook starts off the kings' file so the task's "
                "immediate rank mate is the instruction. Checks a one-move mate and "
                "the stalemate-prevention entry."
            ),
            start_fen=make_fen("a3", "d5", "a1"),
            black_policy=black_adversarial,
            black_policy_name="adversarial (no reply expected if the move is mate)",
        )
    )

    # 2. Corner, rook on the adjacent file: three-move manoeuvre, edge of the board.
    games.append(
        play_game(
            title="Corner rank opposition, rook on the adjacent rank",
            why=(
                "Already connected, with an invalid 2x2 quarter cage, so phase one is "
                "skipped and phase two's rule 2.1 starts the corner mating task, branch B. "
                "The rook sits on the rank next to the kings, which is the case the "
                "prepare-and-wait steps exist for. The note claims Black has one legal "
                "reply after each of the first two White moves."
            ),
            start_fen=make_fen("c1", "b2", "a1"),
            black_policy=black_adversarial,
            black_policy_name="adversarial; the task says Black has one legal reply after each of the first two White moves",
        )
    )

    # 3. Rook far from the king: rule 1.4 has several legal destinations.
    games.append(
        play_game(
            title="Rook two files and two ranks from the king",
            why=(
                "The rook on a1 shares neither a rank nor a file with any square next "
                "to the king on e4, so rules 1.2 and 1.3 do not apply. Rule 1.4 then "
                "offers several rook moves. Black is already in a corner. The line "
                "continues through a 3.4 choice, the file track, and a direct 5.F1 mate."
            ),
            start_fen=make_fen("e4", "a1", "h8"),
            black_policy=black_adversarial,
            black_policy_name="adversarial: capture the rook if legal (smaller UCI if several), else maximise distance to the nearest corner, then distance from White's king, then the greater UCI string",
        )
    )

    # 4. Wide one-line cage, connected near the rook, Black on the far edge.
    #    Exercises phase four's walk and shrink, and a long edge defence.
    games.append(
        play_game(
            title="Wide one-rank cage on the h-file edge",
            why=(
                "Already connected, with a valid one-rank quarter cage that is not the "
                "target cage, so phases one through three are skipped and phase four "
                "starts at once. Black is on the edge, away from the cage corner. "
                "Black's policy walks toward corners when it can, which keeps the king "
                "on the edge and presses the shrinking rules."
            ),
            start_fen=make_fen("h3", "h2", "b1"),
            black_policy=black_edge,
            black_policy_name="edge: a legal capture of the rook is preferred; otherwise minimise distance to the nearest corner, then the smaller UCI string",
        )
    )

    # 5. Unconnected rook, both kings toward the centre: phase one prepare/connect,
    #    then later phases. Adversarial Black, the long-defence attempt.
    games.append(
        play_game(
            title="Unconnected central kings, long defence",
            why=(
                "Ordinary scattered KRK: not connected, no cage. Phase one must "
                "prepare or connect, then later phases have to build and shrink. "
                "Black keeps the king central and takes the rook if the method leaves it."
            ),
            start_fen=make_fen("e4", "a4", "e7"),
            black_policy=black_adversarial,
            black_policy_name="adversarial: capture the rook if legal (smaller UCI if several), else maximise distance to the nearest corner, then distance from White's king, then the greater UCI string",
            max_white_moves=50,
        )
    )
    return games


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="KRK quarter-board method")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--games", action="store_true")
    parser.add_argument("--explain", metavar="FEN")
    parser.add_argument("--games-json", metavar="PATH")
    args = parser.parse_args(argv)
    if args.explain:
        print(explain(args.explain))
        return 0
    if args.self_test:
        report = run_self_test()
        print(json.dumps(report, indent=2))
        return 0 if not report["definition_errors"] else 1
    if args.games or args.games_json:
        games = demo_games()
        payload = [game_to_dict(g) for g in games]
        text = json.dumps(payload, indent=2)
        if args.games_json:
            with open(args.games_json, "w", encoding="utf-8") as handle:
                handle.write(text)
            print(f"wrote {args.games_json}")
        else:
            print(text)
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
