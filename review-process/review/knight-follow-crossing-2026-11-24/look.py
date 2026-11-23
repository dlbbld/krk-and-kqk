"""Worst-case value of each permitted White move in given positions.
Usage: python3 look.py <graph.tsv> <fen> [<fen> ...]"""
import sys, collections
nodes={}; edges=collections.defaultdict(lambda: collections.defaultdict(list))
for line in open(sys.argv[1]):
    f=line.rstrip('\n').split('\t')
    if f[0]=='node': nodes[f[1]]=(f[2]=='1',f[5],f[6])
    elif f[0]=='edge': edges[f[1]][f[3]].append((f[4],f[5],f[6]))
val={}
def v(n):
    stack=[n]
    while stack:
        x=stack[-1]; todo=[to for mv in edges[x].values() for r,to,l in mv if r!='-' and to not in val]
        if todo: stack.extend(todo); continue
        stack.pop()
        val[x]=max(max(1 if r=='-' else 1+val[to] for r,to,l in rs) for rs in edges[x].values())
    return val[n]
for fen in sys.argv[2:]:
    for n in nodes:
        if nodes[n][1]==fen and nodes[n][0]:
            print(fen,'value',v(n),{mv:(max(1 if r=='-' else 1+val[to] for r,to,l in rs),rs[0][2]) for mv,rs in edges[n].items()})
