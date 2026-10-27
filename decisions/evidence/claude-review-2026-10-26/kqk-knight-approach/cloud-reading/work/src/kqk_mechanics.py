"""Plain chess mechanics for King+Queen (White) vs King (Black).

Written for this review; no external chess library is used. This module only
answers chess-legality questions (legal moves, check, mate, stalemate, FEN).
It never chooses a move for the method.

Squares are (file, rank) tuples with 0..7 for a..h and 1..8.
"""

from dataclasses import dataclass
from typing import Optional

FILES = "abcdefgh"
KING_STEPS = [(df, dr) for df in (-1, 0, 1) for dr in (-1, 0, 1) if (df, dr) != (0, 0)]
QUEEN_DIRS = KING_STEPS
CORNERS = [(0, 0), (7, 0), (0, 7), (7, 7)]


def sq(name):
    return (FILES.index(name[0]), int(name[1]) - 1)


def name(s):
    return FILES[s[0]] + str(s[1] + 1)


def on_board(s):
    return 0 <= s[0] < 8 and 0 <= s[1] < 8


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def adjacent(a, b):
    return cheb(a, b) == 1


def knight_rel(a, b):
    d = sorted((abs(a[0] - b[0]), abs(a[1] - b[1])))
    return d == [1, 2]


@dataclass(frozen=True)
class Pos:
    wk: tuple
    wq: Optional[tuple]  # None after Black has captured the queen
    bk: tuple
    white_to_move: bool = True
    halfmove: int = 0
    fullmove: int = 1

    def fen(self):
        rows = []
        for r in range(7, -1, -1):
            row, empty = "", 0
            for f in range(8):
                s = (f, r)
                p = "K" if s == self.wk else "Q" if s == self.wq else "k" if s == self.bk else None
                if p is None:
                    empty += 1
                else:
                    if empty:
                        row += str(empty)
                        empty = 0
                    row += p
            if empty:
                row += str(empty)
            rows.append(row)
        stm = "w" if self.white_to_move else "b"
        return f"{'/'.join(rows)} {stm} - - {self.halfmove} {self.fullmove}"


def from_fen(fen):
    parts = fen.split()
    wk = wq = bk = None
    rows = parts[0].split("/")
    for i, row in enumerate(rows):
        r = 7 - i
        f = 0
        for ch in row:
            if ch.isdigit():
                f += int(ch)
            else:
                s = (f, r)
                if ch == "K":
                    wk = s
                elif ch == "Q":
                    wq = s
                elif ch == "k":
                    bk = s
                else:
                    raise ValueError(f"unsupported piece {ch!r} in KQK FEN")
                f += 1
    stm = parts[1] == "w" if len(parts) > 1 else True
    hm = int(parts[4]) if len(parts) > 4 else 0
    fm = int(parts[5]) if len(parts) > 5 else 1
    return Pos(wk, wq, bk, stm, hm, fm)


def queen_attacks(q, target, blockers):
    """True if a queen on q attacks target, with pieces in `blockers` blocking."""
    if q is None or q == target:
        return False
    df, dr = target[0] - q[0], target[1] - q[1]
    if not (df == 0 or dr == 0 or abs(df) == abs(dr)):
        return False
    step = ((df > 0) - (df < 0), (dr > 0) - (dr < 0))
    s = (q[0] + step[0], q[1] + step[1])
    while s != target:
        if s in blockers:
            return False
        s = (s[0] + step[0], s[1] + step[1])
    return True


def black_in_check(p):
    return queen_attacks(p.wq, p.bk, {p.wk})


def is_legal_white_to_move(p):
    squares = [p.wk, p.bk] + ([p.wq] if p.wq else [])
    if len(set(squares)) != len(squares) or not all(on_board(s) for s in squares):
        return False
    return not adjacent(p.wk, p.bk) and not black_in_check(p)


def queen_destinations(p):
    """Squares the white queen can legally move to (it cannot capture a king)."""
    out = []
    if p.wq is None:
        return out
    occupied = {p.wk, p.bk}
    for d in QUEEN_DIRS:
        s = (p.wq[0] + d[0], p.wq[1] + d[1])
        while on_board(s) and s not in occupied:
            out.append(s)
            s = (s[0] + d[0], s[1] + d[1])
    return out


def white_king_destinations(p):
    out = []
    for d in KING_STEPS:
        s = (p.wk[0] + d[0], p.wk[1] + d[1])
        if on_board(s) and s != p.wq and s != p.bk and not adjacent(s, p.bk):
            out.append(s)
    return out


def black_king_destinations(p):
    """Legal Black king moves. Capturing the queen is legal if it is unprotected."""
    out = []
    for d in KING_STEPS:
        s = (p.bk[0] + d[0], p.bk[1] + d[1])
        if not on_board(s) or s == p.wk or adjacent(s, p.wk):
            continue
        if s == p.wq:
            out.append(s)  # protected only by the white king, checked above
            continue
        if queen_attacks(p.wq, s, {p.wk}):  # Black king itself does not block
            continue
        out.append(s)
    return out


@dataclass(frozen=True)
class Move:
    piece: str  # "Q" or "K"
    frm: tuple
    to: tuple

    def __str__(self):
        return f"{self.piece}{name(self.to)}"


def white_moves(p):
    return [Move("Q", p.wq, s) for s in queen_destinations(p)] + [
        Move("K", p.wk, s) for s in white_king_destinations(p)]


def apply_white(p, m):
    assert p.white_to_move
    if m.piece == "Q":
        return Pos(p.wk, m.to, p.bk, False, p.halfmove + 1, p.fullmove)
    return Pos(m.to, p.wq, p.bk, False, p.halfmove + 1, p.fullmove)


def apply_black(p, to):
    assert not p.white_to_move
    if to == p.wq:
        return Pos(p.wk, None, to, True, 0, p.fullmove + 1)
    return Pos(p.wk, p.wq, to, True, p.halfmove + 1, p.fullmove + 1)


def black_status(p):
    """For a Black-to-move position: 'mate', 'stalemate' or 'play'."""
    if black_king_destinations(p):
        return "play"
    return "mate" if black_in_check(p) else "stalemate"


def white_san(p, m):
    after = apply_white(p, m)
    st = black_status(after)
    suffix = "#" if st == "mate" else "+" if black_in_check(after) else ""
    return f"{m.piece}{name(m.to)}{suffix}"


def black_san(p, to):
    return f"Kx{name(to)}" if to == p.wq else f"K{name(to)}"
