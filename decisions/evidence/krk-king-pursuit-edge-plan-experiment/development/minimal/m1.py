"""EXPERIMENT (label: minimal) -- not the adopted method.
Adopted King-Pursuit rules plus an edge rule in phase one (after 1.2, before 1.3)."""
import os, sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES, steps

NEAR = int(os.environ.get("NEAR", "1"))
# edge frames: picture file h (across 7) is the edge; our king not above Black
EDGE_PUSHES = [(1, 1, "file"), (1, -1, "file"), (-1, 1, "file"), (-1, -1, "file"),
               (1, 1, "rank"), (1, -1, "rank"), (-1, 1, "rank"), (-1, -1, "rank")]

def frames(king, black):
    out = []
    for p in PUSHES:
        bx, by = view(black, p); kx, ky = view(king, p)
        if 7 - bx <= NEAR and ky < by:
            out.append(p)
    return out

def edge_rule(king, rook, black, av):
    ok = lambda a, b: av.get((a, b)) is not None
    res = {}
    for p in frames(king, black):
        (kx, ky), (rx, ry), (bx, by) = (view(s, p) for s in (king, rook, black))
        if rx != bx - 1:
            mv = [(king, r) for (kk, r) in av if kk == king and r != rook and ok(kk, r) and view(r, p)[0] == bx - 1]
            if mv: res.setdefault("E.a cut", []).extend(mv); continue
            continue
        goal = square_at(bx, by - 2, p)
        if goal is not None:
            here = steps(king, goal)
            mv = [(kk, rook) for (kk, r) in av if r == rook and kk != king and ok(kk, r) and steps(kk, goal) < here]
            if mv: res.setdefault("E.b walk", []).extend(mv); continue
        mv = [(king, r) for (kk, r) in av if kk == king and r != rook and ok(kk, r)
              and view(r, p)[0] == bx - 1 and view(r, p)[1] < ky]
        if mv: res.setdefault("E.c rook behind", []).extend(mv); continue
    return res

def rule_moves(king, rook, black, push=None):
    if push is not None:
        return k.rule_moves(king, rook, black, push)
    av = moves(king, rook, black)
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab in ("mate", "2 opposition", "2 already in opposition"):
        return lab, mv
    res = edge_rule(king, rook, black, av)
    for key in ("E.a cut", "E.b walk", "E.c rook behind"):
        if key in res:
            return key, [(a, b, None) for a, b in sorted(set(res[key]))]
    return lab, mv
