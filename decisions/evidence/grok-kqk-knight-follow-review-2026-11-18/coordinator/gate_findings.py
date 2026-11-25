"""Check Grok's stage-one findings on the author's graph (coordinator's own script, written after the stage-one freeze).

Reads target/live/graphs/kqk-knight-follow.tsv: every state the author's program reaches from a legal start,
with the rule that selects each White move.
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
def knight(a, b): return sorted((abs(a[0]-b[0]), abs(a[1]-b[1]))) == [1, 2]
nodes, labels, moves = {}, collections.defaultdict(set), collections.defaultdict(set)
for line in open(G):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'node': nodes[p[1]] = (p[5], p[6])
    elif p[0] == 'edge': labels[p[1]].add(p[6][:3]); moves[p[1]].add(p[3])
print('nodes', len(nodes), 'nodes with White moves', len(labels))
print('nodes with more than one rule label:', sum(1 for v in labels.values() if len(v) > 1))
c = collections.Counter(); ex = {}
for n, labs in labels.items():
    lab = next(iter(labs)); pos = parse(nodes[n][0]); Q, K, k = pos['Q'], pos['K'], pos['k']
    c['label ' + lab] += 1
    corner = k[0] in (0, 7) and k[1] in (0, 7)
    c32 = Q[1] in (0, 7) and knight(Q, k)
    c33 = Q[0] in (0, 7) and knight(Q, k)
    if lab.startswith('3'):
        if lab > '3.1' and corner: c['3.1 condition true, other phase-three rule used'] += 1; ex.setdefault('a', nodes[n])
        if lab > '3.2' and not corner and c32: c['3.2 condition true, later rule used'] += 1; ex.setdefault('b', nodes[n])
        if lab > '3.3' and not corner and not c32 and c33: c['3.3 condition true, later rule used'] += 1; ex.setdefault('c', nodes[n])
        if lab == '3.2':
            c['3.2 nodes with %d moves' % len(moves[n])] += 1
            if Q[0] in (0, 7): c['3.2 with the queen in a corner'] += 1
        if lab == '3.3': c['3.3 nodes with %d moves' % len(moves[n])] += 1
        if lab == '3.1': c['3.1 nodes with %d moves' % len(moves[n])] += 1
    if lab == '4.1': c['4.1 nodes with %d moves' % len(moves[n])] += 1
    # 2x2 block: queen diagonally next to a corner
    if (Q[0] in (1, 6)) and (Q[1] in (1, 6)): c['queen diagonally next to a corner (any rule)'] += 1
for key in sorted(c): print(c[key], key)
print(ex)
# Two-by-two block (Grok's second finding): the queen diagonally next to the corner that holds Black's king.
two = sum(1 for n in nodes if (lambda p: p['k'][0] in (0, 7) and p['k'][1] in (0, 7) and abs(p['Q'][0]-p['k'][0]) == 1 and abs(p['Q'][1]-p['k'][1]) == 1)(parse(nodes[n][0])))
print(two, 'nodes with a two-by-two block and White to move')
