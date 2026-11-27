import sys, collections, pickle, os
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
def load(path):
    nodes = {}; mem = {}; edges = collections.defaultdict(list)
    for line in open(path):
        f = line.rstrip('\n').split('\t')
        if f[0] == 'node': nodes[f[1]] = parse_fen(f[5]); mem[f[1]] = f[6]
        elif f[0] == 'edge': edges[f[1]].append((f[3], f[4], f[5], f[6].split()[0]))
    return nodes, mem, edges
def norm(k, r, b):
    """rank play normalised so that Black's side is up; returns (kx,ky,rx,ry,bx,by) or None"""
    if R(b) > R(r) > R(k): return F(k), R(k), F(r), R(r), F(b), R(b)
    if R(b) < R(r) < R(k): return F(k), 7-R(k), F(r), 7-R(r), F(b), 7-R(b)
    return None
