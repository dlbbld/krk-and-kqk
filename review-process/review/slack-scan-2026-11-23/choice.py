"""Choice potential: mean longest game if, at the nodes of one rule, White picked the best
of the moves the method already permits (all other rules stay worst case).
Usage: choice.py graph.tsv"""
import sys, collections
path = sys.argv[1]
nodes = {}; edges = collections.defaultdict(lambda: collections.defaultdict(list)); lab = collections.defaultdict(set)
for line in open(path):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node': nodes[f[1]] = (f[2] == '1', int(f[4]))
    elif f[0] == 'edge':
        edges[f[1]][f[3]].append(f[5]); lab[f[1]].add(f[6].split()[0])
labels = {n: (min(l) if len(l) == 1 else 'CHOICE ' + '/'.join(sorted(l))) for n, l in lab.items()}
order = sorted(nodes, key=lambda n: nodes[n][1])
roots = [n for n in nodes if nodes[n][0]]
def run(rule):
    V = {}
    for n in order:
        vals = [1 + max((0 if t == '-' else V[t]) for t in ts) for ts in edges[n].values()]
        V[n] = min(vals) if (rule == 'ALL' or labels[n] == rule) else max(vals)
    return sum(V[n] for n in roots) / len(roots), max(V[n] for n in roots)
base, bmax = run(None)
print(f'{path}: mean {base:.4f} longest {bmax}')
multi = collections.Counter(labels[n] for n in nodes if len(edges[n]) > 1)
m, mx = run('ALL'); print(f'  best permitted choice everywhere: mean {m:.4f} (saves {base-m:.4f}) longest {mx}')
res = []
for rule in multi:
    m, mx = run(rule); res.append((base - m, rule, mx, multi[rule]))
for s, rule, mx, c in sorted(res, reverse=True):
    print(f'  {rule:28} nodes with a choice {c:7}  best-choice saving {s:7.4f}  longest {mx}')
