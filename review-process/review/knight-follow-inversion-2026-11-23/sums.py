"""Quarter cage files+ranks before and after every permitted White move of Knight Follow.
Usage: python3 sums.py <graph.tsv>"""
import sys, collections
F = lambda s: s & 7
R = lambda s: s >> 3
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
    """(files, ranks, corner) of the quarter cage, walls included, or None"""
    if F(b) == F(q) or R(b) == R(q): return None
    cf = 7 if F(b) > F(q) else 0
    cr = 7 if R(b) > R(q) else 0
    lo_f, hi_f = sorted((F(q), cf)); lo_r, hi_r = sorted((R(q), cr))
    if lo_f <= F(k) <= hi_f and lo_r <= R(k) <= hi_r: return None
    return hi_f-lo_f+1, hi_r-lo_r+1, cr*8+cf
def valid(q, c):
    return (abs(F(q)-F(c)), abs(R(q)-R(c))) not in ((1,2),(2,1))
nodes = {}; edges = collections.defaultdict(set)
for line in open(sys.argv[1]):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node': nodes[f[1]] = parse_fen(f[5])
    elif f[0] == 'edge': edges[f[1]].add((f[3], f[6]))
stat = collections.defaultdict(lambda: collections.Counter())
examples = {}
inv = collections.Counter(); invsq = collections.Counter()
for n, es in edges.items():
    k, q, b = nodes[n]
    before = cage(k, q, b)
    for mv, label in es:
        a, t = sq(mv[:2]), sq(mv[2:4])
        k2, q2 = (t, q) if a == k else (k, t)
        after = cage(k2, q2, b)
        rule = label.split()[0]
        if before is None or after is None:
            stat[rule]['no cage before' if before is None else 'no cage after'] += 1
            continue
        d = (after[0]+after[1]) - (before[0]+before[1])
        stat[rule]['up' if d > 0 else 'same' if d == 0 else 'down'] += 1
        if before[2] != after[2]: stat[rule]['corner changes'] += 1
        if not valid(q, before[2]): stat[rule]['invalid before'] += 1
        if d > 0: examples.setdefault(rule, (k, q, b, mv, before, after))
        if rule in ('3.2', '3.3'):
            inv[(before[0]+before[1], after[0]+after[1])] += 1
            invsq[(before[0]*before[1], after[0]*after[1])] += 1
S = lambda s: 'abcdefgh'[F(s)] + str(R(s)+1)
for rule in sorted(stat):
    print(rule, dict(stat[rule]))
for rule, (k, q, b, mv, be, af) in sorted(examples.items()):
    print('increase example', rule, 'K', S(k), 'Q', S(q), 'k', S(b), mv, be[:2], '->', af[:2])
print('inversion files+ranks before->after:', sorted(inv.items()))
print('inversion squares saved min/max:', min(a-b for a, b in invsq), max(a-b for a, b in invsq), 'sum drop min/max', min(a-b for a, b in inv), max(a-b for a, b in inv))
