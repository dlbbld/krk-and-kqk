"""EXPERIMENT 'corner' (not the adopted method): KRK King-Pursuit with a cut towards Black's nearest edge.

Adopted phase one and phase two, plus (a) a new phase-one rule 1.C that cuts Black's king off on the
edge he is nearest to and starts a "cut phase" in which our king walks along that edge (exception to
1.3a), and (b) corner preferences in 1.2, 1.5 and 1.6. Self-contained restatement of cw6 with
NEAR=2 LEVEL1=0 TIE=1 (other options at their defaults).

Cut-phase picture: the cut edge is file h; the rook stands on a file left of Black's king; the strip
is the files between the rook's file and file h. Rows: "ahead" coordinate in either orientation.
"""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import (view, square_at, forward, moves, PUSHES, file_of, rank_of,
                                      on_edge, in_corner, steps, rook_behind, on_line_behind, push_rook, KNIGHT)

EDGES = [("file", 1), ("file", -1), ("rank", 1), ("rank", -1)]


def edist(sq):
    f, r = file_of(sq), rank_of(sq)
    return min(f, 7 - f, r, 7 - r)


def frames(E):
    """the two pictures with edge E as file h (they differ in which end is 'up')"""
    kind, s = E
    return [p for p in PUSHES if p[2] == kind and (p[0] if kind == "file" else p[1]) == s]


def phase_two(king, rook, black, push, available):
    """adopted phase two, rules 2.2-2.5"""
    if view(black, push) == (7, 7):
        target = square_at(6, 5, push)
        if (target, rook) in available:
            return "2.2 corner", [(target, rook, push)]
    a, h = view(black, push)
    target = square_at(a, h - 2, push)
    if target is not None and (target, rook) in available and forward(king, target, push):
        return "2.3 opposition", [(target, rook, push)]
    return "2.4/2.5 rook", push_rook(king, rook, black, push)


# ---------- corner preferences (rules 1.2, 1.5, 1.6) ----------
def corner_good(push, black):
    """the push corner lies on an edge nearest to Black's king"""
    a, h = view(black, push)
    return min(7 - a, 7 - h) == edist(black)


def corner_sq(rook, black):
    return chess.square(7 if file_of(black) > file_of(rook) else 0, 7 if rank_of(black) > rank_of(rook) else 0)


def sq_good(corner, black):
    d = edist(black)
    return abs(file_of(black) - file_of(corner)) == d or abs(rank_of(black) - rank_of(corner)) == d


def good_behind(king, rook, black):
    return rook_behind(king, rook, black) and sq_good(corner_sq(rook, black), black)


def good_line_behind(king, sq, black):
    if not on_line_behind(king, sq, black):
        return False
    return file_of(sq) != file_of(black) and rank_of(sq) != rank_of(black) and sq_good(corner_sq(sq, black), black)


def push_starts(king, rook, black, available):
    safe = lambda a, b: available.get((a, b)) is not None
    found = []
    if in_corner(black):
        return []
    for way in PUSHES:
        a, h = view(black, way)
        target = square_at(a, h - 2, way)
        r_a, r_h = view(rook, way)
        if target is not None and safe(target, rook) and forward(king, target, way) and r_a < a and r_h < h - 2:
            found.append((target, rook, way))
    if found:
        return found
    if rook_behind(king, rook, black):
        for way in PUSHES:
            (k_a, k_h), (r_a, r_h), (b_a, b_h) = (view(s, way) for s in (king, rook, black))
            if k_a == b_a and b_h - k_h == 2 and r_a < k_a and r_h < k_h:
                found += push_rook(king, rook, black, way)
    return found


def phase_one_adopted(king, rook, black, available):
    """adopted 1.2-1.6 with the corner preferences"""
    found = push_starts(king, rook, black, available)
    if found:
        good = [m for m in found if corner_good(m[2], black)]
        return "1.2 start the push", good or found
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab == "5 rook behind":
        g = [m for m in mv if good_behind(king, m[1], black)]
        return "1.5 rook behind", g or mv
    if lab == "6 line behind":
        g = [m for m in mv if good_line_behind(king, m[1], black)]
        return "1.6 line behind", g or mv
    return "1." + lab, mv


# ---------- cut phase ----------
def cut_holds(K, R, B):
    """the rook's file stays closed: our king may stand on it only with the rook on Black's side of him"""
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    if r_a >= b_a:
        return False
    if k_a == r_a and not (k_h < r_h and k_h < b_h or k_h > r_h and k_h > b_h):
        return False
    return True


def cut_rules(king, rook, black, E, available):
    ok = lambda kk, r: available.get((kk, r)) is not None
    tag = ("C", E)
    fr = frames(E)
    p = fr[0]
    # C1 start the push
    found = []
    for q in fr:
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = (view(s, q) for s in (king, rook, black))
        if b_h - 2 < 1 or k_h > b_h - 2:
            continue
        t = square_at(b_a, b_h - 2, q)
        if t != king and ok(t, rook) and r_a < b_a and r_h < b_h - 2:
            found.append((t, rook, q))
    if found:
        return "C1 start the push", found
    for q in fr:
        (k_a, k_h), (r_a, r_h), (b_a, b_h) = (view(s, q) for s in (king, rook, black))
        if k_a == b_a and b_h - k_h == 2 and k_h >= 1 and r_a < k_a and r_h < k_h:
            found += phase_two(king, rook, black, q, available)[1]
    if found:
        return "C1 push has begun", found
    K, R, B = (view(s, p) for s in (king, rook, black))
    (k_a, k_h), (r_a, r_h), (b_a, b_h) = K, R, B
    # C2 rook closer
    if r_a < b_a - 1:
        t = square_at(b_a - 1, r_h, p)
        if ok(king, t) and (k_a >= b_a or k_a == b_a - 1 and cut_holds(K, (b_a - 1, r_h), B)):
            return "C2 rook closer", [(king, t, tag)]
        if t == king:
            c = [(steps(square_at(r_a, h, p), black), square_at(r_a, h, p)) for h in range(8) if h != r_h]
            c = [(d, s) for d, s in c if ok(king, s)]
            if c:
                m = max(c)[0]
                return "C2 rook along its file", [(king, s, tag) for d, s in c if d == m]
    # C3 into the strip
    if k_a == r_a:
        c = [kk for (kk, r) in available if r == rook and kk != king and ok(kk, r) and view(kk, p)[0] > r_a]
        if c:
            return "C3 into the strip", [(kk, rook, tag) for kk in c]
    # C4 walk
    width, mid = 7 - r_a, r_a + 2
    Ts = [(b_a, h) for h in (b_h - 2, b_h + 2) if 1 <= h <= 6]
    if b_a == 7 and k_a <= 5:
        Ts = Ts + [(5, b_h)]
    if Ts and k_a > r_a and (k_h != b_h or b_a == 7 and k_a <= 5 and (k_a, k_h) != (5, b_h)):
        score = lambda V: (abs(V[0] - mid) if width >= 3 else 0,
                           min(abs(V[0] - T[0]) + abs(V[1] - T[1]) for T in Ts))
        here = score(K)
        cand = []
        for (kk, r) in available:
            if r != rook or kk == king or not ok(kk, r):
                continue
            V = view(kk, p)
            if V[0] > r_a and score(V) < here:
                cand.append((score(V), kk))
        if cand:
            m = min(cand)[0]
            return "C4 walk", [(kk, rook, tag) for sc, kk in cand if sc == m]
    # C5 rook behind
    out = []
    for q in fr:
        (qk_a, qk_h), (qr_a, qr_h), (qb_a, qb_h) = (view(s, q) for s in (king, rook, black))
        if qk_a > qr_a and qk_h < qb_h and qr_h >= qk_h:
            for h in range(0, qk_h):
                s = square_at(qr_a, h, q)
                if ok(king, s):
                    out.append((king, s, tag))
                    break
    if out:
        return "C5 rook behind", sorted(set(out))
    # C6 wait
    out = []
    for q in fr:
        (qk_a, qk_h), (qr_a, qr_h), (qb_a, qb_h) = (view(s, q) for s in (king, rook, black))
        if not (qk_h < qb_h and qr_h < qk_h):
            continue
        c = [(steps(square_at(qr_a, h, q), black), square_at(qr_a, h, q)) for h in range(qk_h) if h != qr_h]
        c = [(d, s) for d, s in c if ok(king, s)]
        if c:
            m = max(c)[0]
            out += [(king, s, tag) for d, s in c if d == m]
    if out:
        return "C6 wait", sorted(set(out))
    # C7 rook away
    c = [(steps(square_at(r_a, h, p), black), square_at(r_a, h, p)) for h in range(8) if h != r_h]
    c = [(d, s) for d, s in c if ok(king, s) and cut_holds(K, view(s, p), B)]
    if c:
        m = max(c)[0]
        return "C7 rook away", [(king, s, tag) for d, s in c if d == m]
    return "C none", []


def cut_entry(king, rook, black, available):
    ok = lambda kk, r: available.get((kk, r)) is not None
    d = edist(black)
    if d > 3:
        return None, []
    out, already = [], []
    for E in EDGES:
        p = frames(E)[0]
        K, R, B = (view(s, p) for s in (king, rook, black))
        if 7 - B[0] != d or K[0] < B[0]:
            continue
        if R[0] == B[0] - 1:
            already.append(E)
            continue
        t = square_at(B[0] - 1, R[1], p)
        if t is not None and ok(king, t):
            out.append((king, t, ("C", E)))
    mv = []
    for E in already:
        mv += cut_rules(king, rook, black, E, available)[1]
    if mv:
        return "1.C cut already stands", mv
    if out:
        return "1.C cut", out
    return None, []


def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates:
        return "mate", mates
    if push and push[0] == "C":
        return cut_rules(king, rook, black, push[1], available)
    if push:
        return phase_two(king, rook, black, push, available)
    lab, mv = cut_entry(king, rook, black, available)
    if mv:
        return lab, mv
    return phase_one_adopted(king, rook, black, available)
