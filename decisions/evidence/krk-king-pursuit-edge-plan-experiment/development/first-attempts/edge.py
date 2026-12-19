"""EXPERIMENT (not the adopted method): Daniel's edge plan, version 1.

The push frame is chosen at White's first move and kept until mate:
- the rook's edge (picture: file h) is the edge nearest Black's king;
- the push corner is the end of that edge away from our king (picture: Black above our king).
Rules in the picture (file push, corner h8), first that supplies a move:
 E1 mate; E2 corner (Black on h8: our king to g6); E3 opposition below Black, not moving back;
 E4 rook along its rank to the file directly left of Black's king;
 E5 if the rook is not left of Black's king: rook along its file to the top rank (rank 8);
 E6 walk: our king, not moving back, to a square nearer the opposition square;
 E7 wait: rook one square along its file below our king's rank; if it is not below our king,
    rook along its file to the lowest permitted square below him; on the edge with no
    such square, one square up level with our king.
"""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, forward, moves, PUSHES, file_of, rank_of

def edge_distance(sq):
    return {"a": file_of(sq), "h": 7 - file_of(sq), "1": rank_of(sq), "8": 7 - rank_of(sq)}

def frames(king, black):
    d = edge_distance(black); near = min(d.values())
    out = []
    for p in PUSHES:
        right, up, kind = p
        edge = ("h" if right == 1 else "a") if kind == "file" else ("8" if up == 1 else "1")
        if d[edge] == near:
            out.append(p)
    strict = [p for p in out if view(black, p)[1] > view(king, p)[1]]
    return strict or [p for p in out if view(black, p)[1] == view(king, p)[1]]

def dist(a, b):
    return abs(file_of(a) - file_of(b)) + abs(rank_of(a) - rank_of(b))

def framed(king, rook, black, p):
    available = moves(king, rook, black)
    ok = lambda kk, r: available.get((kk, r)) is not None
    mates = [(kk, r, p) for (kk, r), rep in available.items() if rep == []]
    if mates:
        return "E1 mate", mates
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = (view(s, p) for s in (king, rook, black))
    if (b_a, b_h) == (7, 7):
        t = square_at(6, 5, p)
        if ok(t, rook):
            return "E2 corner", [(t, rook, p)]
    t = square_at(b_a, b_h - 2, p)
    if t is not None and ok(t, rook) and forward(king, t, p):
        return "E3 opposition", [(t, rook, p)]
    if r_a != b_a - 1:
        t = square_at(b_a - 1, r_h, p)
        if t is not None and ok(king, t):
            return "E4 rook beside", [(king, t, p)]
    if r_a >= b_a:
        t = square_at(r_a, 7, p)
        if t != rook and ok(king, t):
            return "E5 rook to the top", [(king, t, p)]
    goal = square_at(b_a, b_h - 2, p)
    if goal is not None:
        here = dist(king, goal)
        walk = [(dist(kk, goal), kk) for (kk, r) in available if r == rook and kk != king
                and ok(kk, r) and forward(king, kk, p)]
        walk = [w for w in walk if w[0] < here]
        if walk:
            m = min(walk)[0]
            return "E6 walk", [(kk, rook, p) for d, kk in walk if d == m]
    if r_h < k_h:
        cand = [square_at(r_a, h, p) for h in (r_h - 1, r_h + 1) if 0 <= h < k_h]
        got = [(king, s, p) for s in cand if ok(king, s)]
        if got:
            return "E7 wait", got
    else:
        for h in range(0, k_h):
            s = square_at(r_a, h, p)
            if ok(king, s):
                return "E7 rook down", [(king, s, p)]
    s = square_at(r_a, r_h + 1, p) if r_h + 1 == k_h else None
    if s is not None and ok(king, s):
        return "E7 wait level", [(king, s, p)]
    return "none", []

def rule_moves(king, rook, black, push=None):
    if push is not None:
        return framed(king, rook, black, push)
    labels, out = [], []
    for p in frames(king, black):
        lab, mv = framed(king, rook, black, p)
        labels.append(lab); out += mv
    return " | ".join(sorted(set(labels))), out
