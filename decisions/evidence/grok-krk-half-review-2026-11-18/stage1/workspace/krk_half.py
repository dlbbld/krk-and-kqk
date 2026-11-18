#!/usr/bin/env python3
"""KRK half-board method, implemented from instructions.md only.

Run:
  python3 krk_half.py selftest
  python3 krk_half.py decide --fen "<FEN>" [--mode start|resume:1.1|enter:2|from:2.R1|from:2.F1]
  python3 krk_half.py play --fen "<FEN>" --black central --white alpha
  python3 krk_half.py games

Chess legality and terminal detection come from python-chess.
The library does not choose method moves. No engine and no tablebase.

Literal choices that are easy to miss:
- A rule marked (*) is not a filter. Every move the wording allows is returned.
- If a rule's condition holds but the wording supplies no legal move, or a
  required lookup is undefined, the result is an instruction gap. Later rules
  are not tried.
- "Our king guards" means the white king attacks the square. The rook does not
  count. Guard does not cancel an attack except where a rule says "or that our
  king guards" (rule 1.1 only).
- No extra filter drops stalemate, hanging-rook, or non-mating moves.
"""

from __future__ import annotations

import argparse
import random
import sys
from dataclasses import dataclass, field
from typing import Optional

import chess

RANK = "rank"
FILE = "file"

CORNERS = (chess.A1, chess.A8, chess.H1, chess.H8)
EDGE_LINES = {
    "rank 1": [chess.square(f, 0) for f in range(8)],
    "rank 8": [chess.square(f, 7) for f in range(8)],
    "a-file": [chess.square(0, r) for r in range(8)],
    "h-file": [chess.square(7, r) for r in range(8)],
}


class Skip:
    """The rule's condition does not hold."""


SKIP = Skip()


@dataclass(frozen=True)
class Memory:
    """Facts the instructions tell White to remember between moves."""

    mode: str = "start"
    phase: Optional[int] = None
    direction: Optional[str] = None

    def label(self) -> str:
        parts = [f"mode={self.mode}"]
        if self.phase is not None:
            parts.append(f"phase={self.phase}")
        if self.direction is not None:
            parts.append(f"direction={self.direction}")
        return ", ".join(parts)


@dataclass
class Candidate:
    move: chess.Move
    san: str
    rule: str
    memory_after: Memory
    needs_reply: bool
    authorizes_end: bool
    claims_mate: bool
    claims_check: bool
    continuation_quote: str
    starred: bool = False
    note: str = ""


@dataclass
class Gap:
    rule: str
    detail: str
    fen: str
    memory: str
    quotation: str
    starred: bool = False


@dataclass
class Finding:
    kind: str
    rule: str
    fen: str
    memory: str
    quotation: str
    detail: str
    line: str = ""


@dataclass
class Decision:
    candidates: list[Candidate] = field(default_factory=list)
    gap: Optional[Gap] = None
    optional_gaps: list[Gap] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def rule_id(axis: str, number: str) -> str:
    letter = "R" if axis == RANK else "F"
    return f"2.{letter}{number}"


def king_attacks(src: int, dst: int) -> bool:
    return chess.square_distance(src, dst) == 1


def in_opposition(wk: int, bk: int) -> bool:
    """Kings share a rank or file with one square between them."""
    same_file = chess.square_file(wk) == chess.square_file(bk)
    same_rank = chess.square_rank(wk) == chess.square_rank(bk)
    if same_file and not same_rank:
        return abs(chess.square_rank(wk) - chess.square_rank(bk)) == 2
    if same_rank and not same_file:
        return abs(chess.square_file(wk) - chess.square_file(bk)) == 2
    return False


def axis_coord(sq: int, axis: str) -> int:
    if axis == RANK:
        return chess.square_rank(sq)
    return chess.square_file(sq)


def cage_depth(wk: int, bk: int, rook: int, axis: str) -> Optional[int]:
    """Depth of the rank cage (axis rank) or file cage (axis file).

    The cage is the lines on Black's side of the rook's line, including the
    rook's line, through the board edge. None if the kings are not on opposite
    sides of that line.
    """
    pivot = axis_coord(rook, axis)
    kw = axis_coord(wk, axis)
    kb = axis_coord(bk, axis)
    if (kw - pivot) * (kb - pivot) >= 0:
        return None
    if kb > pivot:
        return 8 - pivot
    return pivot + 1


def has_rank_cage(wk: int, bk: int, rook: int) -> bool:
    return cage_depth(wk, bk, rook, RANK) is not None


def has_file_cage(wk: int, bk: int, rook: int) -> bool:
    return cage_depth(wk, bk, rook, FILE) is not None


def has_half_cage(wk: int, bk: int, rook: int) -> bool:
    return has_rank_cage(wk, bk, rook) or has_file_cage(wk, bk, rook)


def pieces(board: chess.Board) -> Optional[tuple[int, int, int]]:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1:
        return None
    # KRK: nothing else on the board.
    others = [
        sq
        for sq, piece in board.piece_map().items()
        if sq not in (wk, bk, rooks[0])
    ]
    if others:
        return None
    if board.pieces(chess.ROOK, chess.BLACK) or board.pieces(chess.QUEEN, chess.WHITE):
        return None
    return wk, bk, rooks[0]


def make_krk(wk: int, bk: int, rook: int) -> chess.Board:
    board = chess.Board.empty()
    board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    board.set_piece_at(rook, chess.Piece(chess.ROOK, chess.WHITE))
    board.turn = chess.WHITE
    return board


def legal_between(board: chess.Board, src: int, dst: int) -> Optional[chess.Move]:
    for move in board.legal_moves:
        if move.from_square == src and move.to_square == dst and move.promotion is None:
            return move
    return None


def step_toward(src: int, dst: int) -> Optional[int]:
    """One king step toward dst: orthogonal if a line is shared, else diagonal."""
    if src == dst:
        return None
    sf, sr = chess.square_file(src), chess.square_rank(src)
    df, dr = chess.square_file(dst), chess.square_rank(dst)
    nf = sf if df == sf else sf + (1 if df > sf else -1)
    nr = sr if dr == sr else sr + (1 if dr > sr else -1)
    return chess.square(nf, nr)


def farthest_edge(index: int) -> Optional[int]:
    """Edge 0 or 7 farther from index. None if the distances are equal."""
    dist0 = index
    dist7 = 7 - index
    if dist0 > dist7:
        return 0
    if dist7 > dist0:
        return 7
    return None


def inward_from_edge(edge: int) -> Optional[int]:
    if edge == 0:
        return 1
    if edge == 7:
        return 6
    return None


def square_on(axis: str, axis_value: int, cross_value: int) -> int:
    """Build a square. For axis rank, axis_value is the rank and cross is the file."""
    if axis == RANK:
        return chess.square(cross_value, axis_value)
    return chess.square(axis_value, cross_value)


def approach_square(rook: int, bk: int, axis: str) -> tuple[Optional[int], Optional[str]]:
    """King approach square for rank play (axis rank) or file play (axis file).

    Returns (square, None) or (None, reason).
    """
    pivot = axis_coord(rook, axis)
    black_along = axis_coord(bk, axis)
    black_cross = axis_coord(bk, FILE if axis == RANK else RANK)
    if abs(black_along - pivot) != 1:
        return None, "not-adjacent"
    opposite = pivot - (black_along - pivot)
    if not 0 <= opposite <= 7:
        return None, "opposite-off-board"
    # Low half (files a-d / ranks 1-4) shifts toward h / rank 8.
    if black_cross <= 3:
        cross = black_cross + 1
    else:
        cross = black_cross - 1
    if not 0 <= cross <= 7:
        return None, "shift-off-board"
    square = square_on(axis, opposite, cross)
    return square, None


def waiting_square(rook: int, bk: int, axis: str) -> tuple[Optional[int], Optional[str]]:
    """Edge line farthest from Black on the cross axis, or one square inward."""
    black_cross = axis_coord(bk, FILE if axis == RANK else RANK)
    edge = farthest_edge(black_cross)
    if edge is None:
        return None, "the two edges are equally far from Black; farthest edge is undefined"
    rook_cross = axis_coord(rook, FILE if axis == RANK else RANK)
    keep = axis_coord(rook, axis)
    if rook_cross == edge:
        dest_cross = inward_from_edge(edge)
        if dest_cross is None:
            return None, "inward step is undefined off the edge"
    else:
        dest_cross = edge
    return square_on(axis, keep, dest_cross), None


def check_square(rook: int, bk: int, axis: str) -> int:
    """Rook destination that rides onto Black's rank (rank play) or file (file play)."""
    if axis == RANK:
        return chess.square(chess.square_file(rook), chess.square_rank(bk))
    return chess.square(chess.square_file(bk), chess.square_rank(rook))


def one_toward_black(rook: int, bk: int, axis: str) -> Optional[int]:
    pivot = axis_coord(rook, axis)
    black_along = axis_coord(bk, axis)
    if pivot == black_along:
        return None
    step = 1 if black_along > pivot else -1
    nxt = pivot + step
    if not 0 <= nxt <= 7:
        return None
    cross = axis_coord(rook, FILE if axis == RANK else RANK)
    return square_on(axis, nxt, cross)


def would_tighten(wk: int, bk: int, rook: int, dest: int, axis: str) -> bool:
    if dest == wk:
        return False
    current = cage_depth(wk, bk, rook, axis)
    if current is None:
        return False
    new = cage_depth(wk, bk, dest, axis)
    return new is not None and new < current


def mate_trap(wk: int, bk: int, rook: int, axis: str) -> bool:
    depth = cage_depth(wk, bk, rook, axis)
    if depth is None or depth <= 2:
        return False
    if abs(axis_coord(bk, axis) - axis_coord(wk, axis)) != 2:
        return False
    mid = (axis_coord(bk, axis) + axis_coord(wk, axis)) // 2
    if axis_coord(rook, axis) != mid:
        return False
    white_cross = axis_coord(wk, FILE if axis == RANK else RANK)
    black_cross = axis_coord(bk, FILE if axis == RANK else RANK)
    if white_cross == 2 and black_cross in (0, 1):
        return True
    if white_cross == 5 and black_cross in (6, 7):
        return True
    return False


def on_edge_for_mate(dest: int, axis: str) -> bool:
    return axis_coord(dest, axis) in (0, 7)


def king_free_line_names(wk: int, bk: int) -> list[str]:
    names = []
    for name, squares in EDGE_LINES.items():
        if wk not in squares and bk not in squares:
            names.append(name)
    return names


def square_on_king_free_line(sq: int, wk: int, bk: int) -> bool:
    for name in king_free_line_names(wk, bk):
        if sq in EDGE_LINES[name]:
            return True
    return False


def phase0_entry(wk: int, bk: int, rook: int) -> bool:
    if bk not in CORNERS:
        return False
    if not in_opposition(wk, bk):
        return False
    if chess.square_file(wk) == chess.square_file(bk):
        return abs(chess.square_file(rook) - chess.square_file(wk)) == 1
    if chess.square_rank(wk) == chess.square_rank(bk):
        return abs(chess.square_rank(rook) - chess.square_rank(wk)) == 1
    return False


# Continuation quotations used when a move requires a Black reply.
Q_AFTER_BLACK = {
    "0.1 step 1": "After Black's reply, move the rook one square along its file farther from Black's king's rank.",
    "0.1 step 2": "After Black's reply, move the rook along its file onto Black's king's rank: mate.",
    "0.2 step 1": "After Black's reply, move the rook one square along its rank farther from Black's king's file.",
    "0.2 step 2": "After Black's reply, move the rook along its rank onto Black's king's file: mate.",
    "1.1": "Then after any Black move, proceed to phase two.",
    "1.2": "Then after any Black move, continue with 1.1.",
    "1.3": "Then after any Black move, continue with 1.1.",
    "1.4": "Then after any Black move, continue with 1.1.",
    "2.R1": "Then after any Black move, continue with 2.R1.",
    "2.R2": "Then after any Black move, continue with 2.R1.",
    "2.R3": "Then after any Black move, continue with 2.R1.",
    "2.R4-other": "If the check is on another rank, then after any Black move, continue with 2.R1.",
    "2.R4-edge": "A check on rank 1 or rank 8 is mate.",
    "2.R5": "Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise continue with this two-move manoeuvre:",
    "2.R5 step 1": "After Black's reply, move the rook along its rank onto Black's king's file: mate.",
    "2.R5 step 2": "move the rook along its rank onto Black's king's file: mate.",
    "2.R6": "Then after any Black move, continue with 2.R1.",
    "2.R7": "Then after any Black move, continue with 2.R1.",
    "2.F1": "Then after any Black move, continue with 2.F1.",
    "2.F2": "Then after any Black move, continue with 2.F1.",
    "2.F3": "Then after any Black move, continue with 2.F1.",
    "2.F4-other": "If the check is on another file, then after any Black move, continue with 2.F1.",
    "2.F4-edge": "A check on the a-file or h-file is mate.",
    "2.F5": "Then after Black's reply, if we still have a file cage, continue with 2.F1. Otherwise continue with this two-move manoeuvre:",
    "2.F5 step 1": "After Black's reply, move the rook along its file onto Black's king's rank: mate.",
    "2.F5 step 2": "move the rook along its file onto Black's king's rank: mate.",
    "2.F6": "Then after any Black move, continue with 2.F1.",
    "2.F7": "Then after any Black move, continue with 2.F1.",
}


def _candidate(
    board: chess.Board,
    move: chess.Move,
    rule: str,
    memory_after: Memory,
    *,
    needs_reply: bool,
    authorizes_end: bool,
    claims_mate: bool,
    claims_check: bool,
    quote_key: str,
    starred: bool,
    note: str = "",
) -> Candidate:
    return Candidate(
        move=move,
        san=board.san(move),
        rule=rule,
        memory_after=memory_after,
        needs_reply=needs_reply,
        authorizes_end=authorizes_end,
        claims_mate=claims_mate,
        claims_check=claims_check,
        continuation_quote=Q_AFTER_BLACK.get(quote_key, ""),
        starred=starred,
        note=note,
    )


def _gap(rule: str, detail: str, board: chess.Board, memory: Memory, quotation: str, starred: bool = False) -> Gap:
    return Gap(
        rule=rule,
        detail=detail,
        fen=board.fen(),
        memory=memory.label(),
        quotation=quotation,
        starred=starred,
    )


def _require_move(
    board: chess.Board,
    memory: Memory,
    src: int,
    dest: int,
    rule: str,
    quotation: str,
    starred: bool,
) -> chess.Move | Gap:
    if dest == src:
        return _gap(
            rule,
            f"the instructed destination {chess.square_name(dest)} is the piece's current square; the wording supplies no move",
            board,
            memory,
            quotation,
            starred,
        )
    move = legal_between(board, src, dest)
    if move is None:
        occupied = board.piece_at(dest)
        occ = f", occupied by {occupied.symbol()}" if occupied else ""
        return _gap(
            rule,
            f"the instructed move {chess.square_name(src)}-{chess.square_name(dest)} is not legal{occ}",
            board,
            memory,
            quotation,
            starred,
        )
    return move


def phase0_step_destination(wk: int, bk: int, rook: int, rule: str, step: int) -> tuple[Optional[int], Optional[str]]:
    """Geometric destination for a phase-zero manoeuvre step, before legality."""
    if rule == "0.1":
        if step == 1:
            kings_file = chess.square_file(wk)
            rook_file = chess.square_file(rook)
            if rook_file == kings_file:
                return None, "the rook is on the kings' file, so one square further from that file is undefined"
            dest_file = rook_file + (1 if rook_file > kings_file else -1)
            if not 0 <= dest_file <= 7:
                return None, "one square further from the kings' file leaves the board, and step 1 gives no alternative"
            return chess.square(dest_file, chess.square_rank(rook)), None
        if step == 2:
            rook_rank = chess.square_rank(rook)
            black_rank = chess.square_rank(bk)
            if rook_rank == black_rank:
                return None, "the rook and Black's king share a rank, so farther from Black's king's rank is undefined"
            dest_rank = rook_rank + (-1 if black_rank > rook_rank else 1)
            if not 0 <= dest_rank <= 7:
                dest_rank = rook_rank + (1 if dest_rank < 0 else -1)
            if not 0 <= dest_rank <= 7:
                return None, "both one-square steps along the file leave the board"
            return chess.square(chess.square_file(rook), dest_rank), None
        if step == 3:
            return chess.square(chess.square_file(rook), chess.square_rank(bk)), None
    if rule == "0.2":
        if step == 1:
            kings_rank = chess.square_rank(wk)
            rook_rank = chess.square_rank(rook)
            if rook_rank == kings_rank:
                return None, "the rook is on the kings' rank, so one square further from that rank is undefined"
            dest_rank = rook_rank + (1 if rook_rank > kings_rank else -1)
            if not 0 <= dest_rank <= 7:
                return None, "one square further from the kings' rank leaves the board, and step 1 gives no alternative"
            return chess.square(chess.square_file(rook), dest_rank), None
        if step == 2:
            rook_file = chess.square_file(rook)
            black_file = chess.square_file(bk)
            if rook_file == black_file:
                return None, "the rook and Black's king share a file, so farther from Black's king's file is undefined"
            dest_file = rook_file + (-1 if black_file > rook_file else 1)
            if not 0 <= dest_file <= 7:
                dest_file = rook_file + (1 if dest_file < 0 else -1)
            if not 0 <= dest_file <= 7:
                return None, "both one-square steps along the rank leave the board"
            return chess.square(dest_file, chess.square_rank(rook)), None
        if step == 3:
            return chess.square(chess.square_file(bk), chess.square_rank(rook)), None
    return None, f"unknown phase-zero step {rule} {step}"


def do_phase0_step(board: chess.Board, memory: Memory, wk: int, bk: int, rook: int, rule: str, step: int) -> Decision:
    quote = {
        ("0.1", 1): "Move the rook along its rank one square further from the kings' file.",
        ("0.1", 2): "move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead.",
        ("0.1", 3): "move the rook along its file onto Black's king's rank: mate.",
        ("0.2", 1): "Move the rook along its file one square further from the kings' rank.",
        ("0.2", 2): "move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead.",
        ("0.2", 3): "move the rook along its rank onto Black's king's file: mate.",
    }[(rule, step)]
    label = f"{rule} step {step}"
    dest, reason = phase0_step_destination(wk, bk, rook, rule, step)
    if dest is None:
        return Decision(gap=_gap(label, reason or "no destination", board, memory, quote, True))
    found = _require_move(board, memory, rook, dest, label, quote, True)
    if isinstance(found, Gap):
        return Decision(gap=found)
    if step < 3:
        after = Memory(mode=f"p0:{rule}:{step + 1}", phase=0, direction=None)
        cand = _candidate(
            board,
            found,
            label,
            after,
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key=label,
            starred=True,
        )
    else:
        after = Memory(mode=f"claimed-end:{rule}", phase=0, direction=None)
        cand = _candidate(
            board,
            found,
            label,
            after,
            needs_reply=False,
            authorizes_end=True,
            claims_mate=True,
            claims_check=True,
            quote_key=label,
            starred=True,
        )
    return Decision(candidates=[cand])


def start_phase0(board: chess.Board, memory: Memory, wk: int, bk: int, rook: int) -> Decision:
    if chess.square_file(wk) == chess.square_file(bk):
        return do_phase0_step(board, memory, wk, bk, rook, "0.1", 1)
    if chess.square_rank(wk) == chess.square_rank(bk):
        return do_phase0_step(board, memory, wk, bk, rook, "0.2", 1)
    return Decision(
        gap=_gap(
            "phase zero",
            "phase-zero entry holds but the kings share neither a rank nor a file",
            board,
            memory,
            "If the kings share a file, perform this three-move manoeuvre",
            False,
        )
    )


def moves_making_cages(board: chess.Board, wk: int, bk: int, rook: int) -> list[tuple[chess.Move, Optional[int], Optional[int]]]:
    found = []
    for move in board.legal_moves:
        if move.from_square != rook or move.promotion is not None:
            continue
        dest = move.to_square
        attacked = king_attacks(bk, dest)
        guarded = king_attacks(wk, dest)
        if attacked and not guarded:
            continue
        rank_d = cage_depth(wk, bk, dest, RANK)
        file_d = cage_depth(wk, bk, dest, FILE)
        if rank_d is None and file_d is None:
            continue
        found.append((move, rank_d, file_d))
    return found


def rule_1_1(board: chess.Board, memory: Memory, wk: int, bk: int, rook: int):
    made = moves_making_cages(board, wk, bk, rook)
    if not made:
        return SKIP
    rank_moves = [(move, rd) for move, rd, _fd in made if rd is not None]
    file_moves = [(move, fd) for move, _rd, fd in made if fd is not None]
    chosen: list[tuple[chess.Move, str]] = []
    if rank_moves:
        best = min(rd for _m, rd in rank_moves)
        for move, rd in rank_moves:
            if rd == best:
                chosen.append((move, f"smallest rank cage depth {best}"))
    if file_moves:
        best = min(fd for _m, fd in file_moves)
        for move, fd in file_moves:
            if fd == best:
                chosen.append((move, f"smallest file cage depth {best}"))
    # One move may satisfy both orientations. Keep it once and join the notes.
    merged: dict[str, tuple[chess.Move, list[str]]] = {}
    for move, note in chosen:
        key = move.uci()
        if key not in merged:
            merged[key] = (move, [note])
        elif note not in merged[key][1]:
            merged[key][1].append(note)
    after = Memory(mode="enter:2", phase=1, direction=memory.direction)
    candidates = []
    for move, notes in merged.values():
        candidates.append(
            _candidate(
                board,
                move,
                "1.1",
                after,
                needs_reply=True,
                authorizes_end=False,
                claims_mate=False,
                claims_check=False,
                quote_key="1.1",
                starred=False,
                note="; ".join(notes),
            )
        )
    candidates.sort(key=lambda c: c.move.uci())
    return candidates


def rule_1_2(board: chess.Board, memory: Memory, wk: int, bk: int, rook: int):
    if square_on_king_free_line(rook, wk, bk):
        return SKIP
    moves = []
    for move in board.legal_moves:
        if move.from_square != rook or move.promotion is not None:
            continue
        dest = move.to_square
        if not square_on_king_free_line(dest, wk, bk):
            continue
        if king_attacks(bk, dest):
            continue
        moves.append(move)
    if not moves:
        return SKIP
    after = Memory(mode="resume:1.1", phase=1, direction=memory.direction)
    return [
        _candidate(
            board,
            move,
            "1.2",
            after,
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key="1.2",
            starred=False,
            note="king-free edge line",
        )
        for move in moves
    ]


def _corner_moves(board: chess.Board, wk: int, bk: int, rook: int, other_only: bool) -> list[chess.Move]:
    moves = []
    for move in board.legal_moves:
        if move.from_square != rook or move.promotion is not None:
            continue
        dest = move.to_square
        if dest not in CORNERS:
            continue
        if other_only and dest == rook:
            continue
        if king_attacks(bk, dest):
            continue
        moves.append(move)
    return moves


def rule_1_3(board: chess.Board, memory: Memory, wk: int, bk: int, rook: int):
    if rook in CORNERS:
        return SKIP
    quote = "If the rook is not in a corner, move it to a corner where Black's king does not attack it"
    moves = _corner_moves(board, wk, bk, rook, other_only=False)
    if not moves:
        return _gap(
            "1.3",
            "the rook is not in a corner, but no legal corner move is free of Black's attack",
            board,
            memory,
            quote,
            False,
        )
    after = Memory(mode="resume:1.1", phase=1, direction=memory.direction)
    return [
        _candidate(
            board,
            move,
            "1.3",
            after,
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key="1.3",
            starred=False,
        )
        for move in moves
    ]


def rule_1_4(board: chess.Board, memory: Memory, wk: int, bk: int, rook: int):
    quote = "Move the rook to another corner where Black's king does not attack it"
    moves = _corner_moves(board, wk, bk, rook, other_only=True)
    if not moves:
        return _gap(
            "1.4",
            "no other legal corner is free of Black's attack",
            board,
            memory,
            quote,
            False,
        )
    after = Memory(mode="resume:1.1", phase=1, direction=memory.direction)
    return [
        _candidate(
            board,
            move,
            "1.4",
            after,
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key="1.4",
            starred=False,
        )
        for move in moves
    ]


def phase1_pass(board: chess.Board, memory: Memory, wk: int, bk: int, rook: int) -> Decision:
    for fn in (rule_1_1, rule_1_2, rule_1_3, rule_1_4):
        result = fn(board, memory, wk, bk, rook)
        if result is SKIP:
            continue
        if isinstance(result, Gap):
            return Decision(gap=result)
        return Decision(candidates=result)
    return Decision(
        gap=_gap(
            "phase one",
            "one pass through phase one supplied no move",
            board,
            memory,
            "whenever you enter a phase or resume checking at the rule you are referred to, one pass through the applicable rules supplies a move",
            False,
        )
    )


def tightening_candidates(board: chess.Board, wk: int, bk: int, rook: int, axis: str) -> list[chess.Move]:
    current = cage_depth(wk, bk, rook, axis)
    if current is None:
        return []
    best: list[chess.Move] = []
    best_depth: Optional[int] = None
    for move in board.legal_moves:
        if move.from_square != rook or move.promotion is not None:
            continue
        dest = move.to_square
        if axis == RANK and chess.square_file(dest) != chess.square_file(rook):
            continue
        if axis == FILE and chess.square_rank(dest) != chess.square_rank(rook):
            continue
        if king_attacks(bk, dest):
            continue
        new = cage_depth(wk, bk, dest, axis)
        if new is None or new >= current:
            continue
        if best_depth is None or new < best_depth:
            best_depth = new
            best = [move]
        elif new == best_depth:
            best.append(move)
    return best


def _resume_memory(axis: str) -> Memory:
    mode = "from:2.R1" if axis == RANK else "from:2.F1"
    return Memory(mode=mode, phase=2, direction=axis)


def _waiting_move(board: chess.Board, memory: Memory, wk: int, bk: int, rook: int, axis: str, rule: str, quote: str):
    dest, reason = waiting_square(rook, bk, axis)
    if dest is None:
        return _gap(rule, reason or "waiting square undefined", board, memory, quote, True)
    return _require_move(board, memory, rook, dest, rule, quote, True)


def rule_axis_1(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "1")
    quote = "If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible" if axis == RANK else "If you can tighten the file cage by moving the rook to a square Black's king does not attack, tighten as much as possible"
    moves = tightening_candidates(board, wk, bk, rook, axis)
    if not moves:
        return SKIP
    return [
        _candidate(
            board,
            move,
            rid,
            _resume_memory(axis),
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key=rid,
            starred=True,
            note="tighten as much as possible",
        )
        for move in moves
    ]


def rule_axis_2(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "2")
    quote = (
        "If moving the rook one square along its file towards Black's king would tighten the rank cage, but Black's king attacks that square, move the rook along its rank to the edge file farthest from Black's king's file"
        if axis == RANK
        else "If moving the rook one square along its rank towards Black's king would tighten the file cage, but Black's king attacks that square, move the rook along its file to the edge rank farthest from Black's king's rank"
    )
    dest = one_toward_black(rook, bk, axis)
    if dest is None or not would_tighten(wk, bk, rook, dest, axis) or not king_attacks(bk, dest):
        return SKIP
    found = _waiting_move(board, memory, wk, bk, rook, axis, rid, quote)
    if isinstance(found, Gap):
        return found
    return [
        _candidate(
            board,
            found,
            rid,
            _resume_memory(axis),
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key=rid,
            starred=True,
        )
    ]


def rule_axis_3(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "3")
    quote = (
        "If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook along its rank to the edge file farthest from Black's king's file"
        if axis == RANK
        else "If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook along its file to the edge rank farthest from Black's king's rank"
    )
    if not king_attacks(bk, rook):
        return SKIP
    found = _waiting_move(board, memory, wk, bk, rook, axis, rid, quote)
    if isinstance(found, Gap):
        return found
    return [
        _candidate(
            board,
            found,
            rid,
            _resume_memory(axis),
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key=rid,
            starred=True,
        )
    ]


def rule_axis_4(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "4")
    quote = (
        "If the kings stand in opposition, move the rook along its file onto Black's king's rank to check."
        if axis == RANK
        else "If the kings stand in opposition, move the rook along its rank onto Black's king's file to check."
    )
    if not in_opposition(wk, bk):
        return SKIP
    dest = check_square(rook, bk, axis)
    found = _require_move(board, memory, rook, dest, rid, quote, True)
    if isinstance(found, Gap):
        return found
    edge = on_edge_for_mate(dest, axis)
    if edge:
        after = Memory(mode=f"claimed-end:{rid}", phase=2, direction=axis)
        return [
            _candidate(
                board,
                found,
                rid,
                after,
                needs_reply=False,
                authorizes_end=True,
                claims_mate=True,
                claims_check=True,
                quote_key=f"{rid}-edge",
                starred=True,
                note="edge check claimed to be mate",
            )
        ]
    return [
        _candidate(
            board,
            found,
            rid,
            _resume_memory(axis),
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=True,
            quote_key=f"{rid}-other",
            starred=True,
            note="check not on the outer line",
        )
    ]


def rule_axis_5_check(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "5")
    quote = (
        "move the rook along its file onto Black's king's rank to check"
        if axis == RANK
        else "move the rook along its rank onto Black's king's file to check"
    )
    if not mate_trap(wk, bk, rook, axis):
        return SKIP
    dest = check_square(rook, bk, axis)
    found = _require_move(board, memory, rook, dest, rid, quote, True)
    if isinstance(found, Gap):
        return found
    after = Memory(mode=f"cond:{rid}", phase=2, direction=axis)
    return [
        _candidate(
            board,
            found,
            rid,
            after,
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=True,
            quote_key=rid,
            starred=True,
            note="mate-trap check",
        )
    ]


def rule_axis_5_step1(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "5 step 1")
    quote = Q_AFTER_BLACK[rid]
    found = _waiting_move(board, memory, wk, bk, rook, axis, rid, quote)
    if isinstance(found, Gap):
        return found
    after = Memory(mode=f"man:{rule_id(axis, '5')}:2", phase=2, direction=axis)
    return [
        _candidate(
            board,
            found,
            rid,
            after,
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key=rid,
            starred=True,
        )
    ]


def rule_axis_5_step2(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "5 step 2")
    quote = Q_AFTER_BLACK[rid]
    # File mate in rank play moves along the rank onto Black's file.
    # Rank mate in file play moves along the file onto Black's rank.
    if axis == RANK:
        dest = chess.square(chess.square_file(bk), chess.square_rank(rook))
    else:
        dest = chess.square(chess.square_file(rook), chess.square_rank(bk))
    found = _require_move(board, memory, rook, dest, rid, quote, True)
    if isinstance(found, Gap):
        return found
    after = Memory(mode=f"claimed-end:{rid}", phase=2, direction=axis)
    return [
        _candidate(
            board,
            found,
            rid,
            after,
            needs_reply=False,
            authorizes_end=True,
            claims_mate=True,
            claims_check=True,
            quote_key=rid,
            starred=True,
        )
    ]


def rule_axis_6(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "6")
    quote = "Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square"
    square, reason = approach_square(rook, bk, axis)
    if square is None:
        if reason == "not-adjacent":
            detail = (
                "the king approach square is undefined: Black's king is not on a "
                + ("rank" if axis == RANK else "file")
                + " immediately next to the rook's "
                + ("rank" if axis == RANK else "file")
            )
        elif reason == "opposite-off-board":
            detail = "the king approach construction asks for the line on the opposite side of the rook, and that line is off the board"
        else:
            detail = f"the king approach square is undefined ({reason})"
        return _gap(rid, detail, board, memory, quote, True)
    if wk == square:
        return SKIP
    dest = step_toward(wk, square)
    if dest is None:
        return _gap(rid, "king step toward the approach square is undefined", board, memory, quote, True)
    found = _require_move(board, memory, wk, dest, rid, quote, True)
    if isinstance(found, Gap):
        found.detail += f" (approach square {chess.square_name(square)})"
        return found
    return [
        _candidate(
            board,
            found,
            rid,
            _resume_memory(axis),
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key=rid,
            starred=True,
            note=f"toward approach {chess.square_name(square)}",
        )
    ]


def rule_axis_7(board, memory, wk, bk, rook, axis):
    rid = rule_id(axis, "7")
    quote = (
        "Move the rook along its rank to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead"
        if axis == RANK
        else "Move the rook along its file to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead"
    )
    found = _waiting_move(board, memory, wk, bk, rook, axis, rid, quote)
    if isinstance(found, Gap):
        return found
    return [
        _candidate(
            board,
            found,
            rid,
            _resume_memory(axis),
            needs_reply=True,
            authorizes_end=False,
            claims_mate=False,
            claims_check=False,
            quote_key=rid,
            starred=True,
        )
    ]


def axis_pass(board, memory, wk, bk, rook, axis) -> Decision:
    rules = (
        rule_axis_1,
        rule_axis_2,
        rule_axis_3,
        rule_axis_4,
        rule_axis_5_check,
        rule_axis_6,
        rule_axis_7,
    )
    for fn in rules:
        result = fn(board, memory, wk, bk, rook, axis)
        if result is SKIP:
            continue
        if isinstance(result, Gap):
            return Decision(gap=result)
        if isinstance(result, list):
            if len(result) > 1 and result[0].starred:
                # Still return every move. The caller records the * mismatch.
                pass
            return Decision(candidates=result)
    letter = "rank" if axis == RANK else "file"
    return Decision(
        gap=_gap(
            f"phase two {letter}",
            f"one pass through the {letter} rules supplied no move",
            board,
            memory,
            "whenever you enter a phase or resume checking at the rule you are referred to, one pass through the applicable rules supplies a move",
            False,
        )
    )


def _with_direction(decision: Decision, axis: str, why: str) -> Decision:
    if decision.gap:
        return decision
    for cand in decision.candidates:
        cand.memory_after = Memory(
            mode=cand.memory_after.mode,
            phase=2,
            direction=axis,
        )
        extra = f"direction {axis} ({why})"
        cand.note = extra if not cand.note else cand.note + "; " + extra
    decision.notes.append(why)
    return decision


def enter_phase2(board, memory, wk, bk, rook) -> Decision:
    quote = "Enter if: there is a half cage."
    if not has_half_cage(wk, bk, rook):
        return Decision(
            gap=_gap(
                "phase two",
                "entry condition fails (there is no half cage) and the instructions name no phase after phase two",
                board,
                memory,
                quote + " If it does not hold, proceed to the next phase.",
                False,
            )
        )
    if memory.direction in (RANK, FILE):
        return axis_pass(board, memory, wk, bk, rook, memory.direction)
    rank_exists = has_rank_cage(wk, bk, rook)
    file_exists = has_file_cage(wk, bk, rook)
    if rank_exists and not file_exists:
        return _with_direction(axis_pass(board, memory, wk, bk, rook, RANK), RANK, "only a rank cage exists")
    if file_exists and not rank_exists:
        return _with_direction(axis_pass(board, memory, wk, bk, rook, FILE), FILE, "only a file cage exists")
    rank_dec = axis_pass(board, memory, wk, bk, rook, RANK)
    file_dec = axis_pass(board, memory, wk, bk, rook, FILE)
    rank_dec = _with_direction(rank_dec, RANK, "both half cages exist; rank play chosen")
    file_dec = _with_direction(file_dec, FILE, "both half cages exist; file play chosen")
    candidates: list[Candidate] = []
    optional: list[Gap] = []
    if rank_dec.gap:
        optional.append(rank_dec.gap)
    else:
        candidates.extend(rank_dec.candidates)
    if file_dec.gap:
        optional.append(file_dec.gap)
    else:
        candidates.extend(file_dec.candidates)
    if candidates:
        return Decision(candidates=candidates, optional_gaps=optional, notes=["both half cages exist; either direction may be chosen"])
    gap = rank_dec.gap or file_dec.gap
    return Decision(gap=gap, optional_gaps=optional)


def select(board: chess.Board, memory: Optional[Memory] = None) -> Decision:
    memory = memory or Memory()
    if board.is_game_over(claim_draw=True):
        return Decision(
            gap=_gap(
                memory.mode,
                f"the game is already over ({board.result(claim_draw=True)})",
                board,
                memory,
                "",
                False,
            )
        )
    found = pieces(board)
    if found is None:
        return Decision(
            gap=_gap(
                memory.mode,
                "the position is not king, rook, and lone black king, so the instructed piece cannot be moved",
                board,
                memory,
                "",
                False,
            )
        )
    wk, bk, rook = found
    mode = memory.mode
    if mode == "start":
        if phase0_entry(wk, bk, rook):
            return start_phase0(board, memory, wk, bk, rook)
        if not has_half_cage(wk, bk, rook):
            return phase1_pass(board, memory, wk, bk, rook)
        return enter_phase2(board, memory, wk, bk, rook)
    if mode.startswith("p0:"):
        _p, rule, step_s = mode.split(":")
        return do_phase0_step(board, memory, wk, bk, rook, rule, int(step_s))
    if mode == "resume:1.1":
        return phase1_pass(board, memory, wk, bk, rook)
    if mode == "enter:2":
        return enter_phase2(board, memory, wk, bk, rook)
    if mode == "from:2.R1":
        return axis_pass(board, memory, wk, bk, rook, RANK)
    if mode == "from:2.F1":
        return axis_pass(board, memory, wk, bk, rook, FILE)
    if mode == "cond:2.R5":
        if has_rank_cage(wk, bk, rook):
            return axis_pass(board, Memory(mode="from:2.R1", phase=2, direction=RANK), wk, bk, rook, RANK)
        result = rule_axis_5_step1(board, memory, wk, bk, rook, RANK)
        if isinstance(result, Gap):
            return Decision(gap=result)
        return Decision(candidates=result)
    if mode == "cond:2.F5":
        if has_file_cage(wk, bk, rook):
            return axis_pass(board, Memory(mode="from:2.F1", phase=2, direction=FILE), wk, bk, rook, FILE)
        result = rule_axis_5_step1(board, memory, wk, bk, rook, FILE)
        if isinstance(result, Gap):
            return Decision(gap=result)
        return Decision(candidates=result)
    if mode == "man:2.R5:2":
        result = rule_axis_5_step2(board, memory, wk, bk, rook, RANK)
        if isinstance(result, Gap):
            return Decision(gap=result)
        return Decision(candidates=result)
    if mode == "man:2.F5:2":
        result = rule_axis_5_step2(board, memory, wk, bk, rook, FILE)
        if isinstance(result, Gap):
            return Decision(gap=result)
        return Decision(candidates=result)
    if mode.startswith("claimed-end"):
        return Decision(
            gap=_gap(
                mode.split(":", 1)[-1],
                "the previous move's instruction ended on a mate claim and gave no continuation, but it is White to move in a position that is not over",
                board,
                memory,
                Q_AFTER_BLACK.get(mode.split(":", 1)[-1], "mate"),
                True,
            )
        )
    return Decision(gap=_gap(mode, f"unrecognised memory mode {mode}", board, memory, "", False))


def star_findings(board: chess.Board, memory: Memory, decision: Decision) -> list[Finding]:
    findings = []
    by_rule: dict[str, list[Candidate]] = {}
    for cand in decision.candidates:
        if cand.starred:
            by_rule.setdefault(cand.rule, []).append(cand)
    for rule, cands in by_rule.items():
        if len(cands) > 1:
            moves = ", ".join(c.san for c in cands)
            findings.append(
                Finding(
                    kind="star-mismatch",
                    rule=rule,
                    fen=board.fen(),
                    memory=memory.label(),
                    quotation="An instruction marked (*) allows exactly one move when it applies.",
                    detail=f"the wording supplies {len(cands)} moves: {moves}",
                )
            )
    return findings


def assess_candidate(board: chess.Board, memory: Memory, cand: Candidate, line: str = "") -> list[Finding]:
    """Compare the move's chess result with the continuation the rule states."""
    after = board.copy(stack=False)
    after.push(cand.move)
    mate = after.is_checkmate()
    stale = after.is_stalemate()
    check = after.is_check()
    ended = after.is_game_over(claim_draw=True)
    reason = after.result(claim_draw=True) if ended else "continues"
    findings: list[Finding] = []
    base = (
        f"White plays {cand.san}. FEN after: {after.fen()}. "
        f"Chess result: {'checkmate' if mate else 'stalemate' if stale else 'check' if check else 'not check'}; game {reason}."
    )
    if cand.claims_check and not check:
        findings.append(
            Finding(
                kind="false-claim",
                rule=cand.rule,
                fen=board.fen(),
                memory=memory.label(),
                quotation=cand.continuation_quote,
                detail=base + " The instruction says the move is a check, and the position is not check.",
                line=line,
            )
        )
    if cand.claims_mate and not mate:
        kind = "false-claim"
        extra = " The instruction states that this move is mate."
        if not ended:
            extra += " No continuation is given for a position that is not mate, so the next White move is an instruction gap."
        if stale:
            extra += " The actual result is stalemate."
        findings.append(
            Finding(
                kind=kind,
                rule=cand.rule,
                fen=board.fen(),
                memory=memory.label(),
                quotation=cand.continuation_quote,
                detail=base + extra,
                line=line,
            )
        )
    if ended and cand.needs_reply and not (cand.authorizes_end and mate):
        findings.append(
            Finding(
                kind="deep-red",
                rule=cand.rule,
                fen=board.fen(),
                memory=memory.label(),
                quotation=cand.continuation_quote,
                detail=base
                + " The rule tells White to continue after a Black reply. "
                + ("Checkmate ends the game, so that reply cannot occur. Chess success and instruction compliance are separate." if mate else "The game has ended, so that reply cannot occur."),
                line=line,
            )
        )
    return findings


def choose_white(candidates: list[Candidate], policy: str) -> Candidate:
    """Presentation choice only. The method itself returns every candidate."""
    if policy == "file":
        preferred = [c for c in candidates if c.memory_after.direction == FILE]
        pool = preferred or candidates
    elif policy == "rank":
        preferred = [c for c in candidates if c.memory_after.direction == RANK]
        pool = preferred or candidates
    else:
        pool = candidates
    return min(pool, key=lambda c: (c.move.uci(), c.rule, c.memory_after.direction or "", c.memory_after.mode))


def black_score(board: chess.Board, move: chess.Move, policy: str) -> tuple:
    captured = board.piece_at(move.to_square)
    takes_rook = captured is not None and captured.piece_type == chess.ROOK and captured.color == chess.WHITE
    after = board.copy(stack=False)
    after.push(move)
    bk = after.king(chess.BLACK)
    wk = after.king(chess.WHITE)
    assert bk is not None and wk is not None
    rank = chess.square_rank(bk)
    file = chess.square_file(bk)
    centrality = min(rank, 7 - rank, file, 7 - file)
    dist_king = chess.square_distance(bk, wk)
    rook_sqs = list(after.pieces(chess.ROOK, chess.WHITE))
    if rook_sqs:
        rd = cage_depth(wk, bk, rook_sqs[0], RANK) or 0
        fd = cage_depth(wk, bk, rook_sqs[0], FILE) or 0
        caged = 1 if (rd or fd) else 0
    else:
        rd = fd = caged = 0
        takes_rook = True
    uci = move.uci()
    if policy == "corner":
        return (1 if takes_rook else 0, -centrality, dist_king, -caged, uci)
    if policy == "escape":
        return (1 if takes_rook else 0, -caged, rd + fd, centrality, dist_king, uci)
    if policy == "alpha":
        return (uci,)
    # central / long defence: take a hanging rook, stay off the edge, keep distance.
    return (1 if takes_rook else 0, centrality, dist_king, rd + fd, uci)


def choose_black(board: chess.Board, policy: str) -> chess.Move:
    moves = list(board.legal_moves)
    if not moves:
        raise RuntimeError("no black move")
    return max(moves, key=lambda move: black_score(board, move, policy))


def describe_black_choice(board: chess.Board, move: chess.Move, policy: str) -> str:
    moves = list(board.legal_moves)
    san = board.san(move)
    if len(moves) == 1:
        return f"{san} is the only legal reply."
    names = ", ".join(board.san(item) for item in moves)
    captured = board.piece_at(move.to_square)
    if captured is not None and captured.piece_type == chess.ROOK:
        return f"{san} captures the rook. Policy {policy} takes a hanging rook first. Legal replies: {names}."
    return f"Policy {policy} selects {san} from {names}."


@dataclass
class WhiteTurn:
    fen: str
    memory: str
    candidates: list[str]
    chosen_san: str
    chosen_uci: str
    rule: str
    note: str
    memory_after: str
    black_san: str
    black_why: str
    findings: list[Finding]
    stop: str = ""


@dataclass
class Game:
    title: str
    start_fen: str
    black_policy: str
    white_policy: str
    turns: list[WhiteTurn]
    result: str
    white_moves: int
    findings: list[Finding]
    reply_note: str = ""


def play_game(
    fen: str,
    *,
    title: str = "",
    black_policy: str = "central",
    white_policy: str = "alpha",
    max_white_moves: int = 60,
    memory: Optional[Memory] = None,
    scripted_black: Optional[list[str]] = None,
    reply_note: str = "",
) -> Game:
    board = chess.Board(fen)
    memory = memory or Memory()
    turns: list[WhiteTurn] = []
    findings: list[Finding] = []
    seen: dict[tuple[str, str], int] = {}
    result = ""
    white_moves = 0
    line_sans: list[str] = []
    scripted_black = list(scripted_black or [])
    while white_moves < max_white_moves:
        if board.is_game_over(claim_draw=True):
            result = _terminal_text(board)
            break
        key = (board.fen(), memory.label())
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 2:
            result = "stopped: the same FEN and memory occurred three times"
            findings.append(
                Finding(
                    kind="loop",
                    rule=memory.mode,
                    fen=board.fen(),
                    memory=memory.label(),
                    quotation="",
                    detail="The same position and remembered state recurred. No instruction detects repetition.",
                    line=" ".join(line_sans),
                )
            )
            break
        decision = select(board, memory)
        turn_findings: list[Finding] = []
        turn_findings.extend(star_findings(board, memory, decision))
        for gap in decision.optional_gaps:
            turn_findings.append(
                Finding(
                    kind="instruction-gap",
                    rule=gap.rule,
                    fen=gap.fen,
                    memory=gap.memory,
                    quotation=gap.quotation,
                    detail="A permitted direction meets an instruction gap. Another direction still supplies a move. " + gap.detail,
                    line=" ".join(line_sans),
                )
            )
        if decision.gap:
            turn_findings.append(
                Finding(
                    kind="instruction-gap",
                    rule=decision.gap.rule,
                    fen=decision.gap.fen,
                    memory=decision.gap.memory,
                    quotation=decision.gap.quotation,
                    detail=decision.gap.detail,
                    line=" ".join(line_sans),
                )
            )
            turns.append(
                WhiteTurn(
                    fen=board.fen(),
                    memory=memory.label(),
                    candidates=[],
                    chosen_san="",
                    chosen_uci="",
                    rule=decision.gap.rule,
                    note=decision.gap.detail,
                    memory_after="",
                    black_san="",
                    black_why="",
                    findings=turn_findings,
                    stop="instruction-gap",
                )
            )
            findings.extend(turn_findings)
            result = f"instruction-gap at {decision.gap.rule}"
            break
        for cand in decision.candidates:
            turn_findings.extend(assess_candidate(board, memory, cand, " ".join(line_sans)))
        chosen = choose_white(decision.candidates, white_policy)
        cand_text = [
            f"{c.san} ({c.rule}; after {c.memory_after.label()}" + (f"; {c.note}" if c.note else "") + ")"
            for c in decision.candidates
        ]
        fen_before = board.fen()
        memory_before = memory.label()
        white_moves += 1
        line_sans.append(f"{board.fullmove_number}. {chosen.san}")
        board.push(chosen.move)
        if board.is_game_over(claim_draw=True):
            turns.append(
                WhiteTurn(
                    fen=fen_before,
                    memory=memory_before,
                    candidates=cand_text,
                    chosen_san=chosen.san,
                    chosen_uci=chosen.move.uci(),
                    rule=chosen.rule,
                    note=chosen.note,
                    memory_after=chosen.memory_after.label(),
                    black_san="",
                    black_why="Black has no reply.",
                    findings=turn_findings,
                    stop=_terminal_text(board),
                )
            )
            findings.extend(turn_findings)
            result = _terminal_text(board)
            if chosen.claims_mate and board.is_checkmate():
                result += "; prescribed mate occurred"
            break
        if not any(board.legal_moves):
            result = _terminal_text(board)
            break
        if scripted_black:
            wanted = scripted_black.pop(0)
            black_move = next(move for move in board.legal_moves if board.san(move) == wanted)
            black_why = (
                f"Hand-chosen reply {wanted}. "
                + describe_black_choice(board, black_move, black_policy).split("selects ", 1)[-1]
            )
            # describe_black_choice already names the move; keep the legal list.
            names = ", ".join(board.san(item) for item in board.legal_moves)
            black_why = f"Hand-chosen from the legal replies ({names}) in order to follow this branch."
        else:
            black_move = choose_black(board, black_policy)
            black_why = describe_black_choice(board, black_move, black_policy)
        black_san = board.san(black_move)
        line_sans.append(black_san)
        board.push(black_move)
        memory = chosen.memory_after
        turns.append(
            WhiteTurn(
                fen=fen_before,
                memory=memory_before,
                candidates=cand_text,
                chosen_san=chosen.san,
                chosen_uci=chosen.move.uci(),
                rule=chosen.rule,
                note=chosen.note,
                memory_after=memory.label(),
                black_san=black_san,
                black_why=black_why,
                findings=turn_findings,
            )
        )
        findings.extend(turn_findings)
        if board.is_game_over(claim_draw=True):
            findings.append(
                Finding(
                    kind="deep-red" if chosen.needs_reply else "terminal",
                    rule=chosen.rule,
                    fen=fen_before,
                    memory=key[1],
                    quotation=chosen.continuation_quote,
                    detail=(
                        f"After {chosen.san} Black played {black_san} and the game ended ({_terminal_text(board)}). "
                        "The continuation after that reply cannot be carried out."
                    ),
                    line=" ".join(line_sans),
                )
            )
            result = f"ended on Black's reply: {_terminal_text(board)}"
            break
    else:
        result = f"stopped after {max_white_moves} White moves without mate"
        findings.append(
            Finding(
                kind="length",
                rule="",
                fen=board.fen(),
                memory=memory.label(),
                quotation="Following the instructions leads to checkmate within 50 White moves",
                detail=f"This line made {white_moves} White moves and had not mated. Cap {max_white_moves}.",
                line=" ".join(line_sans),
            )
        )
    if white_moves > 50 and "checkmate" not in result:
        findings.append(
            Finding(
                kind="length",
                rule="",
                fen=board.fen(),
                memory=memory.label(),
                quotation="Following the instructions leads to checkmate within 50 White moves, whichever permitted moves White chooses and however Black replies.",
                detail=f"This line used {white_moves} White moves. Result: {result}.",
                line=" ".join(line_sans),
            )
        )
    return Game(
        title=title,
        start_fen=fen,
        black_policy=black_policy,
        white_policy=white_policy,
        turns=turns,
        result=result,
        white_moves=white_moves,
        findings=findings,
        reply_note=reply_note,
    )


def _terminal_text(board: chess.Board) -> str:
    if board.is_checkmate():
        winner = "White" if board.turn == chess.BLACK else "Black"
        return f"checkmate, {winner} wins"
    if board.is_stalemate():
        return "stalemate"
    if board.is_insufficient_material():
        return "draw by insufficient material"
    if board.is_fifty_moves():
        return "fifty-move rule available"
    if board.can_claim_fifty_moves():
        return "fifty-move draw can be claimed"
    if board.is_game_over(claim_draw=True):
        return f"game over {board.result(claim_draw=True)}"
    return "not over"


def format_game(game: Game) -> str:
    lines = []
    lines.append(f"## {game.title}")
    lines.append("")
    lines.append(f"Start FEN: `{game.start_fen}`")
    lines.append("")
    if game.reply_note:
        lines.append(game.reply_note)
    else:
        lines.append(
            f"Black replies use policy `{game.black_policy}`. "
            f"When White has several candidates, policy `{game.white_policy}` picks one for this transcript. "
            "alpha picks the least UCI move, then rule id, then direction. "
            "rank or file keeps candidates of that direction when any exist. "
            "That pick is not a method rule. Every candidate is listed."
        )
    lines.append("")
    lines.append(f"Result: {game.result}. White moves played: {game.white_moves}.")
    lines.append("")
    for index, turn in enumerate(game.turns, start=1):
        lines.append(f"### White move {index}")
        lines.append("")
        lines.append(f"FEN before: `{turn.fen}`")
        lines.append("")
        lines.append(f"Remembered state: {turn.memory}")
        lines.append("")
        if turn.stop == "instruction-gap" and not turn.chosen_san:
            lines.append(f"Instruction gap at {turn.rule}: {turn.note}")
            lines.append("")
            continue
        lines.append("Candidates:")
        for cand in turn.candidates:
            lines.append(f"- {cand}")
        lines.append("")
        lines.append(
            f"Played: {turn.chosen_san} ({turn.chosen_uci}), rule {turn.rule}."
            + (f" {turn.note}." if turn.note else "")
        )
        lines.append("")
        lines.append(f"State to remember after the move: {turn.memory_after}")
        lines.append("")
        if turn.black_san:
            lines.append(f"Black: {turn.black_san}. {turn.black_why}")
            lines.append("")
        elif turn.stop:
            lines.append(f"Stop: {turn.stop}")
            lines.append("")
    interesting = [
        f
        for f in game.findings
        if f.kind in {"deep-red", "false-claim", "instruction-gap", "star-mismatch", "length", "loop"}
    ]
    if interesting:
        lines.append("Findings on this line:")
        lines.append("")
        # De-duplicate identical details.
        seen = set()
        for finding in interesting:
            key = (finding.kind, finding.rule, finding.fen, finding.detail)
            if key in seen:
                continue
            seen.add(key)
            lines.append(f"- {finding.kind} / {finding.rule}: {finding.detail}")
        lines.append("")
    return "\n".join(lines)


def selftest() -> None:
    assert in_opposition(chess.parse_square("a6"), chess.parse_square("a8"))
    assert in_opposition(chess.parse_square("c8"), chess.parse_square("a8"))
    assert not in_opposition(chess.parse_square("a7"), chess.parse_square("a8"))
    assert not in_opposition(chess.parse_square("b7"), chess.parse_square("a8"))

    wk = chess.parse_square("e2")
    bk = chess.parse_square("e6")
    rook = chess.parse_square("e4")
    assert cage_depth(wk, bk, rook, RANK) == 5  # ranks 4 through 8
    assert cage_depth(wk, bk, chess.parse_square("e1"), RANK) is None

    # Approach: rook e4, black e5 -> d3, a knight move.
    sq, reason = approach_square(chess.parse_square("e4"), chess.parse_square("e5"), RANK)
    assert reason is None and sq is not None and chess.square_name(sq) == "d3"
    assert abs(chess.square_file(sq) - chess.square_file(chess.E5)) == 1
    assert abs(chess.square_rank(sq) - chess.square_rank(chess.E5)) == 2
    sq, reason = approach_square(chess.parse_square("e4"), chess.parse_square("d4"), FILE)
    assert reason is None and sq is not None and chess.square_name(sq) == "f5"

    # Waiting squares.
    dest, reason = waiting_square(chess.parse_square("d4"), chess.parse_square("b8"), RANK)
    assert dest == chess.parse_square("h4") and reason is None
    dest, reason = waiting_square(chess.parse_square("h4"), chess.parse_square("b8"), RANK)
    assert dest == chess.parse_square("g4") and reason is None
    dest, reason = waiting_square(chess.parse_square("d4"), chess.parse_square("a2"), FILE)
    assert dest == chess.parse_square("d8") and reason is None

    # 1.1 offers both orientations, depths may differ. White b4, black h7, rook a2.
    board = make_krk(chess.parse_square("b4"), chess.parse_square("h7"), chess.parse_square("a2"))
    assert board.is_valid()
    decision = select(board, Memory())
    moves = sorted(c.move.uci() for c in decision.candidates)
    assert moves == ["a2a6", "a2g2"], moves
    assert {c.rule for c in decision.candidates} == {"1.1"}
    assert decision.gap is None

    # Phase 0 stalemate shape selects 0.1 step 1, Rc7.
    board = make_krk(chess.parse_square("a6"), chess.parse_square("a8"), chess.parse_square("b7"))
    assert board.is_valid()
    decision = select(board, Memory())
    assert len(decision.candidates) == 1
    assert decision.candidates[0].rule == "0.1 step 1"
    assert decision.candidates[0].move.uci() == "b7c7"

    # Farthest edge never ties on an 8-wide board.
    for index in range(8):
        assert farthest_edge(index) is not None

    # Mate-trap predicate, rank play: white c4, black a6, rook e5.
    assert mate_trap(
        chess.parse_square("c4"),
        chess.parse_square("a6"),
        chess.parse_square("e5"),
        RANK,
    )
    # Depth 2 blocks the trap: white c6, black a8, rook e7.
    assert not mate_trap(
        chess.parse_square("c6"),
        chess.parse_square("a8"),
        chess.parse_square("e7"),
        RANK,
    )
    print("selftest ok")


def _example_line(moves: list[str]) -> str:
    return " ".join(moves)


def probe_phase0() -> list[Finding]:
    """Every phase-zero entry, every Black reply, through the three-move manoeuvre."""
    findings: list[Finding] = []
    starts = 0
    leaves = 0
    mates = 0
    examples: dict[str, int] = {}

    def walk(board: chess.Board, memory: Memory, sans: list[str], white_left: int) -> None:
        nonlocal leaves, mates
        if white_left == 0:
            return
        decision = select(board, memory)
        findings.extend(star_findings(board, memory, decision))
        if decision.gap:
            kind = "phase0-gap"
            if examples.get(kind, 0) < 6:
                findings.append(
                    Finding(
                        kind="instruction-gap",
                        rule=decision.gap.rule,
                        fen=board.fen(),
                        memory=memory.label(),
                        quotation=decision.gap.quotation,
                        detail=decision.gap.detail,
                        line=_example_line(sans),
                    )
                )
            examples[kind] = examples.get(kind, 0) + 1
            return
        if len(decision.candidates) != 1:
            findings.append(
                Finding(
                    kind="star-mismatch",
                    rule=decision.candidates[0].rule if decision.candidates else "phase zero",
                    fen=board.fen(),
                    memory=memory.label(),
                    quotation="An instruction marked (*) allows exactly one move when it applies.",
                    detail="phase zero supplied "
                    + ", ".join(c.san for c in decision.candidates),
                    line=_example_line(sans),
                )
            )
        for cand in decision.candidates:
            findings.extend(assess_candidate(board, memory, cand, _example_line(sans)))
            after = board.copy(stack=False)
            after.push(cand.move)
            step_sans = sans + [cand.san]
            if after.is_game_over(claim_draw=True):
                leaves += 1
                if after.is_checkmate() and cand.claims_mate:
                    mates += 1
                else:
                    kind = "phase0-terminal"
                    examples[kind] = examples.get(kind, 0) + 1
                    if examples[kind] <= 8:
                        findings.append(
                            Finding(
                                kind="deep-red" if cand.needs_reply or (cand.claims_mate and not after.is_checkmate()) else "terminal",
                                rule=cand.rule,
                                fen=board.fen(),
                                memory=memory.label(),
                                quotation=cand.continuation_quote,
                                detail=f"line {' '.join(step_sans)} ends as {_terminal_text(after)}",
                                line=_example_line(step_sans),
                            )
                        )
                continue
            replies = list(after.legal_moves)
            if not replies:
                continue
            for reply in replies:
                nxt = after.copy(stack=False)
                reply_san = nxt.san(reply)
                nxt.push(reply)
                if nxt.is_game_over(claim_draw=True):
                    leaves += 1
                    kind = "phase0-black-ended"
                    examples[kind] = examples.get(kind, 0) + 1
                    if examples[kind] <= 6:
                        findings.append(
                            Finding(
                                kind="deep-red",
                                rule=cand.rule,
                                fen=board.fen(),
                                memory=memory.label(),
                                quotation=cand.continuation_quote,
                                detail=f"after {' '.join(step_sans)} {reply_san} the game ended ({_terminal_text(nxt)})",
                                line=_example_line(step_sans + [reply_san]),
                            )
                        )
                    continue
                if white_left == 1:
                    leaves += 1
                    continue
                walk(nxt, cand.memory_after, step_sans + [reply_san], white_left - 1)

    for bk in CORNERS:
        for wk in _opposition_squares(bk):
            share_file = chess.square_file(wk) == chess.square_file(bk)
            if share_file:
                neighbours = [chess.square_file(wk) + delta for delta in (-1, 1)]
                squares = [
                    chess.square(file, rank)
                    for file in neighbours
                    if 0 <= file <= 7
                    for rank in range(8)
                ]
            else:
                neighbours = [chess.square_rank(wk) + delta for delta in (-1, 1)]
                squares = [
                    chess.square(file, rank)
                    for rank in neighbours
                    if 0 <= rank <= 7
                    for file in range(8)
                ]
            for rook in squares:
                if rook in (wk, bk):
                    continue
                board = make_krk(wk, bk, rook)
                if not board.is_valid():
                    continue
                if not phase0_entry(wk, bk, rook):
                    continue
                starts += 1
                walk(board, Memory(), [], 3)
                if board.is_checkmate():
                    mates += 1
    print(f"phase0 starts={starts} leaf-events={leaves} prescribed-mates={mates}")
    for key, count in sorted(examples.items()):
        print(f"  {key}: {count}")
    return findings


def _opposition_squares(bk: int) -> list[int]:
    rank = chess.square_rank(bk)
    file = chess.square_file(bk)
    found = []
    for delta in (-2, 2):
        if 0 <= rank + delta <= 7:
            found.append(chess.square(file, rank + delta))
        if 0 <= file + delta <= 7:
            found.append(chess.square(file + delta, rank))
    return found


def probe_forced_resume(axis: str, limit_examples: int = 6) -> list[Finding]:
    """Every opposition placement under an already-chosen direction.

    This is the resume point of 2.R1 or 2.F1, not a claim that each position
    occurs in method play.
    """
    findings: list[Finding] = []
    mode = "from:2.R1" if axis == RANK else "from:2.F1"
    memory = Memory(mode=mode, phase=2, direction=axis)
    counts = {"positions": 0, "selected-edge": 0, "edge-not-mate": 0, "edge-mate": 0, "gaps": 0, "deep-red": 0}
    king_squares = list(chess.SQUARES)
    for bk in king_squares:
        for wk in _opposition_squares(bk):
            for rook in chess.SQUARES:
                if rook in (wk, bk):
                    continue
                board = make_krk(wk, bk, rook)
                if not board.is_valid():
                    continue
                counts["positions"] += 1
                decision = select(board, memory)
                if decision.gap:
                    counts["gaps"] += 1
                    if counts["gaps"] <= limit_examples:
                        findings.append(
                            Finding(
                                kind="instruction-gap",
                                rule=decision.gap.rule,
                                fen=board.fen(),
                                memory=memory.label(),
                                quotation=decision.gap.quotation,
                                detail="forced resume. " + decision.gap.detail,
                                line="",
                            )
                        )
                    continue
                findings.extend(star_findings(board, memory, decision))
                for cand in decision.candidates:
                    if cand.rule not in (rule_id(axis, "4"),):
                        continue
                    after = board.copy(stack=False)
                    after.push(cand.move)
                    edge = "edge" in cand.note
                    if not edge:
                        if after.is_checkmate() and cand.needs_reply:
                            counts["deep-red"] += 1
                            if counts["deep-red"] <= limit_examples:
                                findings.extend(assess_candidate(board, memory, cand, "forced resume"))
                        continue
                    counts["selected-edge"] += 1
                    if after.is_checkmate():
                        counts["edge-mate"] += 1
                    else:
                        counts["edge-not-mate"] += 1
                        if counts["edge-not-mate"] <= limit_examples:
                            findings.extend(assess_candidate(board, memory, cand, "forced resume"))
    print(
        f"forced {axis} resume positions={counts['positions']} gaps={counts['gaps']} "
        f"edge-checks={counts['selected-edge']} edge-mates={counts['edge-mate']} "
        f"edge-not-mate={counts['edge-not-mate']} other-deep-red={counts['deep-red']}"
    )
    return findings


def probe_mate_trap() -> list[Finding]:
    """Every geometry in which 2.R5 or 2.F5's condition is true at a phase-two resume."""
    findings: list[Finding] = []
    summary = {"rank-selected": 0, "file-selected": 0, "rank-mate": 0, "file-mate": 0, "rank-gap": 0, "file-gap": 0}
    examples = {"rank-mate": 0, "file-mate": 0, "manoeuvre-fail": 0}

    def consider(axis: str) -> None:
        mode = "from:2.R1" if axis == RANK else "from:2.F1"
        memory = Memory(mode=mode, phase=2, direction=axis)
        # White cross coordinate is file c/f or rank 3/6: index 2 or 5.
        for white_cross in (2, 5):
            black_crosses = (0, 1) if white_cross == 2 else (6, 7)
            for black_cross in black_crosses:
                for white_along in range(8):
                    for delta in (-2, 2):
                        black_along = white_along + delta
                        if not 0 <= black_along <= 7:
                            continue
                        rook_along = white_along + (1 if delta > 0 else -1)
                        for rook_cross in range(8):
                            if axis == RANK:
                                wk = chess.square(white_cross, white_along)
                                bk = chess.square(black_cross, black_along)
                                rook = chess.square(rook_cross, rook_along)
                            else:
                                wk = chess.square(white_along, white_cross)
                                bk = chess.square(black_along, black_cross)
                                rook = chess.square(rook_along, rook_cross)
                            if len({wk, bk, rook}) < 3:
                                continue
                            board = make_krk(wk, bk, rook)
                            if not board.is_valid():
                                continue
                            if not mate_trap(wk, bk, rook, axis):
                                continue
                            decision = select(board, memory)
                            rid = rule_id(axis, "5")
                            if decision.gap and decision.gap.rule == rid:
                                summary[f"{axis}-gap"] += 1
                                if summary[f"{axis}-gap"] <= 4:
                                    findings.append(
                                        Finding(
                                            kind="instruction-gap",
                                            rule=rid,
                                            fen=board.fen(),
                                            memory=memory.label(),
                                            quotation=decision.gap.quotation,
                                            detail=decision.gap.detail,
                                        )
                                    )
                                continue
                            chosen = [c for c in decision.candidates if c.rule == rid]
                            if not chosen:
                                continue
                            summary[f"{axis}-selected"] += 1
                            cand = chosen[0]
                            after = board.copy(stack=False)
                            after.push(cand.move)
                            if after.is_checkmate():
                                summary[f"{axis}-mate"] += 1
                                key = f"{axis}-mate"
                                examples[key] += 1
                                if examples[key] <= 4:
                                    findings.extend(assess_candidate(board, memory, cand, "mate trap geometry"))
                                continue
                            # Follow every Black reply one step to see the branch, then the manoeuvre if taken.
                            if after.is_game_over(claim_draw=True):
                                findings.extend(assess_candidate(board, memory, cand, "mate trap geometry"))
                                continue
                            for reply in list(after.legal_moves):
                                nxt = after.copy(stack=False)
                                reply_san = nxt.san(reply)
                                nxt.push(reply)
                                if nxt.is_game_over(claim_draw=True):
                                    continue
                                follow = select(nxt, cand.memory_after)
                                if follow.gap:
                                    examples["manoeuvre-fail"] += 1
                                    if examples["manoeuvre-fail"] <= 5:
                                        findings.append(
                                            Finding(
                                                kind="instruction-gap",
                                                rule=follow.gap.rule,
                                                fen=nxt.fen(),
                                                memory=cand.memory_after.label(),
                                                quotation=follow.gap.quotation,
                                                detail=f"after {cand.san} {reply_san}: {follow.gap.detail}",
                                                line=f"{cand.san} {reply_san}",
                                            )
                                        )
                                    continue
                                # If the manoeuvre step 2 is next after one more black move, check the mate claim
                                # only when this reply entered the manoeuvre (rule endswith step 1).
                                for step in follow.candidates:
                                    if not step.rule.endswith("step 1"):
                                        continue
                                    mid = nxt.copy(stack=False)
                                    mid.push(step.move)
                                    if mid.is_game_over(claim_draw=True):
                                        findings.extend(assess_candidate(nxt, cand.memory_after, step, f"{cand.san} {reply_san}"))
                                        continue
                                    for reply2 in list(mid.legal_moves):
                                        end = mid.copy(stack=False)
                                        san2 = end.san(reply2)
                                        end.push(reply2)
                                        if end.is_game_over(claim_draw=True):
                                            continue
                                        last = select(end, step.memory_after)
                                        if last.gap:
                                            examples["manoeuvre-fail"] += 1
                                            if examples["manoeuvre-fail"] <= 5:
                                                findings.append(
                                                    Finding(
                                                        kind="instruction-gap",
                                                        rule=last.gap.rule,
                                                        fen=end.fen(),
                                                        memory=step.memory_after.label(),
                                                        quotation=last.gap.quotation,
                                                        detail=last.gap.detail,
                                                        line=f"{cand.san} {reply_san} {step.san} {san2}",
                                                    )
                                                )
                                            continue
                                        for mate_cand in last.candidates:
                                            if not mate_cand.claims_mate:
                                                continue
                                            final = end.copy(stack=False)
                                            final.push(mate_cand.move)
                                            if not final.is_checkmate():
                                                examples["manoeuvre-fail"] += 1
                                                if examples["manoeuvre-fail"] <= 6:
                                                    findings.extend(
                                                        assess_candidate(
                                                            end,
                                                            step.memory_after,
                                                            mate_cand,
                                                            f"{cand.san} {reply_san} {step.san} {san2}",
                                                        )
                                                    )

    consider(RANK)
    consider(FILE)
    print("mate trap", summary, "examples", examples)
    return findings


def probe_random_starts(n: int = 200, seed: int = 20261118) -> list[Finding]:
    rng = random.Random(seed)
    findings: list[Finding] = []
    gaps = 0
    multi = 0
    checked = 0
    while checked < n:
        squares = rng.sample(list(chess.SQUARES), 3)
        board = make_krk(squares[0], squares[1], squares[2])
        if not board.is_valid():
            continue
        checked += 1
        decision = select(board, Memory())
        if decision.gap:
            gaps += 1
            if gaps <= 8:
                findings.append(
                    Finding(
                        kind="instruction-gap",
                        rule=decision.gap.rule,
                        fen=board.fen(),
                        memory="mode=start",
                        quotation=decision.gap.quotation,
                        detail=decision.gap.detail,
                    )
                )
            continue
        starred_multi = star_findings(board, Memory(), decision)
        if starred_multi:
            multi += len(starred_multi)
            findings.extend(starred_multi[:1])
    print(f"random starts checked={checked} gaps={gaps} star-mismatches={multi}")
    return findings


def probe_approach_undefined(n: int = 400, seed: int = 7) -> list[Finding]:
    """Resume rank or file play from random KRK positions and count 2.R6 / 2.F6 gaps."""
    rng = random.Random(seed)
    findings: list[Finding] = []
    counts = {"rank-gap-2.R6": 0, "file-gap-2.F6": 0, "rank-other": 0, "file-other": 0, "rank-ok": 0, "file-ok": 0}
    checked = 0
    while checked < n:
        squares = rng.sample(list(chess.SQUARES), 3)
        board = make_krk(squares[0], squares[1], squares[2])
        if not board.is_valid():
            continue
        checked += 1
        for axis, key in ((RANK, "rank"), (FILE, "file")):
            mode = "from:2.R1" if axis == RANK else "from:2.F1"
            memory = Memory(mode=mode, phase=2, direction=axis)
            decision = select(board, memory)
            if decision.gap and decision.gap.rule in ("2.R6", "2.F6"):
                counts[f"{key}-gap-2.{'R' if axis == RANK else 'F'}6"] += 1
                if counts[f"{key}-gap-2.{'R' if axis == RANK else 'F'}6"] <= 5:
                    findings.append(
                        Finding(
                            kind="instruction-gap",
                            rule=decision.gap.rule,
                            fen=board.fen(),
                            memory=memory.label(),
                            quotation=decision.gap.quotation,
                            detail=decision.gap.detail,
                        )
                    )
            elif decision.gap:
                counts[f"{key}-other"] += 1
                if counts[f"{key}-other"] <= 4:
                    findings.append(
                        Finding(
                            kind="instruction-gap",
                            rule=decision.gap.rule,
                            fen=board.fen(),
                            memory=memory.label(),
                            quotation=decision.gap.quotation,
                            detail=decision.gap.detail,
                        )
                    )
            else:
                counts[f"{key}-ok"] += 1
    print(f"approach sample checked={checked}", counts)
    return findings


def format_finding(finding: Finding) -> str:
    parts = [
        f"### {finding.kind} — {finding.rule}",
        "",
        f"FEN: `{finding.fen}`" if finding.fen else "FEN: (see detail)",
        "",
        f"Memory: {finding.memory or 'n/a'}",
        "",
    ]
    if finding.quotation:
        parts.append(f"Quotation: “{finding.quotation}”")
        parts.append("")
    if finding.line:
        parts.append(f"Line: {finding.line}")
        parts.append("")
    parts.append(finding.detail)
    parts.append("")
    return "\n".join(parts)


def cmd_decide(fen: str, memory_mode: str, direction: str) -> None:
    board = chess.Board(fen)
    if memory_mode == "start":
        memory = Memory()
    else:
        if not direction:
            if "2.R" in memory_mode:
                direction = RANK
            elif "2.F" in memory_mode:
                direction = FILE
        phase = 1 if memory_mode in ("resume:1.1", "enter:2") else 2
        memory = Memory(mode=memory_mode, phase=phase, direction=direction or None)
    decision = select(board, memory)
    print(board.fen())
    print(memory.label())
    if decision.gap:
        print(f"GAP {decision.gap.rule}: {decision.gap.detail}")
        if decision.gap.quotation:
            print(f"quote: {decision.gap.quotation}")
    for cand in decision.candidates:
        print(
            f"{cand.san:8} {cand.move.uci():6} {cand.rule:14} -> {cand.memory_after.label()}"
            + (f" | {cand.note}" if cand.note else "")
        )
    for gap in decision.optional_gaps:
        print(f"OPTIONAL GAP {gap.rule}: {gap.detail}")
    for finding in star_findings(board, memory, decision):
        print("STAR", finding.detail)
    for cand in decision.candidates:
        for finding in assess_candidate(board, memory, cand):
            print(finding.kind, finding.rule, finding.detail)


def cmd_play(args: argparse.Namespace) -> None:
    script = [part.strip() for part in args.black_moves.split(",") if part.strip()]
    game = play_game(
        args.fen,
        title=args.title or args.fen,
        black_policy=args.black,
        white_policy=args.white,
        max_white_moves=args.max_moves,
        scripted_black=script or None,
    )
    print(format_game(game))


def cmd_probe() -> None:
    selftest()
    print("--- phase 0 ---")
    phase0 = probe_phase0()
    print("--- forced resume edge claims ---")
    rank_findings = probe_forced_resume(RANK)
    file_findings = probe_forced_resume(FILE)
    print("--- mate trap ---")
    trap = probe_mate_trap()
    print("--- random starts ---")
    random_findings = probe_random_starts()
    print("--- approach undefined sample ---")
    approach = probe_approach_undefined()
    print("--- sample games ---")
    games = curated_games()
    for game in games:
        print(format_game(game))
        print()
    print("--- finding counts ---")
    buckets = {
        "phase0": phase0,
        "rank-resume": rank_findings,
        "file-resume": file_findings,
        "trap": trap,
        "random": random_findings,
        "approach": approach,
    }
    for name, items in buckets.items():
        kinds: dict[str, int] = {}
        for item in items:
            kinds[item.kind] = kinds.get(item.kind, 0) + 1
        print(name, kinds)


def curated_games() -> list[Game]:
    """The five lines recorded in games.md. Policies only pick among method candidates."""
    specs: list[tuple[str, str, str, str, Optional[list[str]]]] = [
        (
            "Game 1. Phase zero, corner opposition, near-stalemate shape",
            "k7/1R6/K7/8/8/8/8/8 w - - 0 1",
            "central",
            "alpha",
            None,
        ),
        (
            "Game 2. Phase zero, shared rank, farther step would leave the board",
            "5K1k/R7/8/8/8/8/8/8 w - - 0 1",
            "central",
            "alpha",
            None,
        ),
        (
            "Game 3. Phase one, three king-free edge squares, then phase two",
            "8/8/8/8/2R1K1k1/8/8/8 w - - 0 1",
            "central",
            "alpha",
            None,
        ),
        (
            "Game 4. Long defence: corner rook, then file play",
            "8/8/8/8/8/8/8/R1K1k3 w - - 0 1",
            "central",
            "alpha",
            None,
        ),
        (
            "Game 5. Mate trap; Black's reply drops the rank cage",
            "8/8/8/8/8/k7/2R5/2K5 w - - 0 1",
            "hand",
            "alpha",
            ["Ka2", "Ka1"],
        ),
    ]
    games = []
    for title, fen, black, white, script in specs:
        games.append(
            play_game(
                fen,
                title=title,
                black_policy=black,
                white_policy=white,
                max_white_moves=50,
                scripted_black=script,
                reply_note=(
                    "Black's replies in this game were chosen by hand, not by a policy. "
                    "The corner policy would play Ka4 on the first reply and would keep the rank cage. "
                    "Ka2 was chosen to follow the written branch that loses the rank cage. "
                    "White's single candidate is the method move. Every candidate is listed."
                    if script
                    else ""
                ),
            )
        )
    return games


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="KRK half-board method")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    sub.add_parser("probe")
    decide = sub.add_parser("decide")
    decide.add_argument("--fen", required=True)
    decide.add_argument("--mode", default="start")
    decide.add_argument("--direction", default="")
    play = sub.add_parser("play")
    play.add_argument("--fen", required=True)
    play.add_argument("--black", default="central", choices=("central", "escape", "corner", "alpha"))
    play.add_argument("--white", default="alpha", choices=("alpha", "rank", "file"))
    play.add_argument("--title", default="")
    play.add_argument("--max-moves", type=int, default=50)
    play.add_argument(
        "--black-moves",
        default="",
        help="Comma-separated SAN replies that override Black's policy for this transcript",
    )
    games = sub.add_parser("games")
    games.add_argument("--out", default="")
    args = parser.parse_args(argv)
    if args.cmd == "selftest":
        selftest()
    elif args.cmd == "decide":
        cmd_decide(args.fen, args.mode, args.direction)
    elif args.cmd == "play":
        cmd_play(args)
    elif args.cmd == "probe":
        cmd_probe()
    elif args.cmd == "games":
        selftest()
        text = []
        all_findings: list[Finding] = []
        for game in curated_games():
            text.append(format_game(game))
            all_findings.extend(game.findings)
        rendered = "\n".join(text)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as handle:
                handle.write(rendered)
        else:
            print(rendered)
        print(f"\n# game findings: {len(all_findings)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
