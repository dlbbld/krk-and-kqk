"""KRK quarter-board: positions of the pieces in the king rules and the shrink cycle. Usage: python3 quarter2.py <graph.tsv>"""
import sys, collections
sys.setrecursionlimit(1000000)
from graph import *
nodes, mem, edges = load(sys.argv[1])
def cage(k, r, b):
    if F(b) == F(r) or R(b) == R(r): return None
    cf = 7 if F(b) > F(r) else 0; cr = 7 if R(b) > R(r) else 0
    lo_f, hi_f = sorted((F(r), cf)); lo_r, hi_r = sorted((R(r), cr))
    if lo_f <= F(k) <= hi_f and lo_r <= R(k) <= hi_r: return None
    return hi_f-lo_f+1, hi_r-lo_r+1, cr*8+cf
def rel(k, r, b):
    """king and Black relative to the rook, turned so that the cage corner is at +x, +y"""
    sx = 1 if F(b) > F(r) else -1; sy = 1 if R(b) > R(r) else -1
    return ((F(k)-F(r))*sx, (R(k)-R(r))*sy), ((F(b)-F(r))*sx, (R(b)-R(r))*sy)
pos = collections.defaultdict(collections.Counter); pair = collections.Counter(); replies = collections.defaultdict(set)
for n, es in edges.items():
    k, r, b = nodes[n]
    for mv, reply, to, rule in es:
        if rule in ('3.3', '3.4', '3.2', '4.R3', '4.F3'):
            kk, bb = rel(k, r, b)
            if rule == '3.3': pos[rule][('king', kk, 'Black', bb)] += 0; pos[rule][('Black diagonal to rook', bb == (1, 1))] += 1
            if rule == '3.4': pos[rule][('king', kk)] += 1
            if rule in ('4.R3', '4.F3'): replies[(rule, n, mv)].add(reply)
        if rule == '3.2' and reply != '-':
            c0 = cage(k, r, b)
            for mv2, reply2, to2, rule2 in edges[to]:
                assert rule2 == '3.2(2)'
                k2, r2, b2 = nodes[to]; t = sq(mv2[2:4]); c1 = cage(k2, t, b2)
                pair[('smaller' if c1 and c1[0]*c1[1] < c0[0]*c0[1] else 'not smaller', 'same corner' if c1 and c1[2] == c0[2] else 'other corner', 'lines cut', (c0[0]+c0[1]) - (c1[0]+c1[1]))] += 1
for rule in pos: print(rule, {k: v for k, v in pos[rule].items() if v})
print('two-move shrink:', dict(pair))
print('Black replies after the backward step:', collections.Counter(len(v) for v in replies.values()))
# longest stretch of phase three without a completed shrink
memo = {}
def L(n):
    if n in memo: return memo[n]
    memo[n] = -1; m = 0
    for mv, reply, to, rule in edges[n]:
        if rule in ('3.3', '3.4', '3.2') and reply != '-':
            x = L(to); assert x >= 0
            m = max(m, 1 + x)
    memo[n] = m; return m
print('most White moves in phase three before a rook cut:', max(L(n) for n in list(edges)))
# phase three: start sizes, number of cuts
sizes = collections.Counter(); p4 = collections.Counter()
for n, es in edges.items():
    k, r, b = nodes[n]; c = cage(k, r, b)
    if any(e[3] in ('3.1', '3.2', '3.3', '3.4') for e in es) and c: sizes[(c[0], c[1]) if c[0] >= c[1] else (c[1], c[0])] += 1
    if any(e[3][:2] in ('4.') for e in es) and c: p4[(max(c[0], c[1]), min(c[0], c[1]))] += 1
print('phase three cage shapes (longer side, shorter side):', sorted(sizes))
print('phase four cage shapes:', sorted(p4.items()))
