import chess, collections, functools, sys
from chess import square_file as X, square_rank as Y, square_name as N
args=['guard','entrywait','formed','opposed','allshr']
# An experimental study orientation: rook wall left of Black, aim for rank eight.
start=chess.Board('8/8/8/3k4/1K6/8/8/1R6 w - - 0 1')
def square(x,y):
 return x+8*y if 0<=x<8 and 0<=y<8 else -100
def dist(a,b):
 return max(abs(X(a)-X(b)),abs(Y(a)-Y(b)))
def md(a,b):
 return abs(X(a)-X(b))+abs(Y(a)-Y(b))
def board(k):
 w,r,b,turn=k
 q=chess.Board.empty()
 for s,p in ((w,'K'),(r,'R'),(b,'k')):
  q.set_piece_at(s,chess.Piece.from_symbol(p))
 q.turn=turn
 return q
def key(q):
 return (q.king(1),next(iter(q.pieces(chess.ROOK,1))),q.king(0),q.turn)
@functools.lru_cache(None)
def group(k):
 q=board(k);w,r,b,t=k
 results=[]
 for m in q.legal_moves:
  q.push(m)
  if q.piece_type_at(r if m.from_square!=r else m.to_square)==chess.ROOK:
   results.append((m,key(q),q.is_checkmate(),q.is_stalemate()))
  else:results.append((m,None,False,False))
  q.pop()
 return results
def admissible(k):
 return [(m,kk,mate) for m,kk,mate,st in group(k) if kk and not st and (mate or not any(t[1] is None for t in group(kk)))]
def choose(k,phase):
 w,r,b,t=k
 moves=admissible(k)
 def select(mv,why,ph=phase):
  def newphase(kk):
   if ph!='entry' or 'formed' not in args:return ph
   a,z,d,_=kk
   if X(a)>X(z) and Y(a)>=Y(z) and X(a)==X(d) and Y(a)==Y(d)-2:return 'active'
   return ph
  return [(m,kk,newphase(kk),why) for m,kk,_ in moves if m in mv]
 def pick(rows,score,reason,p=phase):
  if not rows:return []
  hi=max(score(m) for m in rows)
  return select([m for m in rows if score(m)==hi],reason,p)
 def dest(a,d):
  return chess.Move(a,d) if d>=0 else None
 win=[m for m,kk,mate in moves if mate]
 if win:return select(win,'mate')
 if phase=='open':return select([dest(r,chess.B3)],'study first move','entry')
 wm=[m for m,_,_ in moves if m.from_square==w]
 rm=[m for m,_,_ in moves if m.from_square==r]
 # Geometric quarter north-east of rook. Restrict shrink to preserve that corner.
 def shrink(m):
  z=m.to_square
  return X(r)<=X(z)<X(b) and Y(r)<=Y(z)<Y(b) and (X(z)>X(r) or Y(z)>Y(r))
 def area(s):return (7-X(s))*(7-Y(s))
 def stable(kk):
  return all(bb is not None and X(bb[2])>X(kk[1]) and Y(bb[2])>Y(kk[1]) for _,bb,_,_ in group(kk))
 shr=[m for m,kk,_ in moves if m.from_square==r and shrink(m) and stable(kk)]
 T=square(X(b),Y(b)-2)
 def nearT(s):
  return max(abs(X(s)-X(b)),abs(Y(s)-(Y(b)-2))),abs(X(s)-X(b))+abs(Y(s)-(Y(b)-2))
 # Step into active play when the king has reached the rook rank or crossed it on the cage side.
 if phase=='entry' and 'formed' not in args and X(w)>X(r) and Y(w)>=Y(r) and Y(w)<=Y(b)-2:phase='active'
 if phase=='entry' and 'opposed' in args and X(w)>X(r) and Y(w)>=Y(r) and w==T:phase='active'
 if phase=='entry':
  go=pick([m for m in shr if 'guard' not in args or dist(m.to_square,w)==1],lambda m:0 if 'allshr' in args else -area(m.to_square),'entry shrink',phase)
  if go:return go
  # Can a king step immediately occupy the opposition square? Otherwise approach it,
  # keeping Black behind both walls on its next turn.
  candidates=[m for m,kk,_ in moves if m.from_square==w and stable(kk)]
  go=pick([m for m in candidates if nearT(m.to_square)<nearT(w)],lambda m:tuple(-v for v in nearT(m.to_square)),'approach',phase)
  if go:return go
  if 'entrywait' not in args:return []
 # c-file represents the left wall. In the active play the back rank needs special treatment.
 if X(b)==7 and Y(b)==7:
  z=chess.G6
  if dest(w,z) in wm:return select([dest(w,z)],'corner',phase)
 if T>=0 and dest(w,T) in wm and (Y(T)>Y(w) or (Y(T)==Y(w) and X(T)>X(w))):
  return select([dest(w,T)],'take opposition',phase)
 # When the king has reached rank eight, cut on the far side if that leaves just
 # the square ahead of our king, ready for rook mate. Same test works elsewhere.
 if Y(b)==7:
  forcing=[]
  for m,kk,_ in moves:
   if m.from_square!=r:continue
   replies=group(kk)
   if replies and all(nk and any(p[2] for p in group(nk)) for _,nk,_,_ in replies):
    forcing.append(m)
  if forcing:return select(forcing,'force mate next',phase)
 filecuts=[m for m in shr if Y(m.to_square)==Y(r)]
 go=pick(filecuts,lambda m:X(m.to_square),'cut file',phase)
 if go:return go
 # Waiting move on the rook file, one square back, or forward if on rank one.
 wait=dest(r,square(X(r),Y(r)-1 if Y(r)>0 else 1))
 return select([wait],'rook wait',phase)
def run(k,phase):
 start=(k,phase)
 pred={start:None}; todo=collections.deque([start]); edges={};fail=[]; roles=collections.Counter()
 while todo:
  n=todo.popleft();k,p=n
  if k[3]:
   al=choose(k,p)
   if not al:fail.append((n,'no move'))
  else:
   al=[(m,kk,p,'Black') for m,kk,_,_ in group(k)]
   if not al and not board(k).is_checkmate():fail.append((n,'stalemate'))
  edges[n]=[]
  for m,kk,pp,why in al:
   if kk is None:fail.append((n,'rook capture'));continue
   u=(kk,pp);roles[why]+=1
   edges[n].append((m,u,why))
   if u not in pred:
    pred[u]=(n,m,why);todo.append(u)
 def trace(n):
  path=[]
  while pred[n]:
   n,m,why=pred[n];path.append(m)
  return list(reversed(path))
 import graphlib
 ts=graphlib.TopologicalSorter({n:[u for _,u,_ in us] for n,us in edges.items()})
 print('start/states/edges/mates/deadends',start,len(edges),sum(map(len,edges.values())),sum(not v and not n[0][3] and board(n[0]).is_checkmate() for n,v in edges.items()),len(fail))
 for n,why in fail[:6]:
  print(why,n[1],board(n[0]).fen(),board(start[0]).variation_san(trace(n)))
 try:order=list(ts.static_order())
 except graphlib.CycleError as e:
  cc=list(reversed(e.args[1]))
  print('CYCLE path',board(start[0]).variation_san(trace(cc[0])),'cycle',board(cc[0][0]).variation_san([next(m for m,u,_ in edges[a] if u==b) for a,b in zip(cc,cc[1:])]))
  return
 if fail:return
 val={}; line={}
 for n in order:
  vs=edges[n]
  if vs:
   m,u,_=max(vs,key=lambda item:val[item[1]])
   val[n]=val[u]+1;line[n]=(m,u)
  else:val[n]=0
 n=start;ms=[]
 while n in line:
  m,n=line[n];ms.append(m)
 print('max white moves',(val[start]+1)//2,board(start[0]).variation_san(ms))
if __name__=='__main__':
 args=sys.argv[1:] or args
 run(key(start),'open')
 b=chess.Board('8/8/8/3k4/8/2RK4/8/8 b - - 0 7')
 run(key(b),'active')
