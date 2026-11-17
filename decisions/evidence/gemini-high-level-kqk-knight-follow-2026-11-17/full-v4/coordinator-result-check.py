"""Coordinator checks of frozen independent outputs, without author implementation."""
from pathlib import Path
from collections import Counter
import json,re
import chess
from kqk_knight_follow import get_permitted_moves,resolve_black_transition
p=Path('/work/output/full-v4')
summary=json.loads((p/'summary.json').read_text())
rows=[line.split('\t') for line in (p/'per-start.tsv').read_text().splitlines()]
assert len({r[0] for r in rows})==len(rows)==summary['total_starts_examined']
lengths=[int(r[1]) for r in rows]
assert sum(lengths)==summary['total_l_sum'] and max(lengths)==summary['max_l']
assert f'{sum(lengths)/len(rows):.9f}'==summary['mean_l_exact']
report=(p/'measurement.md').read_text()
fen=re.search(r'Starting FEN:\*\* `([^`]+)`',report).group(1)
line=re.search(r'Complete Replayable Line:\*\* `([^`]+)`',report).group(1).split()
b=chess.Board(fen);state='START';white=0;hist=Counter({(b.board_fen(),b.turn):1})
for uci in line:
    move=chess.Move.from_uci(uci);assert move in b.legal_moves
    if b.turn==chess.WHITE:
        rule,moves=get_permitted_moves(b,state)
        assert move in [m for m,_ in moves]
        state=next(s for m,s in moves if m==move)
        white+=1;b.push(move)
    else:
        b.push(move);state=resolve_black_transition(state,b)
    hist[(b.board_fen(),b.turn)]+=1
assert b.is_checkmate() and white==max(lengths) and max(hist.values())<3
print(json.dumps({'starts':len(rows),'exact_sum':sum(lengths),'maximum':max(lengths),
    'mean':summary['mean_l_exact'],'starts_attaining_maximum':lengths.count(max(lengths)),
    'longest_witness':{'root_fen':fen,'plies':len(line),'white_moves':white,
       'legal_and_method_permitted':True,'post_black_memory_transitions':True,
       'ends_in_mate':True,'maximum_board_occurrences_on_same_turn':max(hist.values())}},indent=2))
