"""EXPERIMENT (label: minimal) -- NOT the adopted method.

The adopted King-Pursuit rules unchanged, plus Daniel's edge plan as one new phase-one rule 1.E
(checked after 1.1, before 1.2) that starts an edge phase. Phase two is unchanged.

Edge picture: the board turned/mirrored like the push picture so that the chosen edge is file h
and our king stands lower than Black's king.

1.E Cut towards the edge. In an edge picture where Black's king is on file f, g or h, our king is
    lower than Black's king and to the right of the file directly left of Black's king (if Black's
    king is on file f and our king on file h, at least four ranks lower):
    - if the rook already stands on the file directly left of Black's king, the edge phase begins
      in this picture; choose this move there;
    - otherwise, if the rook can move along its rank to that file, do so; the edge phase begins.
Edge phase (picture fixed), first rule that supplies a move:
 E1 Mate.
 E2 Start the push. If the kings stand in opposition (ours below) with the rook behind our king,
    phase two begins in this picture; choose this move there. * If our king can move into that
    opposition without moving back, with the rook behind him, do so; phase two begins.
 E3 Rook beside Black. If the rook is not on the file directly left of Black's king, move it along
    its rank to that file, if our king stands right of that file, or, with Black's king on file h,
    on that file below the rook.
 E4 Walk. Move our king without moving back to a square right of the rook's file. If the rook is
    on file e: only onto file g (up or diagonally up, or one square sideways from f or h).
 E5 Rook away. Move the rook along its file to a square as far from Black's king as possible.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "checks"))
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES, steps, forward


def edge_pictures(king, black):
    for p in PUSHES:
        (bx, by), (kx, ky) = view(black, p), view(king, p)
        if bx >= 5 and ky < by and kx > bx - 1 and not (bx == 5 and kx == 7 and by - ky < 4):
            yield p


def opp_behind(kx, ky, rx, ry, bx, by):
    return kx == bx and by - ky == 2 and rx < kx and ry < ky


def entry(king, rook, black, av):
    out = []
    for p in edge_pictures(king, black):
        (rx, ry), (bx, by) = view(rook, p), view(black, p)
        if rx == bx - 1:
            out += edge_phase(king, rook, black, ("E", p))[1]
            continue
        t = square_at(bx - 1, ry, p)
        if av.get((king, t)) is not None:
            out.append((king, t, ("E", p)))
    return out


def edge_phase(king, rook, black, state):
    p = state[1]
    av = moves(king, rook, black)
    ok = lambda a, b: av.get((a, b)) is not None
    mates = [(a, b, state) for (a, b), r in av.items() if r == []]
    if mates:
        return "E1 mate", mates
    (kx, ky), (rx, ry), (bx, by) = (view(s, p) for s in (king, rook, black))
    if opp_behind(kx, ky, rx, ry, bx, by):
        lab, mv = k.rule_moves(king, rook, black, p)
        return "E2 push begun, then " + lab, mv
    t = square_at(bx, by - 2, p)
    if t is not None and ok(t, rook) and forward(king, t, p) and opp_behind(bx, by - 2, rx, ry, bx, by):
        return "E2 start the push", [(t, rook, p)]
    if rx != bx - 1 and (kx > bx - 1 or (kx == bx - 1 and ry > ky and bx == 7)):
        t = square_at(bx - 1, ry, p)
        if t is not None and ok(king, t):
            return "E3 rook beside Black", [(king, t, state)]
    walk = []
    for (kk, r) in av:
        if r != rook or kk == king or not ok(kk, r):
            continue
        x, y = view(kk, p)
        if x <= rx:
            continue
        if rx == 4:
            if x == 6 and (y == ky + 1 or (y == ky and kx != 6)):
                walk.append((kk, rook, state))
        elif forward(king, kk, p):
            walk.append((kk, rook, state))
    if walk:
        return "E4 walk", walk
    away = [r for (kk, r) in av if kk == king and r != rook and ok(kk, r) and view(r, p)[0] == rx]
    if away:
        far = max(steps(r, black) for r in away)
        return "E5 rook away", [(king, r, state) for r in away if steps(r, black) == far]
    return "E none", []


def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        return edge_phase(king, rook, black, push)
    if push is not None:
        return k.rule_moves(king, rook, black, push)
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab == "mate":
        return "1.1 mate", mv
    e = entry(king, rook, black, moves(king, rook, black))
    if e:
        return "1.E cut towards the edge", e
    return lab, mv
