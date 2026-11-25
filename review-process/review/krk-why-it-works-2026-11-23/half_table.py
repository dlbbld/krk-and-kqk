import sys, collections
sys.setrecursionlimit(1000000)
from graph import *
nodes, mem, edges = load(sys.argv[1])
ST = ('2.R2', '2.R3', '2.R6', '2.R7')
memo = {}
def L(n):
    if n in memo: return memo[n]
    memo[n] = -1; m = 0
    for mv, reply, to, rule in edges[n]:
        if rule in ST and reply != '-':
            x = L(to); assert x >= 0
            m = max(m, 1 + x)
    memo[n] = m; return m
tab = collections.defaultdict(int); tab2 = collections.defaultdict(int); cnt = collections.Counter()
for n, es in edges.items():
    if not any(e[3].startswith('2.R') for e in es): continue
    if any(e[3].startswith('2.R5(') for e in es): continue
    g = norm(*nodes[n])
    if g is None: continue
    kx, ky, rx, ry, bx, by = g
    up = by - ry - 1
    t = bx + 1 if bx <= 3 else bx - 1
    v = ry - 1 - ky; h = abs(kx - t)
    l = L(n)
    att = max(abs(rx - bx), abs(ry - by)) <= 1
    tab[(up, v, h)] = max(tab[(up, v, h)], l)
    tab2[(up, max(v, h), att, min(bx, 7-bx))] = max(tab2[(up, max(v, h), att, min(bx, 7-bx))], l)
print('up=0: rows v, cols h -> longest remaining stretch')
for v in range(7): print(v, [tab.get((0, v, h), '-') for h in range(7)])
print('up=1:')
for v in range(7): print(v, [tab.get((1, v, h), '-') for h in range(7)])
print('up=0 by D=max(v,h), rook attacked, Black distance to nearer edge file:')
for D in range(7):
    print(D, {(att, e): tab2.get((0, D, att, e)) for att in (False, True) for e in range(4) if (0, D, att, e) in tab2})
