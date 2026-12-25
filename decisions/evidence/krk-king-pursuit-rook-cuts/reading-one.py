"""KRK King-Pursuit, written from instructions.md alone.
Memory: None in phase one; otherwise (phase, picture, flag).
 picture = (t, ff, fr): transpose, then flip files, then flip ranks (real board -> picture).
 flag: phase two = "tighten first"; phase three = "rule 3.2 may be used now"; phase four = False."""
from functools import lru_cache

F = [s & 7 for s in range(64)]
R = [s >> 3 for s in range(64)]
def sq(f, r): return r * 8 + f
NEAR = [frozenset(t for t in range(64) if t != s and abs(F[s]-F[t]) <= 1 and abs(R[s]-R[t]) <= 1) for s in range(64)]
KNIGHT = [[t for t in range(64) if sorted((abs(F[s]-F[t]), abs(R[s]-R[t]))) == [1, 2]] for s in range(64)]
DIST = [[abs(F[s]-F[t]) + abs(R[s]-R[t]) for t in range(64)] for s in range(64)]
CORNER = frozenset((0, 7, 56, 63))
EDGE = frozenset(s for s in range(64) if F[s] in (0, 7) or R[s] in (0, 7))
G1, H1, H2, H6, G6, H8, F1 = 6, 7, 15, 47, 46, 63, 5

PICS = [(t, a, b) for t in (0, 1) for a in (0, 1) for b in (0, 1)]
TO, BACK = {}, {}
for p in PICS:
    m = []
    for s in range(64):
        f, r = F[s], R[s]
        if p[0]: f, r = r, f
        if p[1]: f = 7 - f
        if p[2]: r = 7 - r
        m.append(sq(f, r))
    TO[p] = m
    BACK[p] = [m.index(s) for s in range(64)]
def swap_lr(p): return (p[0], 1 - p[1], p[2])
def swap_tb(p): return (p[0], p[1], 1 - p[2])

def rook_hits(r, t, k):
    """rook on r attacks t; only the white king k can stand between"""
    if r == t: return False
    if F[r] == F[t]:
        return not (F[k] == F[r] and min(R[r], R[t]) < R[k] < max(R[r], R[t]))
    if R[r] == R[t]:
        return not (R[k] == R[r] and min(F[r], F[t]) < F[k] < max(F[r], F[t]))
    return False

def black_replies(k, r, b):
    out = []
    for t in NEAR[b]:
        if t in NEAR[k] or t == k: continue
        if t == r or not rook_hits(r, t, k): out.append(t)
    return out

@lru_cache(None)
def permitted(k, r, b):
    """{(king, rook): mates?} for all permitted White moves"""
    cand = [(t, r) for t in NEAR[k] if t != r and t != b and t not in NEAR[b]]
    for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f, g = F[r] + df, R[r] + dr
        while 0 <= f < 8 and 0 <= g < 8 and sq(f, g) not in (k, b):
            cand.append((k, sq(f, g)))
            f += df; g += dr
    out = {}
    for k2, r2 in cand:
        if r2 in NEAR[b] and r2 not in NEAR[k2]: continue      # rook can be captured
        rep = black_replies(k2, r2, b)
        chk = rook_hits(r2, b, k2)
        if not rep and not chk: continue                       # stalemate
        out[(k2, r2)] = (not rep) and chk
    return out

def far(cands, key):
    cands = list(cands)
    if not cands: return []
    m = max(key(c) for c in cands)
    return [c for c in cands if key(c) == m]

def rook_moves(k, r, b): return [m[1] for m in permitted(k, r, b) if m[0] == k]
def king_moves(k, r, b): return [m[0] for m in permitted(k, r, b) if m[0] != k]
def attacked(r, b): return r in NEAR[b]

def mate(k, r, b): return [m for m, x in permitted(k, r, b).items() if x]

def not_back(k, t):
    return (R[t] - R[k] == 1 and abs(F[t] - F[k]) <= 1) or (R[t] == R[k] and F[t] - F[k] == 1)

def opp_square(k, r, b):
    """square two ranks directly below Black's king if our king can move there without moving back"""
    if R[b] < 2: return None
    t = b - 16
    return t if not_back(k, t) and (t, r) in permitted(k, r, b) else None

def take_opposition(k, r, b):
    """None or (square, is_parallel_pursuit)"""
    t = opp_square(k, r, b)
    if t is None: return None
    if F[r] in (3, 4, 5) and F[b] == F[r] + 1 and R[b] - R[k] == 3 and not (R[b] == 7 and F[r] == 5):
        u = sq(F[r] + 2, R[b] - 2)
        if (u, r) in permitted(k, r, b): return u, True
    return t, False

def after_pursuit(r, p): return (2, p, F[r] in (4, 5))

# Each rule works in picture squares (k, r, b) and returns picture results; `real` maps them back.
def real(p, k, r, mem): return (BACK[p][k], BACK[p][r], mem)
def pics(K, Rk, B):
    for p in PICS:
        m = TO[p]
        yield p, m[K], m[Rk], m[B]

# ---------------- phase one
def rule_1_2(K, Rk, B):
    out = []
    for p, k, r, b in pics(K, Rk, B):
        if F[k] == 7 and F[b] == 7 and R[k] < R[b] and F[r] == 6 and attacked(r, b) and r not in NEAR[k]:
            if (k, G1) in permitted(k, r, b): out.append(real(p, k, G1, (2, p, False)))
    return out

def rule_1_3(K, Rk, B):
    c = []
    for p, k, r, b in pics(K, Rk, B):
        fit = (F[b] >= 4 and R[b] - R[k] >= 2 and F[k] - F[b] in (0, 1)) or (F[b] == 5 and F[k] == 7 and R[k] <= R[b])
        if not fit: continue
        if b in EDGE and F[b] != 7: continue
        if F[r] == F[b] - 1 and R[r] < R[b]: continue
        for r2 in rook_moves(k, r, b):
            if F[r2] == F[b] - 1:
                four = (F[k] == 6 and F[b] == 6 and R[b] - R[k] == 2 and R[r2] == R[r] and R[r2] >= R[b] + 3)
                c.append(((F[r2], DIST[r2][b]), real(p, k, r2, (4 if four else 2, p, False))))
    return [x[1] for x in far(c, lambda x: x[0])]

def rule_1_4(K, Rk, B, phase_one):
    """returns (label, moves)"""
    if B in CORNER: return "1.4", []
    out = []
    for p, k, r, b in pics(K, Rk, B):
        t = take_opposition(k, r, b)
        if t and F[r] < F[b] and R[r] < R[b] - 2:
            out.append(real(p, t[0], r, after_pursuit(r, p) if t[1] else (3, p, phase_one)))
    if out: return "1.4a", out
    for p, k, r, b in pics(K, Rk, B):
        if k == b - 16 and F[r] < F[k] and R[r] < R[k]:
            out += phase_three(K, Rk, B, p, False)[1]
    return "1.4b", out

def rule_1_5d(K, Rk, B, one_below=False):
    out = []
    for p, k, r, b in pics(K, Rk, B):
        if F[b] == 6 and R[b] not in (0, 7) and F[r] == 7 and attacked(r, b) and F[k] >= 5 and R[b] - R[k] >= 3:
            if one_below and R[r] != R[b] - 1: continue
            r2 = sq(4, R[r])
            if (k, r2) in permitted(k, r, b): out.append(real(p, k, r2, (2, p, True)))
    return out

def rule_1_5(K, Rk, B):
    if K not in EDGE: return "1.5", []
    km, rm = king_moves(K, Rk, B), rook_moves(K, Rk, B)
    a = far([t for t in km if t not in EDGE], lambda t: -DIST[t][B])
    if a: return "1.5a", [(t, Rk, None) for t in a]
    if K in CORNER:
        a = far([t for t in km if t in EDGE], lambda t: -DIST[t][B])
        if a: return "1.5b", [(t, Rk, None) for t in a]
        a = rule_1_5d(K, Rk, B, True)
        if a: return "1.5d", a
    c = set()
    for p, k, r, b in pics(K, Rk, B):
        if R[k] != 0: continue
        files = (F[b]-1, F[b]+1) if F[k] == F[b] else ((F[b]-1,) if F[k] < F[b] else (F[b]+1,))
        for r2 in rook_moves(k, r, b):
            if F[r2] in files and R[r2] - R[b] >= 3: c.add(BACK[p][r2])
    c = far(c, lambda t: DIST[t][B])
    if c: return "1.5c", [(K, t, None) for t in c]
    d = rule_1_5d(K, Rk, B)
    if d: return "1.5d", d
    e = []
    for p, k, r, b in pics(K, Rk, B):
        if F[b] == 4 and R[b] in (3, 4, 5) and r == b - 9 and k in (5, 6):
            if (k, 59) in permitted(k, r, b): e.append(real(p, k, 59, (2, p, False)))
    if e: return "1.5e", e
    return "1.5f", [(K, t, None) for t in far(rm, lambda t: DIST[t][B])]

def behind(k, r, b):
    return F[r] != F[k] and R[r] != R[k] and (F[r]-F[k])*(F[b]-F[k]) <= 0 and (R[r]-R[k])*(R[b]-R[k]) <= 0

def rule_1_6(K, Rk, B):
    if not behind(K, Rk, B): return []
    c = [t for t in king_moves(K, Rk, B) if behind(t, Rk, B)]
    return [(t, Rk, None) for t in far(c, lambda t: -min(DIST[t][n] for n in KNIGHT[B]))]

def rule_1_7(K, Rk, B):
    return [(K, t, None) for t in rook_moves(K, Rk, B)
            if abs(F[t]-F[K]) == 1 and abs(R[t]-R[K]) == 1 and behind(K, t, B)]

def rule_1_8(K, Rk, B):
    def away(kc, bc): return (kc-1, kc+1) if kc == bc else ((kc-1,) if bc > kc else (kc+1,))
    fs, rs = away(F[K], F[B]), away(R[K], R[B])
    return [(K, t, None) for t in rook_moves(K, Rk, B) if F[t] in fs or R[t] in rs]

def phase_one(K, Rk, B):
    m = mate(K, Rk, B)
    if m: return "1.1", [(a, c, None) for a, c in m]
    m = rule_1_2(K, Rk, B)
    if m: return "1.2", m
    m = rule_1_3(K, Rk, B)
    if m: return "1.3", m
    l, m = rule_1_4(K, Rk, B, True)
    if m: return l, m
    l, m = rule_1_5(K, Rk, B)
    if m: return l, m
    m = rule_1_6(K, Rk, B)
    if m: return "1.6", m
    m = rule_1_7(K, Rk, B)
    if m: return "1.7", m
    return "1.8", rule_1_8(K, Rk, B)

# ---------------- phase two
def tighten(k, r, b, g1_too):
    c = []
    for r2 in rook_moves(k, r, b):
        if R[r2] == R[r] and F[r2] > F[r] and F[r2] <= F[b] - 1:
            if F[k] > F[r2] or (g1_too and k == G1 and F[r2] == 6): c.append(r2)
    return far(c, lambda t: F[t])

def down_then_up(k, r, b):
    """rule 2.8's move"""
    pm = permitted(k, r, b)
    for d in (-8, 8):
        t = r
        while 0 <= t + d < 64 and t + d not in (k, b): t += d
        if t != r and (k, t) in pm: return [t]
    return []

def phase_two(K, Rk, B, p, tf):
    m = mate(K, Rk, B)
    if m: return "2.1", [(a, c, (2, p, tf)) for a, c in m]
    k, r, b = TO[p][K], TO[p][Rk], TO[p][B]
    pm = permitted(k, r, b)
    def ro(l): return [real(p, k, t, (2, p, tf)) for t in l]
    def ki(l): return [real(p, t, r, (2, p, tf)) for t in l]
    if tf:
        if not (b == H8 and F[r] == 5):
            m = tighten(k, r, b, True)
            if m: return "2.2", ro(m)
    elif F[k] == 7 and F[r] == 4:
        if attacked(r, b) or R[b] == R[k]:
            m = far([t for t in rook_moves(k, r, b) if F[t] == 4], lambda t: DIST[t][b])
            if m: return "2.3a", ro(m)
        if R[b] < R[k]:
            p = swap_tb(p)
            k, r, b = TO[p][K], TO[p][Rk], TO[p][B]
            pm = permitted(k, r, b)
        if F[b] in (6, 7):
            t = sq(F[b]-1, R[r])
            if (k, t) in pm: return "2.3b", ro([t])
        if k in (H1, H2) and R[b] == R[k] + 1 and (k + 8, r) in pm: return "2.3c", ki([k + 8])
        m = far([t for t in king_moves(k, r, b) if F[t] == 6 and R[t] <= R[b] - 2], lambda t: R[t])
        if m: return "2.3d", ki(m)
    l, m = rule_1_4(K, Rk, B, False)
    if m: return "2.4" + l[3:], m
    if F[r] == 3 and (F[b] == 5 or F[k] == 6):
        m = tighten(k, r, b, False)
        if m: return "2.5", ro(m)
    if b == H8 and (G6, r) in pm: return "2.6", ki([G6])
    if F[b] >= 1 and F[r] != F[b] - 1:
        f = F[b] - 1
        ok = F[k] > f or (f == 6 and (k == G1 or (F[k] == 6 and R[k] < R[r] and F[r] == 5 and R[r] > R[b])))
        t = sq(f, R[r])
        if ok and (k, t) in pm: return "2.7", ro([t])
    if attacked(r, b) and r not in NEAR[k]:
        m = down_then_up(k, r, b)
        if m: return "2.8", ro(m)
    if tf and F[k] == 7 and F[b] == 7 and F[r] == 6 and R[r] > R[b] and k != H1 and (k, G1) in pm:
        return "2.9", ro([G1])
    if R[b] >= 2:
        tfile = F[r] + 2
        if F[r] == 6: tfile = 7
        if F[r] == 3 and F[b] in (6, 7) and abs(R[b] - R[r]) >= 2: tfile = 6
        def d(t): return abs(F[t] - tfile) + abs(R[t] - (R[b] - 2))
        m = far([t for t in king_moves(k, r, b) if R[t] >= R[k] and d(t) < d(k)], lambda t: -d(t))
        if m: return "2.10", ki(m)
    if R[r] < R[k]:
        m = [t for t in (r - 8, r + 8) if (k, t) in pm and R[t] < R[k]]
        if not m and (k, r + 8) in pm: m = [r + 8]
        return "2.11", ro(m)
    return "2.11", ro(down_then_up(k, r, b))

# ---------------- phase three
def rules_33_36(K, Rk, B, p, phase):
    k, r, b = TO[p][K], TO[p][Rk], TO[p][B]
    pm = permitted(k, r, b)
    stay = (phase, p, False)
    if b == H8 and (G6, r) in pm: return "3.3", [real(p, G6, r, stay)]
    t = take_opposition(k, r, b)
    if t: return "3.4", [real(p, t[0], r, after_pursuit(r, p) if t[1] else stay)]
    if F[b] >= 1 and F[r] != F[b] - 1 and (k, sq(F[b]-1, R[r])) in pm:
        return "3.5", [real(p, k, sq(F[b]-1, R[r]), stay)]
    m = [t for t in (r - 8, r + 8) if (k, t) in pm and R[t] < R[k]]
    if not m and (k, r + 8) in pm: m = [r + 8]
    return "3.6", [real(p, k, t, stay) for t in m]

def phase_three(K, Rk, B, p, first):
    m = mate(K, Rk, B)
    if m: return "3.1", [(a, c, (3, p, False)) for a, c in m]
    if first:
        m = rule_1_3(K, Rk, B)
        if m: return "3.2", m
        k, r, b = TO[p][K], TO[p][Rk], TO[p][B]
        if F[k] == 2 and F[b] == 1 and F[r] != 3 and (k, sq(3, R[r])) in permitted(k, r, b):
            return "3.2", [real(p, k, sq(3, R[r]), (2, swap_lr(p), False))]
    return rules_33_36(K, Rk, B, p, 3)

# ---------------- phase four
def phase_four(K, Rk, B, p):
    stay = (4, p, False)
    m = mate(K, Rk, B)
    if m: return "4.1", [(a, c, stay) for a, c in m]
    k, r, b = TO[p][K], TO[p][Rk], TO[p][B]
    pm = permitted(k, r, b)
    if R[r] > R[b]:
        t = opp_square(k, r, b)
        if t is not None: return "4.2", [real(p, t, r, stay)]
        if (k, F1) in pm: return "4.3", [real(p, k, F1, stay)]
    if R[b] - R[k] >= 4 and (k + 8, r) in pm: return "4.4", [real(p, k + 8, r, stay)]
    l, m = rules_33_36(K, Rk, B, p, 4)
    if l == "3.3" and opp_square(k, r, b) == H6: m = m + [real(p, H6, r, stay)]
    if l == "3.4" and F[k] == 7 and F[b] == 7 and F[r] == 5 and (k, r + 1) in pm:
        m = m + [real(p, k, r + 1, stay)]
    return "4.5/" + l, m

@lru_cache(None)
def _rule_moves(K, Rk, B, memory):
    if memory is None: rule, m = phase_one(K, Rk, B)
    else:
        ph, p, flag = memory
        if ph == 2: rule, m = phase_two(K, Rk, B, p, flag)
        elif ph == 3: rule, m = phase_three(K, Rk, B, p, flag)
        else: rule, m = phase_four(K, Rk, B, p)
    return rule, tuple(dict.fromkeys(m))

def rule_moves(white_king, white_rook, black_king, memory=None):
    rule, m = _rule_moves(white_king, white_rook, black_king, memory)
    return rule, list(m)
