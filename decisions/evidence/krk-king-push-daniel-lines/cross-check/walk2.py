import pickle, json, chess, chess.pgn, chess.syzygy
W, B, wlegal, valid = pickle.load(open('my.pkl','rb'))
INF=999
def ix(board):
    wk=board.king(chess.WHITE); bk=board.king(chess.BLACK)
    rs=list(board.pieces(chess.ROOK, chess.WHITE))
    if not rs: return None
    return wk*4096+rs[0]*64+bk
def val(board):
    i=ix(board)
    return int(W[i]) if board.turn==chess.WHITE else int(B[i])
tb=chess.syzygy.open_tablebase('/Users/claudecode/datasets/syzygy')
tbres=json.load(open('/private/tmp/claude-506/s/995144866266/scratchpad/daniel/tb/result.json'))
tbn={n['path']:n for n in tbres['nodes']}
game=chess.pgn.read_game(open('/private/tmp/claude-506/s/995144866266/scratchpad/daniel/lines.pgn'))
mine={}; ends=[]
def rec(node, path):
    b=node.board()
    kids=node.variations
    if not kids:
        ends.append((' '.join(path), b.fen(), b.is_checkmate(), val(b)))
    for k in kids:
        mv=k.move; san=b.san(mv)
        num=b.fullmove_number
        p = path+[(f"{num}." if b.turn==chess.WHITE else "")+san.replace('#','').replace('+','')]
        before=val(b); b2=b.copy(); b2.push(mv)
        after=val(b2)
        if b.turn==chess.WHITE:
            dafter=after+1
            alts=[]; best=INF
            for m in b.legal_moves:
                b3=b.copy(); b3.push(m); v=val(b3)+1
                if v<best: best=v; alts=[b.san(m)]
                elif v==best: alts.append(b.san(m))
            mine[' '.join(p)]=dict(side='white',dtm_before=before,dtm_after=dafter,loss=dafter-before,best=alts)
        else:
            alts=[]; best=-1
            for m in b.legal_moves:
                b3=b.copy(); b3.push(m); v=val(b3) if ix(b3) is not None else INF
                if v>best: best=v; alts=[b.san(m)]
                elif v==best: alts.append(b.san(m))
            mine[' '.join(p)]=dict(side='black',dtm_before=before,dtm_after=after,loss=before-after,best=alts)
        # syzygy cross-check on child position
        if not b2.is_checkmate():
            dtz=tb.probe_dtz(b2)
            mine[' '.join(p)]['syz_dtz_child']=dtz
        rec(k,p)
rec(game,[])
mism=0
for p,m in mine.items():
    t=tbn.get(p.replace(' ', ' '))
    if t is None:
        # tb paths include '#'? try
        t=tbn.get(p+'#')
    if t is None: print('missing in tb', p); continue
    if (t['dtm_before'],t['dtm_after'],t['loss'])!=(m['dtm_before'],m['dtm_after'],m['loss']):
        mism+=1; print('MISMATCH',p,t,m)
print('nodes compared',len(mine),'mismatches',mism)
# syzygy consistency: for black-to-move child after white move, dtz (plies, positive=side to move wins) ; black loses so negative
bad=0
for p,m in mine.items():
    if 'syz_dtz_child' in m:
        d=m['syz_dtz_child']
        # child after white move: black to move, black value v white moves needed -> plies = 2v-1 ; dtz negative
        if m['side']=='white':
            v=m["dtm_after"]-1; exp=-(2*v) if v>0 else 0
        else:
            v=m['dtm_after']; exp=2*v-1
        if d!=exp: bad+=1; print('syz diff',p,d,exp)
print('syzygy diffs',bad)
for e in ends: print(e)
json.dump(mine,open('mine.json','w'),indent=0)
