import sys, chess, json, pickle
sys.path.insert(0, '/Users/claudecode/krk-and-kqk/tools/checks')
import krk_king_pursuit_all_starts as K
starts, length, used = K.solve()
pickle.dump(length, open('len.pkl','wb'))
def trace(fen):
    b = chess.Board(fen); s = K.state_of(b, None); out=[]
    while True:
        k,r,bl,p = s
        rule, perm = K.rule_moves(k,r,bl,p)
        av = K.moves(k,r,bl)
        cands=[]
        for nk,nr,np_ in perm:
            reps=av[nk,nr]
            v = 1 if reps==[] else 1+max(length[(nk,nr,x,np_)] for x in reps)
            cands.append((v,nk,nr,np_))
        v,nk,nr,np_=max(cands, key=lambda c:c[0])
        mv = chess.Move(k if nk!=k else r, nk if nk!=k else nr)
        san=b.san(mv); b.push(mv)
        reps=av[nk,nr]
        if not reps: out.append((san,rule,None,np_)); break
        rep=max(reps,key=lambda x:length[(nk,nr,x,np_)])
        bm=chess.Move(bl,rep); bsan=b.san(bm); b.push(bm)
        out.append((san,rule,bsan,np_))
        s=(nk,nr,rep,np_)
    return out
for fen in ["2R5/8/8/8/8/k7/8/1K6 w - - 8 5","2R5/8/8/8/1k6/8/8/1K6 w - - 8 5"]:
    t=trace(fen)
    first=next(i for i,x in enumerate(t) if x[3] is not None)
    print(len(t)+4, 'phase two from move', 5+first, 'count', len(t)-first, )
    for i,x in enumerate(t): print(5+i, x[0], x[1], x[2], x[3])
