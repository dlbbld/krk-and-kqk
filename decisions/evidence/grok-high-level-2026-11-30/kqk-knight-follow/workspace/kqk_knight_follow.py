#!/usr/bin/env python3
"""KQK Knight Follow, implemented from the playing instructions.

Run the exhaustive measurement from this folder:

    python3 kqk_knight_follow.py

That writes measurement.md, per-start.tsv and reached.tsv.
Other commands:

    python3 kqk_knight_follow.py --test
    python3 kqk_knight_follow.py --fen "8/8/8/8/8/8/3k4/5KQ1 w - - 0 1"
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections import defaultdict, deque
from decimal import Decimal

# ---------------------------------------------------------------------------
# Geometry. Squares are 0..63, a1 = 0, file = sq % 8, rank = sq // 8.

DIRS = (
    (1, 0), (-1, 0), (0, 1), (0, -1),
    (1, 1), (1, -1), (-1, 1), (-1, -1),
)
RAYS = []
for _sq in range(64):
    _f, _r = _sq % 8, _sq // 8
    _rays = []
    for _df, _dr in DIRS:
        _ray = []
        _nf, _nr = _f + _df, _r + _dr
        while 0 <= _nf < 8 and 0 <= _nr < 8:
            _ray.append(_nr * 8 + _nf)
            _nf += _df
            _nr += _dr
        _rays.append(_ray)
    RAYS.append(_rays)

KNIGHT_OFFSETS = (
    (1, 2), (1, -2), (-1, 2), (-1, -2),
    (2, 1), (2, -1), (-2, 1), (-2, -1),
)
KNIGHT_DEST = []
KNIGHT_BB = []
for _sq in range(64):
    _f, _r = _sq % 8, _sq // 8
    _dest = []
    _bb = 0
    for _df, _dr in KNIGHT_OFFSETS:
        _nf, _nr = _f + _df, _r + _dr
        if 0 <= _nf < 8 and 0 <= _nr < 8:
            _d = _nr * 8 + _nf
            _dest.append(_d)
            _bb |= 1 << _d
    KNIGHT_DEST.append(_dest)
    KNIGHT_BB.append(_bb)

CORNERS = (0, 7, 56, 63)  # a1, h1, a8, h8
CORNER_SET = set(CORNERS)
# Diagonal neighbour of each corner: the phase-zero mating square.
CORNER_DIAG = {0: 9, 7: 14, 56: 49, 63: 54}  # b2, g2, b7, g7

# Lock, support and mating squares keyed by corner (file, rank).
LOCKS = {
    (0, 7): frozenset((51, 33)),  # a8: d7, b5
    (7, 7): frozenset((52, 38)),  # h8: e7, g5
    (0, 0): frozenset((11, 25)),  # a1: d2, b4
    (7, 0): frozenset((12, 30)),  # h1: e2, g4
}
SUPPORT = {(0, 7): 42, (7, 7): 45, (0, 0): 18, (7, 0): 21}  # c6, f6, c3, f3
MATE_SQ = {(0, 7): 49, (7, 7): 54, (0, 0): 9, (7, 0): 14}  # b7, g7, b2, g2

# Remembered continuation. The number is part of the state key.
M_START = 0  # check phase entries from phase zero
M_PH2 = 1
M_PH3 = 2
M_PH4 = 3
M_R11 = 4
M_R21 = 5
M_R31 = 6
M_R41 = 7
M_A12 = 8  # after 1.2, once Black has replied
M_A22 = 9  # after 2.2, once Black has replied

MEM_NAME = {
    M_START: "start: check phase entries from phase zero",
    M_PH2: "proceed to phase two",
    M_PH3: "proceed to phase three",
    M_PH4: "proceed to phase four",
    M_R11: "continue with 1.1",
    M_R21: "continue with 2.1",
    M_R31: "continue with 3.1",
    M_R41: "continue with 4.1",
    M_A12: "after 1.2: phase two if a valid quarter cage exists, else continue with 1.1",
    M_A22: "after 2.2: phase three if the queen is at knight distance, else continue with 2.1",
}

STAR_RULES = frozenset(("0.1", "3.1", "3.2", "3.3", "4.1", "4.2", "4.3", "4.4"))
# Rules whose text requires a Black reply and a continuation.
# 1.2 names checkmate as the end of the game. 0.1 and 4.1 say the move is mate.
REQUIRES_REPLY = frozenset((
    "1.1", "1.3", "1.4", "2.1", "2.2",
    "3.1", "3.2", "3.3", "3.4", "3.5",
    "4.2", "4.3", "4.4",
))

QUOTE = {
    "0.1": "Move the queen to that guarded square diagonally next to Black's king. This is mate.",
    "1.1": "If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it - Then after any Black move, proceed to phase two.",
    "1.2": "If the queen is off the edge, move it to any edge square that Black's king does not attack, including a corner. If this move gives checkmate, the game is over. After any Black reply, proceed to phase two if there is a valid quarter cage. Otherwise, continue with 1.1.",
    "1.3": "If the queen is not in a corner, move it to any free corner not attacked by Black's king - Then after any Black move, continue with 1.1.",
    "1.4": "Move the queen to any other free corner not attacked by Black's king - Then after any Black move, continue with 1.1.",
    "2.1": "If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then after any Black move, proceed to phase three.",
    "2.2": "Move the queen to a square on a rank next to Black's king's rank or on a file next to Black's king's file. The queen may move along such a rank or file if she is already on it. Choose a square guarded by our king or not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner. After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1.",
    "3.1": "If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1.",
    "3.2": "If the queen stands on either edge rank (1 or 8) and is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1.",
    "3.3": "If the queen stands on either edge file (the a-file or the h-file) and is at knight distance, move the queen along its rank to knight distance from Black's king - Then after any Black move, continue with 3.1.",
    "3.4": "If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance). Immediately after moving the queen, check whether there is a target cage. If so, continue with 4.1 after Black's reply. Otherwise, continue with 3.1 after Black's reply.",
    "3.5": "Move our king to any square outside the valid quarter cage - Then after any Black move, continue with 3.1.",
    "4.1": "If our king is on the support mating square, move the queen to the mating square. This is mate.",
    "4.2": "If our king shares the support mating square's rank or file, move our king one square along that line towards the support mating square.",
    "4.3": "If our king is on the edge of the board and diagonally next to our queen, move our king one square orthogonally off that edge.",
    "4.4": "Move our king one square diagonally, closer to both the support mating square's rank and its file.",
}

SIDE_W = 0
SIDE_B = 1


def sq_name(sq: int) -> str:
    return chr(ord("a") + sq % 8) + str(sq // 8 + 1)


def uci(a: int, b: int) -> str:
    return sq_name(a) + sq_name(b)


def parse_sq(text: str) -> int:
    return (ord(text[0]) - ord("a")) + (int(text[1]) - 1) * 8


def fen_of(wk: int, wq: int, bk: int, side: str = "w") -> str:
    cells = ["."] * 64
    cells[wk] = "K"
    cells[wq] = "Q"
    cells[bk] = "k"
    rows = []
    for rank in range(7, -1, -1):
        empty = 0
        row = []
        for file in range(8):
            ch = cells[rank * 8 + file]
            if ch == ".":
                empty += 1
            else:
                if empty:
                    row.append(str(empty))
                    empty = 0
                row.append(ch)
        if empty:
            row.append(str(empty))
        rows.append("".join(row))
    return "/".join(rows) + f" {side} - - 0 1"


def parse_fen_pieces(fen: str):
    board = fen.split()[0]
    wk = wq = bk = None
    for r, row in enumerate(board.split("/")):
        rank = 7 - r
        file = 0
        for ch in row:
            if ch.isdigit():
                file += int(ch)
            else:
                sq = rank * 8 + file
                if ch == "K":
                    wk = sq
                elif ch == "Q":
                    wq = sq
                elif ch == "k":
                    bk = sq
                file += 1
    return wk, wq, bk


def pack(side: int, wk: int, wq: int, bk: int, mem: int) -> int:
    return (side << 22) | (wk << 16) | (wq << 10) | (bk << 4) | mem


def unpack(state: int):
    mem = state & 15
    bk = (state >> 4) & 63
    wq = (state >> 10) & 63
    wk = (state >> 16) & 63
    side = (state >> 22) & 1
    return side, wk, wq, bk, mem


def on_edge(sq: int) -> bool:
    return sq % 8 in (0, 7) or sq // 8 in (0, 7)


def chebyshev(a: int, b: int) -> int:
    return max(abs(a % 8 - b % 8), abs(a // 8 - b // 8))


def guarded_by_king(wk: int, sq: int) -> bool:
    return sq != wk and chebyshev(wk, sq) == 1


def attacked_by_black(bk: int, sq: int) -> bool:
    return sq != bk and chebyshev(bk, sq) == 1


def knight_distance(wq: int, bk: int) -> bool:
    return (KNIGHT_BB[bk] >> wq) & 1 == 1


def queen_destinations(wq: int, wk: int, bk: int):
    out = []
    for ray in RAYS[wq]:
        for sq in ray:
            if sq == wk or sq == bk:
                break
            out.append(sq)
    return out


def queen_attacks(wq: int, target: int, blocker: int) -> bool:
    qf, qr = wq % 8, wq // 8
    tf, tr = target % 8, target // 8
    df = tf - qf
    dr = tr - qr
    if df == 0 and dr == 0:
        return False
    if df != 0 and dr != 0 and abs(df) != abs(dr):
        return False
    stepf = 0 if df == 0 else (1 if df > 0 else -1)
    stepr = 0 if dr == 0 else (1 if dr > 0 else -1)
    f = qf + stepf
    r = qr + stepr
    while (f, r) != (tf, tr):
        if r * 8 + f == blocker:
            return False
        f += stepf
        r += stepr
    return True


def black_in_check(wk: int, wq: int, bk: int) -> bool:
    if chebyshev(wk, bk) <= 1:
        return True
    return queen_attacks(wq, bk, wk)


def black_moves(wk: int, wq: int, bk: int):
    bf, br = bk % 8, bk // 8
    wf, wr = wk % 8, wk // 8
    out = []
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            nf, nr = bf + df, br + dr
            if nf < 0 or nf > 7 or nr < 0 or nr > 7:
                continue
            sq = nr * 8 + nf
            if max(abs(nf - wf), abs(nr - wr)) <= 1:
                continue
            if sq == wq:
                out.append(sq)
                continue
            if queen_attacks(wq, sq, wk):
                continue
            out.append(sq)
    return out


def king_destinations(wk: int, wq: int, bk: int):
    kf, kr = wk % 8, wk // 8
    bf, br = bk % 8, bk // 8
    out = []
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            nf, nr = kf + df, kr + dr
            if nf < 0 or nf > 7 or nr < 0 or nr > 7:
                continue
            sq = nr * 8 + nf
            if sq == wq:
                continue
            if max(abs(nf - bf), abs(nr - br)) <= 1:
                continue
            out.append(sq)
    return out


def classify(wk: int, wq: int, bk: int) -> str:
    """Result for the side about to move, which is Black, after a White move."""
    moves = black_moves(wk, wq, bk)
    if moves:
        return "cont"
    if black_in_check(wk, wq, bk):
        return "mate"
    return "stale"


def quarter_cage(wk: int, wq: int, bk: int):
    """Valid quarter cage, or None.

    Returns (corner file, corner rank, file min, file max, rank min, rank max).
    At most one quadrant of the queen contains Black's king.
    """
    qf, qr = wq % 8, wq // 8
    bf, br = bk % 8, bk // 8
    if bf == qf or br == qr:
        return None
    cf = 0 if bf < qf else 7
    cr = 0 if br < qr else 7
    dx = abs(qf - cf)
    dy = abs(qr - cr)
    if dx < 1 or dy < 1:
        return None
    if (dx == 1 and dy == 1) or (dx, dy) in ((1, 2), (2, 1)):
        return None
    fmin, fmax = (qf, cf) if qf < cf else (cf, qf)
    rmin, rmax = (qr, cr) if qr < cr else (cr, qr)
    wf, wr = wk % 8, wk // 8
    if fmin <= wf <= fmax and rmin <= wr <= rmax:
        return None
    return (cf, cr, fmin, fmax, rmin, rmax)


def cage_corner(cage):
    return (cage[0], cage[1])


def is_target(cage, wq: int) -> bool:
    return wq in LOCKS[cage_corner(cage)]


def cage_size(cage) -> int:
    return (cage[3] - cage[2] + 1) * (cage[5] - cage[4] + 1)


def outside_cage(cage, sq: int) -> bool:
    f, r = sq % 8, sq // 8
    return not (cage[2] <= f <= cage[3] and cage[4] <= r <= cage[5])


# ---------------------------------------------------------------------------
# Rules.

def phase0_entry(wk, wq, bk, qdest) -> bool:
    diag = CORNER_DIAG.get(bk)
    if diag is None:
        return False
    if not guarded_by_king(wk, diag):
        return False
    return diag in qdest


def enter_phase(phase, wk, wq, bk, qdest):
    if phase == 0:
        if phase0_entry(wk, wq, bk, qdest):
            return ["0.1"]
        return enter_phase(1, wk, wq, bk, qdest)
    if phase == 1:
        if quarter_cage(wk, wq, bk) is None:
            return ["1.1", "1.2", "1.3", "1.4"]
        return enter_phase(2, wk, wq, bk, qdest)
    if phase == 2:
        cage = quarter_cage(wk, wq, bk)
        target = cage is not None and is_target(cage, wq)
        if (not target) and (not knight_distance(wq, bk)):
            return ["2.1", "2.2"]
        return enter_phase(3, wk, wq, bk, qdest)
    if phase == 3:
        cage = quarter_cage(wk, wq, bk)
        target = cage is not None and is_target(cage, wq)
        if not target:
            return ["3.1", "3.2", "3.3", "3.4", "3.5"]
        return enter_phase(4, wk, wq, bk, qdest)
    return ["4.1", "4.2", "4.3", "4.4"]


def rule_sequence(wk, wq, bk, mem, qdest):
    if mem == M_START:
        return enter_phase(0, wk, wq, bk, qdest)
    if mem == M_PH2:
        return enter_phase(2, wk, wq, bk, qdest)
    if mem == M_PH3:
        return enter_phase(3, wk, wq, bk, qdest)
    if mem == M_PH4:
        return enter_phase(4, wk, wq, bk, qdest)
    if mem == M_A12:
        if quarter_cage(wk, wq, bk) is not None:
            return enter_phase(2, wk, wq, bk, qdest)
        return ["1.1", "1.2", "1.3", "1.4"]
    if mem == M_A22:
        if knight_distance(wq, bk):
            return enter_phase(3, wk, wq, bk, qdest)
        return ["2.1", "2.2"]
    if mem == M_R11:
        return ["1.1", "1.2", "1.3", "1.4"]
    if mem == M_R21:
        return ["2.1", "2.2"]
    if mem == M_R31:
        return ["3.1", "3.2", "3.3", "3.4", "3.5"]
    if mem == M_R41:
        return ["4.1", "4.2", "4.3", "4.4"]
    raise KeyError(mem)


def _safe_queen(wk, bk, sq) -> bool:
    return guarded_by_king(wk, sq) or not attacked_by_black(bk, sq)


def _keep_same_corner(wk, bk, dest, corner):
    cage = quarter_cage(wk, dest, bk)
    return cage is not None and cage_corner(cage) == corner


def apply_rule(rule, wk, wq, bk, qdest):
    """Return (status, payload).

    status is skip, zero, gap, illegal or moves.
    moves payload is a list of destination squares.
    illegal payload is the destination square.
    gap payload is a short reason.
    """
    qset = None

    def destinations():
        nonlocal qset
        if qset is None:
            qset = set(qdest)
        return qset

    if rule == "0.1":
        diag = CORNER_DIAG[bk]
        if diag not in destinations():
            return "illegal", diag
        return "moves", [diag]

    if rule == "1.1":
        found = [sq for sq in qdest if _safe_queen(wk, bk, sq) and quarter_cage(wk, sq, bk) is not None]
        if not found:
            return "skip", None
        return "moves", found

    if rule == "1.2":
        if on_edge(wq):
            return "skip", None
        found = [sq for sq in qdest if on_edge(sq) and not attacked_by_black(bk, sq)]
        if not found:
            return "zero", None
        return "moves", found

    if rule == "1.3":
        if wq in CORNER_SET:
            return "skip", None
        dests = destinations()
        found = []
        for corner in CORNERS:
            if corner == wk or corner == bk or corner not in dests:
                continue
            if attacked_by_black(bk, corner):
                continue
            found.append(corner)
        if not found:
            return "zero", None
        return "moves", found

    if rule == "1.4":
        dests = destinations()
        found = []
        for corner in CORNERS:
            if corner == wq or corner == wk or corner == bk or corner not in dests:
                continue
            if attacked_by_black(bk, corner):
                continue
            found.append(corner)
        if not found:
            return "zero", None
        return "moves", found

    if rule == "2.1":
        cage = quarter_cage(wk, wq, bk)
        if cage is None:
            return "skip", None
        corner = cage_corner(cage)
        found = []
        for sq in qdest:
            if not knight_distance(sq, bk):
                continue
            if _keep_same_corner(wk, bk, sq, corner):
                found.append(sq)
        if not found:
            return "skip", None
        return "moves", found

    if rule == "2.2":
        cage = quarter_cage(wk, wq, bk)
        if cage is None:
            return "gap", "no valid quarter cage, so there is no quarter-cage corner to keep"
        corner = cage_corner(cage)
        bf, br = bk % 8, bk // 8
        found = []
        for sq in qdest:
            sf, sr = sq % 8, sq // 8
            if abs(sr - br) != 1 and abs(sf - bf) != 1:
                continue
            if not _safe_queen(wk, bk, sq):
                continue
            if _keep_same_corner(wk, bk, sq, corner):
                found.append(sq)
        if not found:
            return "zero", None
        return "moves", found

    if rule == "3.1":
        if bk not in CORNER_SET:
            return "skip", None
        cf, cr = bk % 8, bk // 8
        # Corners are board corners, so file and rank are 0 or 7.
        dests = destinations()
        found = [sq for sq in LOCKS[(cf, cr)] if sq in dests]
        if not found:
            return "zero", None
        return "moves", found

    if rule == "3.2":
        if wq // 8 not in (0, 7) or not knight_distance(wq, bk):
            return "skip", None
        qf = wq % 8
        br = bk // 8
        bf = bk % 8
        df = qf - bf
        # The only other square on this file at knight distance, if it exists.
        if abs(df) == 1:
            ranks = (br + 2, br - 2)
        elif abs(df) == 2:
            ranks = (br + 1, br - 1)
        else:
            return "zero", None
        qr = wq // 8
        dests = destinations()
        found = []
        for nr in ranks:
            if nr == qr or nr < 0 or nr > 7:
                continue
            sq = nr * 8 + qf
            if sq in dests and knight_distance(sq, bk):
                found.append(sq)
        if not found:
            return "zero", None
        return "moves", found

    if rule == "3.3":
        if wq % 8 not in (0, 7) or not knight_distance(wq, bk):
            return "skip", None
        qr = wq // 8
        bf = bk % 8
        br = bk // 8
        dr = qr - br
        if abs(dr) == 1:
            files = (bf + 2, bf - 2)
        elif abs(dr) == 2:
            files = (bf + 1, bf - 1)
        else:
            return "zero", None
        qf = wq % 8
        dests = destinations()
        found = []
        for nf in files:
            if nf == qf or nf < 0 or nf > 7:
                continue
            sq = qr * 8 + nf
            if sq in dests and knight_distance(sq, bk):
                found.append(sq)
        if not found:
            return "zero", None
        return "moves", found

    if rule == "3.4":
        cage = quarter_cage(wk, wq, bk)
        if cage is None:
            return "skip", None
        corner = cage_corner(cage)
        found = []
        for sq in qdest:
            if not knight_distance(sq, bk):
                continue
            if _keep_same_corner(wk, bk, sq, corner):
                found.append(sq)
        if not found:
            return "skip", None
        return "moves", found

    if rule == "3.5":
        cage = quarter_cage(wk, wq, bk)
        if cage is None:
            return "gap", "no valid quarter cage, so 'outside the valid quarter cage' is undefined"
        found = [sq for sq in king_destinations(wk, wq, bk) if outside_cage(cage, sq)]
        if not found:
            return "zero", None
        return "moves", found

    if rule == "4.1":
        spec = _support_and_mate(wk, wq, bk)
        if spec is None:
            return "gap", "no target cage, so the support mating square and mating square are undefined"
        support, mate_sq, on_support = spec
        if not on_support:
            return "skip", None
        if mate_sq not in destinations():
            return "illegal", mate_sq
        return "moves", [mate_sq]

    if rule == "4.2":
        spec = _support_and_mate(wk, wq, bk)
        if spec is None:
            return "gap", "no target cage, so the support mating square is undefined"
        support, _mate_sq, on_support = spec
        if on_support:
            return "skip", None
        sf, sr = support % 8, support // 8
        kf, kr = wk % 8, wk // 8
        if kf != sf and kr != sr:
            return "skip", None
        if kf == sf:
            step = 1 if sr > kr else -1
            dest = (kr + step) * 8 + kf
        else:
            step = 1 if sf > kf else -1
            dest = kr * 8 + (kf + step)
        legal = set(king_destinations(wk, wq, bk))
        if dest not in legal:
            return "illegal", dest
        return "moves", [dest]

    if rule == "4.3":
        qf, qr = wq % 8, wq // 8
        kf, kr = wk % 8, wk // 8
        if abs(kf - qf) != 1 or abs(kr - qr) != 1:
            return "skip", None
        if kf not in (0, 7) and kr not in (0, 7):
            return "skip", None
        offs = []
        if kr == 0:
            offs.append(1 * 8 + kf)
        if kr == 7:
            offs.append(6 * 8 + kf)
        if kf == 0:
            offs.append(kr * 8 + 1)
        if kf == 7:
            offs.append(kr * 8 + 6)
        if len(offs) != 1:
            return "gap", "the king is on a corner, so two edges meet and the text does not say which edge to leave"
        dest = offs[0]
        legal = set(king_destinations(wk, wq, bk))
        if dest not in legal:
            return "illegal", dest
        return "moves", [dest]

    if rule == "4.4":
        spec = _support_and_mate(wk, wq, bk)
        if spec is None:
            return "gap", "no target cage, so the support mating square is undefined"
        support, _mate_sq, _on = spec
        sf, sr = support % 8, support // 8
        kf, kr = wk % 8, wk // 8
        if kf == sf or kr == sr:
            return "gap", "no diagonal step is closer to both the support mating square's rank and its file"
        dest = (kr + (1 if sr > kr else -1)) * 8 + (kf + (1 if sf > kf else -1))
        legal = set(king_destinations(wk, wq, bk))
        if dest not in legal:
            return "illegal", dest
        return "moves", [dest]

    raise KeyError(rule)


def _support_and_mate(wk, wq, bk):
    cage = quarter_cage(wk, wq, bk)
    if cage is None or not is_target(cage, wq):
        return None
    corner = cage_corner(cage)
    support = SUPPORT[corner]
    return support, MATE_SQ[corner], wk == support


def next_memory(rule, nwk, nwq, nbk):
    if rule == "1.1":
        return M_PH2
    if rule == "1.2":
        return M_A12
    if rule in ("1.3", "1.4"):
        return M_R11
    if rule == "2.1":
        return M_PH3
    if rule == "2.2":
        return M_A22
    if rule == "3.1":
        return M_R41
    if rule in ("3.2", "3.3", "3.5"):
        return M_R31
    if rule == "3.4":
        cage = quarter_cage(nwk, nwq, nbk)
        if cage is not None and is_target(cage, nwq):
            return M_R41
        return M_R31
    if rule in ("4.2", "4.3", "4.4"):
        return M_R41
    return None


def decide(wk, wq, bk, mem):
    """Permitted actions at a White-to-move position.

    Returns (actions, notes, error).
    An action is (frm, to, rule, kind, next_mem).
    kind is mate, stale, cont or nocont.
    error is None or (kind, rule, detail) with kind gap, illegal or missing.
    notes collect star anomalies and reply-less endings even when play continues.
    """
    qdest = queen_destinations(wq, wk, bk)
    qset = set(qdest)
    sequence = rule_sequence(wk, wq, bk, mem, qset)
    notes = []
    for rule in sequence:
        status, payload = apply_rule(rule, wk, wq, bk, qdest)
        if status == "skip":
            continue
        if status == "zero":
            if rule in STAR_RULES:
                notes.append(("star_zero", rule))
            continue
        if status == "gap":
            if rule in STAR_RULES:
                notes.append(("star_gap", rule))
            return [], notes, ("gap", rule, payload)
        if status == "illegal":
            if rule in STAR_RULES:
                notes.append(("star_zero", rule))
            return [], notes, ("illegal", rule, uci(wq if rule not in ("3.5", "4.2", "4.3", "4.4") else wk, payload))
        moves = payload
        if rule in STAR_RULES and len(moves) != 1:
            notes.append(("star_multi", rule))
        king_move = rule in ("3.5", "4.2", "4.3", "4.4")
        actions = []
        for dest in moves:
            if king_move:
                nwk, nwq, nbk = dest, wq, bk
                frm = wk
            else:
                nwk, nwq, nbk = wk, dest, bk
                frm = wq
            kind = classify(nwk, nwq, nbk)
            if rule in ("0.1", "4.1") and kind != "mate":
                notes.append(("claim_not_mate", rule, kind))
                if kind == "cont":
                    kind = "nocont"
            if kind in ("mate", "stale") and rule in REQUIRES_REPLY:
                notes.append(("end_reply", rule, kind))
            nxt = next_memory(rule, nwk, nwq, nbk) if kind == "cont" else None
            actions.append((frm, dest, rule, kind, nxt))
        return actions, notes, None
    last = sequence[-1] if sequence else "?"
    return [], notes, ("missing", last, "no rule in " + " ".join(sequence) + " supplied a move")


# ---------------------------------------------------------------------------
# Enumeration and measurement.

def iter_legal_positions():
    for wk in range(64):
        for bk in range(64):
            if bk == wk or chebyshev(wk, bk) <= 1:
                continue
            for wq in range(64):
                if wq == wk or wq == bk:
                    continue
                if black_in_check(wk, wq, bk):
                    continue
                yield wk, wq, bk


def measure(progress=True):
    """Explore every permitted continuation from every legal start.

    Returns a dict of results and writes the two TSV files.
    """
    starts = list(iter_legal_positions())
    if progress:
        print(f"legal starts: {len(starts)}", file=sys.stderr)

    # Graph.
    edges = {}          # state -> list of edge tuples
    next_states = defaultdict(list)
    came = {}           # state -> (prev, uci, rule or None)
    board_moves = defaultdict(set)  # (wk, wq, bk) -> {(uci, rule)}
    start_state = {}    # (wk, wq, bk) -> state
    notes_at = defaultdict(list)
    local_issue = defaultdict(set)  # state -> issue keys that occur here

    queue = deque()
    seen = set()
    for wk, wq, bk in starts:
        state = pack(SIDE_W, wk, wq, bk, M_START)
        start_state[(wk, wq, bk)] = state
        if state not in seen:
            seen.add(state)
            queue.append(state)

    white_states = 0
    black_states = 0

    while queue:
        state = queue.popleft()
        side, wk, wq, bk, mem = unpack(state)
        if side == SIDE_W:
            white_states += 1
            actions, notes, error = decide(wk, wq, bk, mem)
            notes_at[state] = notes
            for note in notes:
                local_issue[state].add(_note_key(note))
            elist = []
            if error is not None:
                kind, rule, detail = error
                elist.append(("F", kind, rule, detail))
                local_issue[state].add(f"{kind}:{rule}")
            else:
                for frm, dest, rule, kind, nxt in actions:
                    move = uci(frm, dest)
                    board_moves[(wk, wq, bk)].add((move, rule))
                    if kind == "mate":
                        elist.append(("M", move, rule))
                    elif kind == "stale":
                        elist.append(("F", "stalemate", rule, move))
                        local_issue[state].add("stalemate")
                        local_issue[state].add(f"stalemate:{rule}")
                    elif kind == "nocont":
                        elist.append(("F", "nocont", rule, move))
                        local_issue[state].add(f"nocont:{rule}")
                    else:
                        nwk, nwq, nbk = (dest, wq, bk) if frm == wk else (wk, dest, bk)
                        child = pack(SIDE_B, nwk, nwq, nbk, nxt)
                        elist.append(("C", child, move, rule))
                        next_states[state].append(child)
                        if child not in came:
                            came[child] = (state, move, rule)
                        if child not in seen:
                            seen.add(child)
                            queue.append(child)
            edges[state] = elist
        else:
            black_states += 1
            elist = []
            for dest in black_moves(wk, wq, bk):
                move = uci(bk, dest)
                if dest == wq:
                    elist.append(("F", "queen", "-", move))
                    local_issue[state].add("queen")
                    continue
                child = pack(SIDE_W, wk, wq, dest, mem)
                elist.append(("C", child, move, None))
                next_states[state].append(child)
                if child not in came:
                    came[child] = (state, move, None)
                if child not in seen:
                    seen.add(child)
                    queue.append(child)
            if not elist:
                # Black to move with no move should have been classified earlier.
                if black_in_check(wk, wq, bk):
                    elist.append(("M", "-", None))
                else:
                    elist.append(("F", "stalemate", "-", "black has no move"))
                    local_issue[state].add("stalemate")
            edges[state] = elist
        if progress and (white_states + black_states) % 100000 == 0:
            print(
                f"states {white_states + black_states} white {white_states} black {black_states} queue {len(queue)}",
                file=sys.stderr,
            )

    if progress:
        print(
            f"graph built: white {white_states} black {black_states} edges-nodes {len(edges)}",
            file=sys.stderr,
        )

    # Kahn propagation: a node succeeds only when every successor succeeds.
    parents = defaultdict(list)
    for state, elist in edges.items():
        for edge in elist:
            if edge[0] == "C":
                parents[edge[1]].append(state)

    seen_fail = set()
    seen_ok = set()
    unproven = {}
    for state, elist in edges.items():
        has_fail = False
        pending = 0
        for edge in elist:
            if edge[0] == "F":
                has_fail = True
            elif edge[0] == "C":
                pending += 1
        if has_fail or not elist:
            seen_fail.add(state)
        else:
            unproven[state] = pending
            if pending == 0:
                seen_ok.add(state)

    length = {}
    best_index = {}

    def consider_length(state):
        side = unpack(state)[0]
        best_L = -1
        best_i = None
        best_uci = None
        for i, edge in enumerate(edges[state]):
            if edge[0] == "M":
                add = 1 if side == SIDE_W else 0
                cand = add
                move = edge[1]
            elif edge[0] == "C":
                add = 1 if side == SIDE_W else 0
                cand = add + length[edge[1]]
                move = edge[2]
            else:
                continue
            if cand > best_L or (cand == best_L and (best_uci is None or move < best_uci)):
                best_L = cand
                best_i = i
                best_uci = move
        length[state] = best_L
        best_index[state] = best_i

    work = deque((state, False) for state in seen_fail)
    work.extend((state, True) for state in seen_ok)
    while work:
        state, ok = work.popleft()
        if ok:
            if state not in length:
                consider_length(state)
            for parent in parents[state]:
                if parent in seen_fail or parent in seen_ok:
                    continue
                unproven[parent] -= 1
                if unproven[parent] == 0:
                    seen_ok.add(parent)
                    work.append((parent, True))
        else:
            for parent in parents[state]:
                if parent in seen_fail:
                    continue
                seen_fail.add(parent)
                # A parent can already have been queued as a future success if a
                # bug decremented it to zero. Keep the fail.
                if parent in seen_ok:
                    seen_ok.discard(parent)
                    length.pop(parent, None)
                work.append((parent, False))

    unresolved = set(edges) - seen_ok - seen_fail
    cycle_nodes = find_cycle_nodes(next_states, edges)
    if progress:
        print(
            f"ok {len(seen_ok)} fail {len(seen_fail)} unresolved {len(unresolved)} cycle-nodes {len(cycle_nodes)}",
            file=sys.stderr,
        )

    # Starts.
    success_L = {}
    fail_starts = []
    for pos, state in start_state.items():
        if state in seen_ok:
            success_L[pos] = length[state]
        else:
            fail_starts.append(pos)

    # Reverse graph for affected-start counts.
    rev = defaultdict(list)
    for state, children in next_states.items():
        for child in children:
            rev[child].append(state)

    def starts_reaching(seeds):
        visited = set()
        dq = deque()
        for seed in seeds:
            if seed not in visited:
                visited.add(seed)
                dq.append(seed)
        count = 0
        while dq:
            node = dq.popleft()
            if unpack(node)[0] == SIDE_W and unpack(node)[4] == M_START:
                count += 1
            for parent in rev[node]:
                if parent not in visited:
                    visited.add(parent)
                    dq.append(parent)
        return count

    # Issue seeds.
    seeds = defaultdict(set)
    for state, keys in local_issue.items():
        for key in keys:
            seeds[key].add(state)
    # Notes stored as keys already. Star notes are in local_issue via _note_key.
    # end_reply and star_* were added. Good.

    # Non-termination: any start that can reach a cycle, or that itself never resolves.
    cycle_seeds = set(cycle_nodes) | unresolved
    cycle_starts = starts_reaching(cycle_seeds) if cycle_seeds else 0

    # Failure categories for the table.
    def start_count(prefix):
        total_seeds = set()
        for key, group in seeds.items():
            if key == prefix or key.startswith(prefix + ":"):
                total_seeds |= group
        if not total_seeds:
            return 0
        return starts_reaching(total_seeds)

    # Per-rule breakdowns.
    def by_rule(prefix):
        out = []
        for key in sorted(seeds):
            if key == prefix or key.startswith(prefix + ":"):
                rule = key.split(":", 1)[1] if ":" in key else "-"
                out.append((key, rule, starts_reaching(seeds[key]), len(seeds[key])))
        return out

    # Threefold.
    threefold_side, threefold_board, threefold_note = threefold_report(
        next_states, edges, cycle_nodes, progress=progress
    )

    # Longest line.
    longest = None
    if success_L:
        max_L = max(success_L.values())
        # Stable witness: smallest FEN among starts with that length.
        candidates = sorted(
            (fen_of(*pos), pos) for pos, L in success_L.items() if L == max_L
        )
        fen_l, pos_l = candidates[0]
        line = reconstruct_longest(start_state[pos_l], edges, best_index)
        longest = (max_L, fen_l, line, len(candidates))
    else:
        max_L = None

    # Mean.
    if success_L:
        total = sum(success_L.values())
        mean = Decimal(total) / Decimal(len(success_L))
        mean_s = format(mean, ".9f")
    else:
        total = 0
        mean_s = ""

    # Witnesses, one per issue key.
    witnesses = {}
    for key, group in seeds.items():
        state = min(group)  # stable
        witnesses[key] = witness_for(key, state, came, edges, local_issue)

    if cycle_starts and "cycle" not in witnesses:
        state = min(cycle_seeds)
        witnesses["cycle"] = witness_for("cycle", state, came, edges, local_issue, cycle_nodes)

    result = {
        "starts": starts,
        "start_state": start_state,
        "success_L": success_L,
        "board_moves": board_moves,
        "edges": edges,
        "white_states": white_states,
        "black_states": black_states,
        "seen_ok": seen_ok,
        "seen_fail": seen_fail,
        "unresolved": unresolved,
        "cycle_nodes": cycle_nodes,
        "cycle_starts": cycle_starts,
        "max_L": max_L,
        "mean_s": mean_s,
        "total_L": total,
        "longest": longest,
        "seeds": seeds,
        "witnesses": witnesses,
        "starts_reaching": starts_reaching,
        "start_count": start_count,
        "by_rule": by_rule,
        "threefold_side": threefold_side,
        "threefold_board": threefold_board,
        "threefold_note": threefold_note,
        "notes_at": notes_at,
        "length": length,
        "best_index": best_index,
        "came": came,
        "next_states": next_states,
    }
    return result


def _note_key(note) -> str:
    kind = note[0]
    rule = note[1] if len(note) > 1 else "-"
    if kind == "end_reply":
        return f"end_reply:{rule}:{note[2]}"
    if kind == "claim_not_mate":
        return f"claim_not_mate:{rule}:{note[2]}"
    return f"{kind}:{rule}"


def find_cycle_nodes(next_states, edges):
    color = {}
    in_cycle = set()
    for start in edges:
        if start in color:
            continue
        stack = [(start, iter(next_states.get(start, ())))]
        color[start] = 1
        path = [start]
        index = {start: 0}
        while stack:
            node, iterator = stack[-1]
            try:
                nxt = next(iterator)
            except StopIteration:
                stack.pop()
                path.pop()
                index.pop(node, None)
                color[node] = 2
                continue
            col = color.get(nxt, 0)
            if col == 1:
                begin = index[nxt]
                for item in path[begin:]:
                    in_cycle.add(item)
            elif col == 0:
                color[nxt] = 1
                index[nxt] = len(path)
                path.append(nxt)
                stack.append((nxt, iter(next_states.get(nxt, ()))))
    return in_cycle


def reconstruct_longest(state, edges, best_index):
    """Return a list of (uci, rule or None, side) from a successful start to mate."""
    line = []
    guard = 0
    while True:
        guard += 1
        if guard > 10000:
            break
        edge = edges[state][best_index[state]]
        side = unpack(state)[0]
        if edge[0] == "M":
            if side == SIDE_W:
                line.append((edge[1], edge[2], SIDE_W))
            break
        if edge[0] != "C":
            break
        _tag, child, move, rule = edge
        line.append((move, rule, side))
        state = child
    return line


def path_to(state, came):
    chain = []
    guard = 0
    while state in came and guard < 10000:
        prev, move, rule = came[state]
        chain.append((move, rule, unpack(prev)[0]))
        state = prev
        guard += 1
    chain.reverse()
    return chain, state


def format_line(chain) -> str:
    parts = []
    move_no = 1
    i = 0
    while i < len(chain):
        move, rule, side = chain[i]
        if side == SIDE_W:
            label = f"{move_no}. {move_san_like(move)}"
            if rule:
                label += f" {{{rule}}}"
            if i + 1 < len(chain) and chain[i + 1][2] == SIDE_B:
                bmove = chain[i + 1][0]
                label += f" {move_san_like(bmove)}"
                i += 2
            else:
                i += 1
            parts.append(label)
            move_no += 1
        else:
            parts.append(f"{move_no}... {move_san_like(move)}")
            i += 1
            move_no += 1
    return " ".join(parts)


def move_san_like(move: str) -> str:
    """UCI is the required notation in the files; the report shows UCI too."""
    return move


def witness_for(key, state, came, edges, local_issue, cycle_nodes=None):
    side, wk, wq, bk, mem = unpack(state)
    chain, root = path_to(state, came)
    # Attach the local failing or notable move when it is an edge.
    extra = None
    rule = key.split(":")[1] if ":" in key else "-"
    for edge in edges.get(state, ()):
        if edge[0] == "F" and (rule == "-" or edge[2] == rule or key.startswith(edge[1])):
            extra = edge
            break
        if edge[0] == "M" and rule in edge:
            extra = edge
            break
    if extra is not None and extra[0] == "F":
        # ('F', kind, rule, detail)
        if extra[1] in ("stalemate", "nocont", "illegal") and extra[3] and extra[3] not in ("black has no move",):
            chain = chain + [(extra[3], extra[2], side)]
        elif extra[1] == "queen":
            chain = chain + [(extra[3], None, SIDE_B)]
    quote_rule = rule if rule in QUOTE else None
    if quote_rule is None:
        for edge in edges.get(state, ()):
            if len(edge) > 2 and edge[2] in QUOTE:
                quote_rule = edge[2]
                break
    return {
        "key": key,
        "fen": fen_of(wk, wq, bk, "w" if side == SIDE_W else "b"),
        "side": "White" if side == SIDE_W else "Black",
        "memory": MEM_NAME.get(mem, str(mem)),
        "mem": mem,
        "rule": rule,
        "quote": QUOTE.get(quote_rule, ""),
        "line": format_line(chain),
        "root_fen": fen_of(*unpack(root)[1:4]) if True else "",
        "detail": extra[3] if extra is not None and extra[0] == "F" else "",
    }


def threefold_report(next_states, edges, cycle_nodes, progress=True):
    """Return (side_repeat, board_repeat, note).

    side_repeat: the same piece placement and the same side to move can occur
    three times on one permitted path.
    board_repeat: the same piece placement, ignoring side to move, can occur
    three times on one permitted path, counting both sides' turns.
    """
    if cycle_nodes:
        return True, True, "A permitted cycle repeats its boards without end."

    # Acyclic. The same (placement, side, memory) cannot recur. Three visits of
    # (placement, side) need three memories; three visits of a placement can
    # also mix the two sides.
    groups_side = defaultdict(list)
    groups_board = defaultdict(list)
    for state in edges:
        side, wk, wq, bk, mem = unpack(state)
        groups_side[(wk, wq, bk, side)].append(state)
        groups_board[(wk, wq, bk)].append(state)

    side_big = {k: v for k, v in groups_side.items() if len(v) >= 3}
    board_big = {k: v for k, v in groups_board.items() if len(v) >= 3}
    if progress:
        print(
            f"threefold candidates: side {len(side_big)} board {len(board_big)}",
            file=sys.stderr,
        )
    side_yes = chain_repeats(next_states, side_big, 3) if side_big else False
    board_yes = chain_repeats(next_states, board_big, 3) if board_big else False
    return side_yes, board_yes, "The permitted graph has no cycle."


def chain_repeats(next_states, groups, need: int) -> bool:
    """True if some path visits `need` distinct states that share a group label.

    The graph must be acyclic. A path visits three labelled states when one of
    them can reach a second and that second can reach a third.
    """
    for nodes in groups.values():
        node_set = set(nodes)
        reaches = {}
        for src in nodes:
            found = set()
            seen = {src}
            dq = deque((src,))
            while dq:
                cur = dq.popleft()
                for nxt in next_states.get(cur, ()):
                    if nxt in seen:
                        continue
                    seen.add(nxt)
                    if nxt in node_set:
                        found.add(nxt)
                    dq.append(nxt)
            reaches[src] = found
        if need == 3:
            for src, found in reaches.items():
                for mid in found:
                    if reaches[mid]:
                        return True
        else:
            for found in reaches.values():
                if len(found) >= need - 1:
                    return True
    return False


def write_tsv(result, folder):
    start_state = result["start_state"]
    success_L = result["success_L"]
    edges = result["edges"]
    board_moves = result["board_moves"]

    per_path = os.path.join(folder, "per-start.tsv")
    reached_path = os.path.join(folder, "reached.tsv")
    rows = []
    for wk, wq, bk in result["starts"]:
        fen = fen_of(wk, wq, bk)
        state = start_state[(wk, wq, bk)]
        if (wk, wq, bk) in success_L:
            L = str(success_L[(wk, wq, bk)])
        else:
            L = "-"
        moves = []
        for edge in edges[state]:
            if edge[0] in ("M", "C"):
                moves.append(edge[1] if edge[0] == "M" else edge[2])
            elif edge[0] == "F" and edge[1] in ("stalemate", "nocont") and edge[3] not in ("black has no move",):
                # A legal method move that ends the game or has no written continuation.
                moves.append(edge[3])
        moves = sorted(set(moves))
        rows.append((fen, L, " ".join(moves)))
    rows.sort()
    with open(per_path, "w", encoding="utf-8") as fh:
        for fen, L, moves in rows:
            fh.write(f"{fen}\t{L}\t{moves}\n")

    reached_rows = []
    # Every White-to-move board that occurs. Every legal start occurs, and
    # every later White-to-move board is one of those positions.
    seen_boards = set()
    for wk, wq, bk in result["starts"]:
        seen_boards.add((wk, wq, bk))
    for fen_pos in seen_boards:
        fen = fen_of(*fen_pos)
        items = sorted(board_moves.get(fen_pos, ()), key=lambda item: (item[0], item[1]))
        text = " ".join(f"{move}:{rule}" for move, rule in items)
        reached_rows.append((fen, text))
    reached_rows.sort()
    with open(reached_path, "w", encoding="utf-8") as fh:
        for fen, text in reached_rows:
            fh.write(f"{fen}\t{text}\n")
    return per_path, reached_path, len(rows), len(reached_rows)


def write_measurement(result, folder):
    path = os.path.join(folder, "measurement.md")
    n = len(result["starts"])
    n_ok = len(result["success_L"])
    max_L = result["max_L"]
    mean_s = result["mean_s"]
    lines = []
    lines.append("# Measurement of KQK Knight Follow")
    lines.append("")
    lines.append("The definitions and playing instructions in `method.md` decide the moves. Explanations and the companion were not used to add or remove a move.")
    lines.append("")
    lines.append("A starting position is legal when White has king and queen, Black has king, the three pieces stand on different squares, the kings are not adjacent, and Black is not in check. White is to move and the half-move clock is zero. Castling and en passant rights are absent.")
    lines.append("")
    lines.append("A state is a piece placement, the side to move, and the method's remembered continuation. Terminal checkmate and stalemate positions are not given a continuation, so they are not counted as states. The position after the queen is captured is not counted either.")
    lines.append("")
    lines.append("| Indicator | Result |")
    lines.append("| --- | --- |")
    lines.append(f"| Legal starting positions examined | {n} |")
    lines.append(f"| Starts that mate under every choice and reply | {n_ok} |")
    if max_L is None:
        lines.append("| Maximum L(s) | |")
        lines.append("| Mean L(s), each start weighted once, to nine decimals | |")
    else:
        lines.append(f"| Maximum L(s) | {max_L} |")
        lines.append(f"| Mean L(s), each start weighted once, to nine decimals | {mean_s} |")
    lines.append(
        f"| States reached (board together with remembered state) | {result['white_states'] + result['black_states']} |"
    )
    lines.append("")
    lines.append(f"White-to-move states: {result['white_states']}. Black-to-move states: {result['black_states']}.")
    lines.append("")

    # Failure types.
    lines.append("## Failure types and number of affected starts")
    lines.append("")
    fail_rows = []
    cycle_n = result["cycle_starts"]
    if cycle_n:
        fail_rows.append(("play does not end (cycle)", cycle_n))
    for label, prefix in (
        ("stalemate", "stalemate"),
        ("loss of the queen", "queen"),
        ("illegal instructed move", "illegal"),
        ("missing instructed move", "missing"),
        ("instruction gap", "gap"),
        ("mate rule did not mate and gave no continuation", "nocont"),
    ):
        count = result["start_count"](prefix)
        if count:
            fail_rows.append((label, count))
    if not fail_rows:
        lines.append("No start fails. Every permitted continuation ends in checkmate.")
    else:
        lines.append("| Failure | Affected starts |")
        lines.append("| --- | --- |")
        for label, count in fail_rows:
            lines.append(f"| {label} | {count} |")
    lines.append("")
    lines.append(f"Starts that fail for any reason: {n - n_ok}.")
    lines.append("")

    lines.append("## Instruction-gap results, rules and affected starts")
    lines.append("")
    gap_rows = [row for row in result["by_rule"]("gap") if row[0].startswith("gap")]
    # by_rule includes keys starting with prefix. Also star_gap is a note.
    if not gap_rows:
        lines.append("No instruction-gap result occurs.")
    else:
        lines.append("| Rule | Affected starts | States where it occurs |")
        lines.append("| --- | --- | --- |")
        for key, rule, nstarts, nstates in gap_rows:
            lines.append(f"| {rule} | {nstarts} | {nstates} |")
    lines.append("")

    lines.append("## Rules marked as one-move rules that gave no move or several")
    lines.append("")
    star_rows = result["by_rule"]("star_zero") + result["by_rule"]("star_multi") + result["by_rule"]("star_gap")
    if not star_rows:
        lines.append("Every starred rule that applied supplied exactly one legal move.")
    else:
        lines.append("| Case | Rule | Affected starts | States |")
        lines.append("| --- | --- | --- | --- |")
        for key, rule, nstarts, nstates in star_rows:
            lines.append(f"| {key} | {rule} | {nstarts} | {nstates} |")
    lines.append("")

    lines.append("## Moves that end the game under a rule whose text requires a Black reply and a continuation")
    lines.append("")
    end_rows = result["by_rule"]("end_reply")
    if not end_rows:
        lines.append("No such move occurs.")
    else:
        lines.append("| Case | Affected starts | States |")
        lines.append("| --- | --- | --- |")
        for key, rule, nstarts, nstates in end_rows:
            lines.append(f"| {key} | {nstarts} | {nstates} |")
    lines.append("")
    lines.append("Rule 1.2 says that checkmate ends the game, so a mating move under 1.2 is not listed. Rules 0.1 and 4.1 say the move is mate. A checkmate under any other rule is listed, and so is a stalemate under 1.2 or under any rule that asks for a Black reply.")
    lines.append("")

    side_yes = result["threefold_side"]
    board_yes = result["threefold_board"]
    if side_yes or board_yes:
        threefold = "Yes. " + result["threefold_note"]
    else:
        threefold = "No. " + result["threefold_note"]
    lines.append("## Threefold")
    lines.append("")
    lines.append(threefold)
    lines.append("")
    lines.append(
        f"Same placement and the same side to move three times on one path: {'yes' if side_yes else 'no'}."
    )
    lines.append(
        f"Same placement ignoring side to move, counted on both sides' turns, three times on one path: {'yes' if board_yes else 'no'}."
    )
    lines.append("")
    lines.append("Clocks, castling and en passant are not part of the board. A cycle of remembered states repeats a board without end, so it counts as threefold.")
    lines.append("")

    lines.append("## Exhaustive run")
    lines.append("")
    lines.append("Yes. Every legal start was examined, and every permitted White move and every legal Black reply was followed, including tied choices.")
    lines.append("")

    lines.append("## Witnesses")
    lines.append("")
    if not result["witnesses"]:
        lines.append("No failure, gap, one-move anomaly or reply-less ending occurred.")
    else:
        for key in sorted(result["witnesses"]):
            wit = result["witnesses"][key]
            lines.append(f"### {key}")
            lines.append("")
            lines.append(f"- FEN: `{wit['fen']}`")
            lines.append(f"- Side to move: {wit['side']}")
            lines.append(f"- Remembered state: {wit['memory']}")
            lines.append(f"- Rule: {wit['rule']}")
            if wit["quote"]:
                lines.append(f"- Instruction: \"{wit['quote']}\"")
            if wit["detail"]:
                lines.append(f"- Detail: {wit['detail']}")
            lines.append(f"- Line from the start that reaches it: {wit['line'] or '(the position is the start)'}")
            lines.append("")

    lines.append("## Longest line")
    lines.append("")
    if result["longest"] is None:
        lines.append("No successful start.")
    else:
        max_L, fen_l, line, how_many = result["longest"]
        lines.append(f"L(s) = {max_L}. {how_many} successful starts have this length. One of them begins at `{fen_l}`.")
        lines.append("")
        lines.append(format_line(line))
        lines.append("")
        lines.append("Each White move is followed by the rule that selects it. Black moves are the replies on this longest line.")
    lines.append("")

    lines.append("## How to reproduce")
    lines.append("")
    lines.append("```")
    lines.append("python3 kqk_knight_follow.py")
    lines.append("```")
    lines.append("")
    lines.append("The command rewrites `per-start.tsv`, `reached.tsv` and `measurement.md` in this folder. `python-chess` is not required for the measurement. It is used only by `--test`.")
    lines.append("")
    lines.append(f"Sum of L(s) over the {n_ok} successful starts: {result['total_L']}.")
    lines.append("")

    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return path


# ---------------------------------------------------------------------------
# Tests against the companion games and the library.

RULE_RE = re.compile(r"\[%rule\s+([0-9]+\.[0-9]+)\]")


def replay_pgn(path):
    import chess
    import chess.pgn

    with open(path, encoding="utf-8") as fh:
        game = chess.pgn.read_game(fh)
    board = game.board()
    node = game
    mem = M_START
    errors = []
    white_index = 0
    while node.variations:
        node = node.variation(0)
        move = node.move
        if board.turn == chess.WHITE:
            white_index += 1
            wk = board.king(chess.WHITE)
            wq = board.pieces(chess.QUEEN, chess.WHITE).pop()
            bk = board.king(chess.BLACK)
            actions, notes, error = decide(wk, wq, bk, mem)
            uci_move = move.uci()
            match = RULE_RE.search(node.comment or "")
            printed = match.group(1) if match else None
            found = [a for a in actions if uci(a[0], a[1]) == uci_move]
            if error is not None:
                errors.append(f"move {white_index}: engine error {error} at {board.fen()} mem {mem}")
            elif not found:
                got = sorted(f"{uci(a[0], a[1])}:{a[2]}" for a in actions)
                errors.append(
                    f"move {white_index}: {uci_move} not permitted at {board.fen()} mem {MEM_NAME[mem]} got {got}"
                )
            else:
                rules = {a[2] for a in found}
                if printed and printed not in rules:
                    errors.append(
                        f"move {white_index}: {uci_move} permitted by {sorted(rules)} but PGN says {printed}"
                    )
                chosen = None
                for action in found:
                    if printed is None or action[2] == printed:
                        chosen = action
                        break
                if chosen is None:
                    chosen = found[0]
                kind = chosen[3]
                board.push(move)
                if kind == "mate":
                    if not board.is_checkmate():
                        errors.append(f"move {white_index}: rule {chosen[2]} treated as mate but library disagrees")
                    mem = None
                elif kind == "stale":
                    if not board.is_stalemate():
                        errors.append(f"move {white_index}: treated as stalemate but library disagrees")
                    mem = None
                else:
                    if board.is_game_over():
                        errors.append(f"move {white_index}: game ended under {chosen[2]} but engine continued")
                    mem = chosen[4]
        else:
            if move not in board.legal_moves:
                errors.append(f"illegal black reply {move.uci()} at {board.fen()}")
            board.push(move)
    if not board.is_checkmate():
        errors.append(f"game does not end in checkmate: {board.fen()} result {board.result()}")
    return errors


def run_companion_tests():
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "companion", "games")
    failed = 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".pgn"):
            continue
        errors = replay_pgn(os.path.join(folder, name))
        if errors:
            failed += 1
            print(f"FAIL {name}")
            for err in errors:
                print("  ", err)
        else:
            print(f"ok   {name}")
    return failed


def expect_moves(fen, mem, expected):
    """expected is a set of (uci, rule) or None to print the moves."""
    wk, wq, bk = parse_fen_pieces(fen)
    actions, notes, error = decide(wk, wq, bk, mem)
    got = sorted((uci(a[0], a[1]), a[2]) for a in actions)
    if error is not None and expected:
        return [f"{fen} error {error} notes {notes} expected {sorted(expected)}"]
    if expected is None:
        print(fen, MEM_NAME[mem], got, notes, error)
        return []
    if set(got) != set(expected):
        return [f"{fen} mem {mem}: got {got} expected {sorted(expected)} notes {notes} error {error}"]
    return []


def run_unit_tests():
    errors = []
    # Companion and method examples. Exact sets where the text says "only" or lists every move.
    cases = [
        # Game 1 start: only Qh1 under 1.3.
        ("8/8/8/8/8/8/3k4/5KQ1 w - - 0 1", M_START, {("g1h1", "1.3")}),
        # After 1...Kd3. Qh2 and Qg2 under 1.1.
        ("8/8/8/8/8/3k4/8/5K1Q w - - 0 1", M_R11, {("h1h2", "1.1"), ("h1g2", "1.1")}),
        # Method example and neighbouring-file game: five 2.2 moves, not Qg6.
        ("7k/8/8/8/8/8/8/K5Q1 w - - 0 1", M_START, {
            ("g1g2", "2.2"), ("g1g3", "2.2"), ("g1g4", "2.2"), ("g1g5", "2.2"), ("g1a7", "2.2"),
        }),
        # Method: Kf1 Qa2 Kc3, 3.3 plays Qe2 only.
        ("8/8/8/8/8/2k5/Q7/5K2 w - - 0 1", M_START, {("a2e2", "3.3")}),
        # Ka1 Qc4 Ka7 as a fresh start is phase two: the queen is not yet at
        # knight distance. The same moves under 3.4 arise only when play has
        # already resumed inside phase three.
        ("8/k7/8/8/2Q5/8/8/K7 w - - 0 1", M_START, {("c4b5", "2.1"), ("c4c6", "2.1")}),
        ("8/k7/8/8/2Q5/8/8/K7 w - - 0 1", M_R31, {("c4b5", "3.4"), ("c4c6", "3.4")}),
        # 4.3 Ke7. Phase zero does not apply.
        ("k3K3/3Q4/8/8/8/8/8/8 w - - 0 1", M_START, {("e8e7", "4.3")}),
        # 4.4 Kg6.
        ("7k/4Q3/8/7K/8/8/8/8 w - - 0 1", M_START, {("h5g6", "4.4")}),
        # Phase zero before phase four.
        ("k7/3Q4/2K5/8/8/8/8/8 w - - 0 1", M_START, {("d7b7", "0.1")}),
        # Same board reached in phase four is 4.1, not 0.1.
        ("k7/3Q4/2K5/8/8/8/8/8 w - - 0 1", M_R41, {("d7b7", "4.1")}),
        # Guarded build: only Qd7 under 1.1.
        ("2k5/8/2K5/8/8/8/3Q4/8 w - - 0 1", M_START, {("d2d7", "1.1")}),
    ]
    for fen, mem, expected in cases:
        errors.extend(expect_moves(fen, mem, expected))

    # Subset claims.
    subsets = [
        ("8/8/8/8/8/k7/2KQ4/8 w - - 0 1", M_START, {("d2a5", "1.2")}),
        ("8/8/8/8/8/2K5/4k3/Q7 w - - 0 1", M_START, {("a1a8", "1.4"), ("a1h1", "1.4")}),
        ("8/6k1/8/8/8/8/8/K2Q4 w - - 0 1", M_START, {("d1f3", "2.2"), ("d1f1", "2.2"), ("d1d6", "2.2")}),
    ]
    for fen, mem, expected in subsets:
        wk, wq, bk = parse_fen_pieces(fen)
        actions, notes, error = decide(wk, wq, bk, mem)
        got = {(uci(a[0], a[1]), a[2]) for a in actions}
        if error is not None or not expected <= got:
            errors.append(f"subset {fen}: got {sorted(got)} error {error} missing {sorted(expected - got)}")

    # Invalid cage: queen a knight move from a1, king h8, black a1. Not a valid quarter cage.
    # White to move with black in the corner and not in check: queen c2 does not attack a1? 
    # c2 to a1 is dx=2 dy=1, not a queen line. Kings h8 and a1 are far. Legal.
    cage = quarter_cage(parse_sq("h8"), parse_sq("c2"), parse_sq("a1"))
    if cage is not None:
        errors.append(f"c2/a1 should not be a valid quarter cage, got {cage}")

    # Stalemate geometry used by the method note: Qg6, Kh8, Ka1, Black to move.
    if classify(parse_sq("a1"), parse_sq("g6"), parse_sq("h8")) != "stale":
        errors.append("Qg6 vs Kh8 should be stalemate")

    # Qa5 mate vs Ka3 with Kc2.
    if classify(parse_sq("c2"), parse_sq("a5"), parse_sq("a3")) != "mate":
        errors.append("Qa5 vs Ka3 should be mate")

    # Target cage squares: queen d2, black b1, white c4 is outside and not yet on c3.
    cage = quarter_cage(parse_sq("c4"), parse_sq("d2"), parse_sq("b1"))
    if cage is None or not is_target(cage, parse_sq("d2")):
        errors.append(f"d2/b1/c4 should be a target cage, got {cage}")

    if errors:
        print("UNIT FAILURES")
        for err in errors:
            print(" ", err)
    else:
        print(f"unit tests passed ({len(cases)} exact positions)")
    return len(errors)


def verify_against_library(limit=None):
    import chess

    checked = 0
    mismatches = 0
    for wk, wq, bk in iter_legal_positions():
        board = chess.Board(None)
        board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
        board.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
        board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
        board.turn = chess.WHITE
        lib = {(mv.from_square, mv.to_square) for mv in board.legal_moves}
        mine = {(wq, dest) for dest in queen_destinations(wq, wk, bk)}
        mine |= {(wk, dest) for dest in king_destinations(wk, wq, bk)}
        if lib != mine:
            mismatches += 1
            if mismatches <= 5:
                print("white move mismatch", fen_of(wk, wq, bk), "lib-only", lib - mine, "mine-only", mine - lib)
        board.turn = chess.BLACK
        lib_b = {mv.to_square for mv in board.legal_moves}
        mine_b = set(black_moves(wk, wq, bk))
        if lib_b != mine_b:
            mismatches += 1
            if mismatches <= 8:
                print("black move mismatch", fen_of(wk, wq, bk, "b"), "lib-only", lib_b - mine_b, "mine-only", mine_b - lib_b)
        # Mate / stalemate classification for one queen move if any.
        board.turn = chess.WHITE
        for dest in list(queen_destinations(wq, wk, bk))[:1]:
            board.push(chess.Move(wq, dest))
            if board.is_checkmate():
                kind = "mate"
            elif board.is_stalemate():
                kind = "stale"
            else:
                kind = "cont"
            if classify(wk, dest, bk) != kind:
                mismatches += 1
                if mismatches <= 10:
                    print("classify mismatch", fen_of(wk, dest, bk, "b"), kind, classify(wk, dest, bk))
            board.pop()
        checked += 1
        if limit is not None and checked >= limit:
            break
        if checked % 20000 == 0:
            print(f"library check {checked}", file=sys.stderr)
    # Illegal positions: black in check must not be yielded. Spot-check opposite.
    print(f"library compared {checked} legal positions, mismatches {mismatches}")
    return mismatches


def show_fen(fen, mem_name):
    names = {v: k for k, v in {
        "start": M_START, "ph2": M_PH2, "ph3": M_PH3, "ph4": M_PH4,
        "r11": M_R11, "r21": M_R21, "r31": M_R31, "r41": M_R41,
        "a12": M_A12, "a22": M_A22,
    }.items()}
    # Accept the short names and the integers' labels above.
    short = {
        "start": M_START, "phase2": M_PH2, "phase3": M_PH3, "phase4": M_PH4,
        "1.1": M_R11, "2.1": M_R21, "3.1": M_R31, "4.1": M_R41,
        "after12": M_A12, "after22": M_A22,
    }
    mem = short.get(mem_name, M_START)
    wk, wq, bk = parse_fen_pieces(fen)
    actions, notes, error = decide(wk, wq, bk, mem)
    print(fen_of(wk, wq, bk))
    print("memory:", MEM_NAME[mem])
    if error:
        print("error:", error)
    for action in actions:
        frm, dest, rule, kind, nxt = action
        nxt_name = MEM_NAME[nxt] if nxt is not None else "-"
        print(f"  {uci(frm, dest)} rule {rule} {kind} next {nxt_name}")
    if notes:
        print("notes:", notes)


def main(argv):
    parser = argparse.ArgumentParser(description="KQK Knight Follow measurement")
    parser.add_argument("--test", action="store_true", help="replay companion games and unit tests")
    parser.add_argument("--verify-lib", action="store_true", help="compare move generation with python-chess")
    parser.add_argument("--verify-limit", type=int, default=None)
    parser.add_argument("--measure", action="store_true", help="run the exhaustive measurement")
    parser.add_argument("--fen", help="print the method moves for one FEN")
    parser.add_argument("--mem", default="start")
    parser.add_argument("--skip-tests", action="store_true")
    args = parser.parse_args(argv)
    folder = os.path.dirname(os.path.abspath(__file__))

    if args.fen:
        show_fen(args.fen, args.mem)
        return 0
    if args.verify_lib:
        return 1 if verify_against_library(args.verify_limit) else 0

    do_test = args.test or not args.measure
    do_measure = args.measure or not args.test
    if args.test and not args.measure:
        do_measure = False
    if args.measure and not args.test:
        do_test = not args.skip_tests

    if do_test and not args.skip_tests:
        print("unit tests")
        if run_unit_tests():
            return 1
        print("companion games")
        if run_companion_tests():
            print("companion replay failed; measurement not started")
            return 1
    if do_measure:
        result = measure(progress=True)
        per_path, reached_path, n_per, n_reached = write_tsv(result, folder)
        md_path = write_measurement(result, folder)
        print(f"wrote {per_path} ({n_per} rows)")
        print(f"wrote {reached_path} ({n_reached} rows)")
        print(f"wrote {md_path}")
        print(
            f"starts {len(result['starts'])} success {len(result['success_L'])} "
            f"max {result['max_L']} mean {result['mean_s']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
