"""Shrink moves per game in a graph: the most 2.1 moves on any one line, and where they occur.
Usage: python3 shrinks.py <graph.tsv>"""
import sys, collections, chess
nodes={}; edges=collections.defaultdict(list)
for line in open(sys.argv[1]):
    f=line.rstrip('\n').split('\t')
    if f[0]=='node': nodes[f[1]]=(f[2]=='1',f[5],f[6])
    elif f[0]=='edge': edges[f[1]].append((f[3],f[4],f[5],f[6]))
A='2.1 Shrink as much as possible'
most={}
def m(n):
    stack=[n]
    while stack:
        x=stack[-1]; todo=[to for mv,r,to,l in edges[x] if r!='-' and to not in most]
        if todo: stack.extend(todo); continue
        stack.pop()
        most[x]=max(((l==A)+(0 if r=='-' else most[to]) for mv,r,to,l in edges[x]), default=0)
    return most[n]
roots=[n for n in nodes if nodes[n][0]]
dist=collections.Counter(m(n) for n in roots)
print('most shrink moves on one line, by start:',sorted(dist.items()))
def kd(fen):
    b=chess.Board(fen); q=b.pieces(chess.QUEEN,True).pop(); k=b.king(False)
    d=(abs(chess.square_file(q)-chess.square_file(k)),abs(chess.square_rank(q)-chess.square_rank(k)))
    return d in ((1,2),(2,1)), chess.square_file(k) in (0,7) and chess.square_rank(k) in (0,7)
st=[n for n in nodes if any(l==A for mv,r,to,l in edges[n])]
c=collections.Counter(kd(nodes[n][1]) for n in st)
print('states where the shrink is played',len(st),'(queen at knight distance, Black in corner):',dict(c))
ex=[n for n in roots if most[n]==max(dist)][:1]
print('a start with the most shrinks:',nodes[ex[0]][1])
