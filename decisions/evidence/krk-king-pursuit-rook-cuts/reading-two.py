"""KRK King-Pursuit, coded from instructions.md only.
Memory: None or (1,) = phase one; (2, tighten_first, picture); (3, rule_3_2_allowed, picture); (4, False, picture);
('mate',) after a mating move. picture is an index 0..7 into PICS."""
from functools import lru_cache

F = [s & 7 for s in range(64)]
R = [s >> 3 for s in range(64)]
def SQ(f, r): return r * 8 + f
def cheb(a, b): return max(abs(F[a]-F[b]), abs(R[a]-R[b]))
FR = [[abs(F[a]-F[b]) + abs(R[a]-R[b]) for b in range(64)] for a in range(64)]
NEXT = [[cheb(a, b) == 1 for b in range(64)] for a in range(64)]
NB = [[b for b in range(64) if NEXT[a][b]] for a in range(64)]
CORNERS = (0, 7, 56, 63)
EDGE = [F[s] in (0, 7) or R[s] in (0, 7) for s in range(64)]
KNIGHT = [[b for b in range(64) if {abs(F[a]-F[b]), abs(R[a]-R[b])} == {1, 2}] for a in range(64)]
A, B_, C, D, E_, FF, G, H = range(8)      # files
def n(name): return SQ('abcdefgh'.index(name[0]), int(name[1]) - 1)

# pictures: optional swap of files and ranks, then optional left-right and top-bottom swaps
def _t(p, s):
    f, r = F[s], R[s]
    if p & 4: f, r = r, f
    if p & 1: f = 7 - f
    if p & 2: r = 7 - r
    return SQ(f, r)
T = [[_t(p, s) for s in range(64)] for p in range(8)]
INV = [[T[p].index(s) for s in range(64)] for p in range(8)]
def swap_lr(p): return p ^ 1
def swap_tb(p): return p ^ 2


def ray(sq, blockers, df, dr):
    out = []
    f, r = F[sq] + df, R[sq] + dr
    while 0 <= f < 8 and 0 <= r < 8 and SQ(f, r) not in blockers:
        out.append(SQ(f, r)); f += df; r += dr
    return out

@lru_cache(None)
def rook_attacks(wr, wk):       # Black's king does not block
    return frozenset(x for d in ((1,0),(-1,0),(0,1),(0,-1)) for x in ray(wr, (wk,), *d))

@lru_cache(None)
def black_replies(wk, wr, bk):
    att = rook_attacks(wr, wk)
    return tuple(s for s in NB[bk] if s != wk and not NEXT[wk][s] and s not in att)

@lru_cache(None)
def permitted(wk, wr, bk):
    """dict (wk2, wr2) -> mates?"""
    cand = [(s, wr) for s in NB[wk] if s != wr and s != bk and not NEXT[s][bk]]
    for d in ((1,0),(-1,0),(0,1),(0,-1)):
        cand += [(wk, s) for s in ray(wr, (wk, bk), *d)]
    out = {}
    for k, r in cand:
        if NEXT[bk][r] and not NEXT[k][r]:
            continue                         # Black's king can capture the rook
        check = bk in rook_attacks(r, k)
        if not black_replies(k, r, bk):
            if not check: continue           # stalemate
            out[(k, r)] = True
        else:
            out[(k, r)] = False
    return out

def behind(wk, wr, bk):
    def ax(k, r, b): return r != k and (r - k) * (b - k) <= 0
    return ax(F[wk], F[wr], F[bk]) and ax(R[wk], R[wr], R[bk])

def mates(K, Rk, B):
    return [(k, r, ('mate',)) for (k, r), m in permitted(K, Rk, B).items() if m]

class Pic:
    """The position in picture p; all squares are those of the picture."""
    __slots__ = ('p', 'k', 'r', 'b', 'pm')
    def __init__(s, K, Rk, B, p):
        t = T[p]
        s.p, s.k, s.r, s.b = p, t[K], t[Rk], t[B]
        s.pm = permitted(s.k, s.r, s.b)
    def king(s, f, r, mem):
        """king move to (f, r) if permitted"""
        if 0 <= f < 8 and 0 <= r < 8 and (SQ(f, r), s.r) in s.pm and SQ(f, r) != s.k:
            return [s.out(SQ(f, r), s.r, mem)]
        return []
    def rook(s, f, r, mem):
        if 0 <= f < 8 and 0 <= r < 8 and (s.k, SQ(f, r)) in s.pm and SQ(f, r) != s.r:
            return [s.out(s.k, SQ(f, r), mem)]
        return []
    def out(s, k, r, mem):
        i = INV[s.p]
        return (i[k], i[r], mem)
    def attacked(s): return NEXT[s.b][s.r]
    def guarded(s): return NEXT[s.k][s.r]

def tighten_after_pursuit(q): return F[q.r] in (E_, FF)

def can_king(q, sq): return (sq, q.r) in q.pm and q.k != sq

def not_back(q, sq):
    return (F[sq]-F[q.k], R[sq]-R[q.k]) in ((0,1),(1,1),(-1,1),(1,0))

def opposition(q, pursuit=True):
    """None, or (square, is_parallel_pursuit)"""
    f, r = F[q.b], R[q.b] - 2
    if r < 0: return None
    sq = SQ(f, r)
    if not (can_king(q, sq) and not_back(q, sq)): return None
    if pursuit and F[q.r] in (D, E_, FF) and f == F[q.r] + 1 and R[q.b] - R[q.k] == 3 \
            and not (R[q.b] == 7 and F[q.r] == FF):
        t = SQ(F[q.r] + 2, r)
        if can_king(q, t): return t, True
    return sq, False

# ---------------------------------------------------------------- phase one
def rule_1_2(K, Rk, B):
    out = []
    for p in range(8):
        q = Pic(K, Rk, B, p)
        if F[q.k] == H and F[q.b] == H and R[q.k] < R[q.b] and F[q.r] == G and q.attacked() and not q.guarded():
            out += q.rook(G, 0, (2, False, p))
    return out

def rule_1_3(K, Rk, B):
    cand = []
    for p in range(8):
        q = Pic(K, Rk, B, p)
        k, r, b = q.k, q.r, q.b
        fits = (F[b] >= E_ and R[b] - R[k] >= 2 and F[k] - F[b] in (0, 1)) or \
               (F[b] == FF and F[k] == H and R[k] <= R[b])
        if not fits: continue
        if EDGE[b] and F[b] != H: continue
        if F[r] == F[b] - 1 and R[r] < R[b]: continue
        for y in range(8):
            to = SQ(F[b] - 1, y)
            if to == r or (k, to) not in q.pm: continue
            four = F[k] == F[b] == G and R[b] - R[k] == 2 and y == R[r] and y - R[b] >= 3
            cand.append((F[to], FR[to][b], q.out(k, to, (4, False, p) if four else (2, False, p))))
    if not cand: return []
    best = max(c[:2] for c in cand)
    return [c[2] for c in cand if c[:2] == best]

def rule_1_4(K, Rk, B, first_flag):
    """first_flag: whether rule 3.2 is used after the opposition"""
    if B in CORNERS: return '', []
    qs = [Pic(K, Rk, B, p) for p in range(8)]
    out = []
    for q in qs:
        o = opposition(q)
        if o and F[q.r] < F[q.b] and R[q.r] < R[q.b] - 2:
            mem = (2, tighten_after_pursuit(q), q.p) if o[1] else (3, first_flag, q.p)
            out.append(q.out(o[0], q.r, mem))
    if out: return '1.4 first', out
    names = set()
    for q in qs:
        if F[q.k] == F[q.b] and R[q.b] - R[q.k] == 2 and F[q.r] < F[q.k] and R[q.r] < R[q.k]:
            nm, mv = phase_three(K, Rk, B, False, q.p)
            if mv: names.add(nm); out += mv
    return '1.4 now ' + '/'.join(sorted(names)), out

def rule_1_5d(K, Rk, B, need_one_below=False):
    out = []
    for p in range(8):
        q = Pic(K, Rk, B, p)
        k, r, b = q.k, q.r, q.b
        if F[b] == G and R[b] not in (0, 7) and F[r] == H and q.attacked() and F[k] >= FF and R[b] - R[k] >= 3:
            if need_one_below and R[r] != R[b] - 1: continue
            out += q.rook(E_, R[r], (2, True, p))
    return out

def nearest(cands, dist):
    if not cands: return []
    m = min(map(dist, cands))
    return [c for c in cands if dist(c) == m]

def rule_1_5(K, Rk, B):
    if not EDGE[K]: return '', []
    pm = permitted(K, Rk, B)
    km = [k for k, r in pm if k != K]
    rm = [r for k, r in pm if r != Rk]
    one = (1,)
    a = nearest([k for k in km if not EDGE[k]], lambda k: FR[k][B])
    if a: return '1.5a', [(k, Rk, one) for k in a]
    if K in CORNERS:
        b = nearest([k for k in km if EDGE[k]], lambda k: FR[k][B])
        if b: return '1.5b', [(k, Rk, one) for k in b]
        d = rule_1_5d(K, Rk, B, True)
        if d: return '1.5c-d', d
    c = set()
    for p in range(8):
        q = Pic(K, Rk, B, p)
        if R[q.k] != 0: continue
        if F[q.k] < F[q.b]: files = (F[q.b] - 1,)
        elif F[q.k] > F[q.b]: files = (F[q.b] + 1,)
        else: files = (F[q.b] - 1, F[q.b] + 1)
        for f in files:
            for y in range(R[q.b] + 3, 8):
                c.update(q.rook(f, y, one))
    c = nearest(sorted(c), lambda m: -FR[m[1]][B])
    if c: return '1.5c', c
    d = rule_1_5d(K, Rk, B)
    if d: return '1.5d', d
    e = []
    for p in range(8):
        q = Pic(K, Rk, B, p)
        if F[q.b] == E_ and R[q.b] in (3, 4, 5) and F[q.r] == D and R[q.r] == R[q.b] - 1 and q.k in (n('f1'), n('g1')):
            e += q.rook(D, 7, (2, False, p))
    if e: return '1.5e', e
    return '1.5f', [(K, r, one) for r in nearest(rm, lambda r: -FR[r][B])]

def away(k, b):
    v = (k - 1,) if b > k else (k + 1,) if b < k else (k - 1, k + 1)
    return [x for x in v if 0 <= x < 8]

def phase_one(K, Rk, B):
    m = mates(K, Rk, B)
    if m: return '1.1', m
    m = rule_1_2(K, Rk, B)
    if m: return '1.2', m
    m = rule_1_3(K, Rk, B)
    if m: return '1.3', m
    nm, m = rule_1_4(K, Rk, B, True)
    if m: return nm, m
    nm, m = rule_1_5(K, Rk, B)
    if m: return nm, m
    pm = permitted(K, Rk, B)
    if behind(K, Rk, B):
        km = [k for k, r in pm if k != K and behind(k, Rk, B)]
        km = nearest(km, lambda k: min(FR[k][s] for s in KNIGHT[B]))
        if km: return '1.6', [(k, Rk, (1,)) for k in km]
    rm = [r for k, r in pm if r != Rk]
    m = [r for r in rm if abs(F[r]-F[K]) == 1 and abs(R[r]-R[K]) == 1 and behind(K, r, B)]
    if m: return '1.7', [(K, r, (1,)) for r in m]
    fs, rs = away(F[K], F[B]), away(R[K], R[B])
    return '1.8', [(K, r, (1,)) for r in rm if F[r] in fs or R[r] in rs]

# ---------------------------------------------------------------- phase two
def tighten(q, mem, g1):
    """rook along its rank to the right as far as possible"""
    for f in range(F[q.b] - 1, F[q.r], -1):
        if F[q.k] > f or (g1 and f == G and q.k == n('g1')):
            m = q.rook(f, R[q.r], mem)
            if m: return m
    return []

def down_or_up(q, mem):
    for d in (-1, 1):
        x = ray(q.r, (q.k, q.b), 0, d)
        if x:
            m = q.rook(F[x[-1]], R[x[-1]], mem)
            if m: return m
    return []

def wait_below(q, mem):
    m = []
    for d in (-1, 1):
        if R[q.r] + d < R[q.k]: m += q.rook(F[q.r], R[q.r] + d, mem)
    return m or q.rook(F[q.r], R[q.r] + 1, mem)

def corner(q, mem):
    return q.king(G, 5, mem) if q.b == 63 else []

def rule_2_3(K, Rk, B, p):
    """returns (label, moves, picture)"""
    q = Pic(K, Rk, B, p)
    if not (F[q.k] == H and F[q.r] == E_): return '', [], p
    if q.attacked() or R[q.b] == R[q.k]:
        rs = [SQ(E_, y) for y in range(8) if SQ(E_, y) != q.r and (q.k, SQ(E_, y)) in q.pm]
        rs = nearest(rs, lambda r: -FR[r][q.b])
        if rs: return '2.3a', [q.out(q.k, r, (2, False, p)) for r in rs], p
    if R[q.b] < R[q.k]:
        p = swap_tb(p); q = Pic(K, Rk, B, p)
    mem = (2, False, p)
    if F[q.b] in (G, H):
        m = q.rook(F[q.b] - 1, R[q.r], mem)
        if m: return '2.3b', m, p
    if R[q.k] in (0, 1) and R[q.b] - R[q.k] == 1:
        m = q.king(H, R[q.k] + 1, mem)
        if m: return '2.3c', m, p
    for y in range(R[q.b] - 2, -1, -1):
        m = q.king(G, y, mem)
        if m: return '2.3d', m, p
    return '', [], p

def phase_two(K, Rk, B, tf, p):
    m = mates(K, Rk, B)
    if m: return '2.1', m
    q = Pic(K, Rk, B, p)
    if tf:
        if not (q.b == 63 and F[q.r] == FF):
            m = tighten(q, (2, tf, p), True)
            if m: return '2.2', m
    else:
        nm, m, p = rule_2_3(K, Rk, B, p)
        if m: return nm, m
        q = Pic(K, Rk, B, p)
    mem = (2, tf, p)
    nm, m = rule_1_4(K, Rk, B, False)
    if m: return '2.4:' + nm, m
    k, r, b = q.k, q.r, q.b
    if F[r] == D and (F[b] == FF or F[k] == G):
        m = tighten(q, mem, False)
        if m: return '2.5', m
    m = corner(q, mem)
    if m: return '2.6', m
    f = F[b] - 1
    if f >= 0 and F[r] != f:
        if F[k] > f or (f == G and (k == n('g1') or
                        (F[k] == G and R[k] < R[r] and F[r] == FF and R[r] > R[b]))):
            m = q.rook(f, R[r], mem)
            if m: return '2.7', m
    if q.attacked() and not q.guarded():
        m = down_or_up(q, mem)
        if m: return '2.8', m
    if tf and F[k] == H and F[b] == H and F[r] == G and R[r] > R[b] and k != 7:
        m = q.rook(G, 0, mem)
        if m: return '2.9', m
    if R[b] >= 2:
        tx = F[r] + 2
        if F[r] == G: tx = H
        if F[r] == D and F[b] in (G, H) and abs(R[b] - R[r]) >= 2: tx = G
        ty = R[b] - 2
        def dist(s): return abs(F[s] - tx) + abs(R[s] - ty)
        ks = [k2 for k2, r2 in q.pm if k2 != k and R[k2] >= R[k] and dist(k2) < dist(k)]
        ks = nearest(ks, dist)
        if ks: return '2.10', [q.out(k2, r, mem) for k2 in ks]
    if R[r] < R[k]: return '2.11', wait_below(q, mem)
    return '2.11', down_or_up(q, mem)

# ---------------------------------------------------------------- phase three
def rules_3_3_to_3_6(q, mem):
    m = corner(q, mem)
    if m: return '3.3', m
    o = opposition(q)
    if o:
        return '3.4', [q.out(o[0], q.r, (2, tighten_after_pursuit(q), q.p) if o[1] else mem)]
    if F[q.r] != F[q.b] - 1:
        m = q.rook(F[q.b] - 1, R[q.r], mem)
        if m: return '3.5', m
    return '3.6', wait_below(q, mem)

def phase_three(K, Rk, B, first, p):
    m = mates(K, Rk, B)
    if m: return '3.1', m
    q = Pic(K, Rk, B, p)
    if first:
        m = rule_1_3(K, Rk, B)
        if m: return '3.2', m
        if F[q.k] == C and F[q.b] == B_ and F[q.r] != D:
            m = q.rook(D, R[q.r], (2, False, swap_lr(p)))
            if m: return '3.2 swap', m
    return rules_3_3_to_3_6(q, (3, False, p))

# ---------------------------------------------------------------- phase four
def phase_four(K, Rk, B, p):
    m = mates(K, Rk, B)
    if m: return '4.1', m
    q = Pic(K, Rk, B, p)
    mem = (4, False, p)
    above = R[q.r] > R[q.b]
    if above:
        o = opposition(q, pursuit=False)
        if o: return '4.2', [q.out(o[0], q.r, mem)]
        m = q.rook(FF, 0, mem)
        if m: return '4.3', m
    if R[q.b] - R[q.k] >= 4:
        m = q.king(F[q.k], R[q.k] + 1, mem)
        if m: return '4.4', m
    nm, m = rules_3_3_to_3_6(q, mem)
    if nm == '3.3':
        o = opposition(q)
        if o and not o[1]: m = m + [q.out(o[0], q.r, mem)]
    if nm == '3.4' and F[q.k] == H and F[q.b] == H and F[q.r] == FF:
        m = m + q.rook(G, R[q.r], mem)
    return '4.5:' + nm, m


def rule_moves(white_king, white_rook, black_king, memory=None):
    if memory is None or memory[0] == 1:
        nm, m = phase_one(white_king, white_rook, black_king)
    elif memory[0] == 2:
        nm, m = phase_two(white_king, white_rook, black_king, memory[1], memory[2])
    elif memory[0] == 3:
        nm, m = phase_three(white_king, white_rook, black_king, memory[1], memory[2])
    elif memory[0] == 4:
        nm, m = phase_four(white_king, white_rook, black_king, memory[2])
    else:
        raise ValueError('game over')
    return nm, list(dict.fromkeys(m))
