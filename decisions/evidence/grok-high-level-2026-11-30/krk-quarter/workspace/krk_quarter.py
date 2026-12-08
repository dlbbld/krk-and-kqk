#!/usr/bin/env python3
"""KRK quarter-board method.

Run the exhaustive measurement from this folder:

    python3 krk_quarter.py measure

Other commands:

    python3 krk_quarter.py pos FEN
    python3 krk_quarter.py replay
    python3 krk_quarter.py self-check

A general chess library is used only to cross-check legal moves, checkmate
and stalemate, and to read PGN. It does not choose method moves.
"""

from __future__ import annotations

import bisect
import os
import re
import sys
import time
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

# ---------------------------------------------------------------------------
# Squares and geometry

FILES = "abcdefgh"
RANKS = "12345678"


def sq(f: int, r: int) -> int:
    return r * 8 + f


def file_of(s: int) -> int:
    return s & 7


def rank_of(s: int) -> int:
    return s >> 3


def sq_name(s: int) -> str:
    return FILES[s & 7] + RANKS[s >> 3]


def uci(a: int, b: int) -> str:
    return sq_name(a) + sq_name(b)


def sgn(x: int) -> int:
    return (x > 0) - (x < 0)


def chebyshev(a: int, b: int) -> int:
    return max(abs((a & 7) - (b & 7)), abs((a >> 3) - (b >> 3)))


CORNERS = (sq(0, 0), sq(7, 0), sq(0, 7), sq(7, 7))  # a1 h1 a8 h8

KING_STEPS = []
for _s in range(64):
    _f, _r = _s & 7, _s >> 3
    _steps = []
    for _df in (-1, 0, 1):
        for _dr in (-1, 0, 1):
            if _df == 0 and _dr == 0:
                continue
            _nf, _nr = _f + _df, _r + _dr
            if 0 <= _nf < 8 and 0 <= _nr < 8:
                _steps.append(_nr * 8 + _nf)
    KING_STEPS.append(tuple(_steps))

ROOK_RAYS = []
for _s in range(64):
    _f, _r = _s & 7, _s >> 3
    _rays = []
    for _df, _dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        _ray = []
        _nf, _nr = _f + _df, _r + _dr
        while 0 <= _nf < 8 and 0 <= _nr < 8:
            _ray.append(_nr * 8 + _nf)
            _nf += _df
            _nr += _dr
        _rays.append(tuple(_ray))
    ROOK_RAYS.append(tuple(_rays))


def in_corner(s: int) -> bool:
    return s in CORNERS


def in_opposition(a: int, b: int) -> bool:
    af, ar = a & 7, a >> 3
    bf, br = b & 7, b >> 3
    if af == bf and abs(ar - br) == 2:
        return True
    if ar == br and abs(af - bf) == 2:
        return True
    return False


def connected(wk: int, wr: int) -> bool:
    return chebyshev(wk, wr) == 1


def guards(king: int, square: int) -> bool:
    return chebyshev(king, square) == 1


def attacked_by_black_king(square: int, bk: int) -> bool:
    return chebyshev(square, bk) == 1


# ---------------------------------------------------------------------------
# Legal KRK moves. Black has only a king, so there are no pins.

def rook_moves(wr: int, wk: int, bk: int) -> list[int]:
    """Legal rook destinations. Does not include capturing the black king."""
    out = []
    for ray in ROOK_RAYS[wr]:
        for dest in ray:
            if dest == wk or dest == bk:
                break
            out.append(dest)
    return out


def rook_attacks(wr: int, target: int, wk: int) -> bool:
    if (wr & 7) != (target & 7) and (wr >> 3) != (target >> 3):
        return False
    df = sgn((target & 7) - (wr & 7))
    dr = sgn((target >> 3) - (wr >> 3))
    f, r = (wr & 7) + df, (wr >> 3) + dr
    tf, tr = target & 7, target >> 3
    while f != tf or r != tr:
        s = r * 8 + f
        if s == wk:
            return False
        f += df
        r += dr
    return True


def white_king_moves(wk: int, wr: int, bk: int) -> list[int]:
    out = []
    bf, br = bk & 7, bk >> 3
    for dest in KING_STEPS[wk]:
        if dest == wr or dest == bk:
            continue
        if max(abs((dest & 7) - bf), abs((dest >> 3) - br)) < 2:
            continue
        out.append(dest)
    return out


def black_king_moves(wk: int, wr: int, bk: int) -> list[int]:
    """Legal black king destinations, including an unprotected rook capture."""
    out = []
    wf, wrr = wk & 7, wk >> 3
    for dest in KING_STEPS[bk]:
        if dest == wk:
            continue
        if max(abs((dest & 7) - wf), abs((dest >> 3) - wrr)) < 2:
            continue
        if dest != wr and rook_attacks(wr, dest, wk):
            continue
        out.append(dest)
    return out


def black_in_check(wk: int, wr: int, bk: int) -> bool:
    if chebyshev(wk, bk) <= 1:
        return True
    return rook_attacks(wr, bk, wk)


def is_checkmate(wk: int, wr: int, bk: int) -> bool:
    return black_in_check(wk, wr, bk) and not black_king_moves(wk, wr, bk)


def is_stalemate(wk: int, wr: int, bk: int) -> bool:
    return (not black_in_check(wk, wr, bk)) and not black_king_moves(wk, wr, bk)


# ---------------------------------------------------------------------------
# Quarter cages

def quarter_cage(wk: int, wr: int, bk: int):
    """Return the quarter cage, or None.

    A 2x2 block is returned with valid=False. Any other cage is valid.
    Tuple: (corner, size, minf, maxf, minr, maxr, width, height, valid).
    """
    rf, rr = wr & 7, wr >> 3
    bf, br = bk & 7, bk >> 3
    if bf == rf or br == rr:
        return None
    cf = 0 if bf < rf else 7
    cr = 0 if br < rr else 7
    minf = cf if cf < rf else rf
    maxf = rf if cf < rf else cf
    minr = cr if cr < rr else rr
    maxr = rr if cr < rr else cr
    kf, kr = wk & 7, wk >> 3
    if minf <= kf <= maxf and minr <= kr <= maxr:
        return None
    width = maxf - minf + 1
    height = maxr - minr + 1
    # Black is strictly inside this box and off the rook's line.
    corner = cr * 8 + cf
    size = width * height
    valid = not (width == 2 and height == 2)
    return (corner, size, minf, maxf, minr, maxr, width, height, valid)


def valid_cage(wk: int, wr: int, bk: int):
    cage = quarter_cage(wk, wr, bk)
    if cage is None or not cage[8]:
        return None
    return cage


def is_one_line(cage) -> bool:
    if cage is None or not cage[8]:
        return False
    return cage[6] == 2 or cage[7] == 2


def is_one_rank(cage) -> bool:
    return cage is not None and cage[8] and cage[7] == 2


def is_one_file(cage) -> bool:
    return cage is not None and cage[8] and cage[6] == 2


def outside_cage(square: int, cage) -> bool:
    f, r = square & 7, square >> 3
    _c, _s, minf, maxf, minr, maxr, _w, _h, _v = cage
    return not (minf <= f <= maxf and minr <= r <= maxr)


def shrink_targets(wr: int, corner: int) -> tuple[int, int]:
    """(square on the rook's rank, square on the rook's file), towards the corner."""
    cf, cr = corner & 7, corner >> 3
    rf, rr = wr & 7, wr >> 3
    fs = sgn(cf - rf)
    rs = sgn(cr - rr)
    return (rr * 8 + (rf + fs), (rr + rs) * 8 + rf)


def lock_squares(cage, wr: int) -> tuple[int, int, str]:
    """Rook lock, king lock, and 'R' or 'F'."""
    corner, _size, _minf, _maxf, _minr, _maxr, width, height, _valid = cage
    cf, cr = corner & 7, corner >> 3
    rf, rr = wr & 7, wr >> 3
    fs = sgn(rf - cf)
    rs = sgn(rr - cr)
    if height == 2:
        rook_lock = (cr + rs) * 8 + (cf + 2 * fs)
        king_lock = (cr + 2 * rs) * 8 + (cf + fs)
        return rook_lock, king_lock, "R"
    if width == 2:
        rook_lock = (cr + 2 * rs) * 8 + (cf + fs)
        king_lock = (cr + rs) * 8 + (cf + 2 * fs)
        return rook_lock, king_lock, "F"
    raise ValueError("lock squares require a one-line cage")


def is_target_cage(wk: int, wr: int, bk: int) -> bool:
    cage = valid_cage(wk, wr, bk)
    if not is_one_line(cage):
        return False
    rl, kl, _axis = lock_squares(cage, wr)
    return wr == rl and wk == kl


# ---------------------------------------------------------------------------
# Program counter and remembered locks

# Actionable program counters. Entry redirects are resolved before a state
# is stored, except GAP, which is stored so the position is counted.
AT_11 = 1
AT_21 = 2
AT_31 = 3
P4R = 4
P4F = 5
AT_5R = 6
AT_5F = 7
A2_11 = 8
A3_11 = 9
B2_11 = 10
B3_11 = 11
A2_21 = 12
A3_21 = 13
B2_21 = 14
B3_21 = 15
S32_2 = 16
S5R_2 = 17
S5F_2 = 18
GAP = 19
START = 20
ENTER_2 = 21
ENTER_3 = 22
ENTER_4 = 23
ENTER_5 = 24

PC_NAME = {
    AT_11: "phase 1 at 1.1",
    AT_21: "phase 2 at 2.1",
    AT_31: "phase 3 at 3.1",
    P4R: "phase 4 at 4.R1",
    P4F: "phase 4 at 4.F1",
    AT_5R: "phase 5 at 5.R1",
    AT_5F: "phase 5 at 5.F1",
    A2_11: "1.1 manoeuvre step 2 (file opposition)",
    A3_11: "1.1 manoeuvre step 3 (file opposition)",
    B2_11: "1.1 manoeuvre step 2 (rank opposition)",
    B3_11: "1.1 manoeuvre step 3 (rank opposition)",
    A2_21: "2.1 manoeuvre step 2 (file opposition)",
    A3_21: "2.1 manoeuvre step 3 (file opposition)",
    B2_21: "2.1 manoeuvre step 2 (rank opposition)",
    B3_21: "2.1 manoeuvre step 3 (rank opposition)",
    S32_2: "3.2 step 2",
    S5R_2: "5.R2 step 2",
    S5F_2: "5.F2 step 2",
    GAP: "instruction gap",
    START: "start",
    ENTER_2: "enter phase 2",
    ENTER_3: "enter phase 3",
    ENTER_4: "enter phase 4",
    ENTER_5: "enter phase 5",
}

# Gap reasons stored in the lock id when pc == GAP.
GAP_PHASE4 = 1
GAP_PHASE5 = 2
GAP_TEXT = {
    GAP_PHASE4: (
        "phase 4",
        "Before deciding whether to enter phase four, identify the rook cage "
        "lock square and the king cage lock square for the current one-line "
        "quarter cage.",
    ),
    GAP_PHASE5: (
        "phase 5",
        "For a one-rank quarter cage, follow 5.R1–5.R2. Otherwise, for a "
        "one-file quarter cage, follow 5.F1–5.F2.",
    ),
}

lock_index = {(None, None): 0}
lock_list = [(None, None)]


def locks_id(rl, kl) -> int:
    key = (rl, kl)
    i = lock_index.get(key)
    if i is None:
        i = len(lock_list)
        lock_index[key] = i
        lock_list.append(key)
    return i


NONE_LOCKS = 0


def pack(wk: int, wr: int, bk: int, pc: int, lid: int) -> int:
    return wk | (wr << 6) | (bk << 12) | (pc << 18) | (lid << 24)


def unpack(key: int):
    wk = key & 63
    wr = (key >> 6) & 63
    bk = (key >> 12) & 63
    pc = (key >> 18) & 63
    lid = key >> 24
    return wk, wr, bk, pc, lid


def memory_text(pc: int, lid: int) -> str:
    name = PC_NAME.get(pc, str(pc))
    if pc == GAP:
        reason = GAP_TEXT.get(lid, ("?", ""))[0]
        return f"instruction gap at {reason}"
    rl, kl = lock_list[lid] if lid < len(lock_list) else (None, None)
    if rl is not None:
        return f"{name}, remembered locks rook {sq_name(rl)} king {sq_name(kl)}"
    return name


def fen_of(wk: int, wr: int, bk: int) -> str:
    cells = ["."] * 64
    cells[wk] = "K"
    cells[wr] = "R"
    cells[bk] = "k"
    rows = []
    for r in range(7, -1, -1):
        empty = 0
        row = []
        for f in range(8):
            p = cells[r * 8 + f]
            if p == ".":
                empty += 1
            else:
                if empty:
                    row.append(str(empty))
                    empty = 0
                row.append(p)
        if empty:
            row.append(str(empty))
        rows.append("".join(row))
    return "/".join(rows) + " w - - 0 1"


def parse_fen(fen: str):
    board = fen.split()[0]
    wk = wr = bk = None
    rank = 7
    file = 0
    for ch in board:
        if ch == "/":
            rank -= 1
            file = 0
        elif ch.isdigit():
            file += int(ch)
        else:
            s = rank * 8 + file
            if ch == "K":
                wk = s
            elif ch == "R":
                wr = s
            elif ch == "k":
                bk = s
            file += 1
    if wk is None or wr is None or bk is None:
        raise ValueError(f"not a KRK FEN: {fen}")
    return wk, wr, bk


def placement_key(wk: int, wr: int, bk: int) -> int:
    return wk | (wr << 6) | (bk << 12)


# ---------------------------------------------------------------------------
# Instruction text used in witnesses

QUOTES = {
    "1.1": "If Black's king is in a corner and the kings are in opposition, perform the rare corner start mate.",
    "1.2": "If the rook can move to a square guarded by our king so that there is a valid quarter cage, do so - Then after any Black move, proceed to phase three.",
    "1.3": "If the rook can move to a square guarded by our king, do so - Then after any Black move, proceed to phase two.",
    "1.4": "Move the rook to our king's file or an adjacent file, or to our king's rank or an adjacent rank, to a square not attacked by Black's king - Then after any Black move, continue with 1.1.",
    "2.1": "If Black's king is in a corner and the kings are in opposition, perform the rare corner start mate.",
    "2.2": "If the rook can move to a square guarded by our king which builds a valid quarter cage, do so - Then after any Black move, proceed to phase three.",
    "2.3": "Move the rook to a square diagonally next to our king - Then after Black's move, if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1.",
    "3.1": "If the rook can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage.",
    "3.2": "Move our king to that king shrink target.",
    "3.2/2": "After Black's reply, if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file.",
    "3.3": "If our king is at king distance two from both king shrink targets, move our king along its rank onto the rook's file, or along its file onto the rook's rank.",
    "3.4": "If the kings are in opposition, make the only king move that breaks opposition and keeps the rook guarded. Otherwise, move our king into opposition.",
    "4.R1": "If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage.",
    "4.R2": "If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so.",
    "4.R3": "If the kings share a file with one square between them, move our king onto the rook's file, guarding the rook.",
    "4.R4": "If our king is on the king cage lock square's rank, move our king one square along that rank towards the king cage lock square. Otherwise, if our king is on the rook's rank, move our king diagonally to the square that guards the rook and is outside the valid quarter cage. Otherwise, move our king one square along its file onto the rook's rank.",
    "4.F1": "If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage.",
    "4.F2": "If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so.",
    "4.F3": "If the kings share a rank with one square between them, move our king onto the rook's rank, guarding the rook.",
    "4.F4": "If our king is on the king cage lock square's file, move our king one square along that file towards the king cage lock square. Otherwise, if our king is on the rook's file, move our king diagonally to the square that guards the rook and is outside the valid quarter cage. Otherwise, move our king one square along its rank onto the rook's file.",
    "5.R1": "If Black's king is in the quarter cage's corner, move the rook onto Black's king's rank. That is mate.",
    "5.R2": "Move the rook one square along its file to the square guarded by our king.",
    "5.R2/2": "After Black's reply, move the rook onto Black's king's rank. That is mate.",
    "5.F1": "If Black's king is in the quarter cage's corner, move the rook onto Black's king's file. That is mate.",
    "5.F2": "Move the rook one square along its rank to the square guarded by our king.",
    "5.F2/2": "After Black's reply, move the rook onto Black's king's file. That is mate.",
    "corner-A1": "Move the rook to file c if the kings are on file a, or to file f if the kings are on file h.",
    "corner-A2": "Move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead.",
    "corner-A3": "Move the rook onto Black's king's rank. This is mate.",
    "corner-B1": "Move the rook to rank 3 if the kings are on rank 1, or to rank 6 if the kings are on rank 8.",
    "corner-B2": "Move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead.",
    "corner-B3": "Move the rook onto Black's king's file. This is mate.",
    "corner-Am": "Move the rook onto Black's king's rank. This is mate.",
    "corner-Bm": "Move the rook onto Black's king's file. This is mate.",
    "phase 4": GAP_TEXT[GAP_PHASE4][1],
    "phase 5": GAP_TEXT[GAP_PHASE5][1],
}

# Rules whose instruction is marked (*). Manoeuvre steps use the parent rule
# number in output, and a step id for the one-move check.
STARRED = {
    "3.1",
    "3.2",
    "3.2/2",
    "3.4",
    "4.R1",
    "4.R2",
    "4.R3",
    "4.R4",
    "4.F1",
    "4.F2",
    "4.F3",
    "4.F4",
    "5.R1",
    "5.R2",
    "5.R2/2",
    "5.F1",
    "5.F2",
    "5.F2/2",
    "corner-A1",
    "corner-A2",
    "corner-A3",
    "corner-B1",
    "corner-B2",
    "corner-B3",
    "corner-Am",
    "corner-Bm",
}

# Public rule number printed after a move. Step ids map back to the rule.
def public_rule(rule: str) -> str:
    if rule.startswith("corner-"):
        raise RuntimeError("corner steps must be labelled with 1.1 or 2.1")
    if rule.endswith("/2"):
        return rule[:-2]
    return rule


# Continuation tags:
# ('fixed', pc, lid)  lid None means "keep the lid already in the state"
# ('cond23',)
# ('mate',)
# ('shrink',)  one-line check on the position after this rook move, before Black


def normalize(pc: int, lid: int, wk: int, wr: int, bk: int):
    """Resolve phase entry until an actionable program counter remains.

    Returns (pc, lid) or ('gap', gap_code).
    """
    seen = 0
    while True:
        seen += 1
        if seen > 8:
            raise RuntimeError("phase entry did not resolve")
        if pc == START:
            pc = AT_11 if not connected(wk, wr) else ENTER_2
            continue
        if pc == ENTER_2:
            pc = AT_21 if valid_cage(wk, wr, bk) is None else ENTER_3
            continue
        if pc == ENTER_3:
            cage = valid_cage(wk, wr, bk)
            pc = AT_31 if not is_one_line(cage) else ENTER_4
            continue
        if pc == ENTER_4:
            cage = valid_cage(wk, wr, bk)
            if not is_one_line(cage):
                return ("gap", GAP_PHASE4)
            rl, kl, axis = lock_squares(cage, wr)
            if wr == rl and wk == kl:
                pc = ENTER_5
                lid = NONE_LOCKS
                continue
            lid = locks_id(rl, kl)
            pc = P4R if axis == "R" else P4F
            return pc, lid
        if pc == ENTER_5:
            cage = valid_cage(wk, wr, bk)
            if is_one_rank(cage):
                return AT_5R, NONE_LOCKS
            if is_one_file(cage):
                return AT_5F, NONE_LOCKS
            return ("gap", GAP_PHASE5)
        return pc, lid


def initial_state(wk: int, wr: int, bk: int):
    resolved = normalize(START, NONE_LOCKS, wk, wr, bk)
    if resolved[0] == "gap":
        return pack(wk, wr, bk, GAP, resolved[1])
    pc, lid = resolved
    return pack(wk, wr, bk, pc, lid)


# ---------------------------------------------------------------------------
# Move generation for the method

def _king_set(wk, wr, bk):
    return set(white_king_moves(wk, wr, bk))


def _rook_set(wr, wk, bk):
    return set(rook_moves(wr, wk, bk))


def _smallest_shrinks(wk, wr, bk, rook_set):
    """Rook destinations guarded by the king that make the smallest same-corner cage."""
    cage = valid_cage(wk, wr, bk)
    if cage is None:
        return []
    corner, size = cage[0], cage[1]
    best = None
    found = []
    for dest in rook_set:
        if chebyshev(wk, dest) != 1:
            continue
        cage2 = valid_cage(wk, dest, bk)
        if cage2 is None or cage2[0] != corner or cage2[1] >= size:
            continue
        if best is None or cage2[1] < best:
            best = cage2[1]
            found = [dest]
        elif cage2[1] == best:
            found.append(dest)
    return found


def _connect_guarded(wk, wr, bk, rook_set, require_cage: bool):
    out = []
    for dest in rook_set:
        if chebyshev(wk, dest) != 1:
            continue
        if require_cage and valid_cage(wk, dest, bk) is None:
            continue
        out.append(dest)
    return out


def _prepare_connection(wk, wr, bk, rook_set):
    kf, kr = wk & 7, wk >> 3
    out = []
    for dest in rook_set:
        df, dr = dest & 7, dest >> 3
        if abs(df - kf) <= 1 or abs(dr - kr) <= 1:
            if not attacked_by_black_king(dest, bk):
                out.append(dest)
    return out


def _diagonal_rook(wk, rook_set):
    kf, kr = wk & 7, wk >> 3
    out = []
    for dest in rook_set:
        df, dr = dest & 7, dest >> 3
        if abs(df - kf) == 1 and abs(dr - kr) == 1:
            out.append(dest)
    return out


def _onto_black_rank(wr, bk, rook_set):
    dest = (bk >> 3) * 8 + (wr & 7)
    if dest != wr and dest in rook_set:
        return [dest]
    return []


def _onto_black_file(wr, bk, rook_set):
    dest = (wr >> 3) * 8 + (bk & 7)
    if dest != wr and dest in rook_set:
        return [dest]
    return []


def _finish_list(dests, piece, rule, cont):
    """piece 0 = king, 1 = rook. Returns move tuples (dest, piece, rule, cont)."""
    return [(d, piece, rule, cont) for d in dests]


def gen_corner(wk, wr, bk, rule: str):
    """First step of the rare corner start mate. rule is '1.1' or '2.1'."""
    share_file = (wk & 7) == (bk & 7)
    issues = []
    if share_file:
        kings_file = wk & 7
        on_or_adj = abs((wr & 7) - kings_file) <= 1
        step_pcs = (A2_11, A3_11) if rule == "1.1" else (A2_21, A3_21)
        if on_or_adj:
            if kings_file == 0:
                target_file = 2  # c
            elif kings_file == 7:
                target_file = 5  # f
            else:
                return [], [("gap", rule, QUOTES["corner-A1"], "kings share a file other than a or h")]
            dest = (wr >> 3) * 8 + target_file
            rook_set = _rook_set(wr, wk, bk)
            starred = "corner-A1"
            if dest not in rook_set:
                return [], [("nomove", rule, QUOTES[starred], starred)]
            cont = ("fixed", step_pcs[0], NONE_LOCKS)
            moves = _finish_list([dest], 1, rule, cont)
            return moves, issues
        dests = _onto_black_rank(wr, bk, _rook_set(wr, wk, bk))
        if len(dests) != 1:
            kind = "nomove" if not dests else "several-unstar-handled"
            # starred immediate mate
            if not dests:
                return [], [("nomove", rule, QUOTES["corner-Am"], "corner-Am")]
            # several is unexpected; still return them
            issues.append(("several", rule, QUOTES["corner-Am"], "corner-Am"))
        return _finish_list(dests, 1, rule, ("mate",)), issues
    # share a rank
    kings_rank = wk >> 3
    on_or_adj = abs((wr >> 3) - kings_rank) <= 1
    step_pcs = (B2_11, B3_11) if rule == "1.1" else (B2_21, B3_21)
    if on_or_adj:
        if kings_rank == 0:
            target_rank = 2  # rank 3
        elif kings_rank == 7:
            target_rank = 5  # rank 6
        else:
            return [], [("gap", rule, QUOTES["corner-B1"], "kings share a rank other than 1 or 8")]
        dest = target_rank * 8 + (wr & 7)
        rook_set = _rook_set(wr, wk, bk)
        if dest not in rook_set:
            return [], [("nomove", rule, QUOTES["corner-B1"], "corner-B1")]
        cont = ("fixed", step_pcs[0], NONE_LOCKS)
        return _finish_list([dest], 1, rule, cont), issues
    dests = _onto_black_file(wr, bk, _rook_set(wr, wk, bk))
    if not dests:
        return [], [("nomove", rule, QUOTES["corner-Bm"], "corner-Bm")]
    if len(dests) != 1:
        issues.append(("several", rule, QUOTES["corner-Bm"], "corner-Bm"))
    return _finish_list(dests, 1, rule, ("mate",)), issues


def _waiting_along(wr, bk, along_file: bool, rook_set):
    """One square farther from Black; flip if that leaves the board.

    along_file True: move along the file, away from Black's rank (variant A).
    Returns a list of destinations (0 or 1).
    """
    rf, rr = wr & 7, wr >> 3
    if along_file:
        if (bk >> 3) == rr:
            return None  # direction undetermined
        direction = sgn(rr - (bk >> 3))
        nr = rr + direction
        if not (0 <= nr < 8):
            nr = rr - direction
        dest = nr * 8 + rf
    else:
        if (bk & 7) == rf:
            return None
        direction = sgn(rf - (bk & 7))
        nf = rf + direction
        if not (0 <= nf < 8):
            nf = rf - direction
        dest = rr * 8 + nf
    if dest in rook_set:
        return [dest]
    return []


def gen_waiting_step(wk, wr, bk, rule: str, step_id: str, along_file: bool, next_pc: int):
    rook_set = _rook_set(wr, wk, bk)
    dests = _waiting_along(wr, bk, along_file, rook_set)
    if dests is None:
        return [], [("gap", rule, QUOTES[step_id], step_id)]
    if not dests:
        return [], [("nomove", rule, QUOTES[step_id], step_id)]
    if len(dests) != 1:
        # geometry yields at most one
        pass
    cont = ("fixed", next_pc, NONE_LOCKS)
    return _finish_list(dests, 1, rule, cont), []


def gen_mate_step(wk, wr, bk, rule: str, step_id: str, onto_rank: bool):
    rook_set = _rook_set(wr, wk, bk)
    dests = _onto_black_rank(wr, bk, rook_set) if onto_rank else _onto_black_file(wr, bk, rook_set)
    if not dests:
        return [], [("nomove", rule, QUOTES[step_id], step_id)]
    if len(dests) != 1:
        return _finish_list(dests, 1, rule, ("mate",)), [("several", rule, QUOTES[step_id], step_id)]
    return _finish_list(dests, 1, rule, ("mate",)), []


def _note_star(issues, rule, step_id, dests):
    if step_id not in STARRED:
        return
    if len(dests) == 1:
        return
    if len(dests) == 0:
        issues.append(("zero", rule, QUOTES[step_id], step_id))
    else:
        issues.append(("several", rule, QUOTES[step_id], step_id))


def gen_phase1(wk, wr, bk):
    if in_corner(bk) and in_opposition(wk, bk):
        return gen_corner(wk, wr, bk, "1.1")
    rook_set = _rook_set(wr, wk, bk)
    dests = _connect_guarded(wk, wr, bk, rook_set, True)
    if dests:
        return _finish_list(dests, 1, "1.2", ("fixed", ENTER_3, NONE_LOCKS)), []
    dests = _connect_guarded(wk, wr, bk, rook_set, False)
    if dests:
        return _finish_list(dests, 1, "1.3", ("fixed", ENTER_2, NONE_LOCKS)), []
    dests = _prepare_connection(wk, wr, bk, rook_set)
    if not dests:
        return [], [("nomove", "1.4", QUOTES["1.4"], "1.4")]
    return _finish_list(dests, 1, "1.4", ("fixed", AT_11, NONE_LOCKS)), []


def gen_phase2(wk, wr, bk):
    if in_corner(bk) and in_opposition(wk, bk):
        return gen_corner(wk, wr, bk, "2.1")
    rook_set = _rook_set(wr, wk, bk)
    dests = _connect_guarded(wk, wr, bk, rook_set, True)
    if dests:
        return _finish_list(dests, 1, "2.2", ("fixed", ENTER_3, NONE_LOCKS)), []
    dests = _diagonal_rook(wk, rook_set)
    if not dests:
        return [], [("nomove", "2.3", QUOTES["2.3"], "2.3")]
    return _finish_list(dests, 1, "2.3", ("cond23",)), []


def gen_32_step2(wk, wr, bk):
    rook_set = _rook_set(wr, wk, bk)
    issues = []
    if (wk >> 3) == (wr >> 3):
        # King on the rook's rank: one square along the file towards Black's rank.
        if (bk >> 3) == (wr >> 3):
            return [], [("gap", "3.2", QUOTES["3.2/2"], "3.2/2")]
        direction = sgn((bk >> 3) - (wr >> 3))
        dest = ((wr >> 3) + direction) * 8 + (wr & 7)
    else:
        if (bk & 7) == (wr & 7):
            return [], [("gap", "3.2", QUOTES["3.2/2"], "3.2/2")]
        direction = sgn((bk & 7) - (wr & 7))
        dest = (wr >> 3) * 8 + ((wr & 7) + direction)
    if dest not in rook_set:
        return [], [("nomove", "3.2", QUOTES["3.2/2"], "3.2/2")]
    # Starred step: exactly one geometric destination.
    return _finish_list([dest], 1, "3.2", ("shrink",)), issues


def gen_phase3(wk, wr, bk):
    rook_set = _rook_set(wr, wk, bk)
    king_set = None
    cage = valid_cage(wk, wr, bk)
    # 3.1
    dests = _smallest_shrinks(wk, wr, bk, rook_set)
    if dests:
        issues = []
        _note_star(issues, "3.1", "3.1", dests)
        return _finish_list(dests, 1, "3.1", ("shrink",)), issues
    # 3.2
    if cage is not None:
        t_rank, t_file = shrink_targets(wr, cage[0])
        if king_set is None:
            king_set = _king_set(wk, wr, bk)
        dests = [t for t in (t_rank, t_file) if t in king_set]
        if dests:
            issues = []
            _note_star(issues, "3.2", "3.2", dests)
            return _finish_list(dests, 0, "3.2", ("fixed", S32_2, NONE_LOCKS)), issues
    # 3.3
    if cage is not None:
        t_rank, t_file = shrink_targets(wr, cage[0])
        if chebyshev(wk, t_rank) == 2 and chebyshev(wk, t_file) == 2:
            if king_set is None:
                king_set = _king_set(wk, wr, bk)
            along_rank = (wk >> 3) * 8 + (wr & 7)  # onto the rook's file
            along_file = (wr >> 3) * 8 + (wk & 7)  # onto the rook's rank
            dests = []
            for dest in (along_rank, along_file):
                if dest in king_set and dest not in dests:
                    dests.append(dest)
            if not dests:
                return [], [("nomove", "3.3", QUOTES["3.3"], "3.3")]
            return _finish_list(dests, 0, "3.3", ("fixed", AT_31, NONE_LOCKS)), []
    # 3.4 always, once reached
    if king_set is None:
        king_set = _king_set(wk, wr, bk)
    if in_opposition(wk, bk):
        dests = [d for d in king_set if (not in_opposition(d, bk)) and chebyshev(d, wr) == 1]
    else:
        dests = [d for d in king_set if in_opposition(d, bk)]
    issues = []
    _note_star(issues, "3.4", "3.4", dests)
    if not dests:
        return [], [("nomove", "3.4", QUOTES["3.4"], "3.4")] + [i for i in issues if i[0] != "several"]
    return _finish_list(dests, 0, "3.4", ("fixed", AT_31, NONE_LOCKS)), issues


def _approach_rank(wk, wr, bk, king_lock, lid):
    """4.R4. Returns (moves, issues) with continuation fixed at 4.R1."""
    king_set = _king_set(wk, wr, bk)
    issues = []
    if (wk >> 3) == (king_lock >> 3):
        if (wk & 7) == (king_lock & 7):
            return [], [("nomove", "4.R4", QUOTES["4.R4"], "4.R4")]
        dest = (wk >> 3) * 8 + ((wk & 7) + sgn((king_lock & 7) - (wk & 7)))
        dests = [dest] if dest in king_set else []
        if not dests:
            return [], [("nomove", "4.R4", QUOTES["4.R4"], "4.R4")]
        return _finish_list(dests, 0, "4.R4", ("fixed", P4R, lid)), issues
    if (wk >> 3) == (wr >> 3):
        cage = valid_cage(wk, wr, bk)
        if cage is None:
            return [], [("gap", "4.R4", QUOTES["4.R4"], "4.R4")]
        dests = []
        for dest in king_set:
            df = abs((dest & 7) - (wk & 7))
            dr = abs((dest >> 3) - (wk >> 3))
            if df == 1 and dr == 1 and chebyshev(dest, wr) == 1 and outside_cage(dest, cage):
                dests.append(dest)
        _note_star(issues, "4.R4", "4.R4", dests)
        if not dests:
            return [], [("nomove", "4.R4", QUOTES["4.R4"], "4.R4")]
        return _finish_list(dests, 0, "4.R4", ("fixed", P4R, lid)), issues
    if abs((wk >> 3) - (wr >> 3)) == 1:
        dest = (wr >> 3) * 8 + (wk & 7)
        if dest in king_set:
            return _finish_list([dest], 0, "4.R4", ("fixed", P4R, lid)), issues
    return [], [("nomove", "4.R4", QUOTES["4.R4"], "4.R4")]


def _approach_file(wk, wr, bk, king_lock, lid):
    """4.F4."""
    king_set = _king_set(wk, wr, bk)
    issues = []
    if (wk & 7) == (king_lock & 7):
        if (wk >> 3) == (king_lock >> 3):
            return [], [("nomove", "4.F4", QUOTES["4.F4"], "4.F4")]
        dest = ((wk >> 3) + sgn((king_lock >> 3) - (wk >> 3))) * 8 + (wk & 7)
        dests = [dest] if dest in king_set else []
        if not dests:
            return [], [("nomove", "4.F4", QUOTES["4.F4"], "4.F4")]
        return _finish_list(dests, 0, "4.F4", ("fixed", P4F, lid)), issues
    if (wk & 7) == (wr & 7):
        cage = valid_cage(wk, wr, bk)
        if cage is None:
            return [], [("gap", "4.F4", QUOTES["4.F4"], "4.F4")]
        dests = []
        for dest in king_set:
            df = abs((dest & 7) - (wk & 7))
            dr = abs((dest >> 3) - (wk >> 3))
            if df == 1 and dr == 1 and chebyshev(dest, wr) == 1 and outside_cage(dest, cage):
                dests.append(dest)
        _note_star(issues, "4.F4", "4.F4", dests)
        if not dests:
            return [], [("nomove", "4.F4", QUOTES["4.F4"], "4.F4")]
        return _finish_list(dests, 0, "4.F4", ("fixed", P4F, lid)), issues
    if abs((wk & 7) - (wr & 7)) == 1:
        dest = (wk >> 3) * 8 + (wr & 7)
        if dest in king_set:
            return _finish_list([dest], 0, "4.F4", ("fixed", P4F, lid)), issues
    return [], [("nomove", "4.F4", QUOTES["4.F4"], "4.F4")]


def gen_phase4_rank(wk, wr, bk, lid):
    rl, kl = lock_list[lid]
    rook_set = _rook_set(wr, wk, bk)
    # 4.R1
    if wr != rl:
        dests = _smallest_shrinks(wk, wr, bk, rook_set)
        if dests:
            issues = []
            _note_star(issues, "4.R1", "4.R1", dests)
            return _finish_list(dests, 1, "4.R1", ("fixed", P4R, lid)), issues
    # 4.R2
    if wr == rl:
        king_set = _king_set(wk, wr, bk)
        if kl in king_set:
            return _finish_list([kl], 0, "4.R2", ("fixed", AT_5R, NONE_LOCKS)), []
    # 4.R3
    if (wk & 7) == (bk & 7) and abs((wk >> 3) - (bk >> 3)) == 2:
        king_set = _king_set(wk, wr, bk)
        rf = wr & 7
        dests = [d for d in king_set if (d & 7) == rf and chebyshev(d, wr) == 1]
        issues = []
        _note_star(issues, "4.R3", "4.R3", dests)
        if not dests:
            return [], [("nomove", "4.R3", QUOTES["4.R3"], "4.R3")]
        return _finish_list(dests, 0, "4.R3", ("fixed", P4R, lid)), issues
    # 4.R4
    return _approach_rank(wk, wr, bk, kl, lid)


def gen_phase4_file(wk, wr, bk, lid):
    rl, kl = lock_list[lid]
    rook_set = _rook_set(wr, wk, bk)
    if wr != rl:
        dests = _smallest_shrinks(wk, wr, bk, rook_set)
        if dests:
            issues = []
            _note_star(issues, "4.F1", "4.F1", dests)
            return _finish_list(dests, 1, "4.F1", ("fixed", P4F, lid)), issues
    if wr == rl:
        king_set = _king_set(wk, wr, bk)
        if kl in king_set:
            return _finish_list([kl], 0, "4.F2", ("fixed", AT_5F, NONE_LOCKS)), []
    if (wk >> 3) == (bk >> 3) and abs((wk & 7) - (bk & 7)) == 2:
        king_set = _king_set(wk, wr, bk)
        rr = wr >> 3
        dests = [d for d in king_set if (d >> 3) == rr and chebyshev(d, wr) == 1]
        issues = []
        _note_star(issues, "4.F3", "4.F3", dests)
        if not dests:
            return [], [("nomove", "4.F3", QUOTES["4.F3"], "4.F3")]
        return _finish_list(dests, 0, "4.F3", ("fixed", P4F, lid)), issues
    return _approach_file(wk, wr, bk, kl, lid)


def _one_square_guarded(wr, wk, along_file: bool, rook_set):
    rf, rr = wr & 7, wr >> 3
    dests = []
    if along_file:
        for nr in (rr - 1, rr + 1):
            if 0 <= nr < 8:
                dest = nr * 8 + rf
                if dest in rook_set and chebyshev(wk, dest) == 1:
                    dests.append(dest)
    else:
        for nf in (rf - 1, rf + 1):
            if 0 <= nf < 8:
                dest = rr * 8 + nf
                if dest in rook_set and chebyshev(wk, dest) == 1:
                    dests.append(dest)
    return dests


def gen_phase5_rank(wk, wr, bk):
    cage = valid_cage(wk, wr, bk)
    if cage is not None and bk == cage[0]:
        rook_set = _rook_set(wr, wk, bk)
        dests = _onto_black_rank(wr, bk, rook_set)
        if not dests:
            return [], [("nomove", "5.R1", QUOTES["5.R1"], "5.R1")]
        issues = []
        if len(dests) != 1:
            issues.append(("several", "5.R1", QUOTES["5.R1"], "5.R1"))
        return _finish_list(dests, 1, "5.R1", ("mate",)), issues
    rook_set = _rook_set(wr, wk, bk)
    dests = _one_square_guarded(wr, wk, True, rook_set)
    issues = []
    _note_star(issues, "5.R2", "5.R2", dests)
    if not dests:
        return [], [("nomove", "5.R2", QUOTES["5.R2"], "5.R2")]
    return _finish_list(dests, 1, "5.R2", ("fixed", S5R_2, NONE_LOCKS)), issues


def gen_phase5_file(wk, wr, bk):
    cage = valid_cage(wk, wr, bk)
    if cage is not None and bk == cage[0]:
        rook_set = _rook_set(wr, wk, bk)
        dests = _onto_black_file(wr, bk, rook_set)
        if not dests:
            return [], [("nomove", "5.F1", QUOTES["5.F1"], "5.F1")]
        issues = []
        if len(dests) != 1:
            issues.append(("several", "5.F1", QUOTES["5.F1"], "5.F1"))
        return _finish_list(dests, 1, "5.F1", ("mate",)), issues
    rook_set = _rook_set(wr, wk, bk)
    dests = _one_square_guarded(wr, wk, False, rook_set)
    issues = []
    _note_star(issues, "5.F2", "5.F2", dests)
    if not dests:
        return [], [("nomove", "5.F2", QUOTES["5.F2"], "5.F2")]
    return _finish_list(dests, 1, "5.F2", ("fixed", S5F_2, NONE_LOCKS)), issues


def generate(wk: int, wr: int, bk: int, pc: int, lid: int):
    """Return (moves, issues).

    moves: list of (dest, piece, rule, cont)
    issues: list of (kind, rule, quote, step_id)
        kind is 'nomove', 'gap', 'several', 'zero'
    A nomove or gap issue means the position supplies no permitted move.
    'several' and 'zero' on a starred rule are one-move violations; 'zero'
    is always accompanied by nomove.
    """
    if pc == GAP:
        rule, quote = GAP_TEXT[lid]
        return [], [("gap", rule, quote, rule)]
    if pc == AT_11:
        return gen_phase1(wk, wr, bk)
    if pc == AT_21:
        return gen_phase2(wk, wr, bk)
    if pc == AT_31:
        return gen_phase3(wk, wr, bk)
    if pc == P4R:
        return gen_phase4_rank(wk, wr, bk, lid)
    if pc == P4F:
        return gen_phase4_file(wk, wr, bk, lid)
    if pc == AT_5R:
        return gen_phase5_rank(wk, wr, bk)
    if pc == AT_5F:
        return gen_phase5_file(wk, wr, bk)
    if pc == S32_2:
        return gen_32_step2(wk, wr, bk)
    if pc == S5R_2:
        return gen_mate_step(wk, wr, bk, "5.R2", "5.R2/2", True)
    if pc == S5F_2:
        return gen_mate_step(wk, wr, bk, "5.F2", "5.F2/2", False)
    if pc == A2_11:
        return gen_waiting_step(wk, wr, bk, "1.1", "corner-A2", True, A3_11)
    if pc == A3_11:
        return gen_mate_step(wk, wr, bk, "1.1", "corner-A3", True)
    if pc == B2_11:
        return gen_waiting_step(wk, wr, bk, "1.1", "corner-B2", False, B3_11)
    if pc == B3_11:
        return gen_mate_step(wk, wr, bk, "1.1", "corner-B3", False)
    if pc == A2_21:
        return gen_waiting_step(wk, wr, bk, "2.1", "corner-A2", True, A3_21)
    if pc == A3_21:
        return gen_mate_step(wk, wr, bk, "2.1", "corner-A3", True)
    if pc == B2_21:
        return gen_waiting_step(wk, wr, bk, "2.1", "corner-B2", False, B3_21)
    if pc == B3_21:
        return gen_mate_step(wk, wr, bk, "2.1", "corner-B3", False)
    raise RuntimeError(f"unhandled program counter {pc}")


def child_after_reply(cont, lid, nwk, nwr, nbk):
    """Memory after Black's reply. Returns a pack key, or ('gap', code) already packed."""
    kind = cont[0]
    if kind == "fixed":
        pc = cont[1]
        next_lid = cont[2]
        resolved = normalize(pc, next_lid, nwk, nwr, nbk)
    elif kind == "cond23":
        pc = ENTER_3 if valid_cage(nwk, nwr, nbk) is not None else AT_21
        resolved = normalize(pc, NONE_LOCKS, nwk, nwr, nbk)
    elif kind == "shrink":
        cage = valid_cage(nwk, nwr, nbk)
        # The one-line test was already decided before Black moved; `shrink`
        # is only used when the continuation still has to be chosen. Callers
        # pass a resolved fixed continuation instead. This branch is a guard.
        pc = ENTER_4 if is_one_line(cage) else AT_31
        resolved = normalize(pc, NONE_LOCKS, nwk, nwr, nbk)
    else:
        raise RuntimeError(f"bad continuation {cont}")
    if resolved[0] == "gap":
        return pack(nwk, nwr, nbk, GAP, resolved[1])
    pc, next_lid = resolved
    return pack(nwk, nwr, nbk, pc, next_lid)


def continuation_after_white(cont, wk, wr, bk, lid):
    """Fix the shrink decision on the position after White's move, before Black."""
    if cont[0] == "shrink":
        cage = valid_cage(wk, wr, bk)
        pc = ENTER_4 if is_one_line(cage) else AT_31
        return ("fixed", pc, NONE_LOCKS)
    if cont[0] == "fixed" and cont[2] is None:
        return ("fixed", cont[1], lid)
    return cont


# ---------------------------------------------------------------------------
# Enumeration of legal starts

def legal_starts():
    """Every legal KRK position with White to move and half-move clock zero.

    Legal means distinct squares, kings not adjacent, and Black not in check.
    """
    starts = []
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                if chebyshev(wk, bk) <= 1:
                    continue
                if rook_attacks(wr, bk, wk):
                    continue
                starts.append((wk, wr, bk))
    return starts


def fen_key_pieces(fen: str) -> str:
    return fen


# ---------------------------------------------------------------------------
# Search

class Search:
    def __init__(self):
        self.memo = {}
        self.reached = defaultdict(set)  # fen -> {"uci:rule"}
        self.succ = {}  # key -> list of (black_placement or -1, tuple of child keys, terminal)
        # terminal: 'mate', 'stalemate', 'rook', 'none', 'dead'
        self.issue_bit = {}
        self.issue_quote = {}
        self.issue_rule = {}
        self.witness = {}
        self.path = []  # list of (role, text)
        self.has_cycle = False
        self.topo = []
        self.one_move_hits = defaultdict(list)  # step_id -> example moves
        self.early_end = {}  # rule -> witness already via issues
        self.n_generate = 0

    def bit(self, name: str, rule: str, quote: str) -> int:
        bit = self.issue_bit.get(name)
        if bit is None:
            bit = 1 << len(self.issue_bit)
            self.issue_bit[name] = bit
            self.issue_quote[name] = quote
            self.issue_rule[name] = rule
            self.witness[name] = self._snapshot(rule, quote)
        return bit

    def _snapshot(self, rule: str, quote: str):
        wk = wr = bk = pc = lid = None
        if self.path and self.path[-1][0] == "at":
            wk, wr, bk, pc, lid = self.path[-1][1]
        elif self.path:
            # fall back to last 'at' frame
            for role, data in reversed(self.path):
                if role == "at":
                    wk, wr, bk, pc, lid = data
                    break
        line = []
        n = 0
        pending_white = None
        for role, data in self.path:
            if role == "w":
                pending_white = data  # (uci, rule)
            elif role == "b":
                n += 1
                wuci, wrule = pending_white
                line.append(f"{n}. {wuci} {{{wrule}}} {data}")
                pending_white = None
            elif role == "mate":
                n += 1
                wuci, wrule = data
                line.append(f"{n}. {wuci}# {{{wrule}}}")
                pending_white = None
        if pending_white is not None:
            n += 1
            wuci, wrule = pending_white
            line.append(f"{n}. {wuci} {{{wrule}}}")
        fen = fen_of(wk, wr, bk) if wk is not None else "?"
        mem = memory_text(pc, lid) if pc is not None else "?"
        return {
            "fen": fen,
            "memory": mem,
            "rule": rule,
            "quote": quote,
            "line": " ".join(line) if line else "(starting position)",
        }

    def solve(self, key: int):
        cached = self.memo.get(key)
        if cached is not None:
            if cached[0] == "vis":
                self.has_cycle = True
                # Snapshot while the repeated state is the ancestor still on the path.
                mask = self.bit("cycle", "cycle", "Play returns to a previous board and remembered state.")
                return ("fail", 0, mask)
            return cached
        self.memo[key] = ("vis",)
        wk, wr, bk, pc, lid = unpack(key)
        self.path.append(("at", (wk, wr, bk, pc, lid)))
        moves, issues = generate(wk, wr, bk, pc, lid)
        self.n_generate += 1
        fen = fen_of(wk, wr, bk)
        for dest, _piece, rule, _cont in moves:
            origin = wk if _piece == 0 else wr
            self.reached[fen].add(f"{uci(origin, dest)}:{rule}")

        mask = 0
        fatal = False
        for kind, rule, quote, step_id in issues:
            if kind == "gap":
                mask |= self.bit(f"gap:{rule}", rule, quote)
                fatal = True
            elif kind in ("nomove", "zero"):
                mask |= self.bit(f"nomove:{rule}", rule, quote)
                if step_id in STARRED:
                    mask |= self.bit(f"onemove-zero:{step_id}", rule, quote)
                fatal = True
            elif kind == "several":
                if step_id in STARRED:
                    mask |= self.bit(f"onemove-several:{step_id}", rule, quote)
                    if len(self.one_move_hits[step_id]) < 3:
                        self.one_move_hits[step_id].append(
                            (fen, memory_text(pc, lid), [uci(wk if p == 0 else wr, d) for d, p, _r, _c in moves])
                        )

        edges = []
        if fatal or not moves:
            if not fatal:
                mask |= self.bit("nomove:none", "none", "No rule supplied a move.")
                fatal = True
            self.succ[key] = []
            self.path.pop()
            self.memo[key] = ("fail", 0, mask)
            self.topo.append(key)
            return self.memo[key]

        best = 0
        saw_success_branch = False
        all_ok = True
        for dest, piece, rule, cont in moves:
            if piece == 0:
                nwk, nwr, nbk = dest, wr, bk
                origin = wk
            else:
                nwk, nwr, nbk = wk, dest, bk
                origin = wr
            mu = uci(origin, dest)
            fixed = continuation_after_white(cont, nwk, nwr, nbk, lid)
            self.path.append(("w", (mu, rule)))
            if fixed[0] == "mate" or cont[0] == "mate":
                if is_checkmate(nwk, nwr, nbk):
                    self.path.append(("mate", (mu, rule)))
                    # mating rules claim mate; others end early
                    if cont[0] != "mate" and fixed[0] != "mate":
                        mask |= self.bit(
                            f"early-end:{rule}",
                            rule,
                            QUOTES.get(rule, ""),
                        )
                    saw_success_branch = True
                    if best < 1:
                        best = 1
                    edges.append((placement_key(nwk, nwr, nbk), (), "mate"))
                    self.path.pop()
                elif is_stalemate(nwk, nwr, nbk):
                    mask |= self.bit(f"stalemate:{rule}", rule, QUOTES.get(rule, ""))
                    if cont[0] == "mate" or fixed[0] == "mate":
                        mask |= self.bit(f"not-mate:{rule}", rule, QUOTES.get(rule, ""))
                    else:
                        mask |= self.bit(f"early-end:{rule}", rule, QUOTES.get(rule, ""))
                    all_ok = False
                    edges.append((placement_key(nwk, nwr, nbk), (), "stalemate"))
                else:
                    # Claimed mate is not mate, and there is no continuation.
                    mask |= self.bit(f"not-mate:{rule}", rule, QUOTES.get(rule, ""))
                    all_ok = False
                    edges.append((placement_key(nwk, nwr, nbk), (), "dead"))
                self.path.pop()  # white move
                continue

            # The text requires a Black reply.
            if is_checkmate(nwk, nwr, nbk):
                self.path.append(("mate", (mu, rule)))
                mask |= self.bit(f"early-end:{rule}", rule, QUOTES.get(rule, ""))
                saw_success_branch = True
                if best < 1:
                    best = 1
                edges.append((placement_key(nwk, nwr, nbk), (), "mate"))
                self.path.pop()
                self.path.pop()
                continue
            if is_stalemate(nwk, nwr, nbk):
                mask |= self.bit(f"stalemate:{rule}", rule, QUOTES.get(rule, ""))
                mask |= self.bit(f"early-end:{rule}", rule, QUOTES.get(rule, ""))
                all_ok = False
                edges.append((placement_key(nwk, nwr, nbk), (), "stalemate"))
                self.path.pop()
                continue

            bmoves = black_king_moves(nwk, nwr, nbk)
            children = []
            branch_ok = True
            branch_best = 0
            branch_success = False
            b_place = placement_key(nwk, nwr, nbk)
            if not bmoves:
                # Not mate and not stalemate, but no moves: treat as stalemate/dead.
                mask |= self.bit(f"stalemate:{rule}", rule, QUOTES.get(rule, ""))
                branch_ok = False
            for bdest in bmoves:
                if bdest == nwr:
                    self.path.append(("b", uci(nbk, bdest)))
                    mask |= self.bit(f"rook-loss:{rule}", rule, QUOTES.get(rule, ""))
                    self.path.pop()
                    branch_ok = False
                    continue
                self.path.append(("b", uci(nbk, bdest)))
                child = child_after_reply(fixed, lid, nwk, nwr, bdest)
                status, length, child_mask = self.solve(child)
                mask |= child_mask
                if status != "ok":
                    branch_ok = False
                else:
                    branch_success = True
                    if 1 + length > branch_best:
                        branch_best = 1 + length
                children.append(child)
                self.path.pop()
            edges.append((b_place, tuple(children), "none"))
            if not branch_ok:
                all_ok = False
            if branch_success:
                saw_success_branch = True
                if branch_best > best:
                    best = branch_best
            self.path.pop()  # white move

        self.succ[key] = edges
        self.path.pop()  # at
        if all_ok and saw_success_branch:
            self.memo[key] = ("ok", best, mask)
        else:
            self.memo[key] = ("fail", 0, mask)
        self.topo.append(key)
        return self.memo[key]


def _place_squares(place: int) -> str:
    wk, wr, bk = place & 63, (place >> 6) & 63, (place >> 12) & 63
    return f"K{sq_name(wk)} R{sq_name(wr)} k{sq_name(bk)}"


def _fen_turn(place: int, turn: str) -> str:
    wk, wr, bk = place & 63, (place >> 6) & 63, (place >> 12) & 63
    return fen_of(wk, wr, bk).replace(" w ", f" {turn} ")


class _RangeMax:
    """Segment tree for range-maximum queries on a compressed source list."""

    def __init__(self, n: int):
        size = 1
        while size < n:
            size *= 2
        self.size = size
        self.tree = [0] * (2 * size)

    def update(self, index: int, value: int):
        i = index + self.size
        if value <= self.tree[i]:
            return
        self.tree[i] = value
        i //= 2
        while i:
            self.tree[i] = self.tree[2 * i] if self.tree[2 * i] >= self.tree[2 * i + 1] else self.tree[2 * i + 1]
            i //= 2

    def query(self, left: int, right: int) -> int:
        if left > right:
            return 0
        left += self.size
        right += self.size
        best = 0
        while left <= right:
            if left & 1:
                if self.tree[left] > best:
                    best = self.tree[left]
                left += 1
            if not (right & 1):
                if self.tree[right] > best:
                    best = self.tree[right]
                right -= 1
            left //= 2
            right //= 2
        return best


def _chain_upper_bound(sources: list[int], desc_lo: list[int]) -> int:
    """Upper bound on how many of `sources` can lie on one path.

    Node i can reach node j only if desc_lo[i] <= j < i, because children are
    finished before their parents in this topological order. The bound treats
    that necessary condition as if it were sufficient, so it never undercounts.
    """
    sources = sorted(set(sources))
    k = len(sources)
    if k < 3:
        return k
    tree = _RangeMax(k)
    best = 1
    for rank, src in enumerate(sources):
        left = bisect.bisect_left(sources, desc_lo[src])
        reached = tree.query(left, rank - 1)
        length = reached + 1
        if length > best:
            best = length
        tree.update(rank, length)
    return best


def _build_graph(search: Search):
    """Children-first graph. Returns topo index, unique children, and moves.

    Each move is (black placement, child indices). A terminal move has no children.
    The black placement is the board after the White move, before the reply.
    """
    topo = search.topo
    index = {key: i for i, key in enumerate(topo)}
    n = len(topo)
    children = [[] for _ in range(n)]
    moves = [[] for _ in range(n)]
    white_place = [0] * n
    for i, key in enumerate(topo):
        wk, wr, bk, _pc, _lid = unpack(key)
        white_place[i] = placement_key(wk, wr, bk)
        seen = set()
        for bplace, kids, _term in search.succ.get(key, ()):
            cis = []
            for child in kids:
                ci = index[child]
                cis.append(ci)
                if ci not in seen:
                    seen.add(ci)
                    children[i].append(ci)
            moves[i].append((bplace, cis))
    desc_lo = list(range(n))
    for i in range(n):
        lo = i
        for j in children[i]:
            if desc_lo[j] < lo:
                lo = desc_lo[j]
        desc_lo[i] = lo
    return index, children, moves, white_place, desc_lo


def _white_threefold(children, white_place):
    """Exact check for a White-to-move placement three times on one path."""
    groups = defaultdict(list)
    for i, place in enumerate(white_place):
        groups[place].append(i)
    hot = {place: bit for bit, (place, nodes) in enumerate(
        (place, nodes) for place, nodes in groups.items() if len(nodes) >= 3
    )}
    if not hot:
        return False, None, 0, 0
    n = len(white_place)
    node_bit = [0] * n
    for place, bit in hot.items():
        flag = 1 << bit
        for i in groups[place]:
            node_bit[i] = flag
    reach1 = [0] * n
    reach2 = [0] * n
    longest = 1
    for i in range(n):
        once = 0
        twice = 0
        for j in children[i]:
            once |= reach1[j]
            twice |= reach2[j]
        flag = node_bit[i]
        if flag:
            if twice & flag:
                return True, white_place[i], longest, len(hot)
            twice |= once & flag
            once |= flag
            # This node is one occurrence. Descendants may add more.
            if twice & flag:
                run = 2
            else:
                run = 1
            if run > longest:
                longest = run
        reach1[i] = once
        reach2[i] = twice
    # A descendant may already hold the longest run.
    for i in range(n):
        if reach2[i]:
            if longest < 2:
                longest = 2
    return False, None, longest, len(hot)


def threefold_on_dag(search: Search, start_keys: list[int]) -> tuple[bool, str]:
    """Return (possible, detail) for repetition of a board three times.

    A board is the piece placement together with the side to move.
    Both White-to-move states and Black-to-move positions are counted.
    The state graph is walked exhaustively. No line is sampled.
    """
    if search.has_cycle:
        return True, (
            "A cycle of board and remembered state is reachable, so the same "
            "board can recur without bound."
        )
    missing = [key for key in start_keys if key not in search.memo]
    if missing:
        return True, (
            f"Internal error: {len(missing)} start states are missing from the search, "
            "so repetition was not fully checked."
        )

    print("  building threefold graph...", flush=True)
    _index, children, moves, white_place, desc_lo = _build_graph(search)
    n = len(white_place)
    edge_count = sum(len(ms) for ms in moves)
    print(f"  graph nodes {n} white-moves {edge_count}", flush=True)

    white_yes, white_place_hit, white_longest, white_hot = _white_threefold(children, white_place)
    print(
        f"  white placements with 3+ memories: {white_hot}; "
        f"longest white run found while scanning: {white_longest}",
        flush=True,
    )
    if white_yes:
        fen = _fen_turn(white_place_hit, "w")
        return True, (
            "Yes. The same piece placement with White to move occurs three times on a "
            f"permitted path. Placement {_place_squares(white_place_hit)}. "
            f"FEN `{fen}`."
        )

    # Black placements sit on White moves. A placement can occur three times on
    # one path only if at least three distinct states play a move to it and those
    # states lie on one path.
    counts = defaultdict(int)
    for ms in moves:
        for bplace, _cis in ms:
            counts[bplace] += 1
    hot_places = [place for place, count in counts.items() if count >= 3]
    print(f"  black placements on 3+ moves: {len(hot_places)}", flush=True)
    sources = defaultdict(list)
    for i, ms in enumerate(moves):
        seen = set()
        for bplace, _cis in ms:
            if counts[bplace] >= 3 and bplace not in seen:
                seen.add(bplace)
                sources[bplace].append(i)

    suspects = []
    bound_max = 0
    for place in hot_places:
        bound = _chain_upper_bound(sources[place], desc_lo)
        if bound > bound_max:
            bound_max = bound
        if bound >= 3:
            suspects.append(place)
    print(
        f"  black interval upper bound {bound_max}; placements still possible: {len(suspects)}",
        flush=True,
    )
    if not suspects:
        return False, (
            "No. The remembered-state graph has no cycle. "
            f"{white_hot} White-to-move placements occur with three or more memories; "
            "exact dynamic programming on the whole graph finds no path that visits one "
            "of them three times. "
            f"{len(hot_places)} Black-to-move placements are the result of three or more "
            "different White moves in the graph. For each of them, an ancestor-interval "
            f"upper bound on the number of those moves that can lie on one path is at most "
            f"{bound_max}, which is below three. A placement that occurs on fewer than three "
            "moves in the whole graph cannot occur three times on one path. "
            "No permitted game repeats a piece placement with the same side to move three times."
        )

    # Exact bitset DP, only for placements the interval test could not dismiss.
    chunk = 128
    for start in range(0, len(suspects), chunk):
        part = suspects[start:start + chunk]
        print(f"  black exact {start}/{len(suspects)}", flush=True)
        bit_of = {place: 1 << k for k, place in enumerate(part)}
        reach1 = [0] * n
        reach2 = [0] * n
        for i in range(n):
            once = 0
            twice = 0
            for j in children[i]:
                once |= reach1[j]
                twice |= reach2[j]
            for bplace, cis in moves[i]:
                flag = bit_of.get(bplace, 0)
                if not flag:
                    continue
                if not cis:
                    once |= flag
                    continue
                for j in cis:
                    if reach2[j] & flag:
                        fen = _fen_turn(bplace, "b")
                        return True, (
                            "Yes. The same piece placement with Black to move occurs three "
                            f"times on a permitted path. Placement {_place_squares(bplace)}. "
                            f"FEN `{fen}`."
                        )
                    twice |= reach1[j] & flag
                    once |= flag
            reach1[i] = once
            reach2[i] = twice
    return False, (
        "No. The remembered-state graph has no cycle. Exact dynamic programming checked "
        f"every White placement that has three or more memories ({white_hot}) and every "
        f"Black placement that the ancestor-interval test could not dismiss "
        f"({len(suspects)} of {len(hot_places)} placements that occur on three or more moves). "
        "No permitted path repeats a piece placement with the same side to move three times."
    )


def reconstruct_longest(search: Search, start_key: int) -> str:
    """One maximum-length mating line from a successful start, with rules."""
    # Greedy: at each state pick a successor whose length realises the memo length.
    parts = []
    key = start_key
    guard = 0
    move_no = 1
    while True:
        guard += 1
        if guard > 200:
            parts.append("… (reconstruction stopped)")
            break
        status, length, _mask = search.memo[key]
        if status != "ok":
            parts.append("(failed state)")
            break
        wk, wr, bk, pc, lid = unpack(key)
        moves, _issues = generate(wk, wr, bk, pc, lid)
        chosen = None
        for dest, piece, rule, cont in moves:
            if piece == 0:
                nwk, nwr, nbk = dest, wr, bk
                origin = wk
            else:
                nwk, nwr, nbk = wk, dest, bk
                origin = wr
            mu = uci(origin, dest)
            fixed = continuation_after_white(cont, nwk, nwr, nbk, lid)
            if is_checkmate(nwk, nwr, nbk):
                if length == 1:
                    chosen = (mu, rule, None, None)
                    break
                continue
            if is_stalemate(nwk, nwr, nbk):
                continue
            bmoves = black_king_moves(nwk, nwr, nbk)
            for bdest in bmoves:
                if bdest == nwr:
                    continue
                child = child_after_reply(fixed, lid, nwk, nwr, bdest)
                st, ln, _m = search.memo.get(child, ("fail", 0, 0))
                if st == "ok" and 1 + ln == length:
                    chosen = (mu, rule, uci(nbk, bdest), child)
                    break
            if chosen:
                break
        if chosen is None:
            parts.append("(no realising continuation)")
            break
        mu, rule, bu, child = chosen
        if bu is None:
            parts.append(f"{move_no}. {mu}# {{{rule}}}")
            break
        parts.append(f"{move_no}. {mu} {{{rule}}} {bu}")
        move_no += 1
        key = child
        if length == 1:
            break
    return " ".join(parts)


def measure(out_dir: str):
    sys.setrecursionlimit(10000)
    t0 = time.time()
    print("enumerating legal starts...", flush=True)
    starts = legal_starts()
    print(f"legal starts: {len(starts)}", flush=True)
    search = Search()
    rows = []
    success_L = []
    max_L = -1
    max_key = None
    n = len(starts)
    for i, (wk, wr, bk) in enumerate(starts):
        key = initial_state(wk, wr, bk)
        status, length, mask = search.solve(key)
        fen = fen_of(wk, wr, bk)
        moves, _issues = generate(*unpack(key))
        ucis = []
        for dest, piece, _rule, _cont in moves:
            origin = wk if piece == 0 else wr
            # generate uses the state's own wk/wr; initial_state may equal the start
            swk, swr, sbk, spc, slid = unpack(key)
            origin = swk if piece == 0 else swr
            ucis.append(uci(origin, dest))
        ucis = sorted(set(ucis))
        if status == "ok":
            success_L.append(length)
            rows.append((fen, str(length), " ".join(ucis)))
            if length > max_L:
                max_L = length
                max_key = key
        else:
            rows.append((fen, "-", " ".join(ucis)))
        if (i + 1) % 20000 == 0:
            print(f"  solved {i + 1}/{n} states {len(search.memo)}", flush=True)
    print(f"search done in {time.time() - t0:.1f}s, states {len(search.memo)}", flush=True)

    rows.sort(key=lambda r: r[0])
    per_start_path = os.path.join(out_dir, "per-start.tsv")
    with open(per_start_path, "w", encoding="utf-8") as fh:
        for fen, L, moves in rows:
            fh.write(f"{fen}\t{L}\t{moves}\n")

    reached_path = os.path.join(out_dir, "reached.tsv")
    reached_items = sorted(search.reached.items())
    with open(reached_path, "w", encoding="utf-8") as fh:
        for fen, pairs in reached_items:
            ordered = sorted(pairs, key=lambda s: (s.split(":")[0], s.split(":")[1]))
            fh.write(fen + "\t" + " ".join(ordered) + "\n")

    print("checking threefold...", flush=True)
    start_keys = []
    # start keys are exactly the keys we solved first; recover from rows' positions
    for wk, wr, bk in starts:
        start_keys.append(initial_state(wk, wr, bk))
    threefold, threefold_detail = threefold_on_dag(search, start_keys)

    # Affected starts
    start_masks = []
    start_status = []
    for wk, wr, bk in starts:
        key = initial_state(wk, wr, bk)
        status, length, mask = search.memo[key]
        start_masks.append(mask)
        start_status.append(status)

    def count_bit(name: str) -> int:
        bit = search.issue_bit.get(name)
        if bit is None:
            return 0
        return sum(1 for m in start_masks if m & bit)

    examined = len(starts)
    n_success = len(success_L)
    if n_success:
        total = sum(success_L)
        mean = (Decimal(total) / Decimal(n_success)).quantize(Decimal("0.000000001"), rounding=ROUND_HALF_UP)
        mean_s = f"{mean:.9f}"
        max_s = str(max_L)
    else:
        mean_s = ""
        max_s = ""

    # Group failure types
    fatal_prefixes = ("gap:", "nomove:", "stalemate:", "rook-loss:", "not-mate:", "cycle")
    # 'cycle' has no colon
    failure_lines = []
    witness_blocks = []
    seen_types = []
    for name in search.issue_bit:
        fatal = name == "cycle" or name.startswith(fatal_prefixes)
        if not fatal:
            continue
        c = count_bit(name)
        if c == 0:
            continue
        seen_types.append((name, c))
    seen_types.sort()

    # Aggregate by coarse type for the table, keep per-rule detail too.
    coarse = defaultdict(int)
    # A start may have several fine reasons; coarse counts are not a partition.
    coarse_bits = defaultdict(int)
    for name, bit in search.issue_bit.items():
        if name == "cycle" or name.startswith("gap:"):
            group = "instruction gap" if name.startswith("gap:") else "play that does not end (state cycle)"
        elif name.startswith("nomove:"):
            group = "missing or illegal instructed move"
        elif name.startswith("stalemate:"):
            group = "stalemate"
        elif name.startswith("rook-loss:"):
            group = "loss of the rook"
        elif name.startswith("not-mate:"):
            group = "claimed mate is not checkmate and has no continuation"
        else:
            continue
        coarse_bits[group] |= bit
    for group, bit in coarse_bits.items():
        coarse[group] = sum(1 for m in start_masks if m & bit)

    gap_rules = []
    for name, bit in sorted(search.issue_bit.items()):
        if name.startswith("gap:"):
            c = count_bit(name)
            if c:
                gap_rules.append((name[4:], c))

    one_move_lines = []
    for name, bit in sorted(search.issue_bit.items()):
        if name.startswith("onemove-"):
            c = count_bit(name)
            if c:
                one_move_lines.append((name, c))

    early_lines = []
    for name, bit in sorted(search.issue_bit.items()):
        if name.startswith("early-end:"):
            c = count_bit(name)
            if c:
                early_lines.append((name[len("early-end:"):], c))

    longest_line = ""
    if max_key is not None:
        longest_line = reconstruct_longest(search, max_key)
    author_fen = "7R/8/8/8/8/4k3/8/1K6 w - - 0 1"
    awk, awr, abk = parse_fen(author_fen)
    author_status, author_length, _author_mask = search.memo[initial_state(awk, awr, abk)]

    def fmt_witness(name: str) -> str:
        w = search.witness.get(name)
        if not w:
            return "(no witness recorded)"
        return (
            f"- Issue `{name}`\n"
            f"  - FEN: `{w['fen']}`\n"
            f"  - Remembered state: {w['memory']}\n"
            f"  - Rule: {w['rule']}\n"
            f"  - Instruction: \"{w['quote']}\"\n"
            f"  - Line: {w['line']}\n"
        )

    lines = []
    distinct = 64 * 63 * 62
    adjacent = checked = 0
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                if chebyshev(wk, bk) <= 1:
                    adjacent += 1
                elif rook_attacks(wr, bk, wk):
                    checked += 1
    legal_n = distinct - adjacent - checked
    if legal_n != examined:
        raise RuntimeError(f"start breakdown {legal_n} does not match enumerated starts {examined}")

    lines.append("# Measurement: KRK quarter-board method")
    lines.append("")
    lines.append("White moves are counted in L(s), including the mating move.")
    lines.append("The half-move clock is zero at every start and is not part of the remembered state.")
    lines.append("A state is a White-to-move board together with the program counter and, in phase four, the two remembered cage lock squares.")
    lines.append("Mean L(s) is over successful starts only, each successful start weighted once, because L(s) is defined only for those starts.")
    lines.append("")
    lines.append(
        f"There are 64×63×62 = {distinct} ways to place the white king, the white rook and the black king on distinct squares. "
        f"{adjacent} of those have the kings on adjacent squares: the kings attack each other, so the side not to move is in check. "
        f"A further {checked} have the kings apart while the rook attacks the black king, so again the side not to move is in check. "
        f"The remaining {legal_n} positions are the legal starts. White is to move, there are no castling rights and no en passant square, and the half-move clock is zero."
    )
    lines.append("")
    lines.append("| Indicator | Result |")
    lines.append("| --- | --- |")
    lines.append(f"| Legal starting positions examined | {examined} |")
    lines.append(f"| Starts that mate under every choice and reply | {n_success} |")
    lines.append(f"| Maximum L(s) | {max_s} |")
    lines.append(f"| Mean L(s), each start weighted once, to nine decimals | {mean_s} |")
    lines.append(f"| States reached (board together with remembered state) | {len(search.memo)} |")
    if coarse:
        failure_cell = "; ".join(f"{g}: {coarse[g]} starts" for g in sorted(coarse))
    else:
        failure_cell = "none"
    lines.append(f"| Failure types and number of affected starts | {failure_cell} |")
    if gap_rules:
        gap_cell = "; ".join(f"{rule}: {c} starts" for rule, c in gap_rules)
    else:
        gap_cell = "none"
    lines.append(f"| Instruction-gap results, rules and affected starts | {gap_cell} |")
    if one_move_lines:
        om_cell = "; ".join(f"{name}: {c} starts" for name, c in one_move_lines)
    else:
        om_cell = "none"
    lines.append(f"| Rules marked as one-move rules that gave no move or several | {om_cell} |")
    if early_lines:
        ee_cell = "; ".join(f"{rule}: {c} starts" for rule, c in early_lines)
    else:
        ee_cell = "none"
    lines.append(f"| Moves that end the game under a rule whose text requires a Black reply and a continuation | {ee_cell} |")
    lines.append(f"| Threefold repetition possible? | {'yes' if threefold else 'no'} |")
    lines.append("| Exhaustive run complete? | yes |")
    lines.append("")
    lines.append("## Threefold")
    lines.append("")
    lines.append(threefold_detail)
    lines.append("")
    lines.append("Repetition was checked for the piece placement plus the side to move, on White's turns and on Black's turns, along permitted games. A repeated full state (placement, side and remembered memory) was also treated as a cycle.")
    lines.append("")
    lines.append("## Failure detail")
    lines.append("")
    if seen_types:
        lines.append("Fine-grained fatal issues and affected starts:")
        lines.append("")
        for name, c in seen_types:
            lines.append(f"- `{name}`: {c} starts")
        lines.append("")
        lines.append("One witness for each non-zero fatal issue:")
        lines.append("")
        for name, c in seen_types:
            lines.append(fmt_witness(name))
    else:
        lines.append("No failing starts.")
        lines.append("")
    if one_move_lines:
        lines.append("## One-move rules")
        lines.append("")
        lines.append("A starred instruction that produced several legal moves is not itself a failed start: every such move is explored. A starred instruction that produced no legal move fails the start and is also listed under missing moves.")
        lines.append("")
        for name, c in one_move_lines:
            lines.append(fmt_witness(name))
    if early_lines:
        lines.append("## Early end of the game")
        lines.append("")
        lines.append("These moves checkmate or stalemate even though the rule's text asks for a Black reply and a continuation. Checkmate still counts as the branch ending in mate. Stalemate fails the start.")
        lines.append("")
        for name, _c in early_lines:
            lines.append(fmt_witness(f"early-end:{name}"))
    lines.append("## Longest line")
    lines.append("")
    if longest_line:
        lines.append(f"Maximum L(s) = {max_s}. One realising line, with the rule of each White move:")
        lines.append("")
        lines.append(longest_line)
        if max_key is not None:
            wk, wr, bk, pc, lid = unpack(max_key)
            lines.append("")
            lines.append(f"Starting FEN: `{fen_of(wk, wr, bk)}`")
            lines.append(f"Starting remembered state: {memory_text(pc, lid)}")
        lines.append("")
        lines.append(
            "The companion states that the longest defence takes 36 White moves and names the position "
            "with the white king on b1, the rook on h8 and the black king on e3 "
            f"(`{author_fen}`). This measurement gives that start "
            f"{'L(s) = ' + str(author_length) if author_status == 'ok' else 'a failure'}. "
            "The implementation was not adjusted to produce 36."
        )
    else:
        lines.append("No successful start, so there is no longest mating line.")
    lines.append("")
    lines.append("## Commands")
    lines.append("")
    lines.append("```text")
    lines.append("python3 krk_quarter.py measure")
    lines.append("```")
    lines.append("")
    lines.append(f"Runtime: {time.time() - t0:.1f} seconds. Legal starts were derived by enumeration: distinct squares, kings not adjacent, Black not in check from the rook, White to move.")
    lines.append(f"Result files: `per-start.tsv` ({len(rows)} lines), `reached.tsv` ({len(reached_items)} lines).")
    lines.append("")

    path = os.path.join(out_dir, "measurement.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"wrote {path}", flush=True)
    print(f"success {n_success}/{examined} max {max_s} mean {mean_s} threefold {threefold}", flush=True)
    return {
        "examined": examined,
        "success": n_success,
        "max": max_s,
        "mean": mean_s,
        "states": len(search.memo),
        "threefold": threefold,
        "search": search,
        "starts": starts,
    }


# ---------------------------------------------------------------------------
# PGN replay and self-check

RULE_RE = re.compile(r"\[%rule\s+([^\]]+)\]")


def _base_rule(label: str) -> tuple[str, str | None]:
    label = label.strip()
    m = re.match(r"^(1\.1|2\.1|3\.2|5\.R2|5\.F2)\((\d+)\)$", label)
    if m:
        return m.group(1), m.group(2)
    return label, None


def replay_game(game) -> list[str]:
    """Return a list of error strings. Empty means the game agrees."""
    errors = []
    board = game.board()
    wk, wr, bk = _pieces_from_board(board)
    key = initial_state(wk, wr, bk)

    def walk(node, key):
        swk, swr, sbk, spc, slid = unpack(key)
        if node.board().turn != chess.WHITE and node is not game:
            errors.append("internal turn error")
            return
        moves, issues = generate(swk, swr, sbk, spc, slid)
        permitted = {}
        for dest, piece, rule, cont in moves:
            origin = swk if piece == 0 else swr
            permitted[uci(origin, dest)] = (rule, cont, piece)
        fatal = [i for i in issues if i[0] in ("gap", "nomove", "zero")]
        if not node.variations:
            return
        for var in node.variations:
            move = var.move
            mu = move.uci()
            comment = var.comment or ""
            match = RULE_RE.search(comment)
            label = match.group(1).strip() if match else None
            if mu not in permitted:
                errors.append(
                    f"{game.headers.get('Event', '?')}: {mu} not permitted at {node.board().fen()} "
                    f"memory {memory_text(spc, slid)}; permitted {sorted(permitted)}; comment {label}"
                )
                continue
            rule, cont, piece = permitted[mu]
            if label:
                base, step = _base_rule(label)
                if base != rule:
                    errors.append(
                        f"{game.headers.get('Event', '?')}: {mu} labelled {label} but rule {rule} "
                        f"at {node.board().fen()}"
                    )
            # Apply white move and walk black replies.
            nwk, nwr = (move.to_square if piece == 0 else swk), (swr if piece == 0 else move.to_square)
            # Use the actual board move rather than our piece flag, in case of mismatch.
            nbk = sbk
            child_board = var.board()
            # var is after the white move
            if child_board.is_checkmate():
                if not var.variations:
                    continue
            fixed = continuation_after_white(cont, nwk, nwr, nbk, slid)
            if not var.variations:
                # End of this line. If it is mate, accept. If Black is to move and the line stops, ok.
                continue
            for brev in var.variations:
                bmove = brev.move
                if bmove.to_square == nwr and brev.board().piece_at(nwr) is None:
                    errors.append(f"black captured the rook on {bmove.uci()}")
                bb = brev.board()
                twk, twr, tbk = _pieces_from_board(bb)
                child = child_after_reply(fixed, slid, twk, twr, tbk)
                walk(brev, child)

    # python-chess is imported by the caller of replay_all
    walk(game, key)
    return errors


def _pieces_from_board(board):
    wk = wr = bk = None
    for sq_, piece in board.piece_map().items():
        if piece.symbol() == "K":
            wk = sq_
        elif piece.symbol() == "R":
            wr = sq_
        elif piece.symbol() == "k":
            bk = sq_
    return wk, wr, bk


def replay_all(directory: str) -> list[str]:
    import chess.pgn

    errors = []
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".pgn"):
            continue
        path = os.path.join(directory, name)
        with open(path, encoding="utf-8") as fh:
            while True:
                game = chess.pgn.read_game(fh)
                if game is None:
                    break
                errors.extend(replay_game(game))
    return errors


def show_pos(fen: str):
    wk, wr, bk = parse_fen(fen)
    key = initial_state(wk, wr, bk)
    swk, swr, sbk, spc, slid = unpack(key)
    moves, issues = generate(swk, swr, sbk, spc, slid)
    print(memory_text(spc, slid))
    for dest, piece, rule, cont in moves:
        origin = swk if piece == 0 else swr
        print(f"  {uci(origin, dest)}  {rule}  {cont}")
    for issue in issues:
        print("  issue", issue)


def self_check():
    import chess

    global chess
    errors = []

    # Legal-move agreement with python-chess on a sample, plus mate/stalemate.
    sample = legal_starts()
    step = max(1, len(sample) // 400)
    for wk, wr, bk in sample[::step]:
        board = chess.Board(fen_of(wk, wr, bk))
        lib_rook = set()
        lib_king = set()
        for mv in board.legal_moves:
            if mv.from_square == wr:
                lib_rook.add(mv.to_square)
            elif mv.from_square == wk:
                lib_king.add(mv.to_square)
        if set(rook_moves(wr, wk, bk)) != lib_rook or set(white_king_moves(wk, wr, bk)) != lib_king:
            errors.append(f"legal move mismatch {fen_of(wk, wr, bk)}")
            break
        # Black to move after a harmless null: compare by constructing black-to-move if not in check.
        bboard = chess.Board(fen_of(wk, wr, bk).replace(" w ", " b "))
        if bboard.status() == chess.STATUS_VALID or True:
            try:
                if not bboard.is_check():
                    lib_b = {mv.to_square for mv in bboard.legal_moves}
                    mine = set(black_king_moves(wk, wr, bk))
                    if lib_b != mine:
                        errors.append(f"black move mismatch {bboard.fen()} {sorted(sq_name(s) for s in lib_b ^ mine)}")
                        break
            except Exception as exc:
                errors.append(f"chess status error {exc}")
                break

    # Explanation positions.
    def expect(fen, ucis, rule):
        wk, wr, bk = parse_fen(fen)
        key = initial_state(*parse_fen(fen))
        moves, issues = generate(*unpack(key))
        got = {}
        for dest, piece, r, _c in moves:
            origin = unpack(key)[0] if piece == 0 else unpack(key)[1]
            got[uci(origin, dest)] = r
        for u in ucis:
            if got.get(u) != rule:
                errors.append(f"{fen}: expected {u} under {rule}, got {got} issues {issues}")

    # Kc1, Re3, Ka2: 1.4 includes Re2. Black is on a2, not yet in the corner.
    expect("8/8/8/8/8/4R3/k7/2K5 w - - 0 1", ["e3e2"], "1.4")
    # Ka3, Rd5, Ka1: immediate mate Rd1 under 1.1. Connected? a3 and d5 no. Corner opposition.
    expect("8/8/8/3R4/8/K7/8/k7 w - - 0 1", ["d5d1"], "1.1")
    # Ka3, Rb2, Ka1: 2.1 Rc2.
    expect("8/8/8/8/8/K7/1R6/k7 w - - 0 1", ["b2c2"], "2.1")
    # Kc1, Rd1, Ka2: 2.3 Rd2.
    expect("8/8/8/8/8/8/k7/2KR4 w - - 0 1", ["d1d2"], "2.3")
    # Kb3, Rc2, Ka1: 5.R1 Rc1.
    expect("8/8/8/8/8/1K6/2R5/k7 w - - 0 1", ["c2c1"], "5.R1")
    # Kc2, Rb3, Ka1: 5.F1 Ra3.
    expect("8/8/8/8/8/1R6/2K5/k7 w - - 0 1", ["b3a3"], "5.F1")
    # Kb1, Ra2, Kd3: 3.1 Rc2 (smaller than Rb2).
    expect("8/8/8/3k4/8/8/R7/1K6 w - - 0 1", ["a2c2"], "3.1")
    # Kb3, Ra2, Kd1: 4.R1 Rc2.
    expect("8/8/8/8/8/1K6/R7/3k4 w - - 0 1", ["a2c2"], "4.R1")

    # Game 1 start permits Rd6, Rc6, Re6 under 1.3.
    fen = "8/8/5R2/3K4/8/4k3/8/8 w - - 0 1"
    wk, wr, bk = parse_fen(fen)
    moves, _ = generate(*unpack(initial_state(wk, wr, bk)))
    got = sorted(uci(wr, dest) for dest, piece, rule, _c in moves if piece == 1)
    if got != ["f6c6", "f6d6", "f6e6"]:
        errors.append(f"game 1 connect moves {got}")

    here = os.path.dirname(os.path.abspath(__file__))
    errors.extend(replay_all(os.path.join(here, "companion", "games")))
    return errors


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    cmd = argv[1] if len(argv) > 1 else "measure"
    if cmd == "pos":
        show_pos(argv[2])
        return 0
    if cmd == "replay":
        import chess
        import chess.pgn

        globals()["chess"] = chess
        errs = replay_all(os.path.join(here, "companion", "games"))
        if errs:
            print(f"{len(errs)} errors")
            for e in errs[:50]:
                print(e)
            return 1
        print("all companion games agree")
        return 0
    if cmd == "self-check":
        import chess as chesslib

        globals()["chess"] = chesslib
        errs = self_check()
        if errs:
            print(f"{len(errs)} errors")
            for e in errs[:40]:
                print(e)
            return 1
        print("self-check passed")
        return 0
    if cmd == "measure":
        measure(here)
        return 0
    print("usage: python3 krk_quarter.py [measure|replay|self-check|pos FEN]")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
