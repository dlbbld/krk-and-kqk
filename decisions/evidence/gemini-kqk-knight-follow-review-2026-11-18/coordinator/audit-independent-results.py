"""Coordinator per-start accounting audit; no method move selection."""
from pathlib import Path
import chess,json,gzip,csv,io,hashlib
root=Path('decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18')
p=root/'full-independent/work/measurement-per-start.csv.gz'
raw=gzip.decompress(p.read_bytes()) if p.exists() else (root/'full-independent/work/measurement-per-start.csv').read_bytes()
rows=list(csv.DictReader(io.StringIO(raw.decode())))
seen=set(); lengths=[]
for row in rows:
 b=chess.Board(row['fen']);assert b.is_valid() and b.turn==chess.WHITE and b.halfmove_clock==0
 k=(b.king(chess.WHITE),next(iter(b.pieces(chess.QUEEN,chess.WHITE))),b.king(chess.BLACK))
 assert k not in seen;seen.add(k)
 assert row['succeeds_every_line']=='1' and not row['failures'] and not row['audits'],row
 lengths.append(int(row['L_white_moves']))
expected=set();b=chess.Board(None);b.turn=chess.WHITE
for wk in range(64):
 for bk in range(64):
  if chess.square_distance(wk,bk)<=1:continue
  for q in range(64):
   if q in (wk,bk):continue
   b.clear_board();b.set_piece_at(wk,chess.Piece(chess.KING,chess.WHITE));b.set_piece_at(bk,chess.Piece(chess.KING,chess.BLACK));b.set_piece_at(q,chess.Piece(chess.QUEEN,chess.WHITE))
   if b.is_valid():expected.add((wk,q,bk))
assert expected==seen
out={'coordinator_audit':True,'rows':len(rows),'domain_exactly_matches_python_chess':True,'maximum':max(lengths),'exact_sum':sum(lengths),'denominator':len(lengths),'mean':sum(lengths)/len(lengths),'csv_raw_sha256':hashlib.sha256(raw).hexdigest(),'checker_sha256_lf':hashlib.sha256(Path(__file__).read_bytes().replace(bytes([13,10]),bytes([10]))).hexdigest()}
(root/'independent-accounting-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
