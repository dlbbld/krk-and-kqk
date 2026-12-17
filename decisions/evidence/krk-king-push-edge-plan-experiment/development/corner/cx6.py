"""EXPERIMENT corner 'cx' (not the adopted method): set-up aims the push at Black's nearest edge.

Phase one (no memory):
  1.1 mate
  1.2 adopted start of the push, but only for a push whose rook drives Black towards
      an edge nearest to him (push corner on that edge)
  1.3 cut: rook along its line to the line next to Black's king, on the side away from an
      edge nearest to him (cut holds) -> cut phase with that edge (the cut edge)
      if the rook already stands there: enter the cut phase now and choose the move there
  1.4 rook far: rook to a square as far from Black's king as possible (files plus ranks)
Cut phase (memory: the cut edge). Picture: the cut edge is file h; our king's end at the bottom.
  C2 start the push (opposition below/above Black on his file, rook behind) -> phase two
  C3 rook closer: rook along its row to the file directly left of Black (cut holds)
  C4 walk / rook placement / wait (see code)
"""
from base import *
import os
OPT = dict(walkd=os.environ.get("WALKD", "king"))

EDGES = [("file", 1), ("file", -1), ("rank", 1), ("rank", -1)]

def frames(E):
    kind, s = E
    return [p for p in PUSHES if p[2] == kind and (p[0] if kind == "file" else p[1]) == s]

def edge_d(sq, E):
    p = frames(E)[0]
    return 7 - view(sq, p)[0]

def nearest_edges(sq):
    d = edist(sq)
    return [E for E in EDGES if edge_d(sq, E) == d]

def kd(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

def cut_holds(K, R, B):
    """the rook's line stays closed: if our king stands on it, the rook is on Black's side of him"""
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    if r_a >= b_a: return False
    if k_a == r_a and not (k_h < r_h and k_h < b_h or k_h > r_h and k_h > b_h): return False
    return True

def cut_rules(king, rook, black, E, available):
    ok = lambda kk, r: available.get((kk, r)) is not None
    tag = ("C", E)
    fr = frames(E)
    # C2 start the push: opposition on Black's file with the rook behind (any orientation)
    found = []
    for p in fr:
        K, R, B = (view(s, p) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        t = square_at(b_a, b_h - 2, p)
        if t is not None and ok(t, rook) and forward(king, t, p) and r_a < b_a and r_h < b_h - 2:
            found.append((t, rook, p))
    if found:
        return "C2 start the push", found
    for p in fr:
        K, R, B = (view(s, p) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if k_a == b_a and b_h - k_h == 2 and r_a < k_a and r_h < k_h:
            found += phase_two(king, rook, black, p, available)[1]
    if found:
        return "C2 push has begun", found
    p = fr[0]
    K, R, B = (view(s, p) for s in (king, rook, black))
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    # C3 rook closer
    if r_a < b_a - 1:
        t = square_at(b_a - 1, r_h, p)
        if ok(king, t) and cut_holds(K, (b_a - 1, r_h), B):
            return "C3 rook closer", [(king, t, tag)]
    # orientation: our king's end at the bottom
    ors = [q for q in fr if view(king, q)[1] <= view(black, q)[1]]
    # C3b corner: Black in a corner of the cut edge: our king to the knight square on the rook's line -> phase two
    for q in fr:
        if view(black, q) == (7, 7):
            t = square_at(6, 5, q)
            if ok(t, rook) and view(rook, q)[1] < 5:
                return "C3b corner", [(t, rook, q)]
    # C5 walk: our king nearer the opposition square, cut holds
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        T = (b_a, b_h - 2)
        if b_a == 7 and k_a < r_a and os.environ.get("SIDE", "1") == "1":
            T = (5, b_h - 1)
        if T[1] < 0: continue
        meas = lambda V: (V[0] <= r_a, abs(V[0] - T[0]) + abs(V[1] - T[1]))
        here = meas(K)
        for (kk, r) in available:
            if r != rook or kk == king or not ok(kk, r): continue
            V = view(kk, q)
            if not cut_holds(V, R, B): continue
            if os.environ.get("BACK", "0") == "0" and not forward(king, kk, q): continue
            if meas(V) < here: out.append((meas(V), kk))
    if out:
        m = min(out)[0]
        return "C5 walk", sorted({(kk, rook, tag) for d, kk in out if d == m})
    # C6 rook placement: behind our king when he is in the strip, in front of him when he is outside
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if k_a > r_a and r_h >= k_h:
            hs = range(0, k_h)
        elif k_a <= r_a and r_h <= k_h and not (b_a == 7 and k_a < r_a):
            hs = range(7, k_h, -1)
        else:
            continue
        for h in hs:
            s_ = square_at(r_a, h, q)
            if ok(king, s_) and cut_holds(K, (r_a, h), B):
                out.append((king, s_, tag)); break
    if out:
        return "C6 rook placement", out
    # C7 wait: rook along its file to the square farthest from Black on the same side of our king
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        side = [h for h in range(8) if h != r_h and (h < k_h) == (r_h < k_h) and h != k_h]
        c = [(abs(h - b_h), square_at(r_a, h, q)) for h in side]
        c = [(d, s_) for d, s_ in c if ok(king, s_) and cut_holds(K, view(s_, q), B)]
        if c:
            m = max(c)[0]
            out += [(king, s_, tag) for d, s_ in c if d == m]
    if out:
        return "C7 wait", sorted(set(out))
    K, R, B = (view(s, p) for s in (king, rook, black))
    c = [(steps(square_at(R[0], h, p), black), square_at(R[0], h, p)) for h in range(8) if h != R[1]]
    c = [(d, s_) for d, s_ in c if ok(king, s_) and cut_holds(K, view(s_, p), B)]
    if c:
        m = max(c)[0]
        return "C7 wait far", [(king, s_, tag) for d, s_ in c if d == m]
    return "C none", []

def push_good(push, black):
    return 7 - view(black, push)[0] == edist(black)

def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates: return "mate", mates
    if push and push[0] == "C":
        return cut_rules(king, rook, black, push[1], available)
    if push: return phase_two(king, rook, black, push, available)
    ok = lambda kk, r: available.get((kk, r)) is not None
    lab, found = push_starts(king, rook, black, available)
    good = [m for m in found if push_good(m[2], black)]
    if good: return "1.2 " + lab, good
    out, already = [], []
    for E in nearest_edges(black):
        p = frames(E)[0]
        K, R, B = (view(s, p) for s in (king, rook, black))
        if R[0] == B[0] - 1 and cut_holds(K, R, B):
            already.append(E); continue
        t = square_at(B[0] - 1, R[1], p)
        if t is not None and ok(king, t) and cut_holds(K, (B[0] - 1, R[1]), B):
            out.append((king, t, ("C", E)))
    if already:
        mv = []
        for E in already: mv += cut_rules(king, rook, black, E, available)[1]
        if mv: return "1.3 already cut", mv
    if out: return "1.3 cut", out
    rm = [r for (kk, r) in available if kk == king and r != rook and ok(kk, r)]
    far = max((steps(r, black) for r in rm), default=0)
    return "1.4 rook far", [(king, r, None) for r in rm if steps(r, black) == far]
