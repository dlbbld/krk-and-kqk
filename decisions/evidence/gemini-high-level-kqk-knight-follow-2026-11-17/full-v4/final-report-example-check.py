"""Coordinator checks of factual examples in Gemini's final prose."""
import chess,json
from kqk_knight_follow import get_permitted_moves,resolve_black_transition,get_quarter_cage
from measure_v4 import UnifiedMeasurementEngine
engine=UnifiedMeasurementEngine()
b=chess.Board('8/8/8/8/3k4/8/8/KQ6 w - - 0 1')
rule,moves=get_permitted_moves(b,'START');tied=[]
for m,nxt in moves:
    q=b.copy();q.push(m);status,corner,size=get_quarter_cage(q)
    queen=next(iter(q.pieces(chess.QUEEN,chess.WHITE)))
    lengths=[]
    for reply in list(q.legal_moves):
        c=q.copy();c.push(reply);state=resolve_black_transition(nxt,c)
        result=engine.evaluate_start(c,state);assert result[0]
        lengths.append(1+result[1])
    tied.append({'move':m.uci(),'corner':chess.square_name(corner),'cage_size':size,
        'file_indices_inclusive':sorted([chess.square_file(queen),chess.square_file(corner)]),
        'rank_indices_inclusive':sorted([chess.square_rank(queen),chess.square_rank(corner)]),
        'longest_white_moves_including_first_move':max(lengths)})
b=chess.Board('8/3Q4/8/8/8/2k5/8/1K6 w - - 0 1')
_,moves=get_permitted_moves(b,'START');nxt=next(s for m,s in moves if m.uci()=='d7h3')
b.push_uci('d7h3');b.push_uci('c3b4');state=resolve_black_transition(nxt,b)
result=engine.evaluate_start(b,state);assert result[0]
_,corner,_=get_quarter_cage(b)
print(json.dumps({'tied_shrink':tied,'after_Qh3_Kb4':{'fen':b.fen(),
    'corner':chess.square_name(corner),'memory':state,'remaining_longest_white_moves':result[1],
    'total_including_Qh3':result[1]+1}},indent=2))
