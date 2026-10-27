"""Coordinator chess-mechanics replay; does not load either independent selector."""
import datetime
import hashlib
import json
from pathlib import Path
import sys
import chess
method=sys.argv[1]
supplement=len(sys.argv)>2 and sys.argv[2]=='supplement'
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
work=base/'work'/method/'reading'
games=[]
if method=='kqk-half':
    selected=json.loads((work/'games_raw_output.json').read_text())
    if supplement:selected=[row for row in selected if str(row['game_id'])!='4']+[json.loads((work/'game4_replacement_raw.json').read_text())]
    for row in selected:
        games.append((str(row['game_id']),row['start_fen'],row['final_fen'],row['white_moves_count'],row['turns']))
else:
    for path in sorted((work/'game_outputs').glob('*.json')):
        if supplement and path.name not in ('game1_zero_a_legal.json','game2_zero_b.json','game3_r1_tie.json','game1_b4_l_phases.json','game5_b4_l3.json'):continue
        row=json.loads(path.read_text())
        if 'steps' in row:games.append((path.name,row['starting_fen'],row['final_fen'],row['total_white_moves'],row['steps']))
checked=[]
for name,start,final,count,turns in games:
    board=chess.Board(start)
    if not board.is_valid():
        checked.append({'game':name,'starting_fen':start,'valid_start':False,'board_status':int(board.status()),'failure':'illegal initial position; sample cannot count as a legal complete game'})
        continue
    candidates=0
    for turn in turns:
        assert board.fen()==turn['fen_before_white'],(name,'FEN')
        if method=='kqk-half':
            permitted=[row['uci'] for row in turn['allowed_candidates']]
            chosen=turn['selected_white_move']['uci']
            reply=turn['black_reply']['uci'] if turn['black_reply'] else None
        else:permitted,chosen,reply=turn['all_candidates'],turn['white_move_uci'],turn.get('black_move_uci')
        assert chosen in permitted,(name,'chosen candidate')
        assert all(chess.Move.from_uci(uci) in board.legal_moves for uci in permitted),(name,'illegal candidate')
        candidates+=len(permitted)
        board.push_uci(chosen)
        if reply:
            assert chess.Move.from_uci(reply) in board.legal_moves,(name,'illegal Black reply')
            board.push_uci(reply)
    assert len(turns)==count and board.fen()==final and board.is_checkmate(),name
    checked.append({'game':name,'valid_start':True,'white_moves':count,'legal_candidates_checked':candidates,'checkmate':True})
result={'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'method':method,'checker':'Coordinator mechanics replay only, no method selector imported',
        'python_chess':chess.__version__,'games':checked,
        'checker_sha256_raw':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'checker_revision':'v4 adds separately labelled corrected-game selection; v3 original results remain unchanged; v2 stopped at illegal starts, v1 at absent terminal reply',
        'supplement_selected_games':supplement,
        'not_claimed':'Method candidate completeness, instruction compliance or exhaustive success'}
if method=='kqk-quarter':
    rejected=chess.Board('k7/8/2Q5/8/8/8/8/7K w - - 2 2')
    assert not rejected.is_valid()
    result['rejected_first_reading_R1_counterexample']='Invalid White-to-move position: Black king already attacked by queen; chess.Board.is_valid() false'
target=base/'coordinator'/method/('coordinator-games-supplement-replay.json' if supplement else 'coordinator-games-replay.json')
assert not target.exists();target.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
