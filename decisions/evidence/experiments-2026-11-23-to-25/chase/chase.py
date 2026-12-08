"""Facts used by the book's proof that the Knight Follow chase reaches a queen cage lock square.
Usage: python3 chase.py <graph.tsv>   (graph from kqk_daniel --knight-follow graph)"""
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
def cage(k, q, b):
    """(files, ranks, corner) of the quarter cage, walls included, or None"""
    if F(b) == F(q) or R(b) == R(q): return None
    cf = 7 if F(b) > F(q) else 0
    cr = 7 if R(b) > R(q) else 0
    lo_f, hi_f = sorted((F(q), cf)); lo_r, hi_r = sorted((R(q), cr))
    if lo_f <= F(k) <= hi_f and lo_r <= R(k) <= hi_r: return None
    return hi_f-lo_f+1, hi_r-lo_r+1, cr*8+cf
def knight(a, b): return sorted((abs(F(a)-F(b)), abs(R(a)-R(b)))) == [1, 2]
def lock(q, c): return sorted((abs(F(q)-F(c)), abs(R(q)-R(c)))) == [1, 3]
def gap(b, c): return abs(F(b)-F(c)) + abs(R(b)-R(c))
nodes = {}; edges = collections.defaultdict(list)
for line in open(sys.argv[1]):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node': nodes[f[1]] = parse_fen(f[5])
    elif f[0] == 'edge': edges[f[1]].append((f[3], f[4], f[5], f[6].split()[0]))
CH = ('3.1', '3.2', '3.3', '3.4', '3.5', '3.6')
after = collections.Counter(); delta = collections.defaultdict(collections.Counter)
shape = collections.Counter(); replies = collections.Counter(); replykind = collections.Counter()
formula = collections.Counter(); tmin = 99; tmax = 0; entry = collections.Counter()
run = collections.defaultdict(list)   # node -> [(to, is_wait, direction)] over follow/wait edges
chase = collections.defaultdict(set)
for n, es in edges.items():
    k, q, b = nodes[n]
    seen = {}
    for mv, reply, to, rule in es:
        if rule not in CH: continue
        a, t = sq(mv[:2]), sq(mv[2:4])
        k2, q2 = (t, q) if a == k else (k, t)
        be, af = cage(k, q, b), cage(k2, q2, b)
        assert be and af, (S(k), S(q), S(b), mv)
        T0, T1 = be[0]+be[1], af[0]+af[1]
        if (mv, rule) not in seen:
            seen[(mv, rule)] = 1
            kd, lk = knight(q2, b), lock(q2, af[2])
            after[(rule, 'knight distance' if kd else '', 'lock' if lk else '')] += 1
            delta[rule][T1-T0] += 1
            tmin = min(tmin, T1); tmax = max(tmax, T0)
            if kd: formula[T1 - gap(b, af[2])] += 1
            if rule == '3.5': shape[(abs(F(q2)-F(q)), abs(R(q2)-R(q)))] += 1
            if rule == '3.4': shape[('restore inside old cage', be[2] == af[2])] += 1
        if reply != '-':
            chase[n].add(to)
            b2 = sq(reply[2:4])
            if knight(q2, b) and not lock(q2, af[2]):
                d = gap(b2, af[2]) - gap(b, af[2])
                step = (abs(F(b2)-F(b)), abs(R(b2)-R(b)))
                replykind[(d, 'trade' if knight(q2, b2) else 'nearer', step)] += 1
            if rule in ('3.5', '3.6'):
                run[n].append((to, rule == '3.6', (F(q2)-F(q), R(q2)-R(q))))
print('after White move (rule, knight distance, lock):'); [print('  ', k, v) for k, v in sorted(after.items())]
print('cage total change per rule:', {r: dict(c) for r, c in sorted(delta.items())})
print('cage total minus Black gap sum at knight distance:', dict(formula))
print('cage total range in the chase:', tmin, tmax)
print('follow and restore shapes:', dict(shape))
print('Black replies at knight distance (gap change, kind, step):'); [print('  ', k, v) for k, v in sorted(replykind.items(), key=str)]
# longest run of follows and waits; most waits in one run; direction changes
memo = {}
def best(n):
    """(most White moves, most waits) over runs of follows/waits starting at n"""
    if n in memo: return memo[n]
    memo[n] = None
    m = w = 0
    for to, wait, d in run.get(n, ()):
        r = best(to); assert r is not None, 'cycle'
        m = max(m, 1 + r[0]); w = max(w, wait + r[1])
    memo[n] = (m, w); return memo[n]
print('longest run of follows and king waits, most waits in a run:', max(best(n)[0] for n in list(run)), max(best(n)[1] for n in list(run)))
turn = collections.Counter()
for n, lst in run.items():
    for to, wait, d in lst:
        if wait: continue
        for to2, wait2, d2 in run.get(to, ()):
            if not wait2: turn['same direction' if d2 == d else 'other direction'] += 1
            else:
                for to3, wait3, d3 in run.get(to2, ()):
                    if not wait3: turn['after a wait: ' + ('reversed' if (d3[0], d3[1]) == (-d[0], -d[1]) else 'not reversed')] += 1
print('consecutive follows:', dict(turn))
memo2 = {}
def longest(n):
    if n in memo2: return memo2[n]
    memo2[n] = None
    m = 0
    for to in chase.get(n, ()):
        r = longest(to); assert r is not None, 'cycle'
        m = max(m, 1 + r)
    if n in chase and m == 0: m = 1
    memo2[n] = m; return m
vals = {n: longest(n) for n in list(chase)}
top = max(vals.values()); ex = next(n for n, v in vals.items() if v == top)
print('longest chase in White moves:', top, 'e.g. K', S(nodes[ex][0]), 'Q', S(nodes[ex][1]), 'k', S(nodes[ex][2]))
