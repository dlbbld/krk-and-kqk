"""Cage total 6 in the chase: the queen is on a lock square or reaches one with her next move.
Usage: python3 six.py <graph.tsv>"""
import sys, collections
F = lambda s: s & 7
R = lambda s: s >> 3
S = lambda s: 'abcdefgh'[F(s)] + str(R(s)+1)
def parse_fen(fen):
    k = p = b = None
    for i, row in enumerate(fen.split()[0].split('/')):
        f = 0
        for ch in row:
            if ch.isdigit(): f += int(ch); continue
            s = (7-i)*8+f
            if ch == 'K': k = s
            elif ch == 'k': b = s
            else: p = s
            f += 1
    return k, p, b
def sq(name): return (int(name[1])-1)*8 + 'abcdefgh'.index(name[0])
def cage(k, q, b):
    if F(b) == F(q) or R(b) == R(q): return None
    cf = 7 if F(b) > F(q) else 0
    cr = 7 if R(b) > R(q) else 0
    return abs(F(q)-cf)+1, abs(R(q)-cr)+1, cr*8+cf
def off(q, c): return tuple(sorted((abs(F(q)-F(c)), abs(R(q)-R(c)))))
nodes = {}; edges = collections.defaultdict(list)
for line in open(sys.argv[1]):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node': nodes[f[1]] = parse_fen(f[5])
    elif f[0] == 'edge': edges[f[1]].append((f[3], f[4], f[5], f[6].split()[0]))
CH = ('3.1', '3.2', '3.3', '3.4', '3.5', '3.6')
def after(n, mv):
    k, q, b = nodes[n]; a, t = sq(mv[:2]), sq(mv[2:4])
    k2, q2 = (t, q) if a == k else (k, t)
    c = cage(k2, q2, b); return q2, c[0]+c[1], c[2]
stat = collections.Counter(); locktotal = collections.Counter(); corner = collections.Counter()
for n, es in edges.items():
    k, q, b = nodes[n]
    for mv, reply, to, rule in es:
        if rule not in CH: continue
        q2, T, c = after(n, mv)
        if off(q2, c) == (1, 3): locktotal[T] += 1
        if rule == '3.1': corner[(off(b, cage(k, q, b)[2]), off(q2, c))] += 1
        if T != 6 or reply == '-': continue
        if off(q2, c) == (1, 3): stat['total 6: on a lock square'] += 1; continue
        assert off(q2, c) == (2, 2), (S(q2), S(c))
        nxt = [e for e in edges[to] if e[3] in CH]
        assert nxt
        for mv2, reply2, to2, rule2 in nxt:
            q3, T3, c3 = after(to, mv2)
            if off(q3, c3) == (1, 3): stat['total 6, middle square: next move ' + rule2 + ' locks'] += 1; continue
            assert rule2 == '3.6', rule2
            for mv3, reply3, to3, rule3 in [e for e in edges[to2] if e[3] in CH]:
                q4, T4, c4 = after(to2, mv3)
                assert off(q4, c4) == (1, 3), (S(q4), rule3)
                stat['total 6, middle square: king wait, then ' + rule3 + ' locks'] += 1
print(dict(stat)); print('cage total on a lock square:', dict(locktotal)); print('corner finish (Black to corner offset, queen to corner offset):', dict(corner))
