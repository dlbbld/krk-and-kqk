"""EXPERIMENT corner 'cw' (not the adopted method): adopted phase one + cut rule + cut phase.

Picture of the cut phase: the cut edge is file h (rook on a file left of Black's king, Black's king in
the strip between the rook's file and file h). "Below"/"above" in the cut phase: either orientation;
an opposition square is a square on Black's king's file two ranks below or above him, not on the
first or last rank.
"""
from base import *
import os
NEAR = int(os.environ.get("NEAR", "2"))
ONLINE = os.environ.get("ONLINE", "1") == "1"
R12 = os.environ.get("R12", "0") == "1"
WALKMID = os.environ.get("WALKMID", "1") == "1"
EDGES = [("file", 1), ("file", -1), ("rank", 1), ("rank", -1)]

def frames(E):
    kind, s = E
    return [p for p in PUSHES if p[2] == kind and (p[0] if kind == "file" else p[1]) == s]

def cut_holds(K, R, B):
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    if r_a >= b_a: return False
    if k_a == r_a and not (k_h < r_h and k_h < b_h or k_h > r_h and k_h > b_h): return False
    return True

def cut_rules(king, rook, black, E, available):
    ok = lambda kk, r: available.get((kk, r)) is not None
    tag = ("C", E)
    fr = frames(E)
    p = fr[0]
    # C2 start the push
    found = []
    for q in fr:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if b_h - 2 < 1 or k_h > b_h - 2: continue
        t = square_at(b_a, b_h - 2, q)
        if t != king and ok(t, rook) and r_a < b_a and r_h < b_h - 2:
            found.append((t, rook, q))
    if found:
        return "C2 start the push", found
    for q in fr:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if k_a == b_a and b_h - k_h == 2 and k_h >= 1 and r_a < k_a and r_h < k_h:
            found += phase_two(king, rook, black, q, available)[1]
    if found:
        return "C2 push has begun", found
    K, R, B = (view(s, p) for s in (king, rook, black))
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    # C3 rook closer
    if r_a < b_a - 1:
        t = square_at(b_a - 1, r_h, p)
        if ok(king, t) and (k_a >= b_a or ONLINE and k_a == b_a - 1 and cut_holds(K, (b_a - 1, r_h), B)):
            return "C3 rook closer", [(king, t, tag)]
        if t == king and os.environ.get("BLOCKED", "1") == "1":
            c = [(steps(square_at(r_a, h, p), black), square_at(r_a, h, p)) for h in range(8) if h != r_h]
            c = [(d, s_) for d, s_ in c if ok(king, s_)]
            if c:
                m = max(c)[0]
                return "C3b rook along", [(king, s_, tag) for d, s_ in c if d == m]
    # C4 into the strip
    if k_a == r_a:
        c = [kk for (kk, r) in available if r == rook and kk != king and ok(kk, r) and view(kk, p)[0] > r_a]
        if c:
            return "C4 into the strip", [(kk, rook, tag) for kk in c]
    # C6 walk
    K, R, B = (view(s, p) for s in (king, rook, black))
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    width = 7 - r_a
    mid = r_a + 2
    Ts = [(b_a, h) for h in (b_h - 2, b_h + 2) if 1 <= h <= 6]
    if Ts and k_a > r_a and not (os.environ.get('LEVELWAIT', '1') == '1' and k_h == b_h):
        if os.environ.get("MIDFIRST", "1") == "1":
            score = lambda V: (abs(V[0] - mid) if width >= 3 else 0, min(abs(V[0] - T[0]) + abs(V[1] - T[1]) for T in Ts))
        else:
            score = lambda V: (min(abs(V[0] - T[0]) + abs(V[1] - T[1]) for T in Ts),
                           abs(V[0] - mid) if (WALKMID and width >= 3) else 0)
        here = score(K)
        cand = []
        for (kk, r) in available:
            if r != rook or kk == king or not ok(kk, r): continue
            V = view(kk, p)
            if V[0] <= r_a: continue
            if score(V) < here: cand.append((score(V), kk))
        if cand:
            m = min(cand)[0]
            return "C6 walk", [(kk, rook, tag) for sc, kk in cand if sc == m]
    # C5 rook behind
    out = []
    for q in fr:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if k_a > r_a and k_h < b_h and r_h >= k_h:
            for h in range(0, k_h):
                s_ = square_at(r_a, h, q)
                if ok(king, s_):
                    out.append((king, s_, tag)); break
    if out:
        return "C5 rook behind", sorted(set(out))
    # C7 wait: rook along its file, behind our king if it is, farthest from Black
    out = []
    for q in fr:
        K, R, B = (view(s, q) for s in (king, rook, black))
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
        if not (k_h < b_h and r_h < k_h): continue
        hs = [h for h in range(k_h) if h != r_h]
        c = [(steps(square_at(r_a, h, q), black), square_at(r_a, h, q)) for h in hs]
        c = [(d, s_) for d, s_ in c if ok(king, s_)]
        if c:
            m = max(c)[0]
            out += [(king, s_, tag) for d, s_ in c if d == m]
    if out:
        return "C7 wait", sorted(set(out))
    K, R, B = (view(s, p) for s in (king, rook, black))
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    hs = [h for h in range(8) if h != r_h]
    if k_h == b_h and os.environ.get("LEVEL1", "1") == "1":
        hs = [h for h in (r_h - 1, r_h + 1) if 0 <= h < 8]
    c = [(steps(square_at(r_a, h, p), black), square_at(r_a, h, p)) for h in hs]
    c = [(d, s_) for d, s_ in c if ok(king, s_) and cut_holds(K, view(s_, p), B)]
    if c:
        m = max(c)[0]
        return "C8 rook away", [(king, s_, tag) for d, s_ in c if d == m]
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
    for E in already: mv += cut_rules(king, rook, black, E, available)[1]
    if mv: return "1.C already cut", mv
    if out: return "1.C cut", out
    if os.environ.get("PRECUT", "0") == "1" and any(7 - view(black, frames(E)[0])[0] == d and view(king, frames(E)[0])[0] >= view(black, frames(E)[0])[0] for E in EDGES):
        c = [(steps(r, black), r) for (kk, r) in available if kk == king and r != rook and ok(kk, r)
             and (file_of(r) == file_of(rook) or rank_of(r) == rank_of(rook))]
        if c:
            m = max(c)[0]
            return "1.C rook far", [(king, r, None) for d_, r in c if d_ == m]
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
    if os.environ.get("TIE", "0") == "1":
        import v3
        return v3.rule_moves(king, rook, black, None)
    return k.rule_moves(king, rook, black, None)
