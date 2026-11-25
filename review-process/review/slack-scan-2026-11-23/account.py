"""Where the moves go: for every start follow one longest permitted line and book, per rule,
loss = 1 + DTM(next position) - DTM(position).  Sum over rules = mean longest game - mean exact distance to mate.
Usage: account.py graph.tsv dtm.pickle"""
import sys, pickle, collections
from scan import parse_fen
path, dp = sys.argv[1:3]
D = pickle.load(open(dp, 'rb'))
nodes = {}; edges = collections.defaultdict(list)
for line in open(path):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node': nodes[f[1]] = (f[2] == '1', int(f[4]), parse_fen(f[5]))
    elif f[0] == 'edge': edges[f[1]].append((f[5], f[6].split()[0]))
# per node: the worst edge and its loss; then accumulate along the worst line by dynamic programming
order = sorted(nodes, key=lambda n: nodes[n][1])
acc = {}        # node -> Counter of loss by rule along its longest line
cnt = {}
for n in order:
    v = nodes[n][1]; best = None
    for t, lab in edges[n]:
        tv = 0 if t == '-' else nodes[t][1]
        if tv == v - 1: best = (t, lab); break
    t, lab = best
    d0 = D[nodes[n][2]]; d1 = 0 if t == '-' else D[nodes[t][2]]
    a = dict(acc[t]) if t != '-' else {}
    c = dict(cnt[t]) if t != '-' else {}
    a[lab] = a.get(lab, 0) + 1 + d1 - d0
    c[lab] = c.get(lab, 0) + 1
    acc[n] = a; cnt[n] = c
roots = [n for n in nodes if nodes[n][0]]
tot = collections.Counter(); moves = collections.Counter()
for n in roots:
    for k, x in acc[n].items(): tot[k] += x
    for k, x in cnt[n].items(): moves[k] += x
N = len(roots)
mv = sum(nodes[n][1] for n in roots)/N; md = sum(D[nodes[n][2]] for n in roots)/N
print(f'{path}: mean longest game {mv:.4f}, mean exact distance {md:.4f}, slack {mv-md:.4f}')
print(f'  {"rule":10} {"moves per start":>16} {"moves lost per start":>22} {"lost per move":>14}')
for k, x in sorted(tot.items(), key=lambda kv: -kv[1]):
    print(f'  {k:10} {moves[k]/N:16.3f} {x/N:22.3f} {x/moves[k]:14.3f}')
