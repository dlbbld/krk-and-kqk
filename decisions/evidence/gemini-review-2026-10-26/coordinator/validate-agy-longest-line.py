"""Replay a saved longest witness using ordinary chess mechanics only."""
import hashlib
import json
from pathlib import Path
import sys
method,relative,output=sys.argv[1:]
work=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8/work')/method/'reading'
sys.path.insert(0,str(work))
import chess
source=work/relative;summary=json.loads(source.read_text())
if method=='kqk-half':
    example=summary['longest_line_example'];fen=example['start_fen'];moves=example['line_uci'];expected=example['white_moves_L']
else:
    fen=summary['longest_line_start_fen'];expected=summary['successful_cohort_max_L'];moves=[]
    for step in summary['longest_line_steps']:
        moves.append(step['white_uci'])
        if step.get('black_uci'):moves.append(step['black_uci'])
board=chess.Board(fen);assert board.is_valid();whites=0
for ply,uci in enumerate(moves,start=1):
    assert not board.is_game_over(),('Move after game over',ply)
    move=chess.Move.from_uci(uci);assert move in board.legal_moves,(ply,uci,board.fen())
    if board.turn==chess.WHITE:whites+=1
    board.push(move)
assert board.is_checkmate() and whites==expected
record={'scope':'Longest witness mechanics and length only, not instruction compliance or proof of maximality',
    'method':method,'summary':relative,'summary_sha256_raw':hashlib.sha256(source.read_bytes()).hexdigest(),
    'start_fen':fen,'plies':len(moves),'white_moves':whites,'final_fen':board.fen(),'legal_checkmate':True,
    'checker_sha256_raw':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
Path(output).write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
