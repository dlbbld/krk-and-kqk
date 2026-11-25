"""Rule-wise potential: how much shorter the mean longest game over all starts would be
if, at the nodes of ONE rule, White instead played the best move by one-move lookahead
(valued with the method's own fresh-start values).  Usage: potential.py graph.tsv scan.pickle"""
import sys, collections, pickle
sys.setrecursionlimit(1000000)
path, pk = sys.argv[1:3]
rows = pickle.load(open(pk, 'rb'))
edges = collections.defaultdict(list)
for line in open(path):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'edge': edges[f[1]].append((f[5], f[6].split()[0]))
info = {r[0]: r for r in rows}
labels = {}
for n, es in edges.items():
    ls = sorted({l for _, l in es})
    labels[n] = ls[0] if len(ls) == 1 else 'CHOICE ' + '/'.join(ls)
roots = [r[0] for r in rows if r[1]]
base = sum(info[n][2] for n in roots) / len(roots)
order = []      # topological order by original value (children have smaller value)
order = sorted(info, key=lambda n: info[n][2])
def run(rule=None, mates=False):
    V = {}
    for n in order:
        v = 1 + max((0 if t == '-' else V[t]) for t, _ in edges[n])
        r = info[n]
        if rule is not None and labels[n] == rule: v = min(v, r[8])
        if mates and r[10]: v = 1
        V[n] = v
    return sum(V[n] for n in roots) / len(roots), max(V[n] for n in roots)
print(f'{path}: mean {base:.4f}')
m, mx = run(mates=True)
print(f'  if every mate in one were played: mean {m:.4f} (saves {base-m:.4f}), longest {mx}')
res = []
for rule in sorted(set(labels.values())):
    m, mx = run(rule)
    res.append((base-m, rule, mx, sum(1 for n in labels if labels[n] == rule)))
for s, rule, mx, cnt in sorted(res, reverse=True):
    print(f'  {rule:40} nodes {cnt:7}  potential saving {s:7.4f}  longest {mx}')
