import sys, collections
sys.setrecursionlimit(1000000)
def load(path):
    nodes={}; edges=collections.defaultdict(list)
    for line in open(path):
        f=line.rstrip('\n').split('\t')
        if f[0]=='node':
            nodes[f[1]]=(f[2]=='1', int(f[4]), f[5], f[6])
        elif f[0]=='edge':
            edges[f[1]].append((f[3], f[4], f[5], f[6]))
    return nodes, edges
def longest(nodes, edges):
    val={}; state={}
    order=[]
    for start in nodes:
        if start in val: continue
        stack=[(start,0)]
        state[start]=1
        while stack:
            n,i=stack[-1]
            es=edges.get(n,[])
            if not es: raise SystemExit(f'dead end {nodes[n]}')
            if i<len(es):
                stack[-1]=(n,i+1)
                t=es[i][2]
                if t=='-': continue
                if state.get(t)==1: raise SystemExit(f'cycle at {nodes[t]}')
                if t not in val:
                    state[t]=1; stack.append((t,0))
            else:
                val[n]=1+max(0 if e[2]=='-' else val[e[2]] for e in es)
                state[n]=2; stack.pop()
    return val
if __name__=='__main__':
    base=None
    for path in sys.argv[1:]:
        nodes,edges=load(path)
        val=longest(nodes,edges)
        bad=sum(1 for n in nodes if val[n]!=nodes[n][1])
        roots={nodes[n][2]:val[n] for n in nodes if nodes[n][0]}
        if base is None: base=roots
        d=[base[f]-roots[f] for f in base]
        rules=collections.Counter()
        print(f'{path}: starts {len(roots)} max {max(roots.values())} mean {sum(roots.values())/len(roots):.4f} value-mismatch {bad} | vs first: shorter {sum(x>0 for x in d)} equal {sum(x==0 for x in d)} longer {sum(x<0 for x in d)} best {max(d)} worst {-min(d)} meandiff {sum(d)/len(d):.4f}')
