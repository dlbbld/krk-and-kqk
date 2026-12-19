"""EXPERIMENT v2 (not the adopted method): Daniel's edge plan inserted into phase one, stateless.

Phase one: 1.1 mate, 1.2 start the push (adopted), then the edge rules E, then adopted 1.3-1.6.
Edge frames: Black's king at most two lines from its nearest edge, our king at least as near to that
edge as Black's king and not beyond him along the edge. Picture: that edge is file h (across 7),
our king below (ahead <= Black's).
 E1 flee: rook on the cut line and attacked: along the line to the end farther from Black.
 E2 cut: rook to the line next to Black's king, away from the edge (across ba-1).
 E3 walk: rook on the cut line; our king (staying in the strip) nearer to T = (min(7, ba+1), bh-2).
 E4 prepare: rook along its line parallel to the edge, two or more lines from Black, able to go straight
    to the cut line next.
 E5 wait: rook one square along the cut line, below our king; if not below him, to the end on our side.
"""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES

NEAR = 2

def frames(king, black):
    """Edges within NEAR of Black's king with our king on Black's side (on the cut line or nearer
    the edge) and not beyond Black along the edge; the nearest such edges."""
    cand = []
    for p in PUSHES:
        (ka, kh), (ba, bh) = view(king, p), view(black, p)
        if 7 - ba <= NEAR and ka >= ba - 1 and kh <= bh:
            cand.append((7 - ba, p))
    if not cand:
        return []
    near = min(c[0] for c in cand)
    return [p for d, p in cand if d == near]

def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

def clear(p, frm, to, king, black):
    """Straight path from frm to to (picture coords), exclusive, free of both kings."""
    (x0, y0), (x1, y1) = frm, to
    dx = (x1 > x0) - (x1 < x0); dy = (y1 > y0) - (y1 < y0)
    x, y = x0 + dx, y0 + dy
    occ = {view(king, p), view(black, p)}
    while (x, y) != (x1, y1):
        if (x, y) in occ:
            return False
        x += dx; y += dy
    return True

def e_rules(king, rook, black, p, av):
    ok = lambda kk, r: av.get((kk, r)) is not None
    (ka, kh), (ra, rh), (ba, bh) = (view(s, p) for s in (king, rook, black))
    cut = ba - 1
    res = {}
    # E1 flee
    if ra == cut and max(abs(ra - ba), abs(rh - bh)) == 1 and cheb((ka, kh), (ra, rh)) > 1:
        far = 0 if abs(0 - bh) >= abs(7 - bh) else 7
        t = square_at(ra, far, p)
        if ok(king, t):
            res["E1 flee"] = [(king, t)]
    # E2 cut
    if ra != cut:
        got = [(king, r) for (kk, r) in av if kk == king and r != rook and ok(kk, r) and view(r, p)[0] == cut]
        if got:
            res["E2 cut"] = got
    # E3 walk
    if ra == cut and bh >= 2:
        T = (min(7, ba + 1), bh - 2)
        here = cheb((ka, kh), T)
        walk = []
        for (kk, r) in av:
            if r == rook and kk != king and ok(kk, r):
                a, h = view(kk, p)
                if a > cut and h <= bh:
                    d = cheb((a, h), T)
                    if d < here:
                        walk.append((d, kk))
        if walk:
            m = min(walk)[0]
            res["E3 walk"] = [(kk, rook) for d, kk in walk if d == m]
    # E4 prepare
    if ra != cut:
        got = []
        for (kk, r) in av:
            if kk == king and r != rook and ok(kk, r):
                a, h = view(r, p)
                if a == ra and abs(h - bh) >= 2 and clear(p, (a, h), (cut, h), king, black) \
                        and square_at(cut, h, p) not in (king, black):
                    got.append((king, r))
        if got:
            far = max(abs(view(r, p)[1] - bh) for _, r in got)
            res["E4 prepare"] = [(kk, r) for kk, r in got if abs(view(r, p)[1] - bh) == far]
    # E5 wait
    if ra == cut:
        if rh < kh:
            c = [square_at(ra, h, p) for h in (rh - 1, rh + 1) if 0 <= h < kh]
        else:
            c = [square_at(ra, 0, p)] if clear(p, (ra, rh), (ra, 0), king, black) else []
        got = [(king, s) for s in c if s is not None and ok(king, s)]
        if not got and rh + 1 == kh:
            s = square_at(ra, kh, p)
            if ok(king, s):
                got = [(king, s)]
        if got:
            res["E5 wait"] = got
    return res

ORDER = ["E1 flee", "E2 cut", "E3 walk", "E4 prepare", "E5 wait"]

def rule_moves(king, rook, black, push=None):
    if push is not None:
        return k.rule_moves(king, rook, black, push)
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab in ("mate", "2 opposition", "2 already in opposition"):
        return lab, mv
    fr = frames(king, black)
    if fr:
        av = moves(king, rook, black)
        per = [e_rules(king, rook, black, p, av) for p in fr]
        for name in ORDER:
            got = set()
            for r in per:
                got |= set(r.get(name, []))
            if got:
                return name, [(a, b, None) for a, b in sorted(got)]
    return lab, mv
