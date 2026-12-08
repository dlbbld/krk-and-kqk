#!/usr/bin/env python3
"""KRK half-board method.

Tests:    python3 krk_half.py test
Measure:  python3 krk_half.py measure

A general chess library is used only to cross-check mates and to read PGN.
Move choice is entirely this file.
"""

from __future__ import annotations

import os
import sys
import time
from collections import defaultdict

# Memories the player must keep.
BEGIN = 0
P1 = 1
P2C = 2
P2R = 3
P2F = 4
P2R5 = 5
P2F5 = 6
TR2 = 7
TF2 = 8
Z12 = 9
Z13 = 10
Z22 = 11
Z23 = 12

MEM_NAME = {
    BEGIN: "start, no phase entered",
    P1: "phase 1, resume at 1.1",
    P2C: "phase 2, direction not chosen",
    P2R: "phase 2 rank play, resume at 2.R1",
    P2F: "phase 2 file play, resume at 2.F1",
    P2R5: "phase 2 rank play, after 2.R5",
    P2F5: "phase 2 file play, after 2.F5",
    TR2: "trap mate in rank play, file-mate next",
    TF2: "trap mate in file play, rank-mate next",
    Z12: "0.1, rook waiting move next",
    Z13: "0.1, rank mate next",
    Z22: "0.2, rook waiting move next",
    Z23: "0.2, file mate next",
}

# kind: 0 continuation required, 1 text claims mate (no continuation)
CONT = 0
CLAIM = 1

RULES = [
    "0.1", "0.2",
    "1.1", "1.2", "1.3", "1.4",
    "2.R1", "2.R2", "2.R3", "2.R4", "2.R5", "2.R6", "2.R7",
    "2.F1", "2.F2", "2.F3", "2.F4", "2.F5", "2.F6", "2.F7",
    "2.select", "phase1.end",
]
R = {name: i for i, name in enumerate(RULES)}

QUOTES = {
    "0.1": "Move the rook to file c if the kings are on file a, or to file f if the kings are on file h.",
    "0.2": "Move the rook to rank 3 if the kings are on rank 1, or to rank 6 if the kings are on rank 8.",
    "1.1": "If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make.",
    "1.2": "If the rook is off the edge, move it to any edge square that Black's king does not attack.",
    "1.3": "If the rook is not in a corner, move it to a corner where Black's king does not attack it.",
    "1.4": "Move the rook to another corner where Black's king does not attack it.",
    "2.R1": "If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible.",
    "2.R2": "If Black's king is a knight's move from the rook and there is one rank between them, move the rook to the edge file farthest from Black's king's file.",
    "2.R3": "If Black's king attacks the rook, move the rook to the edge file farthest from Black's king's file.",
    "2.R4": "If the kings stand in opposition, move the rook onto Black's king's rank to check.",
    "2.R5": "move the rook onto Black's king's rank to check. Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise perform the trap mate in rank play.",
    "2.R6": "Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square.",
    "2.R7": "Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead.",
    "2.F1": "If you can tighten the file cage by moving the rook to a square Black's king does not attack, tighten as much as possible.",
    "2.F2": "If Black's king is a knight's move from the rook and there is one file between them, move the rook to the edge rank farthest from Black's king's rank.",
    "2.F3": "If Black's king attacks the rook, move the rook to the edge rank farthest from Black's king's rank.",
    "2.F4": "If the kings stand in opposition, move the rook onto Black's king's file to check.",
    "2.F5": "move the rook onto Black's king's file to check. Then after Black's reply, if we still have a file cage, continue with 2.F1. Otherwise perform the trap mate in file play.",
    "2.F6": "Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square.",
    "2.F7": "Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead.",
    "2.select": "If only a rank cage exists, the playing direction is rank play. Otherwise, if only a file cage exists, it is file play. Otherwise, both half cages exist: choose either direction.",
    "phase1.end": "On entering a phase, check its rules in order and use the first one that supplies a candidate.",
}

KATT = [0] * 64
for _s in range(64):
    _f, _r = _s & 7, _s >> 3
    _bits = 0
    for _df in (-1, 0, 1):
        for _dr in (-1, 0, 1):
            if _df == 0 and _dr == 0:
                continue
            _nf, _nr = _f + _df, _r + _dr
            if 0 <= _nf < 8 and 0 <= _nr < 8:
                _bits |= 1 << ((_nr << 3) | _nf)
    KATT[_s] = _bits

CORNERS = (0, 7, 56, 63)
CORNER_MASK = (1 << 0) | (1 << 7) | (1 << 56) | (1 << 63)


def pack(wk, wr, bk, mem):
    return wk | (wr << 6) | (bk << 12) | (mem << 18)


def unpack(p):
    return p & 63, (p >> 6) & 63, (p >> 12) & 63, p >> 18


def sq_name(s):
    return "abcdefgh"[s & 7] + str((s >> 3) + 1)


def uci(a, b):
    return sq_name(a) + sq_name(b)


def fen_of(wk, wr, bk, stm="w"):
    rows = []
    for r in range(7, -1, -1):
        empty = 0
        part = []
        for f in range(8):
            s = (r << 3) | f
            ch = "K" if s == wk else "R" if s == wr else "k" if s == bk else ""
            if not ch:
                empty += 1
            else:
                if empty:
                    part.append(str(empty))
                    empty = 0
                part.append(ch)
        if empty:
            part.append(str(empty))
        rows.append("".join(part))
    return "/".join(rows) + f" {stm} - - 0 1"


def parse_fen(fen):
    board = fen.split()[0]
    wk = wr = bk = None
    r = 7
    f = 0
    for ch in board:
        if ch == "/":
            r -= 1
            f = 0
        elif ch.isdigit():
            f += int(ch)
        else:
            s = (r << 3) | f
            if ch == "K":
                wk = s
            elif ch == "R":
                wr = s
            elif ch == "k":
                bk = s
            f += 1
    return wk, wr, bk


def opposition(wk, bk):
    df = abs((wk & 7) - (bk & 7))
    dr = abs((wk >> 3) - (bk >> 3))
    return (df == 0 and dr == 2) or (dr == 0 and df == 2)


def on_edge(sq):
    f, r = sq & 7, sq >> 3
    return f == 0 or f == 7 or r == 0 or r == 7


def rook_can(wk, wr, bk, dest):
    if dest == wr or dest == wk or dest == bk:
        return False
    rf, rr = wr & 7, wr >> 3
    df, dr = dest & 7, dest >> 3
    if rf != df and rr != dr:
        return False
    sf = 0 if rf == df else (1 if df > rf else -1)
    sr = 0 if rr == dr else (1 if dr > rr else -1)
    f = rf + sf
    r = rr + sr
    while (f, r) != (df, dr):
        s = (r << 3) | f
        if s == wk or s == bk:
            return False
        f += sf
        r += sr
    return True


def rook_sees(wr, target, block):
    if wr == target:
        return False
    rf, rr = wr & 7, wr >> 3
    tf, tr = target & 7, target >> 3
    if rf != tf and rr != tr:
        return False
    sf = 0 if rf == tf else (1 if tf > rf else -1)
    sr = 0 if rr == tr else (1 if tr > rr else -1)
    f = rf + sf
    r = rr + sr
    while (f, r) != (tf, tr):
        s = (r << 3) | f
        if s == block:
            return False
        f += sf
        r += sr
    return True


def rook_destinations(wk, wr, bk):
    rf, rr = wr & 7, wr >> 3
    out = []
    for sf, sr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f = rf + sf
        r = rr + sr
        while 0 <= f < 8 and 0 <= r < 8:
            s = (r << 3) | f
            if s == wk or s == bk:
                break
            out.append(s)
            f += sf
            r += sr
    return out


def black_moves(wk, wr, bk):
    out = []
    bits = KATT[bk]
    wk_att = KATT[wk]
    while bits:
        bit = bits & -bits
        s = bit.bit_length() - 1
        bits ^= bit
        if wk_att & bit:
            continue
        if s != wr and rook_sees(wr, s, wk):
            continue
        out.append(s)
    return out


def split(sq, axis):
    """axis 0 rank-play: primary rank, secondary file. axis 1 swaps them."""
    f, r = sq & 7, sq >> 3
    if axis == 0:
        return r, f
    return f, r


def join(primary, secondary, axis):
    if axis == 0:
        return (primary << 3) | secondary
    return (secondary << 3) | primary


def cage_depth(wk, wr, bk, axis):
    wp, _ws = split(wk, axis)
    rp, _rs = split(wr, axis)
    bp, _bs = split(bk, axis)
    dwp = wp - rp
    dbp = bp - rp
    if dwp * dbp < 0:
        if bp > rp:
            return 8 - rp
        return rp + 1
    return None


def far_secondary(sec):
    return 7 if sec <= 3 else 0


def king_step(wk, target):
    wf, wr = wk & 7, wk >> 3
    tf, tr = target & 7, target >> 3
    if wf == tf and wr == tr:
        return None
    sf = 0 if wf == tf else (1 if tf > wf else -1)
    sr = 0 if wr == tr else (1 if tr > wr else -1)
    return ((wr + sr) << 3) | (wf + sf)


def king_legal(wk, wr, bk, dest):
    if dest is None or dest == wk or dest == wr:
        return False
    df = abs((dest & 7) - (wk & 7))
    dr = abs((dest >> 3) - (wk >> 3))
    if df > 1 or dr > 1:
        return False
    if KATT[bk] & (1 << dest):
        return False
    return True


def approach_square(wr, bk, axis):
    rp, _rs = split(wr, axis)
    bp, bs = split(bk, axis)
    if abs(rp - bp) != 1:
        return None
    opp = rp - (bp - rp)
    if not 0 <= opp <= 7:
        return "off"
    shift = 1 if bs <= 3 else -1
    ns = bs + shift
    if not 0 <= ns <= 7:
        return "off"
    return join(opp, ns, axis)


def tighten_dest(wk, wr, bk, axis):
    if cage_depth(wk, wr, bk, axis) is None:
        return None
    rp, rs = split(wr, axis)
    bp, _bs = split(bk, axis)
    step = 1 if bp > rp else -1
    att = KATT[bk]
    best = None
    p = rp + step
    while p != bp:
        dest = join(p, rs, axis)
        if (att & (1 << dest)) == 0:
            best = dest
        p += step
    return best


def waiting_dest(wr, bk, axis):
    rp, rs = split(wr, axis)
    _bp, bs = split(bk, axis)
    edge = far_secondary(bs)
    if rs != edge:
        return join(rp, edge, axis)
    inward = 1 if edge == 0 else -1
    return join(rp, rs + inward, axis)


def slide_to_black_primary(wr, bk, axis):
    _rp, rs = split(wr, axis)
    bp, _bs = split(bk, axis)
    return join(bp, rs, axis)


# A generated move: dest, mover ('K' or 'R'), rule, step or None, next_mem, kind
# step is the manoeuvre step when the rule is played as consecutive moves.


def _mv(dest, mover, rule, step, nxt, kind):
    return (dest, mover, rule, step, nxt, kind)


def phase0_kind(wk, wr, bk):
    if bk not in CORNERS or not opposition(wk, bk):
        return 0
    bf, br = bk & 7, bk >> 3
    wf, wrr = wk & 7, wk >> 3
    rf, rr = wr & 7, wr >> 3
    if wf == bf:
        if (bf == 0 and rf == 1) or (bf == 7 and rf == 6):
            return 1
        return 0
    if wrr == br:
        if (br == 0 and rr == 1) or (br == 7 and rr == 6):
            return 2
    return 0


def step_farther(wr, bk, along_file):
    """Squares one step along file (or rank) farther from Black, with the off-board fallback."""
    if along_file:
        cur = wr >> 3
        other = bk >> 3
        fixed = wr & 7

        def make(v):
            return (v << 3) | fixed
    else:
        cur = wr & 7
        other = bk & 7
        fixed = wr >> 3

        def make(v):
            return (fixed << 3) | v

    if cur == other:
        cands = []
        for d in (1, -1):
            n = cur + d
            if 0 <= n <= 7:
                cands.append(make(n))
        return cands
    primary = cur + (1 if cur > other else -1)
    if 0 <= primary <= 7:
        return [make(primary)]
    other_way = cur - (primary - cur)
    return [make(other_way)]


def legal_rook_list(wk, wr, bk, dests):
    return [d for d in dests if rook_can(wk, wr, bk, d)]


def manoeuvre_01(wk, wr, bk, step):
    """Return (geom_dests, legal_dests, next_mem, kind, step_no)."""
    if step == 1:
        target_file = 2 if (bk & 7) == 0 else 5
        dest = (wr & ~7) | target_file
        geom = [dest]
        nxt, kind, sno = Z12, CONT, 1
    elif step == 2:
        geom = step_farther(wr, bk, True)
        nxt, kind, sno = Z13, CONT, 2
    else:
        dest = ((bk >> 3) << 3) | (wr & 7)
        geom = [dest]
        nxt, kind, sno = None, CLAIM, 3
    return geom, legal_rook_list(wk, wr, bk, geom), nxt, kind, sno


def manoeuvre_02(wk, wr, bk, step):
    if step == 1:
        target_rank = 2 if (bk >> 3) == 0 else 5
        dest = (target_rank << 3) | (wr & 7)
        geom = [dest]
        nxt, kind, sno = Z22, CONT, 1
    elif step == 2:
        geom = step_farther(wr, bk, False)
        nxt, kind, sno = Z23, CONT, 2
    else:
        dest = (wr & ~7) | (bk & 7)
        geom = [dest]
        nxt, kind, sno = None, CLAIM, 3
    return geom, legal_rook_list(wk, wr, bk, geom), nxt, kind, sno


def rule_11(wk, wr, bk):
    att = KATT[bk]
    guard = KATT[wk]
    rank_opts = {}
    file_opts = {}
    for dest in rook_destinations(wk, wr, bk):
        attacked = (att & (1 << dest)) != 0
        guarded = (guard & (1 << dest)) != 0
        if attacked and not guarded:
            continue
        rd = cage_depth(wk, dest, bk, 0)
        fd = cage_depth(wk, dest, bk, 1)
        if rd is not None:
            rank_opts.setdefault(rd, []).append(dest)
        if fd is not None:
            file_opts.setdefault(fd, []).append(dest)
    found = []
    seen = set()
    if rank_opts:
        for d in rank_opts[min(rank_opts)]:
            if d not in seen:
                seen.add(d)
                found.append(d)
    if file_opts:
        for d in file_opts[min(file_opts)]:
            if d not in seen:
                seen.add(d)
                found.append(d)
    return found


def rule_12(wk, wr, bk):
    if on_edge(wr):
        return None
    att = KATT[bk]
    out = []
    for dest in rook_destinations(wk, wr, bk):
        if on_edge(dest) and (att & (1 << dest)) == 0:
            out.append(dest)
    return out


def rule_13(wk, wr, bk):
    if wr in CORNERS:
        return None
    att = KATT[bk]
    out = []
    for dest in CORNERS:
        if (att & (1 << dest)) == 0 and rook_can(wk, wr, bk, dest):
            out.append(dest)
    return out


def rule_14(wk, wr, bk):
    att = KATT[bk]
    out = []
    for dest in CORNERS:
        if dest == wr:
            continue
        if (att & (1 << dest)) == 0 and rook_can(wk, wr, bk, dest):
            out.append(dest)
    return out


def axis_rule(wk, wr, bk, axis, which):
    """Return None if the rule does not apply, else a list of geometric dests
    (empty when the prescribed move is illegal). which is 1..7.
    """
    rp, rs = split(wr, axis)
    wp, ws = split(wk, axis)
    bp, bs = split(bk, axis)
    name_edge_is_mate = bp in (0, 7)

    if which == 1:
        dest = tighten_dest(wk, wr, bk, axis)
        if dest is None:
            return None
        return [dest]

    if which == 2:
        if abs(rp - bp) == 2 and abs(rs - bs) == 1:
            dest = join(rp, far_secondary(bs), axis)
            if rook_can(wk, wr, bk, dest):
                return [dest]
            return []
        return None

    if which == 3:
        if KATT[bk] & (1 << wr):
            dest = join(rp, far_secondary(bs), axis)
            if rook_can(wk, wr, bk, dest):
                return [dest]
            return []
        return None

    if which == 4:
        if not opposition(wk, bk):
            return None
        dest = slide_to_black_primary(wr, bk, axis)
        if rook_can(wk, wr, bk, dest):
            return [dest]
        return []

    if which == 5:
        if abs(wp - rp) == 1 and abs(bp - rp) == 1 and wp != bp and bp not in (0, 7):
            if (ws == 2 and bs in (0, 1)) or (ws == 5 and bs in (6, 7)):
                dest = slide_to_black_primary(wr, bk, axis)
                if rook_can(wk, wr, bk, dest):
                    return [dest]
                return []
        return None

    if which == 6:
        target = approach_square(wr, bk, axis)
        if target is None:
            return None
        if target == "off":
            return "off"
        if wk == target:
            return None
        dest = king_step(wk, target)
        if king_legal(wk, wr, bk, dest):
            return [dest]
        return []

    # 7 waiting
    dest = waiting_dest(wr, bk, axis)
    if rook_can(wk, wr, bk, dest):
        return [dest]
    return []


def trap_step(wk, wr, bk, axis, step):
    if step == 1:
        dest = waiting_dest(wr, bk, axis)
        legal = [dest] if rook_can(wk, wr, bk, dest) else []
        nxt = TR2 if axis == 0 else TF2
        return legal, nxt, CONT, 1
    dest = join(split(wr, axis)[0], split(bk, axis)[1], 1 - axis)
    # Move onto Black's file (rank play) or rank (file play): the other axis's primary.
    if axis == 0:
        dest = (wr & ~7) | (bk & 7)  # same rank, black file
    else:
        dest = ((bk >> 3) << 3) | (wr & 7)  # black rank, same file
    legal = [dest] if rook_can(wk, wr, bk, dest) else []
    return legal, None, CLAIM, 2


STAR = {
    "0.1", "0.2",
    "2.R1", "2.R2", "2.R3", "2.R4", "2.R5", "2.R6", "2.R7",
    "2.F1", "2.F2", "2.F3", "2.F4", "2.F5", "2.F6", "2.F7",
}


def evaluate(wk, wr, bk, mem):
    """Return dict moves, bads, stars.

    moves: list of (dest, mover, rule, step, next_mem, kind)
    bads: list of (tag, rule) where tag is 'gap', 'illegal', 'nomove'
    stars: list of (rule, 'none'|'several')
    """
    moves = []
    bads = []
    stars = []

    def add_rook_moves(legal, geom_n, rule, step, nxt, kind):
        if geom_n > 1 and len(legal) > 1:
            stars.append((rule, "several"))
        if geom_n >= 1 and len(legal) == 0:
            stars.append((rule, "none"))
            bads.append(("illegal", rule))
            return
        for d in legal:
            moves.append(_mv(d, "R", rule, step, nxt, kind))

    if mem in (Z12, Z13, Z22, Z23):
        step = 2 if mem in (Z12, Z22) else 3
        if mem in (Z12, Z13):
            geom, legal, nxt, kind, sno = manoeuvre_01(wk, wr, bk, step)
            add_rook_moves(legal, len(geom), "0.1", sno, nxt, kind)
        else:
            geom, legal, nxt, kind, sno = manoeuvre_02(wk, wr, bk, step)
            add_rook_moves(legal, len(geom), "0.2", sno, nxt, kind)
        return {"moves": moves, "bads": bads, "stars": stars}

    if mem == TR2:
        legal, nxt, kind, sno = trap_step(wk, wr, bk, 0, 2)
        add_rook_moves(legal, 1, "2.R5", sno, nxt, kind)
        return {"moves": moves, "bads": bads, "stars": stars}
    if mem == TF2:
        legal, nxt, kind, sno = trap_step(wk, wr, bk, 1, 2)
        add_rook_moves(legal, 1, "2.F5", sno, nxt, kind)
        return {"moves": moves, "bads": bads, "stars": stars}

    if mem == BEGIN:
        k = phase0_kind(wk, wr, bk)
        if k == 1:
            geom, legal, nxt, kind, sno = manoeuvre_01(wk, wr, bk, 1)
            add_rook_moves(legal, len(geom), "0.1", sno, nxt, kind)
            return {"moves": moves, "bads": bads, "stars": stars}
        if k == 2:
            geom, legal, nxt, kind, sno = manoeuvre_02(wk, wr, bk, 1)
            add_rook_moves(legal, len(geom), "0.2", sno, nxt, kind)
            return {"moves": moves, "bads": bads, "stars": stars}
        if cage_depth(wk, wr, bk, 0) is None and cage_depth(wk, wr, bk, 1) is None:
            mem = P1
        else:
            mem = P2C

    if mem == P1:
        m = rule_11(wk, wr, bk)
        if m:
            for d in m:
                moves.append(_mv(d, "R", "1.1", None, P2C, CONT))
            return {"moves": moves, "bads": bads, "stars": stars}
        m = rule_12(wk, wr, bk)
        if m:
            for d in m:
                moves.append(_mv(d, "R", "1.2", None, P1, CONT))
            return {"moves": moves, "bads": bads, "stars": stars}
        m = rule_13(wk, wr, bk)
        if m:
            for d in m:
                moves.append(_mv(d, "R", "1.3", None, P1, CONT))
            return {"moves": moves, "bads": bads, "stars": stars}
        m = rule_14(wk, wr, bk)
        if m:
            for d in m:
                moves.append(_mv(d, "R", "1.4", None, P1, CONT))
            return {"moves": moves, "bads": bads, "stars": stars}
        bads.append(("gap", "phase1.end"))
        return {"moves": moves, "bads": bads, "stars": stars}

    # Phase 2, possibly after a mate-trap check.
    axes = []
    if mem == P2R or mem == P2R5:
        axes = [(0, mem == P2R5)]
    elif mem == P2F or mem == P2F5:
        axes = [(1, mem == P2F5)]
    elif mem == P2C or mem == BEGIN:
        rc = cage_depth(wk, wr, bk, 0) is not None
        fc = cage_depth(wk, wr, bk, 1) is not None
        if rc and not fc:
            axes = [(0, False)]
        elif fc and not rc:
            axes = [(1, False)]
        elif rc and fc:
            axes = [(0, False), (1, False)]
        else:
            bads.append(("gap", "2.select"))
            return {"moves": moves, "bads": bads, "stars": stars}
    else:
        bads.append(("gap", "2.select"))
        return {"moves": moves, "bads": bads, "stars": stars}

    for axis, after5 in axes:
        prefix = "2.R" if axis == 0 else "2.F"
        if after5 and cage_depth(wk, wr, bk, axis) is None:
            legal, nxt, kind, sno = trap_step(wk, wr, bk, axis, 1)
            add_rook_moves(legal, 1, prefix + "5", sno, nxt, kind)
            continue
        produced = False
        for which in range(1, 8):
            rule = prefix + str(which)
            got = axis_rule(wk, wr, bk, axis, which)
            if got is None:
                continue
            if got == "off":
                bads.append(("gap", rule))
                stars.append((rule, "none"))
                produced = True
                break
            if got == []:
                stars.append((rule, "none"))
                bads.append(("illegal", rule))
                produced = True
                break
            if len(got) > 1:
                stars.append((rule, "several"))
            for dest in got:
                mover = "K" if which == 6 else "R"
                if which == 4:
                    bp = split(bk, axis)[0]
                    kind = CLAIM if bp in (0, 7) else CONT
                    nxt = (P2R if axis == 0 else P2F) if kind == CONT else None
                elif which == 5:
                    kind = CONT
                    nxt = P2R5 if axis == 0 else P2F5
                else:
                    kind = CONT
                    nxt = P2R if axis == 0 else P2F
                moves.append(_mv(dest, mover, rule, None, nxt, kind))
            produced = True
            break
        if not produced:
            bads.append(("nomove", prefix + "7"))
    return {"moves": moves, "bads": bads, "stars": stars}


def apply_move(wk, wr, bk, dest, mover):
    if mover == "K":
        return dest, wr, bk
    return wk, dest, bk


def terminal_status(wk, wr, bk):
    """After a white move, with Black to move. 'mate', 'stale', or None."""
    if black_moves(wk, wr, bk):
        return None
    if rook_sees(wr, bk, wk):
        return "mate"
    return "stale"


def all_starts():
    starts = []
    for wk in range(64):
        for bk in range(64):
            if wk == bk or (KATT[wk] & (1 << bk)):
                continue
            for wr in range(64):
                if wr == wk or wr == bk:
                    continue
                if rook_sees(wr, bk, wk):
                    continue
                starts.append(pack(wk, wr, bk, BEGIN))
    return starts


# ---------------------------------------------------------------------------
# Measurement
# ---------------------------------------------------------------------------

MATE = -1
STALE = -2
CAPTURE = -3
GAP = -4
ILLEGAL = -5
NOMOVE = -6


def measure(out_dir):
    t0 = time.time()
    print("enumerating starts", flush=True)
    starts = all_starts()
    print(f"legal starts {len(starts)}", flush=True)

    id_of = {}
    packed_of = []
    edges = []  # per state: list of (next, rule, dest_from, dest, black or -1, flag, step)
    # flag 0 normal, 1 mate, 2 mate but text wanted a reply, 3 stale, 4 capture, 5 gap, 6 illegal, 7 nomove

    stack = []
    for s in starts:
        if s not in id_of:
            id_of[s] = len(packed_of)
            packed_of.append(s)
            edges.append(None)
            stack.append(s)

    star_none = []
    star_several = []
    gap_events = []
    cont_end = []
    direct_fail = defaultdict(list)  # tag -> list of state ids
    reached = defaultdict(dict)  # placement -> { (uci, rule): True }
    btm_count = defaultdict(int)

    n_expand = 0
    while stack:
        s = stack.pop()
        sid = id_of[s]
        wk, wr, bk, mem = unpack(s)
        ev = evaluate(wk, wr, bk, mem)
        elist = []
        placement = (wk, wr, bk)
        for dest, mover, rule, step, nxt, kind in ev["moves"]:
            u = uci(wk if mover == "K" else wr, dest)
            reached[placement][(u, rule)] = True
            nwk, nwr, nbk = apply_move(wk, wr, bk, dest, mover)
            bms = black_moves(nwk, nwr, nbk)
            status = None if bms else ("mate" if rook_sees(nwr, nbk, nwk) else "stale")
            if status == "mate":
                flag = 2 if kind == CONT else 1
                elist.append((MATE, rule, wk if mover == "K" else wr, dest, -1, flag, step))
                if kind == CONT:
                    if len(cont_end) < 8:
                        cont_end.append((s, rule, u))
            elif status == "stale":
                elist.append((STALE, rule, wk if mover == "K" else wr, dest, -1, 3, step))
                direct_fail["stalemate"].append(sid)
            elif kind == CLAIM:
                # Text ends at mate, but Black can reply.
                elist.append((GAP, rule, wk if mover == "K" else wr, dest, -1, 5, step))
                direct_fail["gap"].append(sid)
                if len(gap_events) < 12:
                    gap_events.append((s, rule, "mate claim is not checkmate", u))
            else:
                btm_count[(nwk, nwr, nbk)] += 1
                for b in bms:
                    if b == nwr:
                        elist.append((CAPTURE, rule, wk if mover == "K" else wr, dest, b, 4, step))
                        direct_fail["rook"].append(sid)
                    else:
                        ns = pack(nwk, nwr, b, nxt)
                        if ns not in id_of:
                            id_of[ns] = len(packed_of)
                            packed_of.append(ns)
                            edges.append(None)
                            stack.append(ns)
                        elist.append((id_of[ns], rule, wk if mover == "K" else wr, dest, b, 0, step))
        for tag, rule in ev["bads"]:
            if tag == "gap":
                elist.append((GAP, rule, -1, -1, -1, 5, None))
                direct_fail["gap"].append(sid)
                if len(gap_events) < 12:
                    gap_events.append((s, rule, "no determined move", ""))
            elif tag == "illegal":
                elist.append((ILLEGAL, rule, -1, -1, -1, 6, None))
                direct_fail["illegal"].append(sid)
            else:
                elist.append((NOMOVE, rule, -1, -1, -1, 7, None))
                direct_fail["nomove"].append(sid)
        for rule, how in ev["stars"]:
            rec = (s, rule, how)
            if how == "none" and len(star_none) < 16:
                star_none.append(rec)
            elif how == "several" and len(star_several) < 16:
                star_several.append(rec)
        edges[sid] = elist
        n_expand += 1
        if n_expand % 50000 == 0:
            print(f"expanded {n_expand} states", flush=True)

    n = len(packed_of)
    print(f"states {n} in {time.time()-t0:.1f}s", flush=True)

    # Parent pointers from starts, for witnesses (BFS).
    parent = [-1] * n
    parent_edge = [None] * n
    from collections import deque
    q = deque()
    seen_b = [0] * n
    for s in starts:
        sid = id_of[s]
        if not seen_b[sid]:
            seen_b[sid] = 1
            q.append(sid)
    while q:
        u = q.popleft()
        for e in edges[u]:
            v = e[0]
            if v >= 0 and not seen_b[v]:
                seen_b[v] = 1
                parent[v] = u
                parent_edge[v] = e
                q.append(v)

    # Successors among state ids, and reverse.
    succ = [[] for _ in range(n)]
    rev = [[] for _ in range(n)]
    for u in range(n):
        for e in edges[u]:
            v = e[0]
            if v >= 0:
                succ[u].append(v)
                rev[v].append(u)

    # Cycles. Iterative so a long chain cannot overflow the call stack.
    color = [0] * n
    on_cycle = [0] * n
    for start_i in range(n):
        if color[start_i]:
            continue
        stack_c = [(start_i, 0)]
        color[start_i] = 1
        while stack_c:
            u, i = stack_c[-1]
            if i < len(succ[u]):
                stack_c[-1] = (u, i + 1)
                v = succ[u][i]
                if color[v] == 1:
                    seen_v = False
                    for x, _idx in stack_c:
                        if x == v:
                            seen_v = True
                        if seen_v:
                            on_cycle[x] = 1
                elif color[v] == 0:
                    color[v] = 1
                    stack_c.append((v, 0))
            else:
                stack_c.pop()
                color[u] = 2
    cycle_seeds = [i for i in range(n) if on_cycle[i]]
    print(f"cycle nodes {len(cycle_seeds)}", flush=True)

    def ancestors(seeds):
        mark = [0] * n
        dq = deque()
        for s in seeds:
            if not mark[s]:
                mark[s] = 1
                dq.append(s)
        while dq:
            u = dq.popleft()
            for p in rev[u]:
                if not mark[p]:
                    mark[p] = 1
                    dq.append(p)
        return mark

    # Failure marks per type, including ancestors.
    fail_marks = {}
    direct_fail["cycle"] = cycle_seeds
    for tag, seeds in direct_fail.items():
        # unique seeds
        uniq = list(dict.fromkeys(seeds))
        fail_marks[tag] = ancestors(uniq)
        print(f"fail {tag}: direct {len(uniq)} affected-states {sum(fail_marks[tag])}", flush=True)

    bad = [0] * n
    for mark in fail_marks.values():
        for i, v in enumerate(mark):
            if v:
                bad[i] = 1

    # Longest path on the good subgraph. Iterative postorder.
    good_succ = []
    for u in range(n):
        if bad[u]:
            good_succ.append([])
        else:
            good_succ.append([v for v in succ[u] if not bad[v]])

    L = [0] * n
    best_e = [None] * n
    visited = [0] * n
    for i in range(n):
        if bad[i] or visited[i]:
            continue
        # iterative DFS postorder
        st = [(i, 0)]
        visited[i] = 1
        while st:
            u, k = st[-1]
            gs = good_succ[u]
            if k < len(gs):
                st[-1] = (u, k + 1)
                v = gs[k]
                if not visited[v]:
                    visited[v] = 1
                    st.append((v, 0))
            else:
                st.pop()
                best = 0
                choice = None
                wk, wr, bk, mem = unpack(packed_of[u])
                for e in edges[u]:
                    v = e[0]
                    rule, src, dst, bsq, flag = e[1], e[2], e[3], e[4], e[5]
                    if flag in (1, 2):
                        val = 1
                        if val > best or (val == best and choice is None):
                            best = val
                            choice = (rule, uci(src, dst), None, None)
                        elif val == best and choice is not None:
                            uu = uci(src, dst)
                            if uu < choice[1]:
                                choice = (rule, uu, None, None)
                    elif v >= 0 and not bad[v]:
                        val = 1 + L[v]
                        uu = uci(src, dst)
                        bu = uci(bk, bsq) if bsq >= 0 else ""
                        if val > best or (val == best and (choice is None or (uu, bu) < (choice[1], choice[2] or ""))):
                            best = val
                            choice = (rule, uu, bu if bsq >= 0 else None, v)
                L[u] = best
                best_e[u] = choice

    # Starts results.
    start_rows = []
    success_L = []
    longest = -1
    longest_sid = None
    fail_start_counts = defaultdict(set)
    for s in starts:
        sid = id_of[s]
        wk, wr, bk, mem = unpack(s)
        fen = fen_of(wk, wr, bk)
        ev = evaluate(wk, wr, bk, mem)
        mvset = sorted({uci(wk if mover == "K" else wr, dest) for dest, mover, rule, step, nxt, kind in ev["moves"]})
        if bad[sid]:
            start_rows.append((fen, "-", " ".join(mvset)))
            for tag, mark in fail_marks.items():
                if mark[sid]:
                    fail_start_counts[tag].add(sid)
        else:
            start_rows.append((fen, str(L[sid]), " ".join(mvset)))
            success_L.append(L[sid])
            if L[sid] > longest:
                longest = L[sid]
                longest_sid = sid

    start_rows.sort()
    per_path = os.path.join(out_dir, "per-start.tsv")
    with open(per_path, "w", encoding="utf-8") as f:
        for fen, ell, mvs in start_rows:
            f.write(f"{fen}\t{ell}\t{mvs}\n")
    print(f"wrote {per_path}", flush=True)

    reached_path = os.path.join(out_dir, "reached.tsv")
    with open(reached_path, "w", encoding="utf-8") as f:
        items = []
        for (wk, wr, bk), mp in reached.items():
            fen = fen_of(wk, wr, bk)
            parts = [f"{u}:{rule}" for (u, rule) in sorted(mp)]
            items.append((fen, " ".join(parts)))
        items.sort()
        for fen, parts in items:
            f.write(f"{fen}\t{parts}\n")
    print(f"wrote {reached_path} boards {len(items)}", flush=True)

    def line_from(sid, follow_best=False, stop_sid=None):
        # Reconstruct a concrete line from a start to sid using BFS parents,
        # then if follow_best, continue along longest-path choices.
        chain = []
        cur = sid
        guard = 0
        while parent[cur] != -1 and guard < n + 2:
            e = parent_edge[cur]
            chain.append((parent[cur], e))
            cur = parent[cur]
            guard += 1
        chain.reverse()
        start = cur
        moves_txt = []
        # verify start is a start
        wk, wr, bk, mem = unpack(packed_of[start])
        for u, e in chain:
            _v, rule, src, dst, bsq, flag, step = e
            pwk, pwr, pbk, _pm = unpack(packed_of[u])
            moves_txt.append(f"{uci(src, dst)}:{rule}")
            if bsq >= 0:
                moves_txt.append(uci(pbk, bsq))
        if follow_best:
            cur = sid
            guard = 0
            while best_e[cur] is not None and guard < 200:
                rule, uu, bu, nxt = best_e[cur]
                moves_txt.append(f"{uu}:{rule}")
                if nxt is None:
                    break
                if bu:
                    moves_txt.append(bu)
                cur = nxt
                guard += 1
        return start, moves_txt

    def fmt_line(start_pack, tokens):
        wk, wr, bk, mem = unpack(packed_of[start_pack] if isinstance(start_pack, int) and start_pack < n else start_pack)
        # start_pack is state id in line_from
        return tokens

    # Witnesses
    def witness_for_state(sid, rule_hint=None):
        wk, wr, bk, mem = unpack(packed_of[sid])
        st_id, tokens = line_from(sid, follow_best=False)
        swk, swr, sbk, sm = unpack(packed_of[st_id])
        # Append the failing edge if any
        extra = ""
        for e in edges[sid]:
            if e[5] in (3, 4, 5, 6, 7) and (rule_hint is None or e[1] == rule_hint):
                if e[2] >= 0:
                    extra = uci(e[2], e[3]) + ":" + e[1]
                else:
                    extra = e[1]
                break
        line_tokens = tokens + ([extra] if extra else [])
        return {
            "fen": fen_of(wk, wr, bk),
            "mem": MEM_NAME[mem],
            "start": fen_of(swk, swr, sbk),
            "line": " ".join(line_tokens),
            "rule": rule_hint or "",
        }

    witnesses = {}
    for tag in fail_marks:
        # find a start affected, and a direct seed reachable — use a direct seed's witness
        seeds = list(dict.fromkeys(direct_fail.get(tag, [])))
        if not seeds:
            continue
        sid = seeds[0]
        # rule from its bad edge
        rule = ""
        for e in edges[sid]:
            if tag == "stalemate" and e[5] == 3:
                rule = e[1]
            elif tag == "rook" and e[5] == 4:
                rule = e[1]
            elif tag == "gap" and e[5] == 5:
                rule = e[1]
            elif tag == "illegal" and e[5] == 6:
                rule = e[1]
            elif tag == "nomove" and e[5] == 7:
                rule = e[1]
        if tag == "cycle":
            rule = "cycle"
        witnesses[tag] = witness_for_state(sid, rule or None)
        witnesses[tag]["quote"] = QUOTES.get(rule, "")
        witnesses[tag]["affected_starts"] = len(fail_start_counts.get(tag, ()))

    # Longest line
    longest_line = ""
    longest_start_fen = ""
    if longest_sid is not None:
        # The longest line STARTS at longest_sid only if that state is a start
        # and we follow best_e. Starts' L already includes the full line.
        tokens = []
        cur = longest_sid
        guard = 0
        while best_e[cur] is not None and guard < 400:
            rule, uu, bu, nxt = best_e[cur]
            tokens.append(f"{uu}:{rule}")
            if nxt is None:
                break
            if bu:
                tokens.append(bu)
            cur = nxt
            guard += 1
        wk, wr, bk, mem = unpack(packed_of[longest_sid])
        longest_start_fen = fen_of(wk, wr, bk)
        longest_line = " ".join(tokens)

    # Threefold.
    print("threefold check", flush=True)
    threefold = False
    threefold_note = ""
    if cycle_seeds:
        threefold = True
        threefold_note = "A permitted continuation repeats a white-to-move state, so the same board occurs on every lap of that cycle."
        tw = witnesses.get("cycle")
        if tw:
            threefold_note += " Witness line: " + tw["start"] + " " + tw["line"]
    else:
        # DAG. Hot WTM placements: 3+ memories.
        groups = defaultdict(list)
        for sid, p in enumerate(packed_of):
            wk, wr, bk, mem = unpack(p)
            groups[(wk, wr, bk)].append(sid)
        hot = [(pl, ids) for pl, ids in groups.items() if len(ids) >= 3]
        print(f"hot wtm placements {len(hot)}", flush=True)
        # Topological order.
        indeg = [0] * n
        for u in range(n):
            for v in succ[u]:
                indeg[v] += 1
        dq = deque([i for i in range(n) if indeg[i] == 0])
        topo = []
        while dq:
            u = dq.popleft()
            topo.append(u)
            for v in succ[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    dq.append(v)
        if len(topo) != n:
            threefold = True
            threefold_note = "Topological order missed states; a cycle remains."
        else:
            # WTM chains
            bits = [0] * n
            index_pos = [-1] * n
            for pl, ids in hot:
                ids_sorted = sorted(ids, key=lambda s: topo.index(s) if False else s)
                # assign small indexes; clear bits lazily by stamp generation
            # Use generation stamps instead of clearing the whole array.
            # Re-clear is cheap enough at n~1e5 if hot is small.
            found_pl = None
            t_hot = time.time()
            for hi, (pl, ids) in enumerate(hot):
                if len(ids) > 12:
                    # still fits in an int if <= 60; cap safely
                    pass
                if len(ids) > 60:
                    threefold = True
                    found_pl = pl
                    threefold_note = "A board occurs with more than 60 remembered states; treated as a repetition candidate and checked separately."
                    break
                kindex = {sid: i for i, sid in enumerate(ids)}
                for i in range(n):
                    bits[i] = 0
                dp = [0] * len(ids)
                hit = False
                for u in topo:
                    if u in kindex:
                        i = kindex[u]
                        best = 1
                        b = bits[u]
                        while b:
                            lb = b & -b
                            j = lb.bit_length() - 1
                            b ^= lb
                            if dp[j] + 1 > best:
                                best = dp[j] + 1
                        dp[i] = best
                        if best >= 3:
                            hit = True
                            break
                        bits[u] |= 1 << i
                    mask = bits[u]
                    if mask:
                        for v in succ[u]:
                            bits[v] |= mask
                if hit:
                    threefold = True
                    found_pl = pl
                    wk, wr, bk = pl
                    threefold_note = (
                        "The same white-to-move placement occurs three times on one permitted path, "
                        f"with different remembered states. Board {fen_of(wk, wr, bk)}."
                    )
                    break
                if hi and hi % 500 == 0:
                    print(f"hot progress {hi}/{len(hot)} {time.time()-t_hot:.1f}s", flush=True)
            if not threefold:
                # BTM placements that occur on >= 3 edges.
                hot_b = [pl for pl, c in btm_count.items() if c >= 3]
                print(f"hot btm placements {len(hot_b)}", flush=True)
                # Map placement -> set of from-states is not enough; scan edges each time would be slow
                # if hot_b is large. Build inverted index only for hot.
                hot_set = set(hot_b)
                incoming_x = defaultdict(list)  # pl -> list of (from, to or -1)
                if hot_set:
                    for u in range(n):
                        wk, wr, bk, mem = unpack(packed_of[u])
                        for e in edges[u]:
                            if e[5] not in (0, 1, 2) or e[2] < 0:
                                continue
                            # reconstruct BTM placement: white move applied, black unmoved
                            src, dst = e[2], e[3]
                            if src == wk:
                                nwk, nwr = dst, wr
                            else:
                                nwk, nwr = wk, dst
                            pl = (nwk, nwr, bk)
                            if pl in hot_set:
                                incoming_x[pl].append((u, e[0]))
                arr = [0] * n
                for pl, evs in incoming_x.items():
                    if len(evs) < 3:
                        continue
                    producers = defaultdict(list)
                    for u, v in evs:
                        producers[u].append(v)
                    for i in range(n):
                        arr[i] = 0
                    hit = False
                    for u in topo:
                        base = arr[u]
                        extra = producers.get(u)
                        if extra:
                            val = base + 1
                            if val >= 3:
                                hit = True
                                break
                            for v in extra:
                                if v >= 0 and val > arr[v]:
                                    arr[v] = val
                        if base:
                            for v in succ[u]:
                                if base > arr[v]:
                                    arr[v] = base
                    if hit:
                        threefold = True
                        threefold_note = (
                            "The same black-to-move placement occurs three times on one permitted path. "
                            f"Board {fen_of(*pl, 'b')}."
                        )
                        break
            if not threefold:
                threefold_note = "No permitted path repeats a placement with the same side to move three times. Checked white-to-move states and black-to-move positions after each white move."

    n_success = len(success_L)
    if n_success:
        total = sum(success_L)
        mean = total / n_success
        max_l = max(success_L)
        mean_s = f"{mean:.9f}"
        max_s = str(max_l)
    else:
        mean_s = ""
        max_s = ""

    # Star-rule totals: recount properly from a full pass stored during expand.
    # We only kept witnesses, not counts. Re-scan states for exact counts.
    print("scanning star rules", flush=True)
    star_none_n = 0
    star_sev_n = 0
    star_none_rules = defaultdict(int)
    star_sev_rules = defaultdict(int)
    star_none_w = None
    star_sev_w = None
    gap_n_states = 0
    gap_rules = defaultdict(set)  # rule -> set of start ids? state count first
    cont_n = 0
    cont_w = None
    for sid in range(n):
        wk, wr, bk, mem = unpack(packed_of[sid])
        ev = evaluate(wk, wr, bk, mem)
        for rule, how in ev["stars"]:
            if how == "none":
                star_none_n += 1
                star_none_rules[rule] += 1
                if star_none_w is None:
                    star_none_w = witness_for_state(sid, rule)
            else:
                star_sev_n += 1
                star_sev_rules[rule] += 1
                if star_sev_w is None:
                    star_sev_w = witness_for_state(sid, rule)
        if any(tag == "gap" for tag, rule in ev["bads"]):
            gap_n_states += 1
        for e in edges[sid]:
            if e[5] == 2:
                cont_n += 1
                if cont_w is None:
                    cont_w = witness_for_state(sid, e[1])
                    cont_w["move"] = uci(e[2], e[3])

    # Affected starts for gap / one-move: already in fail_start_counts for failures.
    # One-move several is not always a failure. Count starts that can reach such a state.
    print("ancestor counts for indicators", flush=True)

    def start_reach_count(seed_sids):
        mark = ancestors(seed_sids)
        c = 0
        sids = []
        for s in starts:
            sid = id_of[s]
            if mark[sid]:
                c += 1
                if len(sids) < 3:
                    sids.append(sid)
        return c, sids

    # Rebuild star seeds by rule — a second scan is expensive but n is OK if evaluate is fast.
    # We already know n. Do one more combined scan storing seeds.
    none_seeds = defaultdict(list)
    sev_seeds = defaultdict(list)
    gap_seeds = defaultdict(list)
    cont_seeds = []
    for sid in range(n):
        for e in edges[sid]:
            if e[5] == 2 and len(cont_seeds) < n:
                cont_seeds.append(sid)
        # stars and gaps were not stored on edges except gap/illegal.
        # illegal edges correspond to star none. gap edges to gaps.
        for e in edges[sid]:
            if e[5] == 6:
                none_seeds[e[1]].append(sid)
            elif e[5] == 5:
                gap_seeds[e[1]].append(sid)
            elif e[5] == 7:
                none_seeds[e[1]].append(sid)
    # several is not on edges. One more scan only when we saw several during first limited capture.
    # Full recount of several seeds:
    if star_sev_n:
        for sid in range(n):
            wk, wr, bk, mem = unpack(packed_of[sid])
            ev = evaluate(wk, wr, bk, mem)
            for rule, how in ev["stars"]:
                if how == "several":
                    sev_seeds[rule].append(sid)

    cont_starts, _ = start_reach_count(list(dict.fromkeys(cont_seeds))) if cont_seeds else (0, [])

    summary = {
        "starts": len(starts),
        "success": n_success,
        "max": max_s,
        "mean": mean_s,
        "states": n,
        "boards": len(items),
        "fail_counts": {k: len(v) for k, v in fail_start_counts.items()},
        "longest_fen": longest_start_fen,
        "longest_line": longest_line,
        "longest_L": max_s,
        "threefold": threefold,
        "threefold_note": threefold_note,
        "witnesses": witnesses,
        "star_none_n": star_none_n,
        "star_sev_n": star_sev_n,
        "star_none_rules": dict(star_none_rules),
        "star_sev_rules": dict(star_sev_rules),
        "star_none_w": star_none_w,
        "star_sev_w": star_sev_w,
        "cont_n": cont_n,
        "cont_starts": cont_starts,
        "cont_w": cont_w,
        "gap_events": gap_events,
        "gap_rules_states": {k: len(set(v)) for k, v in gap_seeds.items()},
        "seconds": time.time() - t0,
        "cycle_nodes": len(cycle_seeds),
    }
    # Affected starts per gap rule
    gap_start_by_rule = {}
    for rule, seeds in gap_seeds.items():
        c, _ = start_reach_count(list(dict.fromkeys(seeds)))
        gap_start_by_rule[rule] = c
    summary["gap_start_by_rule"] = gap_start_by_rule
    none_start_by_rule = {}
    for rule, seeds in none_seeds.items():
        c, _ = start_reach_count(list(dict.fromkeys(seeds)))
        none_start_by_rule[rule] = c
    summary["none_start_by_rule"] = none_start_by_rule
    sev_start_by_rule = {}
    for rule, seeds in sev_seeds.items():
        c, _ = start_reach_count(list(dict.fromkeys(seeds)))
        sev_start_by_rule[rule] = c
    summary["sev_start_by_rule"] = sev_start_by_rule

    import json
    data_path = os.path.join(out_dir, "measurement-data.json")
    # witnesses contain only json-friendly stuff
    def conv(o):
        if isinstance(o, dict):
            return {str(k): conv(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [conv(v) for v in o]
        if isinstance(o, set):
            return [conv(v) for v in o]
        return o

    with open(data_path, "w", encoding="utf-8") as f:
        json.dump(conv(summary), f, indent=2)
    print(f"wrote {data_path} in {time.time()-t0:.1f}s", flush=True)
    print("SUCCESS", n_success, "MAX", max_s, "MEAN", mean_s, "THREE", threefold, flush=True)
    return summary


def self_test():
    def expect(fen, mem, ucis, label):
        wk, wr, bk = parse_fen(fen)
        ev = evaluate(wk, wr, bk, mem)
        got = sorted(uci(wk if m == "K" else wr, d) for d, m, rule, step, nxt, kind in ev["moves"])
        if got != sorted(ucis):
            raise SystemExit(f"{label}: got {got} rules {[mv[2] for mv in ev['moves']]} bads {ev['bads']} expected {sorted(ucis)}")

    expect("8/8/8/8/8/8/5R2/k1K5 w - - 0 1", BEGIN, ["f2f3"], "0.2")
    expect("8/8/1R6/8/8/K7/8/k7 w - - 0 1", BEGIN, ["b6c6"], "0.1")
    expect("8/8/k7/8/2K5/8/8/3R4 w - - 0 1", BEGIN, ["d1b1", "d1d5"], "1.1")
    expect("8/8/8/8/8/8/3k4/1K5R w - - 0 1", BEGIN, ["h1c1"], "1.1 guarded")
    expect("8/8/8/8/8/1R6/4k3/2K5 w - - 0 1", BEGIN, ["b3a3", "b3b1", "b3b8", "b3h3"], "1.2")
    expect("2k5/8/8/8/8/3K4/8/3R4 w - - 0 1", BEGIN, ["d1a1", "d1h1"], "1.3")
    expect("8/8/8/8/8/8/8/2k1K2R w - - 0 1", BEGIN, ["h1h8"], "1.4")

    expect("8/8/3k4/8/8/8/7R/K7 w - - 0 1", P2R, ["h2h5"], "2.R1")
    expect("8/8/8/8/2k5/8/1R6/K7 w - - 0 1", P2R, ["b2h2"], "2.R2")
    expect("8/8/8/8/8/2k5/1R6/K7 w - - 0 1", P2R, ["b2h2"], "2.R3")
    expect("8/3k4/R7/3K4/8/8/8/8 w - - 0 1", P2R, ["a6a7"], "2.R4")
    expect("3k4/R7/3K4/8/8/8/8/8 w - - 0 1", P2R, ["a7a8"], "2.R4 mate")
    expect("8/8/8/k7/7R/2K5/8/8 w - - 0 1", P2R, ["h4h5"], "2.R5")
    expect("8/2k5/R7/1K6/8/8/8/8 w - - 0 1", P2R, ["b5c5"], "2.R6 rank")
    expect("8/2k5/R7/8/8/3K4/8/8 w - - 0 1", P2R, ["d3d4"], "2.R6 file")
    expect("8/2k5/R7/8/8/5K2/8/8 w - - 0 1", P2R, ["f3e4"], "2.R6 diag")
    expect("8/5k2/7R/6K1/8/8/8/8 w - - 0 1", P2R, ["g5f5"], "2.R6 half")
    expect("8/8/8/8/8/4k3/1R6/3K4 w - - 0 1", P2R, ["b2a2"], "2.R7")
    expect("8/8/8/8/8/4k3/R7/3K4 w - - 0 1", P2R, ["a2b2"], "2.R7 inward")
    expect("8/8/8/8/8/4k3/7R/3K4 w - - 0 1", P2R, ["h2a2"], "2.R7 whole")

    expect("1R6/8/8/8/5k2/8/8/K7 w - - 0 1", P2F, ["b8e8"], "2.F1")
    expect("8/8/8/8/8/3k4/1R6/K7 w - - 0 1", P2F, ["b2b8"], "2.F2")
    expect("8/8/8/8/8/2k5/1R6/K7 w - - 0 1", P2F, ["b2b8"], "2.F3")
    expect("8/8/8/8/4K1k1/8/8/5R2 w - - 0 1", P2F, ["f1g1"], "2.F4")
    expect("8/8/8/8/5K1k/8/8/6R1 w - - 0 1", P2F, ["g1h1"], "2.F4 mate")
    expect("3R4/8/8/8/8/2K5/8/4k3 w - - 0 1", P2F, ["d8e8"], "2.F5")
    expect("8/8/8/8/8/6k1/4K3/5R2 w - - 0 1", P2F, ["e2e3"], "2.F6 file")
    expect("8/8/8/8/2K5/6k1/8/5R2 w - - 0 1", P2F, ["c4d4"], "2.F6 rank")
    expect("8/8/2K5/8/8/6k1/8/5R2 w - - 0 1", P2F, ["c6d5"], "2.F6 diag")
    expect("5R2/4K3/6k1/8/8/8/8/8 w - - 0 1", P2F, ["e7e6"], "2.F6 half")
    expect("1R6/8/8/2k5/K7/8/8/8 w - - 0 1", P2F, ["b8b1"], "2.F7 whole")
    expect("8/8/8/2k5/K7/8/1R6/8 w - - 0 1", P2F, ["b2b1"], "2.F7 side")
    expect("8/8/8/2k5/K7/8/8/1R6 w - - 0 1", P2F, ["b1b2"], "2.F7 inward")

    # Both cages at the start: rank 2.R2 and file 2.F6.
    expect("8/8/8/8/2k5/8/1R6/K7 w - - 0 1", BEGIN, ["b2h2", "a1a2"], "both directions")
    # Companion: Ke3 Rc5 Ka7, Rc6 or Rb5.
    expect("8/k7/8/2R5/8/4K3/8/8 w - - 0 1", BEGIN, ["c5c6", "c5b5"], "companion both")

    # Explanation preparation line.
    wk, wr, bk = parse_fen("8/8/8/2R5/2K5/8/1k6/8 w - - 0 1")
    ev = evaluate(wk, wr, bk, BEGIN)
    ucis = {uci(wr, d) for d, m, rule, step, nxt, kind in ev["moves"] if m == "R"}
    if "c5c8" not in ucis:
        raise SystemExit(f"prep Rc8 missing {ucis}")

    # Mate claim of phase 0 actually mates, checked with python-chess.
    import chess
    b = chess.Board("8/8/1R6/8/8/K7/8/k7 w - - 0 1")
    mem = BEGIN
    seq = ["b6c6", "a1b1", "c6c7", "b1a1", "c7c1"]
    for i, u in enumerate(seq):
        if i % 2 == 0:
            wk, wr, bk = parse_fen(b.fen())
            ev = evaluate(wk, wr, bk, mem)
            match = [mv for mv in ev["moves"] if uci(wr, mv[0]) == u]
            if not match:
                raise SystemExit(f"phase0 line rejected {u} at {b.fen()} mem {mem} moves {ev}")
            mem = match[0][4]
        mv = chess.Move.from_uci(u)
        if mv not in b.legal_moves:
            raise SystemExit(f"illegal chess {u} in {b.fen()}")
        b.push(mv)
    if not b.is_checkmate():
        raise SystemExit("phase 0 did not mate")

    # Sample python-chess agreement.
    import random
    rng = random.Random(1)
    starts = all_starts()
    for s in rng.sample(starts, 300):
        wk, wr, bk, mem = unpack(s)
        bb = chess.Board(fen_of(wk, wr, bk))
        ours = set(black_moves(wk, wr, bk))
        legal_b = set()
        # black moves from this WTM position are not the side to move.
        # Compare rook attacks and king adjacency via a null-side flip.
        bb.turn = chess.BLACK
        # The position with black to move may be illegal if white is in check, which he is not.
        for mv in bb.legal_moves:
            legal_b.add(mv.to_square)
        if ours != legal_b:
            raise SystemExit(f"black move mismatch {fen_of(wk, wr, bk)} ours {sorted(ours)} chess {sorted(legal_b)}")
    print("self_test ok", len(starts), "starts")


def replay_games(game_dir):
    import chess.pgn
    import re
    issues = []
    files = sorted(os.listdir(game_dir))
    for name in files:
        if not name.endswith(".pgn"):
            continue
        path = os.path.join(game_dir, name)
        with open(path, encoding="utf-8") as f:
            game = chess.pgn.read_game(f)
        if game is None:
            issues.append((name, "unreadable"))
            continue

        def rule_of(comment):
            if not comment:
                return None, None
            m = re.search(r"\[%rule\s+([^\]]+)\]", comment)
            raw = m.group(1).strip() if m else None
            if raw is None:
                m2 = re.match(r"\s*([0-9]+\.[A-Z0-9]+(?:\([0-9]+\))?)", comment)
                raw = m2.group(1) if m2 else None
            if raw is None:
                return None, None
            m3 = re.match(r"([^(]+)(?:\(([0-9]+)\))?$", raw)
            base = m3.group(1)
            step = int(m3.group(2)) if m3.group(2) else None
            return base, step

        def walk(node, mem):
            board = node.board()
            if not node.variations:
                if board.is_checkmate() and board.turn == chess.BLACK:
                    return
                if board.is_checkmate():
                    return
                # terminal node should be mate (black to move and mated means turn is black? )
                # After white mates, turn is black and is_checkmate.
                if not board.is_checkmate():
                    issues.append((name, f"ended without mate at {board.fen()} mem {MEM_NAME[mem]}"))
                return
            if board.turn == chess.WHITE:
                wk, wr, bk = None, None, None
                for sq, piece in board.piece_map().items():
                    if piece.piece_type == chess.KING and piece.color == chess.WHITE:
                        wk = sq
                    elif piece.piece_type == chess.ROOK:
                        wr = sq
                    elif piece.piece_type == chess.KING:
                        bk = sq
                ev = evaluate(wk, wr, bk, mem)
                for child in node.variations:
                    u = child.move.uci()
                    base, step = rule_of(child.comment)
                    cands = []
                    for mv in ev["moves"]:
                        dest, mover, rule, st, nxt, kind = mv
                        uu = uci(wk if mover == "K" else wr, dest)
                        if uu == u and (base is None or rule == base):
                            if step is None or st == step:
                                cands.append(mv)
                    if not cands:
                        got = [(uci(wk if mv[1] == "K" else wr, mv[0]), mv[2], mv[3]) for mv in ev["moves"]]
                        issues.append((name, f"move {u} rule {base} step {step} not permitted at {board.fen()} mem {MEM_NAME[mem]} permitted {got}"))
                        continue
                    # prefer exact step match already filtered
                    nxt = cands[0][4]
                    if base is None:
                        issues.append((name, f"no rule label on {u}"))
                    walk(child, nxt if nxt is not None else mem)
            else:
                for child in node.variations:
                    if child.move not in board.legal_moves:
                        issues.append((name, f"illegal black {child.move.uci()}"))
                        continue
                    walk(child, mem)

        walk(game, BEGIN)
        # result
        res = game.headers.get("Result", "")
        if res != "1-0":
            issues.append((name, f"result {res}"))
    return issues


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "test"
    here = os.path.dirname(os.path.abspath(__file__))
    if cmd == "test":
        self_test()
        issues = replay_games(os.path.join(here, "companion", "games"))
        print(f"pgn issues {len(issues)}")
        for it in issues[:80]:
            print(it)
    elif cmd == "measure":
        measure(here)
    elif cmd == "pgn":
        issues = replay_games(os.path.join(here, "companion", "games"))
        print(f"pgn issues {len(issues)}")
        for it in issues:
            print(it)
    else:
        raise SystemExit("use test, pgn, or measure")


if __name__ == "__main__":
    main()
