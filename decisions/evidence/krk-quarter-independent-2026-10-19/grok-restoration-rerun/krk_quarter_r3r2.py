"""KRK quarter-board method, R3-to-R2 restoration version.

This file is a separate selector. krk_quarter.py is the frozen first reading
and is not changed. Every rule and every tie is the same as that reading
except the memory stored by R3.

R3 tells the next turn to continue with R2. The shrink square is inside the
cage rectangle, so the king step removes a cage that existed before the move.
The first reading stored only whether a cage existed after the move, and R2
then returned nothing. This version remembers that pre-move cage on the R3
continuation alone. If no cage existed before the step, the flag stays as the
post-move position left it.

python-chess is used for FEN, legal moves, check, checkmate, and stalemate.
It does not choose moves and it is not used as an engine or a tablebase.

Run:
  python krk_quarter_r3r2.py --fen "FEN"
  python krk_quarter_r3r2.py --fen "FEN" --state state.json
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from typing import Any, Callable, Optional

import chess

# --- geometry ----------------------------------------------------------------

RuleFn = Callable[[chess.Board, dict], list[dict]]


def file_of(sq: int) -> int:
    return chess.square_file(sq)


def rank_of(sq: int) -> int:
    return chess.square_rank(sq)


def sq_of(file: int, rank: int) -> int:
    return chess.square(file, rank)


def name_of(sq: int) -> str:
    return chess.square_name(sq)


def parse_sq(name: str) -> int:
    return chess.parse_square(name)


def chebyshev(a: int, b: int) -> int:
    return max(abs(file_of(a) - file_of(b)), abs(rank_of(a) - rank_of(b)))


def adjacent(a: int, b: int) -> bool:
    return chebyshev(a, b) == 1


def orthogonal_step(a: int, b: int) -> bool:
    return abs(file_of(a) - file_of(b)) + abs(rank_of(a) - rank_of(b)) == 1


def king_neighbours(sq: int) -> list[int]:
    f, r = file_of(sq), rank_of(sq)
    out = []
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            nf, nr = f + df, r + dr
            if 0 <= nf <= 7 and 0 <= nr <= 7:
                out.append(sq_of(nf, nr))
    return out


def black_attacks(bk: int, sq: int) -> bool:
    return adjacent(bk, sq)


def path_clear(board: chess.Board, origin: int, dest: int) -> bool:
    """Squares strictly between origin and dest are empty. Same rank or file."""
    df = file_of(dest) - file_of(origin)
    dr = rank_of(dest) - rank_of(origin)
    if df != 0 and dr != 0:
        return False
    steps = max(abs(df), abs(dr))
    if steps <= 1:
        return True
    sf = 0 if df == 0 else (1 if df > 0 else -1)
    sr = 0 if dr == 0 else (1 if dr > 0 else -1)
    f, r = file_of(origin), rank_of(origin)
    for i in range(1, steps):
        if board.piece_at(sq_of(f + sf * i, r + sr * i)) is not None:
            return False
    return True


def crosses_coord(start: int, dest: int, line: int) -> bool:
    """Destination lies on `line` or on the far side of it.

    Leaving a line the piece already stands on is not crossing.
    Landing on the line is crossing.
    """
    if start == dest:
        return False
    if dest == line:
        return True
    if start == line:
        return False
    return (start < line < dest) or (dest < line < start)


def rook_crosses_black(
    origin: int,
    dest: int,
    bk: int,
    *,
    ranks: bool,
    files: bool,
) -> bool:
    """Whether a rook slide crosses Black's rank and/or file.

    A horizontal slide is compared with Black's file. It also counts as
    crossing Black's rank when the whole slide travels on that rank, if
    `ranks` is set. A vertical slide is symmetric.
    """
    of, orr = file_of(origin), rank_of(origin)
    df, dr = file_of(dest), rank_of(dest)
    bf, br = file_of(bk), rank_of(bk)
    horizontal = orr == dr and of != df
    vertical = of == df and orr != dr
    if horizontal:
        if files and crosses_coord(of, df, bf):
            return True
        if ranks and orr == br:
            return True
        return False
    if vertical:
        if ranks and crosses_coord(orr, dr, br):
            return True
        if files and of == bf:
            return True
        return False
    return True


def passes_coord(start: int, dest: int, limit: int) -> bool:
    """True when `limit` lies strictly between start and dest. Landing is not passing."""
    if start == dest:
        return False
    return (start < limit < dest) or (dest < limit < start)


def toward(start: int, dest: int, target: int) -> bool:
    return abs(dest - target) < abs(start - target)


# --- position ----------------------------------------------------------------

CORNERS = (chess.A1, chess.A8, chess.H1, chess.H8)

Q1_KING = {
    chess.A1: {parse_sq("a3"), parse_sq("c1")},
    chess.H1: {parse_sq("h3"), parse_sq("f1")},
    chess.A8: {parse_sq("a6"), parse_sq("c8")},
    chess.H8: {parse_sq("h6"), parse_sq("f8")},
}

Q2_DIAGONAL = {
    chess.A1: parse_sq("c3"),
    chess.H1: parse_sq("f3"),
    chess.A8: parse_sq("c6"),
    chess.H8: parse_sq("f6"),
}

Q2_KNIGHT = {
    chess.A1: {parse_sq("b3"), parse_sq("c2")},
    chess.H1: {parse_sq("g3"), parse_sq("f2")},
    chess.A8: {parse_sq("b6"), parse_sq("c7")},
    chess.H8: {parse_sq("g6"), parse_sq("f7")},
}

Q3_KING = {
    # Black one square from a corner along an edge: (opposition, knight post).
    parse_sq("b1"): (parse_sq("b3"), parse_sq("c3")),
    parse_sq("a2"): (parse_sq("c2"), parse_sq("c3")),
    parse_sq("g1"): (parse_sq("g3"), parse_sq("f3")),
    parse_sq("h2"): (parse_sq("f2"), parse_sq("f3")),
    parse_sq("b8"): (parse_sq("b6"), parse_sq("c6")),
    parse_sq("a7"): (parse_sq("c7"), parse_sq("c6")),
    parse_sq("g8"): (parse_sq("g6"), parse_sq("f6")),
    parse_sq("h7"): (parse_sq("f7"), parse_sq("f6")),
}

# Knight-move squares inward from each board corner, as (square, square).
CORNER_KNIGHT = {
    chess.A1: (parse_sq("b3"), parse_sq("c2")),
    chess.H1: (parse_sq("g3"), parse_sq("f2")),
    chess.A8: (parse_sq("b6"), parse_sq("c7")),
    chess.H8: (parse_sq("g6"), parse_sq("f7")),
}

GLOSS = {
    "Q1": "Corner opposition. Mating task, at most three White moves.",
    "Q2": "Corner diagonal or knight-distance post. Mating task, at most three White moves.",
    "Q3": "Beside the corner. Mating task, at most three White moves.",
    "C1": "Corner opposition. Follow Q1, the mating task.",
    "C2": "Move the rook to a guarded square, building a cage.",
    "C3": "Move the rook to a guarded square.",
    "C4": "Play the first move of a two-move route to a guarded square.",
    "B1": "Corner opposition. Follow Q1, the mating task.",
    "B2": "Move the rook to a guarded square which builds a cage.",
    "B3": "Move the king to a square that guards the rook and creates a cage.",
    "B4": "Move the rook one square perpendicular to the line shared with the king.",
    "R1": "Move the rook to a guarded square that creates the smallest strict shrink without crossing Black.",
    "R2": "Move the rook to a guarded square that re-establishes a cage.",
    "R3": "Move the king onto a shrink target.",
    "R4": "Sidestep to another square that guards the rook and stays next to the attacked shrink target.",
    "R5": "Move the king orthogonally to a square that guards the rook.",
    "FR1": "Shrink the rook along its rank toward Black, not passing the final rook target.",
    "FR2": "Move the king onto the final king target.",
    "FR3": "Kings oppose on a file. Move the king onto the rook's file, guarding the rook.",
    "FR4": "Move the king to the nearest guarding square outside the cage.",
    "FF1": "Shrink the rook along its file toward Black, not passing the final rook target.",
    "FF2": "Move the king onto the final king target.",
    "FF3": "Kings oppose on a rank. Move the king onto the rook's rank, guarding the rook.",
    "FF4": "Move the king to the nearest guarding square outside the cage.",
    "MR1": "Black is in the target corner. Move the rook onto that edge rank.",
    "MR2": "Wait: move the rook one square along its file away from the edge.",
    "MF1": "Black is in the target corner. Move the rook onto that edge file.",
    "MF2": "Wait: move the rook one square along its rank away from the edge.",
    "mate": "Continue the mating task within the moves still left.",
}


def initial_state() -> dict:
    return {
        "mode": "start",
        "phase": None,
        "rule": None,
        "mate_remaining": None,
        "targets": None,
        "had_cage": False,
    }


def normalize_state(raw: Optional[dict]) -> dict:
    state = initial_state()
    if not raw:
        return state
    state.update(copy.deepcopy(raw))
    return state


def pieces(board: chess.Board) -> tuple[int, int, int]:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1:
        raise ValueError("expected one white king, one white rook, and one black king")
    return wk, rooks[0], bk


def validate_board(board: chess.Board) -> None:
    if board.turn != chess.WHITE:
        raise ValueError("the method is applied on White's turn")
    occupied = list(board.piece_map().items())
    kinds = []
    for sq, piece in occupied:
        kinds.append((piece.color, piece.piece_type))
    expected = {
        (chess.WHITE, chess.KING),
        (chess.WHITE, chess.ROOK),
        (chess.BLACK, chess.KING),
    }
    if len(occupied) != 3 or set(kinds) != expected:
        raise ValueError("expected exactly White king, White rook, and Black king")
    wk, _wr, bk = pieces(board)
    if adjacent(wk, bk):
        raise ValueError("kings are adjacent; the position is illegal")
    # White to move while Black is in check is an illegal FEN.
    if board.status() & chess.STATUS_OPPOSITE_CHECK:
        raise ValueError("Black is in check and it is White's turn; the position is illegal")


class Cage:
    def __init__(self, corner: int, flo: int, fhi: int, rlo: int, rhi: int, rook: int):
        self.corner = corner
        self.flo = flo
        self.fhi = fhi
        self.rlo = rlo
        self.rhi = rhi
        self.size = (fhi - flo + 1) * (rhi - rlo + 1)
        rf, rr = file_of(rook), rank_of(rook)
        width = fhi - flo + 1
        height = rhi - rlo + 1
        self.one_line = width == 2 or height == 2
        self.rank_cage = False
        self.file_cage = False
        if height == 2:
            other_rank = rlo if rlo != rr else rhi
            if other_rank in (0, 7) and abs(other_rank - rr) == 1:
                self.rank_cage = True
                self.confined_rank = other_rank
            else:
                self.confined_rank = None
        else:
            self.confined_rank = None
        if width == 2:
            other_file = flo if flo != rf else fhi
            if other_file in (0, 7) and abs(other_file - rf) == 1:
                self.file_cage = True
                self.confined_file = other_file
            else:
                self.confined_file = None
        else:
            self.confined_file = None

    def contains(self, sq: int) -> bool:
        f, r = file_of(sq), rank_of(sq)
        return self.flo <= f <= self.fhi and self.rlo <= r <= self.rhi

    def confinement(self, rook: int) -> list[int]:
        rf, rr = file_of(rook), rank_of(rook)
        out = []
        for f in range(self.flo, self.fhi + 1):
            for r in range(self.rlo, self.rhi + 1):
                if f != rf and r != rr:
                    out.append(sq_of(f, r))
        return out

    def to_dict(self) -> dict:
        return {
            "corner": name_of(self.corner),
            "files": f"{chess.FILE_NAMES[self.flo]}-{chess.FILE_NAMES[self.fhi]}",
            "ranks": f"{self.rlo + 1}-{self.rhi + 1}",
            "size": self.size,
            "one_line": self.one_line,
            "rank_cage": self.rank_cage,
            "file_cage": self.file_cage,
        }


def find_cage(board: chess.Board) -> Optional[Cage]:
    wk, wr, bk = pieces(board)
    found: list[Cage] = []
    for corner in CORNERS:
        flo = min(file_of(wr), file_of(corner))
        fhi = max(file_of(wr), file_of(corner))
        rlo = min(rank_of(wr), rank_of(corner))
        rhi = max(rank_of(wr), rank_of(corner))
        bf, br = file_of(bk), rank_of(bk)
        if not (flo <= bf <= fhi and rlo <= br <= rhi):
            continue
        if bf == file_of(wr) or br == rank_of(wr):
            continue
        if flo <= file_of(wk) <= fhi and rlo <= rank_of(wk) <= rhi:
            continue
        found.append(Cage(corner, flo, fhi, rlo, rhi, wr))
    if len(found) > 1:
        # Off the rook's rank and file, the four corner-rectangles are disjoint.
        raise RuntimeError("more than one cage; the definition does not say which")
    return found[0] if found else None


def shrink_targets(wr: int, bk: int) -> list[int]:
    rf, rr = file_of(wr), rank_of(wr)
    bf, br = file_of(bk), rank_of(bk)
    if bf == rf or br == rr:
        return []
    toward_rank = rr + (1 if br > rr else -1)
    toward_file = rf + (1 if bf > rf else -1)
    return [sq_of(rf, toward_rank), sq_of(toward_file, rr)]


def q1_applies(wk: int, bk: int) -> bool:
    return bk in Q1_KING and wk in Q1_KING[bk]


def q2_applies(wk: int, bk: int) -> bool:
    return bk in Q2_DIAGONAL and (wk == Q2_DIAGONAL[bk] or wk in Q2_KNIGHT[bk])


def q3_applies(wk: int, bk: int) -> bool:
    if bk not in Q3_KING:
        return False
    opposition, knight = Q3_KING[bk]
    return wk == opposition or wk == knight


def connected(wk: int, wr: int) -> bool:
    return adjacent(wk, wr)


def guards_rook(sq: int, wr: int) -> bool:
    return adjacent(sq, wr)


def compute_targets(board: chess.Board) -> tuple[Optional[dict], Optional[str]]:
    """Snapshot final targets when the king and rook are connected and the
    cage is a rank cage or a file cage.

    A rectangle from the rook to a board corner confines Black to one line
    only when that line is an edge rank or an edge file, so every one-line
    cage is a rank cage, a file cage, or both.
    """
    wk, wr, bk = pieces(board)
    if not connected(wk, wr):
        return None, None
    cage = find_cage(board)
    if cage is None or not (cage.rank_cage or cage.file_cage):
        return None, None
    note = None
    if cage.rank_cage and cage.file_cage:
        kind = "rank"
        note = (
            "The cage meets both the rank-cage and the file-cage definitions. "
            "Rank-cage targets were fixed. File-cage targets would swap the two squares."
        )
    elif cage.rank_cage:
        kind = "rank"
    else:
        kind = "file"
    bf, br = file_of(bk), rank_of(bk)
    rf, rr = file_of(wr), rank_of(wr)
    if kind == "rank":
        edge_rank = cage.confined_rank
        edge_file = 0 if bf < rf else 7
    else:
        edge_file = cage.confined_file
        edge_rank = 0 if br < rr else 7
    corner = sq_of(edge_file, edge_rank)
    n1, n2 = CORNER_KNIGHT[corner]
    if kind == "rank":
        if rank_of(n1) == rr:
            rook_t, king_t = n1, n2
        elif rank_of(n2) == rr:
            rook_t, king_t = n2, n1
        else:
            return None, "Knight squares from the target corner do not meet the rook's rank."
    else:
        if file_of(n1) == rf:
            rook_t, king_t = n1, n2
        elif file_of(n2) == rf:
            rook_t, king_t = n2, n1
        else:
            return None, "Knight squares from the target corner do not meet the rook's file."
    if kind == "rank":
        step = 1 if rf > edge_file else -1
        other = sq_of(edge_file + step, edge_rank)
    else:
        step = 1 if rr > edge_rank else -1
        other = sq_of(edge_file, edge_rank + step)
    edges = sorted([name_of(corner), name_of(other)])
    targets = {
        "kind": kind,
        "corner": name_of(corner),
        "rook": name_of(rook_t),
        "king": name_of(king_t),
        "edges": edges,
        "ambiguous_both": cage.rank_cage and cage.file_cage,
    }
    return targets, note


def is_final_cage(board: chess.Board, targets: Optional[dict]) -> bool:
    if not targets:
        return False
    wk, wr, bk = pieces(board)
    if wk != parse_sq(targets["king"]) or wr != parse_sq(targets["rook"]):
        return False
    cage = find_cage(board)
    if cage is None:
        return False
    confined = {name_of(sq) for sq in cage.confinement(wr)}
    return confined == set(targets["edges"]) and name_of(bk) in confined


def position_summary(board: chess.Board, state: dict) -> dict:
    wk, wr, bk = pieces(board)
    cage = find_cage(board)
    targets_now = shrink_targets(wr, bk)
    return {
        "white_king": name_of(wk),
        "white_rook": name_of(wr),
        "black_king": name_of(bk),
        "connected": connected(wk, wr),
        "q1": q1_applies(wk, bk),
        "q2": q2_applies(wk, bk),
        "q3": q3_applies(wk, bk),
        "cage": None if cage is None else cage.to_dict(),
        "shrink_targets": [name_of(sq) for sq in targets_now],
        "cage_was_lost": bool(state.get("had_cage")) and cage is None,
        "targets": state.get("targets"),
        "final_cage": is_final_cage(board, state.get("targets")),
    }


# --- mating task -------------------------------------------------------------

def is_draw(board: chess.Board) -> bool:
    if board.is_stalemate() or board.is_insufficient_material():
        return True
    if board.halfmove_clock >= 100:
        return True
    if board.is_repetition(3):
        return True
    return False


def _mate_cache_key(board: chess.Board, white_left: int, tag: str) -> tuple:
    # FEN includes side to move and the half-move clock. python-chess 1.11
    # has no public transposition_key.
    return (tag, board.fen(), white_left)


def white_can_force(board: chess.Board, white_left: int, cache: dict) -> bool:
    """White to move can force checkmate in at most `white_left` White moves."""
    if white_left <= 0 or is_draw(board):
        return False
    key = _mate_cache_key(board, white_left, "w")
    if key in cache:
        return cache[key]
    moves = list(board.legal_moves)
    moves.sort(key=lambda m: not board.gives_check(m))
    found = False
    for move in moves:
        board.push(move)
        if board.is_checkmate() or black_cannot_escape(board, white_left - 1, cache):
            found = True
        board.pop()
        if found:
            break
    cache[key] = found
    return found


def black_cannot_escape(board: chess.Board, white_left: int, cache: dict) -> bool:
    """Black to move. Every defence still loses within `white_left` White moves."""
    if board.is_checkmate():
        return True
    if is_draw(board):
        return False
    key = _mate_cache_key(board, white_left, "b")
    if key in cache:
        return cache[key]
    moves = list(board.legal_moves)
    if not moves:
        cache[key] = False
        return False
    for move in moves:
        board.push(move)
        holds = white_can_force(board, white_left, cache)
        board.pop()
        if not holds:
            cache[key] = False
            return False
    cache[key] = True
    return True


def forcing_moves(board: chess.Board, white_left: int) -> list[chess.Move]:
    """Every legal White move that forces mate within the remaining budget.

    Fastest mate is not required. The written limit is "at most three".
    """
    cache: dict = {}
    found = []
    for move in board.legal_moves:
        board.push(move)
        ok = board.is_checkmate() or black_cannot_escape(board, white_left - 1, cache)
        board.pop()
        if ok:
            found.append(move)
    return found


# --- rule support ------------------------------------------------------------

def legal_king_destinations(board: chess.Board, wk: int) -> list[int]:
    return [m.to_square for m in board.legal_moves if m.from_square == wk]


def legal_rook_destinations(board: chess.Board, wr: int) -> list[int]:
    return [m.to_square for m in board.legal_moves if m.from_square == wr]


def move_of(origin: int, dest: int) -> chess.Move:
    return chess.Move(origin, dest)


def continuation_text(state: dict, *, checkmate: bool = False) -> str:
    if checkmate:
        return "checkmate"
    mode = state["mode"]
    if mode == "mate":
        n = state["mate_remaining"]
        return f"after Black, continue the mating task ({n} White moves left in the whole task)"
    if mode == "proceed":
        return f"after Black, proceed to phase {state['phase']}"
    if mode == "continue":
        return f"after Black, continue with {state['rule']}"
    if mode == "b4_after":
        return "after Black, proceed to phase 3 if there is a cage; otherwise continue with B1"
    if mode == "done":
        return "the rule ends here"
    if mode == "no_continuation":
        return "the rule gives no continuation from the resulting position"
    return mode


def stamp_after(
    board: chess.Board,
    move: chess.Move,
    state: dict,
    *,
    mode: str,
    phase: Optional[int] = None,
    rule: Optional[str] = None,
    mate_remaining: Optional[int] = None,
) -> tuple[dict, bool, Optional[str]]:
    """State to remember after this White move, before Black replies.

    Targets already fixed stay fixed. If this move is the first time the king
    and rook are connected in a rank or file cage, the targets are fixed now.
    """
    board.push(move)
    try:
        checkmate = board.is_checkmate()
        cage = None if checkmate else find_cage(board)
        new_state = copy.deepcopy(state)
        new_state["mode"] = "done" if checkmate and mode == "done" else mode
        new_state["phase"] = phase
        new_state["rule"] = rule
        new_state["mate_remaining"] = mate_remaining
        new_state["had_cage"] = cage is not None
        note = None
        if new_state["targets"] is None and not checkmate:
            targets, note = compute_targets(board)
            if targets is not None:
                new_state["targets"] = targets
        if checkmate:
            new_state["mode"] = "done"
            new_state["phase"] = None
            new_state["rule"] = None
            new_state["mate_remaining"] = 0
        return new_state, checkmate, note
    finally:
        board.pop()


def candidate(
    board: chess.Board,
    move: chess.Move,
    state: dict,
    rule: str,
    *,
    mode: str,
    phase: Optional[int] = None,
    next_rule: Optional[str] = None,
    mate_remaining: Optional[int] = None,
    task: Optional[str] = None,
) -> dict:
    new_state, checkmate, note = stamp_after(
        board,
        move,
        state,
        mode=mode,
        phase=phase,
        rule=next_rule,
        mate_remaining=mate_remaining,
    )
    item = {
        "uci": move.uci(),
        "san": board.san(move),
        "rule": rule,
        "gloss": GLOSS.get(rule, ""),
        "continuation": continuation_text(new_state, checkmate=checkmate),
        "checkmate": checkmate,
        "state": new_state,
    }
    if task:
        item["task"] = task
    if note:
        item["note"] = note
    return item


def sort_candidates(cands: list[dict]) -> list[dict]:
    return sorted(cands, key=lambda c: c["uci"])


def first_rule(
    board: chess.Board,
    state: dict,
    rules: list[tuple[str, Callable[[], list[dict]]]],
) -> tuple[list[dict], list[dict]]:
    trace = []
    for rule_id, fn in rules:
        found = fn()
        trace.append({"rule": rule_id, "candidates": len(found)})
        if found:
            return sort_candidates(found), trace
    return [], trace


# --- phases ------------------------------------------------------------------

def mating_candidates(board: chess.Board, state: dict, remaining: int, rule: str) -> list[dict]:
    moves = forcing_moves(board, remaining)
    out = []
    for move in moves:
        out.append(
            candidate(
                board,
                move,
                state,
                rule,
                mode="mate",
                mate_remaining=remaining - 1,
                task="mating task",
            )
        )
    return out


def phase_zero(board: chess.Board, state: dict) -> tuple[list[dict], list[dict], bool]:
    """Return candidates, trace, and whether a mating task was started.

    Q1, Q2, and Q3 are conditions, not ordinary move generators. When one
    applies, the mating task has started and a later Q rule is not tried,
    even if the search finds no mate.
    """
    wk, _, bk = pieces(board)
    if q1_applies(wk, bk):
        found = mating_candidates(board, state, 3, "Q1")
        return found, [{"rule": "Q1", "candidates": len(found), "started": True}], True
    if q2_applies(wk, bk):
        found = mating_candidates(board, state, 3, "Q2")
        return found, [{"rule": "Q2", "candidates": len(found), "started": True}], True
    if q3_applies(wk, bk):
        found = mating_candidates(board, state, 3, "Q3")
        return found, [{"rule": "Q3", "candidates": len(found), "started": True}], True
    trace = [
        {"rule": "Q1", "candidates": 0},
        {"rule": "Q2", "candidates": 0},
        {"rule": "Q3", "candidates": 0},
    ]
    return [], trace, False


def rule_c2(board: chess.Board, state: dict) -> list[dict]:
    wk, wr, _ = pieces(board)
    out = []
    for dest in legal_rook_destinations(board, wr):
        if not guards_rook(dest, wk):
            continue
        move = move_of(wr, dest)
        board.push(move)
        built = find_cage(board) is not None
        board.pop()
        if built:
            out.append(candidate(board, move, state, "C2", mode="proceed", phase=3))
    return out


def rule_c3(board: chess.Board, state: dict) -> list[dict]:
    wk, wr, _ = pieces(board)
    out = []
    for dest in legal_rook_destinations(board, wr):
        if guards_rook(dest, wk):
            out.append(candidate(board, move_of(wr, dest), state, "C3", mode="proceed", phase=2))
    return out


def one_rook_move_away(board: chess.Board, wr: int, dest: int) -> bool:
    if file_of(wr) != file_of(dest) and rank_of(wr) != rank_of(dest):
        return False
    if dest == wr:
        return False
    piece = board.piece_at(dest)
    if piece is not None and piece.piece_type == chess.KING and piece.color == chess.WHITE:
        return False
    return path_clear(board, wr, dest)


def rule_c4(board: chess.Board, state: dict) -> list[dict]:
    """Two-move preparation.

    "One rook move away" is geometric: same rank or file and a clear path,
    whether or not that move is legal. If any guarded square is one rook
    move away, this rule supplies nothing.
    """
    wk, wr, bk = pieces(board)
    guarded = [sq for sq in king_neighbours(wk) if sq != wr]
    if any(one_rook_move_away(board, wr, sq) for sq in guarded):
        return []
    firsts: dict[int, str] = {}
    for target in guarded:
        if board.piece_at(target) is not None:
            continue
        if file_of(target) == file_of(wr) or rank_of(target) == rank_of(wr):
            continue
        intermediates = [
            sq_of(file_of(wr), rank_of(target)),  # first along a file
            sq_of(file_of(target), rank_of(wr)),  # first along a rank
        ]
        for mid in intermediates:
            if board.piece_at(mid) is not None:
                continue
            if black_attacks(bk, mid):
                continue
            if not path_clear(board, wr, mid):
                continue
            if not path_clear(board, mid, target):
                continue
            move = move_of(wr, mid)
            if move not in board.legal_moves:
                continue
            firsts.setdefault(mid, name_of(target))
    out = []
    for mid in firsts:
        out.append(candidate(board, move_of(wr, mid), state, "C4", mode="continue", next_rule="C1"))
    return out


def play_c_from(board: chess.Board, state: dict, start: str) -> tuple[list[dict], list[dict]]:
    wk, _, bk = pieces(board)
    # C1 starts the mating task. An empty search does not fall through to C2.
    if start == "C1" and q1_applies(wk, bk):
        found = mating_candidates(board, state, 3, "C1")
        return found, [{"rule": "C1", "candidates": len(found), "started": True}]
    order = ["C1", "C2", "C3", "C4"]
    specs = {
        "C1": lambda: [],
        "C2": lambda: rule_c2(board, state),
        "C3": lambda: rule_c3(board, state),
        "C4": lambda: rule_c4(board, state),
    }
    rules = [(rid, specs[rid]) for rid in order[order.index(start) :]]
    return first_rule(board, state, rules)


def rule_b2(board: chess.Board, state: dict) -> list[dict]:
    wk, wr, _ = pieces(board)
    out = []
    for dest in legal_rook_destinations(board, wr):
        if not guards_rook(dest, wk):
            continue
        move = move_of(wr, dest)
        board.push(move)
        built = find_cage(board) is not None
        board.pop()
        if built:
            out.append(candidate(board, move, state, "B2", mode="proceed", phase=3))
    return out


def rule_b3(board: chess.Board, state: dict) -> list[dict]:
    wk, wr, _ = pieces(board)
    out = []
    for dest in legal_king_destinations(board, wk):
        if not guards_rook(dest, wr):
            continue
        move = move_of(wk, dest)
        board.push(move)
        built = find_cage(board) is not None
        board.pop()
        if built:
            out.append(candidate(board, move, state, "B3", mode="proceed", phase=3))
    return out


def rule_b4(board: chess.Board, state: dict) -> list[dict]:
    wk, wr, _ = pieces(board)
    kf, kr = file_of(wk), rank_of(wk)
    rf, rr = file_of(wr), rank_of(wr)
    dests = []
    if kr == rr and kf != rf:
        for dr in (-1, 1):
            nr = rr + dr
            if 0 <= nr <= 7:
                dests.append(sq_of(rf, nr))
    elif kf == rf and kr != rr:
        for df in (-1, 1):
            nf = rf + df
            if 0 <= nf <= 7:
                dests.append(sq_of(nf, rr))
    legal = set(legal_rook_destinations(board, wr))
    out = []
    for dest in dests:
        if dest in legal:
            out.append(
                candidate(board, move_of(wr, dest), state, "B4", mode="b4_after")
            )
    return out


def play_b_from(board: chess.Board, state: dict, start: str) -> tuple[list[dict], list[dict]]:
    wk, _, bk = pieces(board)
    if start == "B1" and q1_applies(wk, bk):
        found = mating_candidates(board, state, 3, "B1")
        return found, [{"rule": "B1", "candidates": len(found), "started": True}]
    order = ["B1", "B2", "B3", "B4"]
    specs = {
        "B1": lambda: [],
        "B2": lambda: rule_b2(board, state),
        "B3": lambda: rule_b3(board, state),
        "B4": lambda: rule_b4(board, state),
    }
    rules = [(rid, specs[rid]) for rid in order[order.index(start) :]]
    return first_rule(board, state, rules)


def qualifying_shrinks(
    board: chess.Board,
    *,
    ranks: bool,
    files: bool,
) -> list[tuple[chess.Move, int]]:
    """Legal rook moves to a guarded square that make a strictly smaller cage."""
    wk, wr, bk = pieces(board)
    cage = find_cage(board)
    if cage is None:
        return []
    out = []
    for dest in legal_rook_destinations(board, wr):
        if not guards_rook(dest, wk):
            continue
        if rook_crosses_black(wr, dest, bk, ranks=ranks, files=files):
            continue
        move = move_of(wr, dest)
        board.push(move)
        new_cage = find_cage(board)
        board.pop()
        if new_cage is not None and new_cage.size < cage.size:
            out.append((move, new_cage.size))
    return out


def rule_r1(board: chess.Board, state: dict) -> list[dict]:
    shrinks = qualifying_shrinks(board, ranks=True, files=True)
    if not shrinks:
        return []
    smallest = min(size for _, size in shrinks)
    out = []
    for move, size in shrinks:
        if size != smallest:
            continue
        new_state, checkmate, note = stamp_after(board, move, state, mode="continue", rule="R1")
        # The rank/file test is applied to the position after the move, before Black.
        board.push(move)
        try:
            cage = None if checkmate else find_cage(board)
            edge = cage is not None and (cage.rank_cage or cage.file_cage)
        finally:
            board.pop()
        if edge and not checkmate:
            new_state["mode"] = "proceed"
            new_state["phase"] = 4
            new_state["rule"] = None
        item = {
            "uci": move.uci(),
            "san": board.san(move),
            "rule": "R1",
            "gloss": GLOSS["R1"],
            "continuation": continuation_text(new_state, checkmate=checkmate),
            "checkmate": checkmate,
            "state": new_state,
            "cage_size": size,
        }
        if note:
            item["note"] = note
        out.append(item)
    return out


def rule_r2(board: chess.Board, state: dict) -> list[dict]:
    if not state.get("had_cage"):
        return []
    if find_cage(board) is not None:
        return []
    wk, wr, _ = pieces(board)
    out = []
    for dest in legal_rook_destinations(board, wr):
        if not guards_rook(dest, wk):
            continue
        move = move_of(wr, dest)
        board.push(move)
        restored = find_cage(board) is not None
        board.pop()
        if not restored:
            continue
        new_state, checkmate, note = stamp_after(board, move, state, mode="continue", rule="R1")
        board.push(move)
        try:
            cage = None if checkmate else find_cage(board)
            edge = cage is not None and (cage.rank_cage or cage.file_cage)
        finally:
            board.pop()
        if edge and not checkmate:
            new_state["mode"] = "proceed"
            new_state["phase"] = 4
            new_state["rule"] = None
        item = {
            "uci": move.uci(),
            "san": board.san(move),
            "rule": "R2",
            "gloss": GLOSS["R2"],
            "continuation": continuation_text(new_state, checkmate=checkmate),
            "checkmate": checkmate,
            "state": new_state,
        }
        if note:
            item["note"] = note
        out.append(item)
    return out


def rule_r3(board: chess.Board, state: dict) -> list[dict]:
    """King onto a shrink target, then continue with R2.

    A shrink square lies inside the rectangle. Stepping there removes a cage
    that existed before the move. The stored flag remembers that pre-move
    cage so R2 can restore it after Black replies. A step from a position
    that had no cage leaves the post-move flag unchanged.
    """
    wk, wr, bk = pieces(board)
    legal = set(legal_king_destinations(board, wk))
    cage_before = find_cage(board) is not None
    out = []
    for target in shrink_targets(wr, bk):
        if target not in legal:
            continue
        item = candidate(board, move_of(wk, target), state, "R3", mode="continue", next_rule="R2")
        if cage_before:
            item["state"]["had_cage"] = True
        out.append(item)
    return out


def rule_r4(board: chess.Board, state: dict) -> list[dict]:
    """Chosen reading of "the other square".

    The king already guards the rook and stands at king distance one from a
    shrink target that Black attacks. Move to any other legal square that
    also guards the rook and is at king distance one from that same target.
    """
    wk, wr, bk = pieces(board)
    if not connected(wk, wr):
        return []
    legal = set(legal_king_destinations(board, wk))
    dests = []
    for target in shrink_targets(wr, bk):
        if chebyshev(wk, target) != 1:
            continue
        if not black_attacks(bk, target):
            continue
        for dest in king_neighbours(target):
            if dest == target or dest == wk:
                continue
            if dest not in legal:
                continue
            if not guards_rook(dest, wr):
                continue
            if chebyshev(dest, target) != 1:
                continue
            dests.append(dest)
    out = []
    seen = set()
    for dest in dests:
        if dest in seen:
            continue
        seen.add(dest)
        out.append(candidate(board, move_of(wk, dest), state, "R4", mode="continue", next_rule="R1"))
    return out


def rule_r5(board: chess.Board, state: dict) -> list[dict]:
    """The king steps orthogonally onto a square next to the rook.

    "Orthogonally" modifies the move. The destination may touch the rook
    diagonally. Every such legal step is a candidate.
    """
    wk, wr, _ = pieces(board)
    out = []
    for dest in legal_king_destinations(board, wk):
        if orthogonal_step(wk, dest) and guards_rook(dest, wr):
            out.append(
                candidate(board, move_of(wk, dest), state, "R5", mode="continue", next_rule="R1")
            )
    return out


def play_r_from(board: chess.Board, state: dict, start: str) -> tuple[list[dict], list[dict]]:
    order = ["R1", "R2", "R3", "R4", "R5"]
    specs = {
        "R1": lambda: rule_r1(board, state),
        "R2": lambda: rule_r2(board, state),
        "R3": lambda: rule_r3(board, state),
        "R4": lambda: rule_r4(board, state),
        "R5": lambda: rule_r5(board, state),
    }
    rules = [(rid, specs[rid]) for rid in order[order.index(start) :]]
    return first_rule(board, state, rules)


def directed_shrinks(
    board: chess.Board,
    state: dict,
    *,
    along_rank: bool,
) -> list[tuple[chess.Move, int]]:
    """FR1 / FF1 qualifiers, tagged with distance travelled."""
    targets = state.get("targets")
    if not targets:
        return []
    wk, wr, bk = pieces(board)
    rook_target = parse_sq(targets["rook"])
    if wr == rook_target:
        return []
    cage = find_cage(board)
    if cage is None:
        return []
    if along_rank:
        axis_start = file_of(wr)
        axis_bk = file_of(bk)
        axis_limit = file_of(rook_target)
        same_line = lambda dest: rank_of(dest) == rank_of(wr) and file_of(dest) != file_of(wr)
        crosses = lambda dest: rook_crosses_black(wr, dest, bk, ranks=False, files=True)
        coord = file_of
    else:
        axis_start = rank_of(wr)
        axis_bk = rank_of(bk)
        axis_limit = rank_of(rook_target)
        same_line = lambda dest: file_of(dest) == file_of(wr) and rank_of(dest) != rank_of(wr)
        crosses = lambda dest: rook_crosses_black(wr, dest, bk, ranks=True, files=False)
        coord = rank_of
    out = []
    for dest in legal_rook_destinations(board, wr):
        if not same_line(dest):
            continue
        if not guards_rook(dest, wk):
            continue
        if not toward(axis_start, coord(dest), axis_bk):
            continue
        if crosses(dest):
            continue
        if passes_coord(axis_start, coord(dest), axis_limit):
            continue
        move = move_of(wr, dest)
        board.push(move)
        new_cage = find_cage(board)
        board.pop()
        if new_cage is None or new_cage.size >= cage.size:
            continue
        out.append((move, abs(coord(dest) - axis_start)))
    return out


def rule_shrink_final(board: chess.Board, state: dict, *, along_rank: bool, rule: str, nxt: str) -> list[dict]:
    moves = directed_shrinks(board, state, along_rank=along_rank)
    if not moves:
        return []
    farthest = max(dist for _, dist in moves)
    out = []
    for move, dist in moves:
        if dist != farthest:
            continue
        out.append(candidate(board, move, state, rule, mode="continue", next_rule=nxt))
    return out


def rule_build_final(board: chess.Board, state: dict, rule: str) -> list[dict]:
    targets = state.get("targets")
    if not targets:
        return []
    wk, wr, _ = pieces(board)
    if wr != parse_sq(targets["rook"]):
        return []
    king_t = parse_sq(targets["king"])
    if king_t not in legal_king_destinations(board, wk):
        return []
    return [candidate(board, move_of(wk, king_t), state, rule, mode="proceed", phase=5)]


def rule_opposition_file(board: chess.Board, state: dict, rule: str, nxt: str) -> list[dict]:
    """Kings share a file with one square between them. King steps onto the rook's file, guarding it."""
    wk, wr, bk = pieces(board)
    if file_of(wk) != file_of(bk) or abs(rank_of(wk) - rank_of(bk)) != 2:
        return []
    out = []
    for dest in legal_king_destinations(board, wk):
        if file_of(dest) == file_of(wr) and guards_rook(dest, wr):
            out.append(candidate(board, move_of(wk, dest), state, rule, mode="continue", next_rule=nxt))
    return out


def rule_opposition_rank(board: chess.Board, state: dict, rule: str, nxt: str) -> list[dict]:
    wk, wr, bk = pieces(board)
    if rank_of(wk) != rank_of(bk) or abs(file_of(wk) - file_of(bk)) != 2:
        return []
    out = []
    for dest in legal_king_destinations(board, wk):
        if rank_of(dest) == rank_of(wr) and guards_rook(dest, wr):
            out.append(candidate(board, move_of(wk, dest), state, rule, mode="continue", next_rule=nxt))
    return out


def rule_approach(board: chess.Board, state: dict, rule: str, nxt: str) -> list[dict]:
    targets = state.get("targets")
    cage = find_cage(board)
    if not targets or cage is None:
        return []
    wk, wr, _ = pieces(board)
    king_t = parse_sq(targets["king"])
    pool = []
    for dest in legal_king_destinations(board, wk):
        if guards_rook(dest, wr) and not cage.contains(dest):
            pool.append(dest)
    if not pool:
        return []
    best = min(chebyshev(dest, king_t) for dest in pool)
    out = []
    for dest in pool:
        if chebyshev(dest, king_t) == best:
            out.append(candidate(board, move_of(wk, dest), state, rule, mode="continue", next_rule=nxt))
    return out


def play_f_from(board: chess.Board, state: dict, start: str) -> tuple[list[dict], list[dict]]:
    kind = (state.get("targets") or {}).get("kind")
    if kind == "rank":
        order = ["FR1", "FR2", "FR3", "FR4"]
        specs = {
            "FR1": lambda: rule_shrink_final(board, state, along_rank=True, rule="FR1", nxt="FR1"),
            "FR2": lambda: rule_build_final(board, state, "FR2"),
            "FR3": lambda: rule_opposition_file(board, state, "FR3", "FR1"),
            "FR4": lambda: rule_approach(board, state, "FR4", "FR1"),
        }
    elif kind == "file":
        order = ["FF1", "FF2", "FF3", "FF4"]
        specs = {
            "FF1": lambda: rule_shrink_final(board, state, along_rank=False, rule="FF1", nxt="FF1"),
            "FF2": lambda: rule_build_final(board, state, "FF2"),
            "FF3": lambda: rule_opposition_rank(board, state, "FF3", "FF1"),
            "FF4": lambda: rule_approach(board, state, "FF4", "FF1"),
        }
    else:
        return [], [{"rule": "phase-4", "candidates": 0, "reason": "no rank-cage or file-cage targets are fixed"}]
    if start not in order:
        return [], [{"rule": start, "candidates": 0, "reason": "rule does not belong to the fixed cage kind"}]
    rules = [(rid, specs[rid]) for rid in order[order.index(start) :]]
    return first_rule(board, state, rules)


def mate_slide(board: chess.Board, state: dict, rule: str, dest: int) -> list[dict]:
    _, wr, _ = pieces(board)
    move = move_of(wr, dest)
    if move not in board.legal_moves:
        return []
    item = candidate(board, move, state, rule, mode="done")
    if not item["checkmate"]:
        item["state"]["mode"] = "no_continuation"
        item["continuation"] = continuation_text(item["state"])
        item["note"] = f"{rule} was played and the position is not checkmate. No continuation is written."
    return [item]


def rule_mr1(board: chess.Board, state: dict) -> list[dict]:
    targets = state.get("targets") or {}
    if targets.get("kind") != "rank":
        return []
    _, wr, bk = pieces(board)
    if name_of(bk) != targets.get("corner"):
        return []
    dest = sq_of(file_of(wr), rank_of(bk))
    if dest == wr:
        return []
    return mate_slide(board, state, "MR1", dest)


def rule_mr2(board: chess.Board, state: dict) -> list[dict]:
    targets = state.get("targets") or {}
    if targets.get("kind") != "rank":
        return []
    _, wr, bk = pieces(board)
    edges = set(targets.get("edges") or [])
    corner = targets.get("corner")
    if name_of(bk) not in edges or name_of(bk) == corner:
        return []
    edge_rank = rank_of(parse_sq(corner))
    direction = 1 if edge_rank == 0 else -1
    nr = rank_of(wr) + direction
    if not 0 <= nr <= 7:
        return []
    dest = sq_of(file_of(wr), nr)
    move = move_of(wr, dest)
    if move not in board.legal_moves:
        return []
    return [candidate(board, move, state, "MR2", mode="continue", next_rule="MR1")]


def rule_mf1(board: chess.Board, state: dict) -> list[dict]:
    targets = state.get("targets") or {}
    if targets.get("kind") != "file":
        return []
    _, wr, bk = pieces(board)
    if name_of(bk) != targets.get("corner"):
        return []
    dest = sq_of(file_of(bk), rank_of(wr))
    if dest == wr:
        return []
    return mate_slide(board, state, "MF1", dest)


def rule_mf2(board: chess.Board, state: dict) -> list[dict]:
    targets = state.get("targets") or {}
    if targets.get("kind") != "file":
        return []
    _, wr, bk = pieces(board)
    edges = set(targets.get("edges") or [])
    corner = targets.get("corner")
    if name_of(bk) not in edges or name_of(bk) == corner:
        return []
    edge_file = file_of(parse_sq(corner))
    direction = 1 if edge_file == 0 else -1
    nf = file_of(wr) + direction
    if not 0 <= nf <= 7:
        return []
    dest = sq_of(nf, rank_of(wr))
    move = move_of(wr, dest)
    if move not in board.legal_moves:
        return []
    return [candidate(board, move, state, "MF2", mode="continue", next_rule="MF1")]


def play_m_from(board: chess.Board, state: dict, start: str) -> tuple[list[dict], list[dict]]:
    kind = (state.get("targets") or {}).get("kind")
    if kind == "rank":
        order = ["MR1", "MR2"]
        specs = {"MR1": lambda: rule_mr1(board, state), "MR2": lambda: rule_mr2(board, state)}
    elif kind == "file":
        order = ["MF1", "MF2"]
        specs = {"MF1": lambda: rule_mf1(board, state), "MF2": lambda: rule_mf2(board, state)}
    else:
        return [], [{"rule": "phase-5", "candidates": 0, "reason": "no fixed cage kind"}]
    if start not in order:
        return [], [{"rule": start, "candidates": 0, "reason": "rule does not belong to the fixed cage kind"}]
    rules = [(rid, specs[rid]) for rid in order[order.index(start) :]]
    return first_rule(board, state, rules)


def phase_entry(board: chess.Board, state: dict, phase: int) -> tuple[bool, str]:
    wk, wr, _ = pieces(board)
    cage = find_cage(board)
    if phase == 1:
        ok = not connected(wk, wr)
        return ok, "king and rook are connected" if not ok else ""
    if phase == 2:
        ok = cage is None
        return ok, "a cage already exists" if not ok else ""
    if phase == 3:
        ok = cage is None or not cage.one_line
        return ok, "a one-line cage already exists" if not ok else ""
    if phase == 4:
        ok = not is_final_cage(board, state.get("targets"))
        return ok, "the final cage already exists" if not ok else ""
    if phase == 5:
        ok = is_final_cage(board, state.get("targets"))
        return ok, "there is no final cage" if not ok else ""
    return False, "unknown phase"


def play_phase(board: chess.Board, state: dict, phase: int) -> tuple[list[dict], list[dict]]:
    if phase == 1:
        return play_c_from(board, state, "C1")
    if phase == 2:
        return play_b_from(board, state, "B1")
    if phase == 3:
        return play_r_from(board, state, "R1")
    if phase == 4:
        kind = (state.get("targets") or {}).get("kind")
        start = "FR1" if kind == "rank" else "FF1" if kind == "file" else "FR1"
        if kind not in ("rank", "file"):
            return [], [{
                "rule": "phase-4",
                "candidates": 0,
                "reason": (
                    "phase 4 was entered but no rank-cage or file-cage targets are fixed. "
                    "The finishing rules name those targets and do not supply another move."
                ),
            }]
        return play_f_from(board, state, start)
    if phase == 5:
        kind = (state.get("targets") or {}).get("kind")
        start = "MR1" if kind == "rank" else "MF1"
        return play_m_from(board, state, start)
    return [], []


def cascade(board: chess.Board, state: dict, start_phase: int, observations: list[str]) -> tuple[list[dict], list[dict], Optional[int]]:
    trace: list[dict] = []
    for phase in range(start_phase, 6):
        ok, why = phase_entry(board, state, phase)
        if not ok:
            observations.append(f"Phase {phase} skipped: {why}.")
            continue
        found, phase_trace = play_phase(board, state, phase)
        trace.extend(phase_trace)
        return found, trace, phase
    return [], trace, None


def continue_at(board: chess.Board, state: dict, rule: str) -> tuple[list[dict], list[dict], Optional[int]]:
    if rule in ("C1", "C2", "C3", "C4"):
        found, trace = play_c_from(board, state, rule)
        return found, trace, 1
    if rule in ("B1", "B2", "B3", "B4"):
        found, trace = play_b_from(board, state, rule)
        return found, trace, 2
    if rule in ("R1", "R2", "R3", "R4", "R5"):
        found, trace = play_r_from(board, state, rule)
        return found, trace, 3
    if rule in ("FR1", "FR2", "FR3", "FR4", "FF1", "FF2", "FF3", "FF4"):
        found, trace = play_f_from(board, state, rule)
        return found, trace, 4
    if rule in ("MR1", "MR2", "MF1", "MF2"):
        found, trace = play_m_from(board, state, rule)
        return found, trace, 5
    return [], [{"rule": rule, "candidates": 0, "reason": "unknown rule"}], None


def resolve(board: chess.Board, state: dict) -> dict:
    state = copy.deepcopy(state)
    observations: list[str] = []
    if board.is_checkmate():
        return {
            "terminal": "checkmate",
            "observations": ["White is checkmated."],
            "candidates": [],
            "rule": None,
        }
    if board.is_stalemate():
        return {
            "terminal": "stalemate",
            "observations": ["Stalemate."],
            "candidates": [],
            "rule": None,
        }
    note = None
    targets, note = compute_targets(board) if state.get("targets") is None else (None, None)
    if state.get("targets") is None and targets is not None:
        state["targets"] = targets
    if note:
        observations.append(note)
    summary = position_summary(board, state)
    mode = state.get("mode") or "start"
    found: list[dict] = []
    trace: list[dict] = []
    phase: Optional[int] = None
    if mode == "done":
        observations.append("The previous rule ended the method.")
    elif mode == "no_continuation":
        observations.append("The previous rule supplied no continuation.")
    elif mode == "mate":
        remaining = int(state.get("mate_remaining") or 0)
        found = mating_candidates(board, state, remaining, "mate")
        trace = [{"rule": "mate", "candidates": len(found), "remaining": remaining}]
        if not found:
            observations.append(
                f"The mating task found no forced mate in {remaining} White moves. "
                "It does not fall through to another rule."
            )
    elif mode == "b4_after":
        if find_cage(board) is not None:
            observations.append("After B4 a cage exists, so proceed to phase 3.")
            found, trace, phase = cascade(board, state, 3, observations)
        else:
            observations.append("After B4 there is no cage, so continue with B1.")
            found, trace, phase = continue_at(board, state, "B1")
    elif mode == "start":
        found, trace, started = phase_zero(board, state)
        if started:
            phase = 0
            if not found:
                observations.append(
                    "Phase 0 started the mating task and found no forced mate in three White moves. "
                    "The task does not fall through."
                )
        else:
            observations.append("Phase 0 did not apply. Proceed to phase 1.")
            found, more, phase = cascade(board, state, 1, observations)
            trace.extend(more)
    elif mode == "proceed":
        start_phase = int(state.get("phase") or 1)
        found, trace, phase = cascade(board, state, start_phase, observations)
    elif mode == "continue":
        rule = state.get("rule")
        if not rule:
            observations.append("Continue was requested without a rule.")
        else:
            found, trace, phase = continue_at(board, state, rule)
    else:
        observations.append(f"Unknown mode {mode!r}.")
    if not found and mode not in ("done", "no_continuation") and not any(
        "found no forced mate" in item for item in observations
    ):
        if not observations or not any("no written" in item or "No rule" in item for item in observations):
            if phase is None and mode != "start":
                observations.append("No phase supplied a move.")
            elif not found:
                observations.append("No rule supplied a candidate.")
    rule = found[0]["rule"] if found else None
    return {
        "fen": board.fen(),
        "state_in": state,
        "position": summary,
        "observations": observations,
        "trace": trace,
        "phase": phase if mode != "mate" else None,
        "rule": rule,
        "gloss": GLOSS.get(rule, "") if rule else "",
        "candidates": found,
    }


def load_board(fen: str) -> chess.Board:
    board = chess.Board(fen)
    validate_board(board)
    return board


def choose(fen: str, state: Optional[dict] = None) -> dict:
    board = load_board(fen)
    return resolve(board, normalize_state(state))


# --- self-check --------------------------------------------------------------

def empty_with(wk: str, wr: str, bk: str) -> chess.Board:
    board = chess.Board(None)
    board.set_piece_at(parse_sq(wk), chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(parse_sq(wr), chess.Piece(chess.ROOK, chess.WHITE))
    board.set_piece_at(parse_sq(bk), chess.Piece(chess.KING, chess.BLACK))
    board.turn = chess.WHITE
    board.halfmove_clock = 0
    return board


def ucis(result: dict) -> list[str]:
    return [c["uci"] for c in result["candidates"]]


def self_check() -> None:
    # Crossing.
    bk = parse_sq("c3")
    assert rook_crosses_black(parse_sq("d4"), parse_sq("b4"), bk, ranks=True, files=True)
    assert rook_crosses_black(parse_sq("d4"), parse_sq("c4"), bk, ranks=True, files=True)
    assert not rook_crosses_black(parse_sq("d4"), parse_sq("e4"), bk, ranks=True, files=True)
    assert rook_crosses_black(parse_sq("d4"), parse_sq("d2"), bk, ranks=True, files=True)
    assert rook_crosses_black(parse_sq("d4"), parse_sq("d3"), bk, ranks=True, files=True)
    assert not rook_crosses_black(parse_sq("d4"), parse_sq("d5"), bk, ranks=True, files=True)
    assert not passes_coord(3, 2, 2)  # d-file index 3 to c-file index 2, limit c: landing
    assert passes_coord(3, 1, 2)  # d to b passes c

    # Q squares.
    assert q1_applies(parse_sq("a6"), parse_sq("a8"))
    assert q1_applies(parse_sq("c1"), parse_sq("a1"))
    assert not q1_applies(parse_sq("b3"), parse_sq("a1"))
    assert q2_applies(parse_sq("b6"), parse_sq("a8"))
    assert q2_applies(parse_sq("c3"), parse_sq("a1"))
    assert q2_applies(parse_sq("c2"), parse_sq("a1"))
    assert q3_applies(parse_sq("b3"), parse_sq("b1"))
    assert q3_applies(parse_sq("c3"), parse_sq("b1"))
    assert q3_applies(parse_sq("c2"), parse_sq("a2"))
    assert not q3_applies(parse_sq("b2"), parse_sq("b1"))

    # Dual corner block: both cages. Connected WK c3, WR b2, BK a1.
    board = empty_with("c3", "b2", "a1")
    cage = find_cage(board)
    assert cage is not None and cage.rank_cage and cage.file_cage and cage.size == 4
    targets, note = compute_targets(board)
    assert targets is not None and targets["kind"] == "rank"
    assert targets["rook"] == "c2" and targets["king"] == "b3"
    assert targets["edges"] == ["a1", "b1"]
    assert note and targets["ambiguous_both"]

    # File cage only: WR b4, BK a2, WK c4. Targets b3 / c2, edges a1 and a2.
    board = empty_with("c4", "b4", "a2")
    cage = find_cage(board)
    assert cage is not None and cage.file_cage and not cage.rank_cage
    targets, _ = compute_targets(board)
    assert targets["kind"] == "file"
    assert targets["rook"] == "b3" and targets["king"] == "c2"
    assert targets["corner"] == "a1" and targets["edges"] == ["a1", "a2"]

    # Rank cage only: WR d2, BK b1, WK e2. Targets c2 / b3.
    board = empty_with("e2", "d2", "b1")
    cage = find_cage(board)
    assert cage is not None and cage.rank_cage and not cage.file_cage
    targets, _ = compute_targets(board)
    assert targets["kind"] == "rank" and targets["rook"] == "c2" and targets["king"] == "b3"

    # King inside the rectangle is not a cage. WK c4, WR e4, BK b2.
    board = empty_with("c4", "e4", "b2")
    assert find_cage(board) is None

    # Phase 1: only C3 Rd1.
    result = choose("4k3/8/8/8/8/8/8/R3K3 w - - 0 1")
    assert result["rule"] == "C3", result
    assert ucis(result) == ["a1d1"]
    assert result["candidates"][0]["state"]["mode"] == "proceed"
    assert result["candidates"][0]["state"]["phase"] == 2

    # Connected, no cage: B2.
    result = choose("4k3/8/8/8/8/8/8/3RK3 w - - 0 1")
    assert result["rule"] == "B2", result
    assert "d1d2" in ucis(result)
    assert all(c["state"]["phase"] == 3 for c in result["candidates"])

    # Phase 3 ties on R5: orthogonal steps d5 and e4. WK e5, WR d4, BK b2.
    result = choose("8/8/8/4K3/3R4/8/1k6/8 w - - 0 1")
    assert result["rule"] == "R5", result
    assert ucis(result) == ["e5d5", "e5e4"], result
    assert all(c["state"]["rule"] == "R1" for c in result["candidates"])

    # Continue at R1 with no cage: fall through to R3, both shrink targets.
    # WK c3, WR d4, BK a1. The king is inside the a1 rectangle, so there is no cage.
    result = choose(
        "8/8/8/8/3R4/2K5/8/k7 w - - 0 1",
        {"mode": "continue", "rule": "R1", "had_cage": False, "targets": None, "phase": None, "mate_remaining": None},
    )
    assert result["rule"] == "R3", result
    assert ucis(result) == ["c3c4", "c3d3"], result
    assert all(c["state"]["rule"] == "R2" for c in result["candidates"])
    # No cage existed before this step, so R2 is not told that one was lost.
    assert all(c["state"]["had_cage"] is False for c in result["candidates"])

    # Cage lost: R2 restores. WK d3, WR d4, BK b2, had_cage.
    result = choose(
        "8/8/8/8/3R4/3K4/1k6/8 w - - 0 1",
        {"mode": "proceed", "phase": 3, "rule": None, "had_cage": True, "targets": None, "mate_remaining": None},
    )
    assert result["rule"] == "R2", result
    assert "d4c4" in ucis(result)
    for cand in result["candidates"]:
        board = chess.Board("8/8/8/8/3R4/3K4/1k6/8 w - - 0 1")
        board.push(chess.Move.from_uci(cand["uci"]))
        assert find_cage(board) is not None

    # Phase 4 rank cage, rook not yet on the final square: FR4, not a mating-task start.
    result = choose("8/8/8/8/8/4K3/3R4/1k6 w - - 0 1")
    assert result["rule"] == "FR4", result
    assert ucis(result) == ["e3d3"], result
    assert result["state_in"]["targets"]["kind"] == "rank"
    assert result["state_in"]["targets"]["rook"] == "c2"
    assert result["candidates"][0]["state"]["rule"] == "FR1"

    # Fresh start on the finished rank cage is Q2, and the edge rook move mates.
    result = choose("8/8/8/8/8/1K6/2R5/k7 w - - 0 1")
    assert result["rule"] == "Q2", result
    mate = [c for c in result["candidates"] if c["uci"] == "c2c1"]
    assert len(mate) == 1 and mate[0]["checkmate"], result["candidates"]

    # The same position, already inside phase 5, is MR1 rather than Q2.
    result = choose(
        "8/8/8/8/8/1K6/2R5/k7 w - - 0 1",
        {"mode": "proceed", "phase": 5, "targets": None, "had_cage": True, "rule": None, "mate_remaining": None},
    )
    assert result["rule"] == "MR1", result
    assert ucis(result) == ["c2c1"]
    assert result["candidates"][0]["checkmate"]

    # Already on the other final square: phase 5 waits with MR2.
    # WK b3, WR c2, BK b1.
    result = choose(
        "8/8/8/8/8/1K6/2R5/1k6 w - - 0 1",
        {"mode": "proceed", "phase": 5, "targets": None, "had_cage": True, "rule": None, "mate_remaining": None},
    )
    assert result["rule"] == "MR2", result
    assert ucis(result) == ["c2c3"]
    assert result["candidates"][0]["state"]["rule"] == "MR1"

    # A fresh start on that waiting square is Q3, not MR2.
    result = choose("8/8/8/8/8/1K6/2R5/1k6 w - - 0 1")
    assert result["rule"] == "Q3", result
    assert "c2c3" in ucis(result)

    # Q2 mate in one is among the forcing moves. BK a8, WK b6, WR h1.
    # A slower forcing move keeps the remaining budget of the whole task.
    result = choose("k7/8/1K6/8/8/8/8/7R w - - 0 1")
    assert result["rule"] == "Q2"
    mate = next(c for c in result["candidates"] if c["uci"] == "h1h8")
    assert mate["checkmate"] and mate["state"]["mode"] == "done" and mate["state"]["mate_remaining"] == 0
    quiet = [c for c in result["candidates"] if not c["checkmate"]]
    assert quiet
    assert quiet[0]["state"]["mode"] == "mate" and quiet[0]["state"]["mate_remaining"] == 2

    # File-cage final position, entered at phase 5: MF1, not the phase-zero search.
    # WK c2, WR b3, BK a1. The mating slide is b3a3.
    result = choose(
        "8/8/8/8/8/1R6/2K5/k7 w - - 0 1",
        {"mode": "proceed", "phase": 5, "targets": None, "had_cage": True, "rule": None, "mate_remaining": None},
    )
    assert result["rule"] == "MF1", result
    assert ucis(result) == ["b3a3"] and result["candidates"][0]["checkmate"]
    assert result["state_in"]["targets"]["kind"] == "file"

    # The other square of that file cage: MF2 waits one square along the rank, away from the a-file.
    # WK c2, WR b3, BK a2.
    result = choose(
        "8/8/8/8/8/1R6/k1K5/8 w - - 0 1",
        {"mode": "proceed", "phase": 5, "targets": None, "had_cage": True, "rule": None, "mate_remaining": None},
    )
    assert result["rule"] == "MF2", result
    assert ucis(result) == ["b3c3"]
    assert result["candidates"][0]["state"]["rule"] == "MF1"

    # h-side rank cage. WR f2, WK e3, BK g1. Final rook target f2, final king target g3.
    board = empty_with("e3", "f2", "g1")
    targets, note = compute_targets(board)
    assert note is None
    assert targets["kind"] == "rank" and targets["corner"] == "h1"
    assert targets["rook"] == "f2" and targets["king"] == "g3"
    assert targets["edges"] == ["g1", "h1"]

    # FR1 goes as far as the final rook target. WK d3, WR e2, BK b1.
    # Final rook target is c2, so e2c2 is kept and the shorter e2d2 is not.
    result = choose("8/8/8/8/8/3K4/4R3/1k6 w - - 0 1")
    assert result["rule"] == "FR1", result
    assert ucis(result) == ["e2c2"], result
    kept = result["candidates"][0]["state"]
    assert kept["targets"]["rook"] == "c2" and kept["targets"]["king"] == "b3"
    assert kept["rule"] == "FR1" and kept["targets"]["ambiguous_both"] is False

    # C4 when no guarded square is one rook move away. WK e4, WR a1, BK e8.
    result = choose("4k3/8/8/8/4K3/8/8/R7 w - - 0 1")
    assert result["rule"] == "C4", result
    assert "a1a5" in ucis(result) and "a1d1" in ucis(result)
    assert all(c["state"]["rule"] == "C1" for c in result["candidates"])

    # R4. WK c5 guards WR d4 and stands next to c4, which BK b3 attacks.
    board = empty_with("c5", "d4", "b3")
    found = rule_r4(board, initial_state())
    assert [c["uci"] for c in found] == ["c5d5"], found

    # B4 returns both perpendicular steps. A diagonal pair shares no line.
    board = empty_with("d4", "d2", "a8")
    found = rule_b4(board, initial_state())
    assert sorted(c["uci"] for c in found) == ["d2c2", "d2e2"], found
    board = empty_with("c5", "d4", "a8")
    assert rule_b4(board, initial_state()) == []

    # Already occupying a shrink target is not an R3 move.
    # King on c4, which is a shrink target of rook d4 toward b2; the other is d3.
    # Use continue R3 directly.
    board = empty_with("c4", "d4", "b2")
    state = initial_state()
    state["mode"] = "continue"
    state["rule"] = "R3"
    found = rule_r3(board, state)
    assert all(c["uci"] != "c4c4" for c in found)
    assert "c4d3" in [c["uci"] for c in found]
    # That step also starts with no cage, so the flag stays false.
    assert all(c["state"]["had_cage"] is False for c in found)

    # Published witness. R5 Kc4 leaves a cage; after Kb1, R3 Kb3 steps inside
    # it. The next turn is the restoration R2 was written to play.
    start = choose("8/8/8/8/3K4/2R5/8/k7 w - - 0 1")
    kc4 = next(c for c in start["candidates"] if c["uci"] == "d4c4")
    assert kc4["rule"] == "R5" and kc4["state"]["had_cage"] is True
    board = chess.Board("8/8/8/8/3K4/2R5/8/k7 w - - 0 1")
    board.push(chess.Move.from_uci("d4c4"))
    board.push(chess.Move.from_uci("a1b1"))
    mid = resolve(board, kc4["state"])
    kb3 = next(c for c in mid["candidates"] if c["uci"] == "c4b3")
    assert mid["rule"] == "R3" and kb3["rule"] == "R3"
    assert kb3["state"]["mode"] == "continue" and kb3["state"]["rule"] == "R2"
    assert kb3["state"]["had_cage"] is True and kb3["state"]["targets"] is None
    board.push(chess.Move.from_uci("c4b3"))
    board.push(chess.Move.from_uci("b1a1"))
    assert board.fen() == "8/8/8/8/8/1KR5/8/k7 w - - 4 3"
    restored = resolve(board, kb3["state"])
    assert restored["rule"] == "R2", restored
    assert ucis(restored) == ["c3c2"], restored
    board.push(chess.Move.from_uci("c3c2"))
    assert find_cage(board) is not None

    print("self-check ok")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Choose KRK quarter-board moves.")
    parser.add_argument("--fen", help="Position with White to move.")
    parser.add_argument("--state", help="JSON file of remembered state. Omit to start at phase zero.")
    parser.add_argument("--self-check", action="store_true", help="Run geometry and rule checks.")
    args = parser.parse_args(argv)
    if args.self_check:
        self_check()
        return 0
    if not args.fen:
        parser.error("--fen is required unless --self-check is set")
    state = None
    if args.state:
        with open(args.state, encoding="utf-8") as handle:
            state = json.load(handle)
    try:
        result = choose(args.fen, state)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
