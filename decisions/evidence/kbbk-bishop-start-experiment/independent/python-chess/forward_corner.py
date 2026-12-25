"""Plays out list C of CORNER.md for one square of our king.
python-chess decides legality, attacks, captures, checkmate and stalemate.
usage: forward_corner.py SQUARE [first|last|both|alltie]   -> out/SQUARE.json"""
import sys, os, json, time, pickle, collections
import chess
from chess import square_file as F, square_rank as R
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/out'; os.makedirs(OUT,exist_ok=True)
S=chess.parse_square
def dist2(a,b): return (F(a)-F(b))**2+(R(a)-R(b))**2          # straight line, middle to middle
def near(a,b): return a!=b and max(abs(F(a)-F(b)),abs(R(a)-R(b)))==1
DARK=[s for s in range(64) if (F(s)+R(s))%2==0]; LIGHT=[s for s in range(64) if (F(s)+R(s))%2]
ds=lambda t:frozenset(map(S,t.split()))
LONG=(ds('a1 b2 c3 d4 e5 f6 g7 h8'),ds('a8 b7 c6 d5 e4 f3 g2 h1'))
BES=(ds('a3 b4 c5 d6 e7 f8 c1 d2 e3 f4 g5 h6'),ds('a6 b5 c4 d3 e2 f1 c8 d7 e6 f5 g4 h3'))
ENDS=((S('a1'),S('h8')),(S('a8'),S('h1')))
CEN=ds('d4 e4 d5 e5')
D4,E4,D5,E5=map(S,('d4','e4','d5','e5'))
TRI=[]   # (triangle, far pair, near pair, six squares), as (dark bishop, light bishop)
def tri(k):
    f,r=F(k),R(k)
    if f==r or f+r==7: return None
    if r>f and r>7-f: return (D4,E4),(E5,D5),ds('d7 e7 c8 d8 e8 f8')
    if f>r and f>7-r: return (D4,D5),(E5,E4),ds('g4 g5 h3 h4 h5 h6')
    if r<f and r<7-f: return (E5,D5),(D4,E4),ds('d2 e2 c1 d1 e1 f1')
    return (E5,E4),(D4,D5),ds('b4 b5 a3 a4 a5 a6')
T=[tri(k) for k in range(64)]
def correct(k,d,l):
    t=T[k]
    return t is not None and ((d,l)==t[0] or ((d,l)==t[1] and k in t[2]))
def syms(s):
    f,r=F(s),R(s)
    return [chess.square(a,b) for a,b in ((f,r),(7-f,r),(f,7-r),(7-f,7-r),(r,f),(7-r,f),(r,7-f),(7-r,7-f))]
EXC={}
def exc(k,Ks,b1,others,name):
    for K in Ks.split():
        for o in others:
            for t in zip(syms(S(k)),syms(S(K)),syms(S(b1)),syms(o)): EXC[(t[0],t[1],frozenset(t[2:]))]=name
exc('a1','c1 c2','a2',[s for s in range(64) if (s in DARK)],'drawn')
exc('b1','c3 d1 d2','a1',ds('b3 c4 d5 e6 f7 g8'),'drawn')
exc('a2','a4 b4','b2',ds('c2 d3 e4 f5 g6 h7'),'special')
def board(K,k,d,l,turn):
    b=chess.Board(None)
    b.set_piece_at(K,chess.Piece(chess.KING,True)); b.set_piece_at(k,chess.Piece(chess.KING,False))
    b.set_piece_at(d,chess.Piece(chess.BISHOP,True)); b.set_piece_at(l,chess.Piece(chess.BISHOP,True))
    b.turn=turn; return b
MATE,STALE,TAKE='mate','stale','take'
def replies(K,k,d,l,memo):
    """after our move: MATE, STALE, TAKE, or the tuple of black king squares"""
    key=(k,d,l); v=memo.get(key)
    if v is None:
        b=board(K,k,d,l,chess.BLACK); m=list(b.legal_moves)
        if not m: v=MATE if b.is_checkmate() else STALE
        elif any(b.is_capture(x) for x in m): v=TAKE
        else: v=tuple(x.to_square for x in m)
        memo[key]=v
    return v
def bishop_moves(K,k,d,l):
    b=board(K,k,d,l,chess.WHITE)
    return [(m.from_square,m.to_square) for m in b.legal_moves if m.from_square!=K]
def best(sqs,corner):
    m=min(dist2(s,corner) for s in sqs); return [s for s in sqs if dist2(s,corner)==m]
def rule(k,d,l,rem,variant=''):
    """rem: remaining moves (from,to). returns (rule number, permitted moves)"""
    out=[]
    for c,b in ((0,d),(1,l)):
        if b in LONG[c] and not near(b,k): continue
        to=[t for f,t in rem if f==b]
        if not to: continue
        tier=[t for t in to if t in LONG[c]] or [t for t in to if t in BES[c]] or to
        e0,e1=ENDS[c]; a,z=dist2(e0,k),dist2(e1,k)
        if a!=z: ch=best(tier,e0 if a>z else e1)
        else:
            base=to if variant=='alltie' else tier
            m0=min(dist2(t,e0) for t in base); m1=min(dist2(t,e1) for t in base)
            ch=[]
            if m0<=m1: ch+=best(tier,e0)
            if m1<=m0: ch+=best(tier,e1)
        out+=[(b,t) for t in dict.fromkeys(ch)]
    if out: return 1,out
    ce=[m for m in rem if m[1] in CEN]
    if ce:
        m=max(dist2(t,k) for f,t in ce); return 2,[x for x in ce if dist2(x[1],k)==m]
    return 0,[]
def apply(d,l,m): return (m[1],l) if m[0]==d else (d,m[1])

def solve(edges,done,need_all):
    """edges[p]=list of moves, each a list of successor positions ([] = checkmate).
    need_all: every permitted move must work; else one is enough. returns rank in our moves."""
    rank={p:0 for p in done}; preds=collections.defaultdict(list); cnt={}; left={}; new=[]
    for p,ms in edges.items():
        if p in rank or not ms: continue
        left[p]=len(ms)
        for i,su in enumerate(ms):
            cnt[p,i]=len(su)
            for q in su: preds[q].append((p,i))
            if not su:
                left[p]-=1
                if (left[p]==0 if need_all else True) and p not in rank: rank[p]=1; new.append(p)
    level=0; cur=list(done); nxt=new
    while cur or nxt:
        level+=1; add=[]
        for q in cur:
            for p,i in preds[q]:
                cnt[p,i]-=1
                if cnt[p,i]==0:
                    left[p]-=1
                    if p not in rank and (left[p]==0 or not need_all): rank[p]=level; add.append(p)
        cur=add+(nxt if level==1 else []); 
        if level==1: nxt=[]
    return rank
def build(K,variant=''):
    memo={}; starts=[]; allp=[]; C={}; A={}; ru={}; done=[]; reached_exc=0
    for k in range(64):
        for d in DARK:
            for l in LIGHT:
                if len({K,k,d,l})<4 or not board(K,k,d,l,chess.WHITE).is_valid(): continue
                p=(k,d,l); allp.append(p)
                if (k,K,frozenset((d,l))) not in EXC: starts.append(p)
                rem=[]; am=[]
                for m in bishop_moves(K,k,d,l):
                    nd,nl=apply(d,l,m); r=replies(K,k,nd,nl,memo)
                    if r in (STALE,TAKE): continue
                    rem.append(m); am.append([] if r==MATE else [(x,nd,nl) for x in r])
                if correct(*p): done.append(p); C[p]=A[p]=[]; ru[p]=(9,[]); continue
                n,ms=rule(k,d,l,rem,variant); ru[p]=(n,ms)
                ix={m:s for m,s in zip(rem,am)}
                C[p]=[ix[m] for m in ms]; A[p]=am
    return allp,starts,done,C,A,ru
def fen(K,p,turn=True): return board(K,*p,turn).fen()
def line(K,p,C,ru,rank,longest):
    """a full line as SAN: longest defence (longest) or a line that never leaves the failing set"""
    b=board(K,*p,chess.WHITE); mv=[]; seen=set(); used=[]
    while True:
        if correct(*p): end='correct pair stands'; break
        if p in seen: end='position repeated: '+fen(K,p); break
        seen.add(p)
        if not C[p]: end='no rule gives a move'; break
        if longest: i,q=max(((i,q) for i,s in enumerate(C[p]) for q in (s or [None])),key=lambda t:rank[t[1]] if t[1] else 0)
        else:
            i,q=min(((i,q) for i,s in enumerate(C[p]) for q in s if q not in rank),key=lambda t:0 if not C[t[1]] else 1 if t[1] in seen else 2)
        m=chess.Move(*ru[p][1][i]); assert b.is_legal(m); used.append(ru[p][0]); mv.append(m); b.push(m)
        if q is None: assert b.is_checkmate(); end='checkmate'; break
        m=chess.Move(p[0],q[0]); assert b.is_legal(m) and not b.is_capture(m); mv.append(m); b.push(m); p=q
    r=b.root(); return dict(fen=r.fen(),line=r.variation_san(mv),rules=used,end=end,final=b.fen())
def main(sq,variant=''):
    t0=time.time(); K=S(sq); allp,starts,done,C,A,ru=build(K,variant)
    rC=solve(C,done,True); rA=solve(A,done,False)
    # reachable from counted starts
    seen=set(starts); st=list(starts)
    while st:
        for s in C[st.pop()]:
            for q in s:
                if q not in seen: seen.add(q); st.append(q)
    ss=set(starts); fails=[p for p in starts if p not in rC]; imp=[p for p in starts if p not in rA]
    bad=[p for p in fails if p in rA]
    top=max((p for p in starts if p in rC),key=lambda p:rC[p])
    outside=sorted(seen-ss); 
    res=dict(square=sq,variant=variant,legal=len(allp),starts=len(starts),already=sum(p in set(done) for p in starts),
     succeeds=len(starts)-len(fails),fails=len(fails),impossible=len(imp),impossible_but_C_ok=sum(p in rC for p in imp),
     fails_possible=len(bad),fails_no_move_at_once=sum(not C[p] for p in fails),
     fails_possible_no_move=sum(not C[p] for p in bad),
     hist=dict(sorted(collections.Counter(rC[p] for p in starts if p in rC).items())),
     longest=rC[top],n_choice=sum(len(C[p])>1 for p in seen),rules=dict(collections.Counter(ru[p][0] for p in starts)),
     best_max=max(rA[p] for p in starts if p in rA),
     reached_uncounted=len(outside),reached_uncounted_ex=[fen(K,p) for p in outside[:3]],
     longest_line=line(K,top,C,ru,rC,True),
     impossible_fens=[fen(K,p) for p in imp] if len(imp)<400 else [fen(K,p) for p in imp[:20]],
     fail_lines=[line(K,p,C,ru,rC,False) for p in (sorted(bad,key=lambda p:hash(p))[:8] or fails[:3])],
     seconds=round(time.time()-t0,1))
    json.dump(res,open(f'{OUT}/{sq}{variant}.json','w'),indent=1)
    pickle.dump((K,rC,rA,[p for p in starts]),open(f'{OUT}/{sq}{variant}.pkl','wb'))
    print({a:b for a,b in res.items() if a in('square','variant','legal','starts','already','succeeds','fails','impossible','fails_possible','longest','best_max','reached_uncounted','seconds')},flush=True)
if __name__=='__main__': main(*sys.argv[1:])
