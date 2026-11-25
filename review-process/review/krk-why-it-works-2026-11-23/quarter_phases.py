"""KRK quarter-board: facts for the book's proof. Usage: python3 quarter1.py <graph.tsv>"""
import sys, collections
sys.setrecursionlimit(1000000)
from graph import *
nodes, mem, edges = load(sys.argv[1])
def cage(k, r, b):
    """(files, ranks, corner) of the quarter cage or None"""
    if F(b) == F(r) or R(b) == R(r): return None
    cf = 7 if F(b) > F(r) else 0; cr = 7 if R(b) > R(r) else 0
    lo_f, hi_f = sorted((F(r), cf)); lo_r, hi_r = sorted((R(r), cr))
    if lo_f <= F(k) <= hi_f and lo_r <= R(k) <= hi_r: return None
    return hi_f-lo_f+1, hi_r-lo_r+1, cr*8+cf
def after(n, mv):
    k, r, b = nodes[n]; a, t = sq(mv[:2]), sq(mv[2:4])
    return (t, r, b) if a == k else (k, t, b)
P3 = ('3.1', '3.2', '3.2(2)', '3.3', '3.4'); P4 = ('4.R1', '4.R2', '4.R3', '4.R4', '4.F1', '4.F2', '4.F3', '4.F4')
stat = collections.defaultdict(collections.Counter); nxt = collections.defaultdict(collections.Counter)
for n, es in edges.items():
    k, r, b = nodes[n]
    for mv, reply, to, rule in es:
        if rule not in P3 + P4: continue
        c0, c1 = cage(k, r, b), cage(*after(n, mv))
        s0 = c0 and c0[0]*c0[1]; s1 = c1 and c1[0]*c1[1]
        key = 'no cage before' if c0 is None else 'no cage after' if c1 is None else 'smaller' if s1 < s0 else 'same' if s1 == s0 else 'larger'
        stat[rule][key] += 1
        if c0 and c1 and c0[2] != c1[2]: stat[rule]['corner changes'] += 1
        if c1 and min(c1[0], c1[1]) == 2 and rule in P3: stat[rule]['one line after'] += 1
        if reply != '-':
            for e in edges[to]: nxt[rule][e[3]] += 1
for rule in P3 + P4: print(rule, dict(stat[rule]))
print('next White rule after each rule:')
for rule in P3 + P4: print('  ', rule, dict(nxt[rule]))
def longest(rules, stop=()):
    memo = {}
    def L(n):
        if n in memo: return memo[n]
        memo[n] = -1; m = 0
        for mv, reply, to, rule in edges[n]:
            if rule in rules and reply != '-':
                x = L(to); assert x >= 0, 'cycle'
                m = max(m, 1 + x)
            elif rule in rules: m = max(m, 1)
        memo[n] = m; return m
    top = max(edges, key=L)
    return L(top), top
for name, rules in (('phase three', P3), ('phase four', P4), ('phase three without a shrink', ('3.3', '3.4')), ('phase four king moves in a row', ('4.R3', '4.R4', '4.F3', '4.F4')),
                    ('phase five', ('5.R1', '5.R2', '5.R2(2)', '5.F1', '5.F2', '5.F2(2)')), ('phases one and two', tuple(r for r in {e[3] for es in edges.values() for e in es} if r[0] in '12'))):
    l, top = longest(rules); k, r, b = nodes[top]
    print(name, 'longest', l, 'from', 'K'+S(k), 'R'+S(r), 'k'+S(b))
