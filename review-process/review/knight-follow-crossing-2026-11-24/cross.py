"""Compare a crossing-experiment graph with the adopted graph.
Usage: python3 cross.py <adopted.tsv> <experiment.tsv>"""
import sys, collections
sys.setrecursionlimit(1000000)
def load(p):
    nodes={}; edges=collections.defaultdict(lambda: collections.defaultdict(list))
    for line in open(p):
        f=line.rstrip('\n').split('\t')
        if f[0]=='node': nodes[f[1]]=(f[2]=='1',f[5],f[6])
        elif f[0]=='edge': edges[f[1]][f[3]].append((f[4],f[5],f[6]))
    return nodes,edges
def values(nodes,edges,pick):
    val={}
    def v(n):
        if n in val: return val[n]
        stack=[n]
        while stack:
            x=stack[-1]; todo=[to for mv in edges[x].values() for r,to,l in mv if r!='-' and to not in val]
            if todo: stack.extend(todo); continue
            stack.pop()
            if x in val: continue
            per=[max(1 if r=='-' else 1+val[to] for r,to,l in rs) for rs in edges[x].values()]
            val[x]=pick(per)
        return val[n]
    return {n:v(n) for n in nodes if nodes[n][0]}
def show(name,d):
    m=max(d.values()); print(name,'longest',m,'mean',round(sum(d.values())/len(d),4),'starts at longest',sum(1 for x in d.values() if x==m))
    return m
an,ae=load(sys.argv[1]); xn,xe=load(sys.argv[2])
aw=values(an,ae,max); xw=values(xn,xe,max); xb=values(xn,xe,min); ab=values(an,ae,min)
show('adopted, every permitted choice',aw); show('adopted, best permitted choice',ab)
m=show('experiment, every permitted choice',xw); show('experiment, best permitted choice',xb)
key=lambda nodes:{(nodes[n][1],nodes[n][2]):n for n in nodes}
ak=key(an); xk=key(xn)
shorter=sum(1 for n in xn if xn[n][0] and xw[n]<aw[ak[(xn[n][1],xn[n][2])]]); longer=sum(1 for n in xn if xn[n][0] and xw[n]>aw[ak[(xn[n][1],xn[n][2])]])
print('starts shorter',shorter,'longer',longer,'of',len(xw))
bs=sum(1 for n in xn if xn[n][0] and xb[n]<ab[ak[(xn[n][1],xn[n][2])]]); bl=sum(1 for n in xn if xn[n][0] and xb[n]>ab[ak[(xn[n][1],xn[n][2])]])
print('best choice: starts shorter',bs,'longer',bl)
new=0; states=0; ex=[]
for k,n in xk.items():
    if k not in ak: continue
    a=set(ae[ak[k]]); x=set(xe[n]); d=x-a
    if d:
        states+=1; new+=len(d)
        if len(ex)<6: ex.append((k[0],sorted(a),sorted(x),next(iter(xe[n][next(iter(d))]))[2]))
print('shared states with a new move',states,'new moves',new,'states only in experiment',sum(1 for k in xk if k not in ak))
for e in ex: print(e)
print('a start at the longest:',[xn[n][1] for n in xn if xn[n][0] and xw[n]==m][:3])
