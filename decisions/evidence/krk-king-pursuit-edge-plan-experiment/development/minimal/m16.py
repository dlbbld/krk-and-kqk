"""EXPERIMENT (label: minimal) -- not the adopted method.
Adopted King-Pursuit rules plus Daniel's edge plan: rule 1.E (after 1.1, before 1.2) enters an
edge phase with a fixed picture (Black's edge = file h, our king below Black's king)."""
import os, sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES, steps, forward

NEAR = int(os.environ.get("NEAR", "2"))
OPT = set(os.environ.get("OPT", "").split(","))

def edge_frames(king, black):
    out = []
    for p in PUSHES:
        bx, by = view(black, p); kx, ky = view(king, p)
        if 7 - bx <= NEAR and ky < by:
            out.append(p)
    return out

def opp_behind(kx, ky, rx, ry, bx, by):
    return kx == bx and by - ky == 2 and rx < kx and ry < ky

def entry(king, rook, black, av):
    ok = lambda a, b: av.get((a, b)) is not None
    out, lab = [], None
    for p in edge_frames(king, black):
        (kx, ky), (rx, ry), (bx, by) = (view(s, p) for s in (king, rook, black))
        if kx <= bx - 1:
            continue
        if "mid3entry" in OPT and bx == 5 and kx != 6 and by - ky < int(os.environ.get("GAP", "99")):
            V = os.environ.get("V", "1")
            if not ((V == "2" and kx == 5) or (V == "3" and kx == 5 and by - ky >= 3)):
                continue
        if rx == bx - 1:
            if "already" in OPT:
                l, mv = edge_phase(king, rook, black, ("E", p)); out += mv
            continue
        t = square_at(bx - 1, ry, p)
        if t is not None and ok(king, t):
            out.append((king, t, ("E", p)))
    return out

def edge_phase(king, rook, black, state):
    p = state[1]
    av = moves(king, rook, black)
    ok = lambda a, b: av.get((a, b)) is not None
    mates = [(a, b, state) for (a, b), r in av.items() if r == []]
    if mates: return "E1 mate", mates
    (kx, ky), (rx, ry), (bx, by) = (view(s, p) for s in (king, rook, black))
    if opp_behind(kx, ky, rx, ry, bx, by):
        return k.rule_moves(king, rook, black, p)
    t = square_at(bx, by - 2, p)
    pushmv = []
    if t is not None and ok(t, rook) and forward(king, t, p) and opp_behind(bx, by - 2, rx, ry, bx, by):
        pushmv = [(t, rook, p)]
        if "merge" not in OPT:
            return "E2 push", pushmv
    if rx != bx - 1 and (kx > bx - 1 or ("nodan" not in OPT and kx == bx - 1 and ry > ky and bx == 7)):
        t = square_at(bx - 1, ry, p)
        if t is not None and ok(king, t):
            return "E3 rook beside", [(king, t, state)]
    w = []
    for (kk, r) in av:
        if r != rook or kk == king or not ok(kk, r): continue
        x, y = view(kk, p)
        if x <= rx: continue
        if "mid3" in OPT and rx == 4:
            if x != 6: continue
            if y == ky + 1 or (y == ky and kx != 6): w.append((kk, rook, state))
        elif y == ky + 1 or ("right" in OPT and forward(king, kk, p)):
            w.append((kk, rook, state))
    if "merge" in OPT and pushmv:
        w = [m for m in w if m[0] != pushmv[0][0]] + pushmv
        return "E2/E4 push or walk", w
    if w: return "E4 walk", w
    if not ry < ky and "nobehind" not in OPT:
        w = [(king, r, state) for (kk, r) in av if kk == king and r != rook and ok(kk, r)
             and view(r, p)[0] == rx and view(r, p)[1] < ky]
        if w: return "E5 rook behind", w
    w = [square_at(rx, h, p) for h in (ry - 1, ry + 1) if 0 <= h < ky]
    w = [(king, s, state) for s in w if ok(king, s)]
    if not w and ry + 1 == ky and ok(king, square_at(rx, ry + 1, p)):
        w = [(king, square_at(rx, ry + 1, p), state)]
    if w and "nowait" not in OPT: return "E6 wait", w
    w = [(king, r) for (kk, r) in av if kk == king and r != rook and ok(kk, r) and view(r, p)[0] == rx]
    if w and "nofar" not in OPT:
        far = max(steps(r, black) for _, r in w)
        return "E7 rook far", [(a, b, state) for a, b in w if steps(b, black) == far]
    return "E none", []

def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        return edge_phase(king, rook, black, push)
    if push is not None:
        return k.rule_moves(king, rook, black, push)
    av = moves(king, rook, black)
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab == "mate":
        return lab, mv
    e = entry(king, rook, black, av)
    if e:
        return "1.E edge", e
    return lab, mv
