"""EXPERIMENT corner e10 (walk line: middle of a 3-wide strip; our king blocks the strip): walk before rook behind; wait below, else level, else far: adopted + edge phase E (fixed frame)."""
from base import *
import os
OPT = dict(poe=os.environ.get("POE", "0") == "1", near=int(os.environ.get("NEAR", "1")), corner=os.environ.get("CORNER", "1") == "1")

def dist(a, b): return abs(file_of(a) - file_of(b)) + abs(rank_of(a) - rank_of(b))

def cuts(k_, r_, b_):
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = k_, r_, b_
    if r_a >= b_a: return False
    if k_a == r_a and (r_h > k_h) != (b_h > k_h): return False
    return True

def blocks(a, r_a):
    return a > r_a and 6 <= a <= r_a + 2

def edge_rules(king, rook, black, p, available):
    ok = lambda kk, r: available.get((kk, r)) is not None
    tag = ("E", p)
    K, Rk, B = (view(s, p) for s in (king, rook, black))
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, Rk, B
    if (OPT['corner'] or (b_a, b_h) != (7, 7)) and (not OPT["poe"] or b_a == 7):
        t = square_at(b_a, b_h - 2, p)
        if t is not None and ok(t, rook) and forward(king, t, p) and r_a < b_a and r_h < b_h - 2:
            return "E2 start the push", [(t, rook, p)]
        if k_a == b_a and b_h - k_h == 2 and r_a < k_a and r_h < k_h:
            mv = phase_two(king, rook, black, p, available)
            return "E2 push has begun, " + mv[0], mv[1]
    if r_a != b_a - 1:
        t = square_at(b_a - 1, r_h, p)
        if t is not None and ok(king, t) and k_a != b_a - 1 and cuts(K, (b_a - 1, r_h), B):
            return "E3 rook beside", [(king, t, tag)]
    goal = square_at(6 if r_a <= 4 else 7, b_h - 2, p)
    if goal is not None:
        here = dist(king, goal)
        w = []
        for (kk, r) in available:
            if r != rook or kk == king or not ok(kk, r): continue
            a, h = view(kk, p)
            if h < k_h or not blocks(a, r_a) or not cuts((a, h), Rk, B): continue
            if dist(kk, goal) < here: w.append((dist(kk, goal), kk))
        if w:
            m = min(w)[0]
            return "E5 walk", [(kk, rook, tag) for d, kk in w if d == m]
    if r_h >= k_h and k_a > r_a:
        c = [square_at(r_a, h, p) for h in range(0, k_h)]
        c = [(king, s, tag) for s in c if ok(king, s)]
        if c: return "E4 rook behind", c
        if r_h > k_h:
            s = square_at(r_a, k_h, p)
            if ok(king, s): return "E4 rook level", [(king, s, tag)]
    for lab, hs in (("E6 wait", [h for h in (r_h - 1, r_h + 1) if 0 <= h < k_h]),
                    ("E6 wait level", [k_h] if abs(r_h - k_h) == 1 else [])):
        c = [square_at(r_a, h, p) for h in hs]
        c = [(king, s, tag) for s in c if s is not None and ok(king, s) and cuts(K, view(s, p), B)]
        if c: return lab, c
    c = [square_at(r_a, h, p) for h in range(8) if h != r_h]
    c = [(steps(s, black), s) for s in c if s is not None and ok(king, s) and cuts(K, view(s, p), B)]
    if c:
        m = max(c)[0]
        return "E6 wait far", [(king, s, tag) for d, s in c if d == m]
    return "E none", []

def edge_frames(king, rook, black):
    d = edist(black)
    if d > OPT["near"]: return []
    out = []
    for p in PUSHES:
        (k_a, k_h), (b_a, b_h) = view(king, p), view(black, p)
        if 7 - b_a == d and k_a >= b_a and k_h < b_h:
            out.append(p)
    return out

def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates: return "mate", mates
    if push and push[0] == "E":
        return edge_rules(king, rook, black, push[1], available)
    if push: return phase_two(king, rook, black, push, available)
    fr = edge_frames(king, rook, black)
    if fr:
        labs, out = [], []
        for p in fr:
            lab, mv = edge_rules(king, rook, black, p, available)
            B = view(black, p)
            mv = [m for m in mv if m[2] == p or (cuts(view(m[0], p), view(m[1], p), B) and view(m[1], p)[0] == B[0] - 1
                                                 and blocks(view(m[0], p)[0], view(m[1], p)[0]))]
            if mv: labs.append(lab); out += mv
        if out: return "enter " + "|".join(sorted(set(labs))), out
    return k.rule_moves(king, rook, black, None)
