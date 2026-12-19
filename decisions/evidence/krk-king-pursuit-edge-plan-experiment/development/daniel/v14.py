"""EXPERIMENT v14 (edge committed, orientation recomputed) (not the adopted method): Daniel's edge plan as a committed phase E.

Picture of an edge frame p (a push in the checker's sense): Black's edge is across 7, our king's end
of that edge is ahead 0, the push corner is (7,7).
Phase one: 1.1, 1.2 as adopted; then "E cut" (enter phase E); then adopted 1.3-1.6.
Phase E (frame fixed): mate; 1.2 start the push (-> phase two); E corner; E flee; E step closer;
E walk; E wait.
"""
import os, sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES

NEAR = int(os.environ.get("NEAR", 2))
LOWCOL = int(os.environ.get("LOWCOL", 6))
ONLINE = int(os.environ.get("ONLINE", 6))
FLEX = os.environ.get("FLEX", "1") == "1"
ORDER = ["E corner", "E flee", "E step closer", "E walk", "E wait"]
CUTFIRST = os.environ.get("CUTFIRST", "1") == "1"
EGAP = int(os.environ.get("EGAP", 3))
GAP = int(os.environ.get("GAP", 3))

def fr(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

def clear(p, frm, to, king, black):
    (x0, y0), (x1, y1) = frm, to
    dx = (x1 > x0) - (x1 < x0); dy = (y1 > y0) - (y1 < y0)
    x, y = x0 + dx, y0 + dy
    occ = {view(king, p), view(black, p)}
    while (x, y) != (x1, y1):
        if (x, y) in occ:
            return False
        x += dx; y += dy
    return True

def blocks(K, ra):
    """Our king keeps Black's king from passing him inside the strip beyond the rook's line ra."""
    ka, kh = K
    if ka <= ra:
        return False
    return (kh == 0 and ka >= LOWCOL) or (ka - 1 <= ra + 1 and ka + 1 >= 7)

def cut_ok(K, R, B):
    """Rook square R is a valid cut: on a line between Black and the far side, not shielded by our king."""
    (ka, kh), (ra, rh), (ba, bh) = K, R, B
    if not (4 <= ra < ba):
        return False
    if ka == ra:
        return kh == 0 and rh > kh and ra >= ONLINE
    return ka > ra

def line_end(king, black, p, R, B, av):
    """The rook along its line to the end on our king's side (ahead 0), else to the other end."""
    occ = {view(king, p), view(black, p)}
    for step in (-1, 1):
        h, last = R[1] + step, None
        while 0 <= h <= 7 and (R[0], h) not in occ:
            last = h; h += step
        if last is not None:
            s = square_at(R[0], last, p)
            if av.get((king, s)) is not None:
                return [s]
    return []

def placed(K, R, B):
    return abs(R[1] - B[1]) >= GAP or cheb(K, R) == 1

def cut_moves(king, rook, black, p, av):
    K, B = view(king, p), view(black, p)
    out = []
    for (kk, r), rep in av.items():
        if kk == king and r != rook and rep is not None:
            R = view(r, p)
            if R[0] == B[0] - 1 and cut_ok(K, R, B) and placed(K, R, B):
                out.append((king, r))
    return out

def edge_of(p):
    right, up, kind = p
    return (kind, right) if kind == "file" else (kind, up)

def frames_of(edge, king, black):
    out = []
    for p in PUSHES:
        if edge_of(p) == edge and view(king, p)[1] <= view(black, p)[1]:
            out.append(p)
    return out

def enter(king, rook, black, av):
    best = None
    near = min(7 - view(black, p)[0] for p in PUSHES)
    for p in PUSHES:
        (ka, kh), (ba, bh) = view(king, p), view(black, p)
        if 7 - ba > NEAR or 7 - ba != near or not (kh < bh or (FLEX and kh == bh)):
            continue
        if not (blocks((ka, kh), ba - 1) or (ka == ba - 1 and kh == 0 and ba - 1 >= ONLINE)):
            continue
        proper = ka > ba - 1 and ka - 1 <= ba and ka + 1 >= 7
        if not proper and bh - kh < EGAP and not FLEX:
            continue
        got = cut_moves(king, rook, black, p, av)
        if got:
            d = 7 - ba
            if best is None or d < best[0]:
                best = (d, [])
            if d == best[0]:
                best[1].extend((a, b, ("E", edge_of(p))) for a, b in got)
    return best[1] if best else []

def phase_e(king, rook, black, p, av):
    ok = lambda kk, r: av.get((kk, r)) is not None
    st = ("E", edge_of(p))
    K, R, B = (ka, kh), (ra, rh), (ba, bh) = [view(s, p) for s in (king, rook, black)]
    # E corner
    if B == (7, 7):
        t = square_at(6, 5, p)
        if ok(t, rook):
            return "E corner", [(t, rook, st)]
    # E flee
    if cheb(R, B) == 1 and cheb(K, R) > 1:
        got = line_end(king, black, p, R, B, av)
        if got:
            return "E flee", [(king, got[0], st)]
    # E step closer
    if ra != ba - 1:
        got = cut_moves(king, rook, black, p, av)
        if got:
            return "E step closer", [(a, b, st) for a, b in got]
    # E walk
    if bh >= 2:
        T = (min(7, ra + 2), bh - 2)
        here = fr(K, T)
        walk = []
        for (kk, r), rep in av.items():
            if r == rook and kk != king and rep is not None:
                K2 = view(kk, p)
                if kh <= K2[1] < bh and blocks(K2, ra) and cut_ok(K2, R, B):
                    d = fr(K2, T)
                    if d < here:
                        walk.append((d, kk))
        if walk:
            m = min(walk)[0]
            return "E walk", [(kk, rook, st) for d, kk in walk if d == m]
    # E wait
    got = []
    if rh < kh:
        c = [square_at(ra, h, p) for h in (rh - 1, rh + 1) if 0 <= h < kh]
        got = [s for s in c if ok(king, s)]
        if not got and rh + 1 == kh and ok(king, square_at(ra, kh, p)):
            got = [square_at(ra, kh, p)]
    else:
        got = line_end(king, black, p, R, B, av)
    if not got:
        for h in (rh - 1, rh + 1):
            s = square_at(ra, h, p)
            if s is not None and ok(king, s):
                got = [s]; break
    if got:
        return "E wait", [(king, s, st) for s in got]
    return "E none", []

def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        av = moves(king, rook, black)
        mates = [(a, b, push) for (a, b), rep in av.items() if rep == []]
        if mates:
            return "E mate", mates
        lab, mv = k.rule_moves(king, rook, black, None)
        if lab in ("2 opposition", "2 already in opposition"):
            return "E->" + lab, mv
        per = [phase_e(king, rook, black, p, av) for p in frames_of(push[1], king, black)]
        for name in ORDER:
            got = set()
            for lab, mv in per:
                if lab == name:
                    got |= set(mv)
            if got:
                return name, sorted(got)
        return "E none", []
    if push is not None:
        return k.rule_moves(king, rook, black, push)
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab == "mate" or (not CUTFIRST and lab in ("2 opposition", "2 already in opposition")):
        return lab, mv
    got = enter(king, rook, black, moves(king, rook, black))
    if got:
        return "E cut", got
    return lab, mv
