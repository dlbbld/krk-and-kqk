"""Recount original per-start output and replay every labelled move of the frozen longest witness."""
import csv, json, sys
from pathlib import Path
import chess, chess.pgn
from selector import MethodMemory, select_candidates
data=Path(sys.argv[1])
summary=json.loads((data/'measurement-summary.json').read_text())['counts_and_denominators']
seen=set();lengths=[]
with (data/'per-start.tsv').open() as source:
 for row in csv.DictReader(source,delimiter='\t'):
  fen=row['fen']
  assert fen not in seen and row['chess_success']=='1'
  seen.add(fen);lengths.append(int(row['L_white_moves']))
assert (len(lengths),sum(lengths),max(lengths))==(summary['legal_starting_positions_examined'],summary['all_starts_sum_L'],summary['all_starts_max_L'])
with (data/'longest-witness.pgn').open() as source:
 game=chess.pgn.read_game(source); assert game and not game.errors
board=game.board(); memory={MethodMemory()};n=0
for step in game.mainline():
 mv=step.move;assert board.is_legal(mv)
 if board.turn:
  n+=1
  memory={cand.next_memory for state in memory for cand in select_candidates(board,state).candidates if cand.move==mv and cand.rule==step.comment.strip()}
  assert memory, (board.fen(),mv,step.comment)
 board.push(mv)
assert n==max(lengths) and board.is_checkmate()
print(json.dumps(dict(unique_starts=len(seen),sum_white_moves=sum(lengths),maximum=max(lengths),verified_white_plies=n,verified_total_plies=board.ply(),start=game.board().fen(),checkmate=board.is_checkmate())))
