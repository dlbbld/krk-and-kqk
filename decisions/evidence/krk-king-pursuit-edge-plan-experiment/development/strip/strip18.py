"""EXPERIMENT 'strip' v7 (not the adopted method): width-3 strips allowed."""
import sys, os
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES

WIDTH = int(os.environ.get("WIDTH", 3))
ROOK_LOW = bool(int(os.environ.get("ROOK_LOW", 0)))
E2EDGE = bool(int(os.environ.get("E2EDGE", 1)))
E2W1 = bool(int(os.environ.get("E2W1", 1)))
HAND = int(os.environ.get("HAND", 2))
MID = int(os.environ.get("MID", 1))
ROOKFAR = int(os.environ.get("ROOKFAR", 1))
BLOCK = bool(int(os.environ.get("BLOCK", 1)))

def V(p, *sqs):
    return [view(s, p) for s in sqs]

ENTRY_KING = int(os.environ.get("ENTRY_KING", 1))

def entry(king, rook, black):
    av = moves(king, rook, black)
    out, already = [], []
    for p in PUSHES:
        (ka, kh), (ra, rh), (ba, bh) = V(p, king, rook, black)
        if ba < 8 - WIDTH:
            continue
        c = ba - 1
        if not (ka > c and bh - kh >= 2):
            continue
        weak = ba == 5 and ka != 6
        bad = weak and (MID == 1 or (MID == 0 and bh - kh < 3) or (MID == 3 and bh - kh < 3 and ka != 5))
        if weak and ROOKFAR and not (abs(rh - bh) >= 3 or rh <= kh):
            bad = True
        if ra == c and ba == 5 and ka != 6 and ENTRY_KING:
            for h in (kh + 1, kh):
                t = square_at(6, h, p)
                if t is not None and t != king and av.get((t, rook)) is not None and h < bh:
                    out.append((t, rook, ("E",) + p)); break
            continue
        if bad:
            continue
        if ra == c:
            already.append(p); continue
        t = square_at(c, rh, p)
        if av.get((king, t)) is None:
            continue
        if ROOK_LOW and rh > kh:
            continue
        out.append((king, t, ("E",) + p))
    return out, already

def phaseE(king, rook, black, p):
    av = moves(king, rook, black)
    ok = lambda kk, r: av.get((kk, r)) is not None
    tag = ("E",) + p
    mates = [(kk, r, tag) for (kk, r), rep in av.items() if rep == []]
    if mates:
        return "E1 mate", mates
    (ka, kh), (ra, rh), (ba, bh) = V(p, king, rook, black)
    # E2 start the push (only on the edge, when E2EDGE)
    t = square_at(ba, bh - 2, p)
    if (not E2EDGE or (ba == 7 and (ra == 6 or not E2W1))) and t is not None and t != king and ok(t, rook) and ra < ba and rh < bh - 2:
        return "E2 start the push", [(t, rook, p)]
    if (not E2EDGE or (ba == 7 and (ra == 6 or not E2W1))) and (ka, kh) == (ba, bh - 2) and ra < ka and rh < kh:
        lab, mv = k.rule_moves(king, rook, black, p)
        return "E2 push begun: " + lab, mv
    if (ba, bh) == (7, 7):
        t = square_at(6, 5, p)
        if ok(t, rook):
            return "E2 corner, push begins", [(t, rook, p)]
    # block: three-wide strip, our king onto the middle line
    if BLOCK and ra == 4 and ka != 6:
        for s in (square_at(6, kh + 1, p), square_at(6, kh, p)):
            if s is not None and ok(s, rook):
                return "E2b block", [(s, rook, tag)]
    # E3 flee
    if ba == ra + 1 and abs(bh - rh) <= 2 and rh > kh and chess.square_distance(king, rook) > 1:
        for h in range(0, 8):
            s = square_at(ra, h, p)
            if s != rook and ok(king, s) and abs(h - bh) > 2:
                return "E3 rook away", [(king, s, tag)]
    # E4 closer
    c = min(ba, ka) - 1
    if c > ra:
        s = square_at(c, rh, p)
        if ok(king, s):
            return "E4 rook closer", [(king, s, tag)]
    # E5 walk along the walking line
    wc = min(ra + 2, 7)
    cand = [square_at(wc, kh + 1, p), square_at(wc, kh, p)]
    for s in cand:
        if s is not None and s != king and ok(s, rook):
            return "E5 walk", [(s, rook, tag)]
    # E6 rook below our king
    if rh >= kh and rh > 0:
        for h in range(0, max(kh, 1)):
            s = square_at(ra, h, p)
            if ok(king, s):
                return "E6 rook down", [(king, s, tag)]
    # E7 wait
    got = []
    for h in (rh - 1, rh + 1):
        if 0 <= h < kh:
            s = square_at(ra, h, p)
            if ok(king, s): got.append((king, s, tag))
    if got:
        return "E7 wait", got
    if rh == 0 and kh == 1:
        s = square_at(ra, 1, p)
        if ok(king, s):
            return "E7 wait level", [(king, s, tag)]
    if kh == 0:
        for h in range(7, rh, -1):
            s = square_at(ra, h, p)
            if ok(king, s):
                return "E7 rook to the far end", [(king, s, tag)]
    return "E none", []

def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        return phaseE(king, rook, black, push[1:])
    if push is not None:
        if HAND:
            (ka, kh), (ra, rh), (ba, bh) = V(push, king, rook, black)
            if HAND == 1 and ba == 6 and ra == 5 and ka >= 6 and bh - kh >= 2 or \
               HAND == 2 and ba >= 5 and ra == ba - 1 and ka > ra and bh - kh >= 2 and (ra >= 5 or ka == 6) or \
               HAND == 3 and ba >= 5 and ra < ba and ra >= 4 and ka > ra and bh - kh >= 2 and (ra >= 5 or ka == 6):
                lab, mv = phaseE(king, rook, black, push)
                return "2.0 to edge/" + lab, mv
            if HAND == 4 and ba >= 5 and ra < ba and ra >= 4 and ka > ra and bh - kh >= 2:
                if ra >= 5 or ka == 6:
                    lab, mv = phaseE(king, rook, black, push)
                    return "2.0 to edge/" + lab, mv
                av = moves(king, rook, black)
                for h in (kh + 1, kh):
                    t = square_at(6, h, push)
                    if t is not None and t != king and av.get((t, rook)) is not None and h < bh:
                        return "2.0 to edge by block", [(t, rook, ("E",) + push)]
        return k.rule_moves(king, rook, black, push)
    av = moves(king, rook, black)
    mates = [(a, b, None) for (a, b), r in av.items() if r == []]
    if mates:
        return "1.1 mate", mates
    out, already = entry(king, rook, black)
    labs = []
    for p in already:
        lab, mv = phaseE(king, rook, black, p)
        labs.append("begun/" + lab); out += mv
    if out:
        return "1.E " + " | ".join(sorted(set(labs))), out
    lab, mv = k.rule_moves(king, rook, black, None)
    return "adopted " + lab, mv
