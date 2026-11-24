"""Why a graph fails to mate: positions with no instructed move, and the shortest repeating line.
Usage: python3 stuck.py <graph.tsv>"""
import sys, collections
nodes={}; edges=collections.defaultdict(list)
for line in open(sys.argv[1]):
    f=line.rstrip('\n').split('\t')
    if f[0]=='node': nodes[f[1]]=(f[2]=='1',f[3],f[5],f[6])
    elif f[0]=='edge': edges[f[1]].append((f[3],f[4],f[5],f[6]))
dead=[n for n in nodes if not edges[n]]
print('nodes',len(nodes),'nodes without a move',len(dead),'flagged failed',sum(1 for n in nodes if nodes[n][1]=='1'))
for n in dead[:5]: print('  dead',nodes[n])
# find a shortest cycle through BFS from each node (limit)
best=None
for n in nodes:
    # 2-step and 3-step cycles
    seen={n:None}; frontier=[n]
    for depth in range(1,5):
        nxt=[]
        for x in frontier:
            for mv,r,to,l in edges[x]:
                if r=='-': continue
                if to==n:
                    path=[(x,mv,r,l)]; y=x
                    while seen[y] is not None:
                        py,pm,pr,pl=seen[y]; path.append((py,pm,pr,pl)); y=py
                    path.reverse()
                    if best is None or len(path)<len(best[1]): best=(n,path)
                    break
                if to not in seen: seen[to]=(x,mv,r,l); nxt.append(to)
        frontier=nxt
        if best and len(best[1])<=depth: break
    if best and len(best[1])<=2: break
print('shortest cycle found, White moves:',len(best[1]))
print(' start',nodes[best[0]])
for x,mv,r,l in best[1]: print('  ',nodes[x][2],mv,r,l)
