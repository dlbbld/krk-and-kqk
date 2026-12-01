"""Project the frozen Gemini half-board graph onto the repository comparator's two documented tables."""
import csv, gzip, re, sys
from pathlib import Path
from collections import defaultdict
import chess
data,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
with (data/'graph-memories.tsv').open() as f:
 initial,=[r['mem_id'] for r in csv.DictReader(f,delimiter='\t') if r['pointer']=='INITIAL' and not r['direction']]
nodes={}
board=chess.Board(None)
with gzip.open(data/'graph-nodes.tsv.gz','rt') as f:
 for r in csv.DictReader(f,delimiter='\t'):
  if r['turn']!='W':continue
  board.clear_board()
  for name,sym in [('wk','K'),('wr','R'),('bk','k')]:
   board.set_piece_at(chess.parse_square(r[name]),chess.Piece.from_symbol(sym))
  nodes[r['node_id']]=(board.board_fen(),r['mem_id']==initial)
moves=defaultdict(set);roots=defaultdict(set)
with gzip.open(data/'graph-edges.tsv.gz','rt') as f:
 for r in csv.DictReader(f,delimiter='\t'):
  if r['src_node_id'] not in nodes:continue
  pos,root=nodes[r['src_node_id']]
  # The project comparator groups all manoeuvre steps under the numbered parent rule.
  number=re.fullmatch(r'(\d+\.[RF]?\d+)(?:\.\d+)?',r['rule']).group(1)
  moves[pos].add(r['move_uci']+':'+number)
  if root:roots[pos].add(r['move_uci'])
with (data/'per-start.tsv').open() as src,(out/'per-start.tsv').open('w') as f:
 for r in csv.DictReader(src,delimiter='\t'):
  p=r['fen'].split()[0]
  print(p,r['L_white_moves'] if r['chess_success']=='1' else '-', ' '.join(sorted(roots[p])),sep='\t',file=f)
with (out/'reached.tsv').open('w') as f:
 for p in sorted({v[0] for v in nodes.values()}):print(p,' '.join(sorted(moves[p])),sep='\t',file=f)
