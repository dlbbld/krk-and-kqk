"""EXPERIMENT v6 (not the adopted method): Daniel's edge plan inserted into phase one, stateless.

Picture of an edge frame: Black's edge is file h (across 7); our king not above Black (ahead).
A "holding" frame: Black's king at most two lines from the edge, the rook on a line between Black's
king and the far side, at most three lines from the edge (across 4..ba-1), our king beyond the rook's
line (strip) -- or at the bottom end of the rook's line with the rook above him.
If holding frames exist (A): E1 flee, E2 step closer, E3 walk, E5 wait.
Otherwise (B): nearest edge within two lines with our king in the strip-to-be: E2 cut, E4 prepare.
Then the adopted 1.3-1.6.
"""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES

import os
NEAR = int(os.environ.get('NEAR', 2))
GAP = 3
PREPARE = os.environ.get('PREPARE', '1') == '1'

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

def holds(K, R, B):
    (ka, kh), (ra, rh), (ba, bh) = K, R, B
    return 4 <= ra < ba and (ka > ra or (ka == ra and kh == 0 and rh > kh))

def holding(king, rook, black):
    out = []
    for p in PUSHES:
        K, R, B = view(king, p), view(rook, p), view(black, p)
        if 7 - B[0] <= NEAR and K[1] <= B[1] and holds(K, R, B):
            out.append(p)
    return out

def fresh(king, black):
    cand = []
    for p in PUSHES:
        (ka, kh), (ba, bh) = view(king, p), view(black, p)
        if 7 - ba <= NEAR and kh <= bh and (ka >= ba or (ka == ba - 1 and kh == 0)):
            cand.append((7 - ba, p))
    if not cand:
        return []
    near = min(c[0] for c in cand)
    return [p for d, p in cand if d == near]

def rules_A(king, rook, black, p, av):
    ok = lambda kk, r: av.get((kk, r)) is not None
    (ka, kh), (ra, rh), (ba, bh) = (view(s, p) for s in (king, rook, black))
    cut = ba - 1
    res = {}
    if max(abs(ra - ba), abs(rh - bh)) == 1 and cheb((ka, kh), (ra, rh)) > 1:
        far = 0 if bh >= 7 - bh else 7
        t = square_at(ra, far, p)
        if clear(p, (ra, rh), (ra, far), king, black) and ok(king, t):
            res["E1 flee"] = [(king, t)]
    if ra != cut:
        got = []
        for (kk, r) in av:
            if kk == king and r != rook and ok(kk, r):
                R = view(r, p)
                if R[0] == cut and (abs(R[1] - bh) >= GAP or cheb((ka, kh), R) == 1) and holds((ka, kh), R, (ba, bh)):
                    got.append((king, r))
        if got:
            res["E2 step closer"] = got
    if bh >= 2:
        T = (min(7, ra + 2), bh - 2)
        here = cheb((ka, kh), T)
        walk = []
        for (kk, r) in av:
            if r == rook and kk != king and ok(kk, r):
                K = view(kk, p)
                if kh <= K[1] <= bh and holds(K, (ra, rh), (ba, bh)):
                    d = cheb(K, T)
                    if d < here:
                        walk.append((d, kk))
        if walk:
            m = min(walk)[0]
            res["E3 walk"] = [(kk, rook) for d, kk in walk if d == m]
    if True:
        got = []
        if rh < kh:
            c = [square_at(ra, h, p) for h in (rh - 1, rh + 1) if 0 <= h < kh]
            got = [(king, s) for s in c if s is not None and ok(king, s)]
            if not got and rh + 1 == kh:
                s = square_at(ra, kh, p)
                if ok(king, s):
                    got = [(king, s)]
        else:
            far = 0 if bh >= 7 - bh else 7
            s = square_at(ra, far, p)
            if far != rh and clear(p, (ra, rh), (ra, far), king, black) and ok(king, s):
                got = [(king, s)]
        if got:
            res["E5 wait"] = got
    return res

def rules_B(king, rook, black, p, av):
    ok = lambda kk, r: av.get((kk, r)) is not None
    (ka, kh), (ra, rh), (ba, bh) = (view(s, p) for s in (king, rook, black))
    cut = ba - 1
    res = {}
    got = []
    for (kk, r) in av:
        if kk == king and r != rook and ok(kk, r):
            R = view(r, p)
            if R[0] == cut and (abs(R[1] - bh) >= GAP or cheb((ka, kh), R) == 1) and holds((ka, kh), R, (ba, bh)):
                got.append((king, r))
    if got:
        res["E2 cut"] = got
    got = []
    for (kk, r) in av:
        if kk == king and r != rook and ok(kk, r):
            a, h = view(r, p)
            t = square_at(cut, h, p)
            if a == ra and abs(h - bh) >= 2 and t not in (king, black) \
                    and clear(p, (a, h), (cut, h), king, black) and holds((ka, kh), (cut, h), (ba, bh)):
                got.append((king, r))
    if got and PREPARE:
        far = max(abs(view(r, p)[1] - bh) for _, r in got)
        res["E4 prepare"] = [(kk, r) for kk, r in got if abs(view(r, p)[1] - bh) == far]
    return res

ORDER = ["E1 flee", "E2 step closer", "E3 walk", "E5 wait", "E2 cut", "E4 prepare"]

def edge_rules(king, rook, black):
    av = moves(king, rook, black)
    fr = holding(king, rook, black)
    if fr:
        per = [rules_A(king, rook, black, p, av) for p in fr]
    else:
        per = [rules_B(king, rook, black, p, av) for p in fresh(king, black)]
    for name in ORDER:
        got = set()
        for r in per:
            got |= set(r.get(name, []))
        if got:
            return name, sorted(got)
    return None, []

def rule_moves(king, rook, black, push=None):
    if push is not None:
        return k.rule_moves(king, rook, black, push)
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab in ("mate", "2 opposition", "2 already in opposition"):
        return lab, mv
    name, got = edge_rules(king, rook, black)
    if got:
        return name, [(a, b, None) for a, b in got]
    return lab, mv
