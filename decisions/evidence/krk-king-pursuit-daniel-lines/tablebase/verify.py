import pickle, random, chess
W,B=pickle.load(open('tb.pkl','rb'))
def idx(b):
    if len(b.piece_map())!=3: return None
    return b.king(chess.WHITE)*4096+b.king(chess.BLACK)*64+list(b.pieces(chess.ROOK,chess.WHITE))[0]
def val(b):
    i=idx(b)
    if i is None: return None
    return W[i] if b.turn else B[i]
random.seed(1); bad=0; n=0
for _ in range(40000):
    wk,bk,wr=random.sample(range(64),3)
    for turn in (True,False):
        b=chess.Board(None); b.set_piece_at(wk,chess.Piece(chess.KING,True)); b.set_piece_at(bk,chess.Piece(chess.KING,False)); b.set_piece_at(wr,chess.Piece(chess.ROOK,True)); b.turn=turn
        if not b.is_valid(): continue
        n+=1
        v=val(b)
        if turn:
            ch=[]
            for m in b.legal_moves:
                b.push(m); ch.append(val(b)); b.pop()
            ws=[x for x in ch if x is not None]
            exp=1+min(ws) if ws else None
        else:
            if b.is_checkmate(): exp=0
            elif b.is_stalemate(): exp=None
            else:
                ch=[]
                for m in b.legal_moves:
                    b.push(m); ch.append(val(b)); b.pop()
                exp=None if any(x is None for x in ch) else max(ch)
        if exp!=v: bad+=1
print('checked',n,'mismatch',bad)
