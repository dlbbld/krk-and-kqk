from pathlib import Path
import sys,hashlib,json
sys.path.insert(0,str(Path('tools').resolve()))
from high_level_review_compare import read_per_start,read_reached,figures
co=Path('/var/tmp/gemini-high-level-d3de1c19-nov30/coordinator')
k=sys.argv[1]
dest=co/'frozen'/k
w=dest/'work'
m=json.loads((dest/'freeze.json').read_text())
for name,expected in m['reviewer_work_sha256'].items():
 with (w/name).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected,name
with (w/'per-start.tsv').open() as f: s=read_per_start(f)
with (w/'reached.tsv').open() as f: r=read_reached(f)
import chess
piece='Q' if k.startswith('kqk') else 'R'
for fen, pairs in r.items():
  assert tuple(fen.count(c) for c in ('K','k',piece))==(1,1,1),fen
  board=chess.Board(fen+' w - - 0 1')
  assert len(board.piece_map())==3 and board.is_valid(),fen
  legal={move.uci() for move in board.legal_moves}
  assert {move for move,_ in pairs} <= legal,fen
# Every initial board must be present once. Build the domain independently
# with python-chess, with no castling rights and an empty halfmove clock.
board=chess.Board.empty()
count=0
for wk in chess.SQUARES:
 board.set_piece_at(wk,chess.Piece(chess.KING,chess.WHITE))
 for bk in chess.SQUARES:
  if chess.square_distance(wk,bk)<=1:continue
  board.set_piece_at(bk,chess.Piece(chess.KING,chess.BLACK))
  for wp in chess.SQUARES:
   if wp in (wk,bk):continue
   board.set_piece_at(wp,chess.Piece.from_symbol(piece))
   if board.is_valid():
    count+=1
    assert board.board_fen() in s,board.fen()
   board.remove_piece_at(wp)
  board.remove_piece_at(bk)
 board.remove_piece_at(wk)
assert len(s)==count
assert s.keys() <= r.keys()
for fen,(v,moves) in s.items():
 assert v is None or v>=1
 assert moves <= {m for m,_ in r[fen]},fen
record={'method':k,'reviewer_figures_recomputed_from_tsv':figures(s),'sum_of_longest_mating_lines':sum(v for v,_ in s.values() if v is not None),'boards':len(r),'move_pairs':sum(len({m for m,_ in v}) for v in r.values()),'move_rule_pairs':sum(map(len,r.values()))}
(co/f'{k}-table-validation.json').write_text(json.dumps(record,indent=2)+'\n')
print(record)
