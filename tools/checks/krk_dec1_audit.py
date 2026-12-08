if __package__:
 from . import active_krk_probe as p
else:
 import active_krk_probe as p
from collections import deque, Counter
import chess
from graphlib import TopologicalSorter
def audit():
 root=(p.key(p.start),'open')
 todo=deque([root]);seen={root};edges={};counts=Counter();examples={};labels=Counter()
 while todo:
  n=todo.popleft();k,ph=n;w,r,b,t=k
  if t:
   children=p.choose(k,ph);assert children
  else:
   children=[(m,kk,ph,'black') for m,kk,_,_ in p.group(k)]
   assert children or p.board(k).is_checkmate()
  edges[n]=[]
  for m,kk,pp,why in children:
   assert kk
   lab=(ph,why)
   counts[lab]+=1
   if lab not in examples:examples[lab]=(k,m)
   if why=='force mate next':labels[(p.X(b)-p.X(w),p.Y(b)-p.Y(w),p.X(r)-p.X(b),p.X(m.to_square)-p.X(b),p.Y(m.to_square)-p.Y(r))]+=1
   u=kk,pp
   edges[n].append((m,u))
   if u not in seen:seen.add(u);todo.append(u)
 print(counts)
 for lab,(k,m) in examples.items():print(lab,p.board(k).board_fen(),p.board(k).san(m))
 print(labels)
 order=TopologicalSorter({n:[u for _,u in us] for n,us in edges.items()}).static_order()
 vals={};best={}
 for n in order:
  if not edges[n]:vals[n]=0;continue
  best[n]=max(edges[n],key=lambda z:vals[z[1]])
  vals[n]=int(n[0][3])+vals[best[n][1]]
 br=edges[root][0][1];print('by first black reply incl move 1',[(p.board(br[0]).san(m),1+vals[u]) for m,u in edges[br]])
 print('different phases on original board',[x[1] for x in edges if x[0]==root[0]])
 return edges,vals
if __name__=='__main__':
 import sys
 p.args = sys.argv[1:] or p.args
 audit()
