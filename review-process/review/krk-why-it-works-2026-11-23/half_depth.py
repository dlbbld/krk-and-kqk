import sys, collections
sys.setrecursionlimit(1000000)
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
nodes = {}; mem = {}; edges = collections.defaultdict(list)
for line in open(sys.argv[1]):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node': nodes[f[1]] = parse_fen(f[5]); mem[f[1]] = f[6]
    elif f[0] == 'edge': edges[f[1]].append((f[3], f[4], f[5], f[6].split()[0]))
def depth(k, r, b):
    """rank cage depth or None"""
    if (R(b) > R(r) > R(k)): return 8 - R(r)
    if (R(b) < R(r) < R(k)): return R(r) + 1
    return None
# rank play only (file play is the mirror image)
stat = collections.defaultdict(collections.Counter)
run = collections.defaultdict(set)
for n, es in edges.items():
    if 'Some(Rank)' not in mem[n] and not any(e[3].startswith('2.R') for e in es): continue
    k, r, b = nodes[n]
    for mv, reply, to, rule in es:
        if not rule.startswith('2.R'): continue
        a, t = sq(mv[:2]), sq(mv[2:4])
        k2, r2 = (t, r) if a == k else (k, t)
        d0 = depth(k, r, b)
        if reply == '-': stat[rule]['mate'] += 1; continue
        b2 = sq(reply[2:4])
        d1 = depth(k2, r2, b2)
        stat[rule][(d0, d1) if (d0 is None or d1 is None) else ('same' if d1 == d0 else 'falls' if d1 < d0 else 'rises')] += 1
        if d0 is not None and d1 == d0: run[n].add((to, rule))
for rule in sorted(stat): print(rule, dict(stat[rule]))
memo = {}
def best(n):
    if n in memo: return memo[n]
    memo[n] = None; m = (0, ())
    for to, rule in run.get(n, ()):
        r = best(to); assert r is not None, 'cycle'
        if 1 + r[0] > m[0]: m = (1 + r[0], (rule, to))
    memo[n] = m; return m
top = max(run, key=lambda n: best(n)[0])
print('longest stretch at one depth:', best(top)[0])
n = top; line = []
while best(n)[0]:
    rule, to = best(n)[1]; k, r, b = nodes[n]; line.append(f'K{S(k)} R{S(r)} k{S(b)} {rule}'); n = to
print('\n'.join(line)); k, r, b = nodes[n]; print(f'K{S(k)} R{S(r)} k{S(b)} end', [e[3] for e in edges[n]][:3])
