"""Check concrete claims in final reviewer prose with its original selector."""
from pathlib import Path
import chess,chess.pgn,json
from kqk_knight_follow import get_permitted_moves,resolve_black_transition,get_quarter_cage,chebyshev_dist
mates={}
for p in sorted(Path('/work/companion/games').glob('*.pgn')):
    with p.open() as f:g=chess.pgn.read_game(f)
    end=g.end();mates[p.stem]={'last_SAN':end.san(),'white_moves':(end.ply()+1)//2}
b=chess.Board('8/8/8/8/2k5/8/5KQ1/8 w - - 0 1')
rule,moves=get_permitted_moves(b,'START');first={'rule':rule,'moves':[b.san(m) for m,_ in moves]}
b=chess.Board('8/8/8/5K2/8/3Q4/k7/8 w - - 0 1');state='START';errors=[]
for ply,san in enumerate(['Qc3','Kb1','Qd2','Ka1','Ke4','Kb1','Kd3','Ka1','Kc3','Kb1','Qb2#'],1):
    move=b.parse_san(san)
    if b.turn==chess.WHITE:
        rule,moves=get_permitted_moves(b,state)
        if move not in [m for m,_ in moves]:
            errors.append({'ply':ply,'claimed_move':san,'actual_rule':rule,'permitted':[b.san(m) for m,_ in moves],'fen':b.fen()});break
        state=next(s for m,s in moves if m==move);b.push(move)
    else:b.push(move);state=resolve_black_transition(state,b)
b=chess.Board('8/3Q4/8/8/8/2k5/8/1K6 w - - 0 1');state='START'
for san in ['Qh3+','Kd2','Qc8']:
    move=b.parse_san(san)
    if b.turn==chess.WHITE:
        rule,moves=get_permitted_moves(b,state);assert move in [m for m,_ in moves]
        state=next(s for m,s in moves if m==move);b.push(move)
    else:b.push(move);state=resolve_black_transition(state,b)
_,corner,_=get_quarter_cage(b)
print(json.dumps({'actual_game_mates':mates,'follow_game_move_one':first,
    'proposed_invalid_cage_game_errors':errors,'corner_after_Qh3_Kd2_Qc8':chess.square_name(corner),
    'king_distance_from_e2':{s:chebyshev_dist(chess.parse_square(s),chess.E2) for s in ['d4','c4','c5']}},indent=2))
