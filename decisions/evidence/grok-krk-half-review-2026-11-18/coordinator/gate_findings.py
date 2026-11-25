"""Check Grok's stage-one findings on the author's graph (coordinator's own script, written after the stage-one freeze).

Reads target/live/graphs/krk-half.tsv: every state the author's program reaches from a legal start,
with the rule that selects each White move. Uses no program of the reviewer.
"""
import sys, collections
G = sys.argv[1]


def sq(s): return (ord(s[0]) - 97, int(s[1]) - 1)


def parse(fen):
    pos = {}
    for r, row in enumerate(fen.split()[0].split('/')):
        f = 0
        for ch in row:
            if ch.isdigit(): f += int(ch)
            else: pos[ch] = (f, 7 - r); f += 1
    return pos


def attacks(k, s): return max(abs(k[0] - s[0]), abs(k[1] - s[1])) == 1


def cage(K, R, k, ax):
    """ax 1: rank cage, ax 0: file cage. Returns the depth, or None."""
    a, b, c = K[ax], R[ax], k[ax]
    if (a - b) * (c - b) >= 0: return None
    return 8 - b if c > b else b + 1


def approach(R, k, ax):
    """King approach square for rank play (ax 1) or file play (ax 0), or None when it is not defined."""
    o = 1 - ax
    if abs(k[ax] - R[ax]) != 1: return None
    line = R[ax] - (k[ax] - R[ax])
    cross = k[o] + (1 if k[o] <= 3 else -1)
    if not (0 <= line <= 7 and 0 <= cross <= 7): return None
    return (cross, line) if ax == 1 else (line, cross)


nodes, edges = {}, collections.defaultdict(list)
for line in open(G):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'node': nodes[p[1]] = p[5]
    elif p[0] == 'edge': edges[p[1]].append((p[3], p[4], p[5], p[6].split()[0]))
c = collections.Counter(); ex = {}
STAR = {'0.1(1)', '0.1(2)', '0.1(3)', '0.2(1)', '0.2(2)', '0.2(3)'} | {f'2.{d}{n}' for d in 'RF' for n in ('1', '2', '3', '4', '5', '5(1)', '5(2)', '6', '7')}
for n, es in edges.items():
    pos = parse(nodes[n]); K, R, k = pos['K'], pos['R'], pos['k']
    by = collections.defaultdict(set)
    for mv, reply, child, lab in es: by[lab].add(mv)
    if len(by) > 1: c['nodes with more than one rule'] += 1
    for lab, mvs in by.items():
        c['nodes of ' + lab] += 1
        if lab in STAR and len(mvs) != 1: c['starred rule with %d moves: %s' % (len(mvs), lab)] += 1
        if lab[:2] == '2.':
            ax = 1 if lab[2] == 'R' else 0
            if cage(K, R, k, ax) is None: c['no %s cage on the board when %s is used' % ('rank' if ax else 'file', lab)] += 1
        if lab in ('2.R6', '2.F6', '2.R7', '2.F7'):
            ax = 1 if lab[2] == 'R' else 0; a = approach(R, k, ax)
            if a is None: c[lab + ': king approach square not defined'] += 1; ex.setdefault(lab + ' undefined', nodes[n])
            elif lab[3] == '7' and a != K: c[lab + ': king not on the approach square'] += 1
            elif lab[3] == '7': c[lab + ': king already on the approach square'] += 1
            elif lab[3] == '6' and a == K: c[lab + ': king on the approach square but 6 used'] += 1
        if lab == '1.1':
            c['1.1 nodes with %d moves' % len(mvs)] += 1
            if cage(K, R, k, 0) is not None or cage(K, R, k, 1) is not None:
                c['1.1 used with a half cage already on the board'] += 1; ex.setdefault('1.1 with cage', nodes[n])
            for mv in mvs:
                d = sq(mv[2:4])
                if attacks(k, d): c['1.1 move to a square Black attacks (our king guards it)' if attacks(K, d) else '1.1 move to an attacked, unguarded square'] += 1
        if lab == '1.3' and R[0] in (0, 7) and R[1] in (0, 7): c['1.3 used with the rook in a corner'] += 1
        if lab == '1.4' and not (R[0] in (0, 7) and R[1] in (0, 7)): c['1.4 used with the rook not in a corner'] += 1; ex.setdefault('1.4 no corner', nodes[n])
        if lab in ('1.3', '1.4'): c['%s nodes with %d moves' % (lab, len(mvs))] += 1
        if lab == '0.1(2)':
            if R[1] == k[1]: c['0.1 step 2 with the rook on Black king rank'] += 1
            mv = next(iter(mvs)); d = sq(mv[2:4])
            c['0.1 step 2: ' + ('farther' if abs(d[1] - k[1]) > abs(R[1] - k[1]) else 'the other way')] += 1
        if lab == '0.2(2)':
            if R[0] == k[0]: c['0.2 step 2 with the rook on Black king file'] += 1
            mv = next(iter(mvs)); d = sq(mv[2:4])
            c['0.2 step 2: ' + ('farther' if abs(d[0] - k[0]) > abs(R[0] - k[0]) else 'the other way')] += 1
    for mv, reply, child, lab in es:
        d = sq(mv[2:4]); mate = reply == '-'
        if lab in ('2.R4', '2.F4'):
            edge = d[1] in (0, 7) if lab == '2.R4' else d[0] in (0, 7)
            c['%s: check on %s, %s' % (lab, 'the outer line' if edge else 'another line', 'mate' if mate else 'play continues')] += 1
        elif mate: c['mate by ' + lab] += 1
        if lab == '1.1' and not mate:
            p2 = parse(nodes[child])
            if cage(p2['K'], p2['R'], p2['k'], 0) is None and cage(p2['K'], p2['R'], p2['k'], 1) is None:
                c['after 1.1 and Black reply: no half cage'] += 1
        if lab in ('2.R5', '2.F5'):
            if mate: c[lab + ' first check is mate'] += 1
            else:
                p2 = parse(nodes[child]); ax = 1 if lab[2] == 'R' else 0
                c[lab + (': cage of the direction still there after the reply' if cage(p2['K'], p2['R'], p2['k'], ax) is not None else ': cage gone after the reply')] += 1
print('nodes', len(nodes), 'nodes with White moves', len(edges))
for key in sorted(c): print(c[key], key)
print(ex)
