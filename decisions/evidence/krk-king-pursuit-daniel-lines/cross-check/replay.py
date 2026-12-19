import sys, chess, chess.pgn, pickle
sys.path.insert(0, '/Users/claudecode/krk-and-kqk/tools/checks')
import krk_king_pursuit_all_starts as K
length=pickle.load(open('len.pkl','rb'))
game=chess.pgn.read_game(open('/private/tmp/claude-506/s/995144866266/scratchpad/daniel/lines.pgn'))
rows=[]
def rec(node, push, path):
    b=node.board()
    for v in node.variations:
        mv=v.move; san=b.san(mv)
        if b.turn==chess.WHITE:
            k,r,bl,_=K.state_of(b,push)
            rule,perm=K.rule_moves(k,r,bl,push)
            after=(mv.to_square,r) if mv.from_square==k else (k,mv.to_square)
            ways=[w for nk,nr,w in perm if (nk,nr)==after]
            names=sorted({b.san(chess.Move(k if nk!=k else r, nk if nk!=k else nr)) for nk,nr,_ in perm})
            ok=bool(ways); newpush= ways[0] if ok else None
            rows.append((b.fullmove_number, san, rule, names, ok, newpush, b.fen()))
            rec(v,newpush,path+[san])
        else:
            rec(v,push,path+[san])
rec(game,None,[])
for r in rows: print(r[0], r[1], '|', r[2], r[3], 'OK' if r[4] else 'NOT', r[5])
print(len(rows), sum(r[4] for r in rows))
