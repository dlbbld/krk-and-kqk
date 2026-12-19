"""EXPERIMENT (label: minimal) -- not the adopted method.
Adopted King-Pursuit rules plus an edge rule 1.E (checked after 1.1, before 1.2) that starts an
edge phase with a fixed picture: Black's edge is file h, our king below Black's king."""
import os, sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES, steps, forward

NEAR = int(os.environ.get("NEAR", "2"))
OPT = set(os.environ.get("OPT", "").split(","))

def in_strip(kx, rx):
    """our king blocks the strip right of the rook's file"""
    w = 7 - rx
    if kx <= rx: return False
    if w == 3 and "mid3" in OPT: return kx == 6
    return True

def edge_frames(king, black):
    out = []
    for p in PUSHES:
        bx, by = view(black, p); kx, ky = view(king, p)
        if 7 - bx <= NEAR and ky < by:
            out.append(p)
    return out

def in_opp_behind(king, rook, black, p):
    (kx, ky), (rx, ry), (bx, by) = (view(s, p) for s in (king, rook, black))
    return kx == bx and by - ky == 2 and rx < kx and ry < ky

def entry(king, rook, black, av):
    ok = lambda a, b: av.get((a, b)) is not None
    out = []
    for p in edge_frames(king, black):
        (kx, ky), (rx, ry), (bx, by) = (view(s, p) for s in (king, rook, black))
        if not in_strip(kx, bx - 1):
            continue
        t = square_at(bx - 1, ry, p)
        if t is not None and t != rook and ok(king, t):
            out.append((king, t, ("E", p)))
    return out

def edge_phase(king, rook, black, state):
    p = state[1]
    av = moves(king, rook, black)
    ok = lambda a, b: av.get((a, b)) is not None
    mates = [(a, b, state) for (a, b), r in av.items() if r == []]
    if mates: return "E mate", mates
    if in_opp_behind(king, rook, black, p):
        return k.rule_moves(king, rook, black, p)
    (kx, ky), (rx, ry), (bx, by) = (view(s, p) for s in (king, rook, black))
    if (bx, by) == (7, 7):
        t = square_at(6, 5, p)
        if ok(t, rook): return "E corner", [(t, rook, state)]
    if rx != bx - 1 and (kx > bx - 1 or (kx == bx - 1 and ry > ky and bx == 7)):
        t = square_at(bx - 1, ry, p)
        if t is not None and ok(king, t):
            return "E rook beside", [(king, t, state)]
    t = square_at(bx, by - 2, p)
    if t is not None and ok(t, rook) and forward(king, t, p) and ("oppstrip" not in OPT or in_strip(view(t, p)[0], rx)):
        nxt = p if in_opp_behind(t, rook, black, p) else state
        return "E opposition", [(t, rook, nxt)]
    goal = square_at(bx, by - 2, p)
    if goal is not None:
        here = steps(king, goal)
        w = [(kk, rook, state) for (kk, r) in av if r == rook and kk != king and ok(kk, r)
             and (forward(king, kk, p) or ("side" in OPT and view(kk, p)[1] == ky))
             and steps(kk, goal) < here
             and ("keep" not in OPT or in_strip(view(kk, p)[0], rx) or not in_strip(kx, rx))]
        if w: return "E walk", w
    if not ry < ky:
        w = [(king, r, state) for (kk, r) in av if kk == king and r != rook and ok(kk, r)
             and view(r, p)[0] == rx and view(r, p)[1] < ky]
        if w: return "E rook behind", w
    w = [square_at(rx, h, p) for h in (ry - 1, ry + 1) if 0 <= h < ky]
    w = [(king, s, state) for s in w if ok(king, s)]
    if not w and ry + 1 == ky and ok(king, square_at(rx, ry + 1, p)):
        w = [(king, square_at(rx, ry + 1, p), state)]
    if w: return "E wait", w
    w = [(king, r) for (kk, r) in av if kk == king and r != rook and ok(kk, r) and view(r, p)[0] == rx]
    if w:
        far = max(steps(r, black) for _, r in w)
        return "E rook far", [(a, b, state) for a, b in w if steps(b, black) == far]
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
