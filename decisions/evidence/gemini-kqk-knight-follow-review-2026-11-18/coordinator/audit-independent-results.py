"""Coordinator audit of retained per-start data, not another method implementation."""
from pathlib import Path
import chess,json,gzip,hashlib,collections
from fractions import Fraction
root=Path('decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18')
run=root/'full-independent';s=json.loads((run/'work/measurement-summary.json').read_text())
p=run/'work/per-start-records.jsonl.gz'
rows=[json.loads(line) for line in gzip.open(p,'rt')]
actual=set();lengths=[];failures=collections.Counter();audits=collections.Counter()
for row in rows:
 b=chess.Board(row['fen']); assert b.is_valid() and b.turn==chess.WHITE and b.halfmove_clock==0
 triple=(b.king(chess.WHITE),next(iter(b.pieces(chess.ROOK,chess.WHITE))),b.king(chess.BLACK))
 assert triple not in actual;actual.add(triple)
 if row['succeeds_all_branches']:lengths.append(row['L'])
 failures.update(row['failures']);audits.update(row['audits'])
expected=set();b=chess.Board(None);b.turn=chess.WHITE
for wk in range(64):
 for bk in range(64):
  if chess.square_distance(wk,bk)<=1:continue
  for wr in range(64):
   if wr in (wk,bk):continue
   b.clear_board();b.set_piece_at(wk,chess.Piece(chess.KING,chess.WHITE));b.set_piece_at(wr,chess.Piece(chess.ROOK,chess.WHITE));b.set_piece_at(bk,chess.Piece(chess.KING,chess.BLACK))
   if b.is_valid():expected.add((wk,wr,bk))
assert actual==expected
co=s['chess_outcomes'];assert len(rows)==s['domain']['legal_starts_examined']
assert len(lengths)==co['succeeding_cohort_denominator']
assert sum(lengths)==co['succeeding_cohort_sum_L_exact'] and max(lengths)==co['succeeding_cohort_max_L']
assert Fraction(sum(lengths),len(lengths))==Fraction(co['succeeding_cohort_mean_L_rational'])
assert all(failures[k]==v for k,v in s['failures']['affected_starts_by_category'].items())
assert all(audits[k]==v for k,v in s['instruction_audit']['affected_starts_by_audit_category'].items())
result={'coordinator_audit':True,'scope':'All retained per-start records; independent python-chess legality set and exact arithmetic; not a second method implementation','python_chess_version':chess.__version__,'distinct_legal_starts':len(actual),'complete_domain_set_equal':True,'successful_starts':len(lengths),'sum_L':sum(lengths),'maximum_L':max(lengths),'mean_rational':str(Fraction(sum(lengths),len(lengths))),'failures':dict(failures),'audits':dict(audits),'checker_sha256_raw':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
out=root/'coordinator-independent-data-audit.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
