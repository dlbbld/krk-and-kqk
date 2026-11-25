"""Where a repeating phase two is left: what White's first move outside it is.
Usage: python3 exits.py <graph.tsv>"""
import sys, collections
nodes={}; edges=collections.defaultdict(list)
for line in open(sys.argv[1]):
    f=line.rstrip('\n').split('\t')
    if f[0]=='node': nodes[f[1]]=(f[2]=='1',f[5],f[6])
    elif f[0]=='edge': edges[f[1]].append((f[3],f[4],f[5],f[6]))
A='2.1 Shrink as much as possible'
def pieces(fen):
    out={}; r=7
    for row in fen.split()[0].split('/'):
        c=0
        for ch in row:
            if ch.isdigit(): c+=int(ch)
            else: out[ch]=(c,r); c+=1
        r-=1
    return out['K'],out['Q'],out['k']
def kd(q,k): return sorted((abs(q[0]-k[0]),abs(q[1]-k[1])))==[1,2]
def corner(k): return k[0] in (0,7) and k[1] in (0,7)
def first(n):
    K,Q,k=pieces(nodes[n][1])
    if not edges[n]: return 'no instructed move'+(' (Black in corner)' if corner(k) else '')
    lab=sorted({l for *_,l in edges[n]})[0]
    if lab.startswith('3.6'): lab+=', queen at knight distance' if kd(Q,k) else ', queen NOT at knight distance'
    return lab
# positions reached by a phase-two move and Black's reply
after=set()
uses=collections.Counter()
for n in nodes:
    for mv,r,to,l in edges[n]:
        if l==A and to!='-': after.add(to)
left=[n for n in after if not any(l==A for *_,l in edges[n])]
print('positions after a phase-two move and reply:',len(after),' phase two goes on:',len(after)-len(left),' phase two is left:',len(left))
c=collections.Counter(first(n) for n in left)
for k_,v in sorted(c.items()): print('  ',v,k_)
bad=[n for n in left if 'NOT' in first(n) or first(n).startswith('no ')]
for n in bad[:4]: print('   example:',nodes[n][1],first(n))
# most phase-two moves in one game
most={}
def m(n):
    stack=[n]; on=set()
    while stack:
        x=stack[-1]; on.add(x)
        todo=[to for mv,r,to,l in edges[x] if to!='-' and to not in most and to not in on]
        if todo: stack.append(todo[0]); continue
        stack.pop(); on.discard(x)
        most[x]=max(((l==A)+(0 if to=='-' else most.get(to,0)) for mv,r,to,l in edges[x]), default=0)
    return most[n]
roots=[n for n in nodes if nodes[n][0]]
print('most phase-two moves in one game, by start:',sorted(collections.Counter(m(n) for n in roots).items()))
print('positions where a phase-two move is played:',len({n for n in nodes if any(l==A for *_,l in edges[n])}),
      ' moves offered:',sorted(collections.Counter(len({mv for mv,r,to,l in edges[n] if l==A}) for n in nodes if any(l==A for *_,l in edges[n])).items()))
