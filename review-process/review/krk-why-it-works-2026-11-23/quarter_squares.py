"""KRK quarter-board: where the pieces stand in phase three and how far the rook cuts. Usage: python3 quarter3.py <graph.tsv>"""
import sys, collections
from graph import *
nodes, mem, edges = load(sys.argv[1])
def rel(k, r, b):
    sx = 1 if F(b) > F(r) else -1; sy = 1 if R(b) > R(r) else -1
    return ((F(k)-F(r))*sx, (R(k)-R(r))*sy), ((F(b)-F(r))*sx, (R(b)-R(r))*sy)
kingsq = collections.Counter(); step = collections.Counter(); cut = collections.Counter(); face = collections.Counter()
for n, es in edges.items():
    k, r, b = nodes[n]
    for mv, reply, to, rule in set((e[0], '', '', e[3]) for e in es):
        a, t = sq(mv[:2]), sq(mv[2:4])
        if rule in ('3.1', '3.2', '3.3', '3.4'):
            kk, bb = rel(k, r, b); kingsq[kk] += 1
            if rule == '3.2':
                sx = 1 if F(b) > F(r) else -1; sy = 1 if R(b) > R(r) else -1
                tt = ((F(t)-F(r))*sx, (R(t)-R(r))*sy)
                on_line = bb[0] == 1 if tt == (1, 0) else bb[1] == 1
                beyond = bb[1] if tt == (1, 0) else bb[0]
                step[(tt, 'Black on the target line' if on_line else 'Black elsewhere', 'lines beyond' , min(beyond, 3))] += 1
        if rule in ('4.R1', '4.F1', '3.1'): cut[(rule, max(abs(F(t)-F(a)), abs(R(t)-R(a))))] += 1
print('king relative to the rook in phase three (corner at +,+):', dict(kingsq))
print('king step onto a target:', dict(step))
print('rook cut distances:', dict(cut))
