"""EXPERIMENT corner 'cy' (not the adopted method).

Phase one = adopted phase one, with one new first rule (after mate):
  1.C cut: if Black's king is at most NEAR lines from an edge, and our king is at least as near to that
       edge as Black's king, move the rook to the line next to Black's king on the side away from that
       edge (cut) -> cut phase with that edge.  (If the rook already stands there: enter now.)
Cut phase (memory: the cut edge). Picture: cut edge = file h, our king's end at the bottom.
  C1 mate; C2 start the push (file push towards the cut edge); C3 rook closer;
  C4 walk (stay in the strip, not moving back, nearer to the opposition square);
  C5 rook behind; C6 wait.
Phase two adopted.
"""
from base import *
import os
NEAR = int(os.environ.get("NEAR", "2"))
EDGES = [("file", 1), ("file", -1), ("rank", 1), ("rank", -1)]

def frames(E):
    kind, s = E
    return [p for p in PUSHES if p[2] == kind and (p[0] if kind == "file" else p[1]) == s]

def across(sq, E):
    return view(sq, frames(E)[0])[0]

def cut_holds(K, R, B):
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    if r_a >= b_a: return False
    if k_a == r_a and not (k_h < r_h and k_h < b_h or k_h > r_h and k_h > b_h): return False
    return True

def cut_rules(king, rook, black, E, available):
    ok = lambda kk, r: available.get((kk, r)) is not None
    tag = ("C", E)
    fr = frames(E)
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
    if r_a < b_a - 1 and k_a >= b_a - int(os.environ.get("ONLINE", "1")):
        t = square_at(b_a - 1, r_h, p)
        if ok(king, t) and cut_holds(K, (b_a - 1, r_h), B):
            return "C3 rook closer", [(king, t, tag)]
    ors = [q for q in fr if view(king, q)[1] <= view(black, q)[1]]
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        T = (b_a, b_h - 2)
        if T[1] < 0: continue
        meas = lambda V: abs(V[0] - T[0]) + abs(V[1] - T[1])
        here = meas(K)
        for (kk, r) in available:
            if r != rook or kk == king or not ok(kk, r): continue
            V = view(kk, q)
            if V[0] <= r_a or not forward(king, kk, q): continue
            if meas(V) < here: out.append((meas(V), kk))
    if out:
        m = min(out)[0]
        return "C4 walk", sorted({(kk, rook, tag) for d, kk in out if d == m})
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if r_h >= k_h:
            for h in range(0, k_h):
                s_ = square_at(r_a, h, q)
                if ok(king, s_) and cut_holds(K, (r_a, h), B):
                    out.append((king, s_, tag)); break
    if out:
        return "C5 rook behind", sorted(set(out))
    out = []
    for q in ors:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        hs = [h for h in range(k_h) if h != r_h] or ([k_h] if r_h == k_h - 1 else [])
        c = [(steps(square_at(r_a, h, q), black), square_at(r_a, h, q)) for h in hs]
        c = [(d, s_) for d, s_ in c if ok(king, s_) and cut_holds(K, view(s_, q), B)]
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
        if R[0] == B[0] - 1 and cut_holds(K, R, B):
            already.append(E); continue
        t = square_at(B[0] - 1, R[1], p)
        if t is not None and ok(king, t) and cut_holds(K, (B[0] - 1, R[1]), B):
            out.append((king, t, ("C", E)))
    mv = []
    for E in already: mv += cut_rules(king, rook, black, E, available)[1]
    if mv: return "1.C already cut", mv
    if out: return "1.C cut", out
    return None, []

def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates: return "mate", mates
    if push and push[0] == "C":
        return cut_rules(king, rook, black, push[1], available)
    if push: return phase_two(king, rook, black, push, available)
    lab, mv = cut_entry(king, rook, black, available)
    if mv: return lab, mv
    return k.rule_moves(king, rook, black, None)
