"""Independent replay of an experimental Knight Follow graph with python-chess.

Usage: python3 kqk_knight_follow_experiment_verify.py <graph.tsv> ...
Checks that every White move is legal, every legal Black reply has an edge to
the right position, and every edge marked as the end of the game is checkmate.
"""
import sys, chess, collections
def run(path):
    nodes={}; edges=collections.defaultdict(lambda: collections.defaultdict(list))
    for line in open(path):
        f=line.rstrip('\n').split('\t')
        if f[0]=='node': nodes[f[1]]=f[5]
        elif f[0]=='edge': edges[f[1]][f[3]].append((f[4],f[5],f[6]))
    mates=0; moves=0; bad=0; labels=collections.Counter()
    for n,fen in nodes.items():
        b=chess.Board(fen)
        for w,reps in edges[n].items():
            moves+=1
            m=chess.Move.from_uci(w)
            if m not in b.legal_moves: bad+=1; print('illegal',fen,w); continue
            b.push(m)
            labels[reps[0][2]]+=1
            if any(r[1]=='-' for r in reps):
                if not b.is_checkmate() or len(reps)!=1: bad+=1; print('not mate',fen,w)
                mates+=1
            else:
                legal={x.uci() for x in b.legal_moves}
                got={r[0] for r in reps}
                if legal!=got or not legal: bad+=1; print('replies differ',fen,w,legal,got)
                else:
                    for r in reps:
                        b.push(chess.Move.from_uci(r[0]))
                        if b.board_fen()!=chess.Board(nodes[r[1]]).board_fen(): bad+=1; print('target differs',fen,w,r)
                        b.pop()
            b.pop()
    print(path,'white moves',moves,'mating moves',mates,'problems',bad)
    for k,v in sorted(labels.items()): print('   ',k,v)
for p in sys.argv[1:]: run(p)
