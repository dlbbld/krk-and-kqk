"""Hand-written KRK chess mechanics retained from Claude Code's review.

Extracted from the reviewer snapshot b0d05ec, without changing the functions.
This is a reusable checking library, independent of the production controller.
"""
FILES = 'abcdefgh'


def sq(f, r):
    return (f, r)


def name(s):
    return FILES[s[0]] + str(s[1] + 1)


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def on_board(f, r):
    return 0 <= f < 8 and 0 <= r < 8


def sign(x):
    return (x > 0) - (x < 0)


KING_STEPS = [(df, dr) for df in (-1, 0, 1) for dr in (-1, 0, 1) if df or dr]
CORNERS = {(0, 0), (0, 7), (7, 0), (7, 7)}


# ---- Chess mechanics -------------------------------------------------------

def rook_attacks(wr, blockers):
    """Squares the rook attacks, sliding until (and including) a blocker."""
    out = set()
    for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f, r = wr[0] + df, wr[1] + dr
        while on_board(f, r):
            out.add((f, r))
            if (f, r) in blockers:
                break
            f, r = f + df, r + dr
    return out


def black_in_check(wk, wr, bk):
    return wr is not None and bk in rook_attacks(wr, {wk, bk})


def black_moves(wk, wr, bk):
    """Legal black king destinations (capturing the rook allowed if unprotected)."""
    out = []
    for df, dr in KING_STEPS:
        t = (bk[0] + df, bk[1] + dr)
        if not on_board(*t) or cheb(t, wk) <= 1:
            continue
        if t == wr:
            out.append(t)  # protection already excluded by cheb(t, wk) <= 1
            continue
        if t in rook_attacks(wr, {wk}):  # black king removed: x-ray along the line
            continue
        out.append(t)
    return out


def white_moves(wk, wr, bk):
    """Legal White moves as (piece, from, to)."""
    out = []
    for df, dr in KING_STEPS:
        t = (wk[0] + df, wk[1] + dr)
        if on_board(*t) and t != wr and cheb(t, bk) > 1:
            out.append(('K', wk, t))
    for t in rook_attacks(wr, {wk, bk}):
        if t not in (wk, bk):
            out.append(('R', wr, t))
    return out


def apply(pos, move):
    wk, wr, bk = pos
    piece, _, to = move
    return (to, wr, bk) if piece == 'K' else (wk, to, bk)


def uci(move):
    return name(move[1]) + name(move[2])


def fen(pos):
    wk, wr, bk = pos
    rows = []
    for r in range(7, -1, -1):
        row, empty = '', 0
        for f in range(8):
            piece = {wk: 'K', wr: 'R', bk: 'k'}.get((f, r))
            if piece:
                row += (str(empty) if empty else '') + piece
                empty = 0
            else:
                empty += 1
        rows.append(row + (str(empty) if empty else ''))
    return '/'.join(rows) + ' w - - 0 1'


def legal_starts():
    squares = [(f, r) for r in range(8) for f in range(8)]
    for wk in squares:
        for wr in squares:
            for bk in squares:
                if len({wk, wr, bk}) == 3 and cheb(wk, bk) > 1 and not black_in_check(wk, wr, bk):
                    yield (wk, wr, bk)


# ---- Symmetry: file play is rank play on the transposed board -------------

def tr(s):
    return (s[1], s[0])


def tpos(pos):
    return tuple(tr(s) for s in pos)


def tmove(move):
    return (move[0], tr(move[1]), tr(move[2]))


# ---- The words -------------------------------------------------------------

