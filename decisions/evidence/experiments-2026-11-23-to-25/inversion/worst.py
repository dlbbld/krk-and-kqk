"""Worst-case length per start in an exported method graph; cycles and dead ends count as no mate.
Usage: python3 worst.py <graph.tsv>"""
import sys, collections
sys.setrecursionlimit(1000000)
INF = float('inf')
nodes = {}; edges = collections.defaultdict(list)
for line in open(sys.argv[1]):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node': nodes[f[1]] = (f[2] == '1', f[5])
    elif f[0] == 'edge': edges[f[1]].append((f[3], f[4], f[5], f[6]))
val = {}; state = {}
def value(n):
    stack = [(n, iter(edges[n]))]; state[n] = 1; best = {n: 0}
    if not edges[n]: val[n] = INF; state[n] = 2; return INF
    while stack:
        node, it = stack[-1]
        for mv, reply, to, label in it:
            if reply == '-': best[node] = max(best[node], 1); continue
            if state.get(to) == 1: best[node] = INF; continue
            if state.get(to) == 2: best[node] = max(best[node], 1 + val[to]); continue
            if not edges[to]: val[to] = INF; state[to] = 2; best[node] = INF; continue
            state[to] = 1; best[to] = 0; stack.append((to, iter(edges[to]))); break
        else:
            stack.pop(); val[node] = best[node]; state[node] = 2
            if stack:
                parent = stack[-1][0]; best[parent] = max(best[parent], 1 + val[node])
    return val[n]
roots = [n for n in nodes if nodes[n][0]]
vals = [value(n) for n in roots]
fin = [v for v in vals if v != INF]
print('starts', len(roots), 'guaranteed mate', len(fin), 'not guaranteed', len(roots) - len(fin), 'longest', max(fin), 'mean', sum(fin)/len(fin) if fin else None)
