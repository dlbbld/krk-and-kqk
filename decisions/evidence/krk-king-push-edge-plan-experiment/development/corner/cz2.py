"""EXPERIMENT corner 'cz' (not the adopted method).

Phase one = adopted phase one, with one new first rule (after mate):
  1.C cut: if Black's king is at most NEAR lines from an edge (an edge nearest to him), and our king is
       at least as near to that edge as Black's king, move the rook along its line to the line next to
       Black's king on the side away from that edge -> cut phase with that edge.
       If the rook already stands there, enter now and choose the move there.
  R12=1: adopted 1.2 starts only pushes whose rook drives Black towards an edge nearest to him.
Cut phase (memory: the cut edge). Picture: cut edge = file h; our king's end at the bottom.
  C2 start the push: our king moves (not down) into opposition below Black on his file with the rook
     behind (left of and below our king) -> phase two with this picture (push corner on the cut edge).
     If already in opposition with the rook behind, phase two now.
  C3 rook closer: if Black's king is not on the file next to the rook, rook along its rank to that file,
     provided our king stays in the strip (files right of the rook).
  C4 rook behind: if the rook is not below our king's rank, rook along its file to the lowest square.
  C5 walk up: if Black's king is 3+ ranks above ours: our king one rank up, staying in the strip,
     to the middle file in a strip 3 files wide, else the file nearest Black's king's file.
     If Black's king is 2 ranks above ours: our king sideways one file towards Black's king's file.
  C6 wait: rook along its file below our king's rank, farthest from Black's king; if none, level.
  C7 rook away: rook along its file to the square farthest from Black's king.
"""
from base import *
import os
NEAR = int(os.environ.get("NEAR", "2"))
R12 = os.environ.get("R12", "0") == "1"
MID = os.environ.get("MID", "1") == "1"
EDGES = [("file", 1), ("file", -1), ("rank", 1), ("rank", -1)]

def frames(E):
    kind, s = E
    return [p for p in PUSHES if p[2] == kind and (p[0] if kind == "file" else p[1]) == s]

def cut_holds(K, R, B):
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    if r_a >= b_a: return False
    if k_a == r_a and not (k_h < r_h and k_h < b_h or k_h > r_h and k_h > b_h): return False
    return True

def flip(q):
    return [p for p in PUSHES if p[2] == q[2] and p != q and (p[0] == q[0] if q[2] == "file" else p[1] == q[1])][0]

def cut_rules(king, rook, black, q0, available):
    ok = lambda kk, r: available.get((kk, r)) is not None
    if view(black, q0)[1] < view(king, q0)[1]:
        q0 = flip(q0)
    tag = ("C", q0)
    fr = [q0]
    ors = [q0]
    found = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        t = square_at(b_a, b_h - 2, q)
        if t is not None and ok(t, rook) and b_h - 2 >= k_h and r_a < b_a and r_h < b_h - 2:
            found.append((t, rook, q))
    if found:
        return "C2 start the push", found
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if k_a == b_a and b_h - k_h == 2 and r_a < k_a and r_h < k_h:
            found += phase_two(king, rook, black, q, available)[1]
    if found:
        return "C2 push has begun", found
    p = fr[0]
    K, R, B = (view(s, p) for s in (king, rook, black))
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    if r_a < b_a - 1 and k_a >= b_a:
        t = square_at(b_a - 1, r_h, p)
        if ok(king, t):
            return "C3 rook closer", [(king, t, tag)]
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if r_h >= k_h and k_a > r_a:
            for h in range(0, k_h):
                s_ = square_at(r_a, h, q)
                if ok(king, s_):
                    out.append((king, s_, tag)); break
    if out:
        return "C4 rook behind", sorted(set(out))
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        width = 7 - r_a
        mid = r_a + 2
        if b_h - k_h >= 2:
            T = (b_a, b_h - 2)
            score = lambda V: (abs(V[0] - T[0]) + abs(V[1] - T[1]), abs(V[0] - mid) if width >= 3 else 0)
        else:
            score = lambda V: (abs(V[0] - mid), 0)
        here = score(K)
        cand = []
        for (kk, r) in available:
            if r != rook or kk == king or not ok(kk, r): continue
            V = view(kk, q)
            if V[0] <= r_a or V[1] < k_h: continue
            if score(V) < here: cand.append((score(V), kk))
        if cand:
            m = min(cand)[0]
            out += [(kk, rook, tag) for sc, kk in cand if sc == m]
    if out:
        return "C5 walk", sorted(set(out))
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        hs = [h for h in range(k_h) if h != r_h] or ([k_h] if r_h == k_h - 1 else [])
        c = [(steps(square_at(r_a, h, q), black), square_at(r_a, h, q)) for h in hs]
        c = [(d, s_) for d, s_ in c if ok(king, s_)]
        if c:
            m = max(c)[0]
            out += [(king, s_, tag) for d, s_ in c if d == m]
    if out:
        return "C6 wait", sorted(set(out))
    K, R, B = (view(s, p) for s in (king, rook, black))
    c = [(steps(square_at(R[0], h, p), black), square_at(R[0], h, p)) for h in range(8) if h != R[1]]
    c = [(d, s_) for d, s_ in c if ok(king, s_) and cut_holds(K, view(s_, p), B)]
    if c:
        m = max(c)[0]
        return "C7 rook away", [(king, s_, tag) for d, s_ in c if d == m]
    return "C none", []

def cut_entry(king, rook, black, available):
    ok = lambda kk, r: available.get((kk, r)) is not None
    d = edist(black)
    if d > NEAR: return None, []
    out, already = [], []
    for E in EDGES:
        p = frames(E)[0]
        K, R, B = (view(s, p) for s in (king, rook, black))
        if 7 - B[0] != d or K[0] < B[0]: continue
        if R[0] == B[0] - 1:
            already.append(E); continue
        t = square_at(B[0] - 1, R[1], p)
        if t is not None and ok(king, t):
            out.append((king, t, ("C", E)))
    mv = []
    for E in already:
        for q in frames(E):
            if view(king, q)[1] <= view(black, q)[1]:
                mv += cut_rules(king, rook, black, q, available)[1]
    if mv: return "1.C already cut", mv
    out2 = []
    for (kk, r, tag) in out:
        for q in frames(tag[1]):
            if view(king, q)[1] <= view(black, q)[1]:
                out2.append((kk, r, ("C", q)))
    if out2: return "1.C cut", out2
    return None, []

def push_good(push, black):
    return 7 - view(black, push)[0] == edist(black)

def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates: return "mate", mates
    if push and push[0] == "C":
        return cut_rules(king, rook, black, push[1], available)
    if push: return phase_two(king, rook, black, push, available)
    lab, mv = cut_entry(king, rook, black, available)
    if mv: return lab, mv
    if R12:
        lab, found = push_starts(king, rook, black, available)
        if found:
            good = [m for m in found if push_good(m[2], black)]
            if good: return "1.2 " + lab, good
            from v1 import later
            return later(king, rook, black)
    return k.rule_moves(king, rook, black, None)
