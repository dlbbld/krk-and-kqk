"""Audit serialization, legal starts and aggregate arithmetic, not method compliance."""
import collections
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

method,relative,output=sys.argv[1:]
work=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8/work')/method/'reading'
sys.path.insert(0,str(work))
import chess
source=work/relative
seen=set();success=0;sum_l=0;max_l=None;failures=collections.Counter();flags=collections.Counter()
for index,line in enumerate(source.read_text().splitlines(),start=1):
    row=json.loads(line);assert row['start_index']==index
    fen=row['start_fen'];board=chess.Board(fen)
    assert board.is_valid() and board.turn==chess.WHITE
    assert board.halfmove_clock==0 and not board.castling_rights and board.ep_square is None
    assert len(board.piece_map())==3 and len(board.pieces(chess.QUEEN,chess.WHITE))==1
    key=board.board_fen();assert key not in seen;seen.add(key)
    ok=row.get('succeeded',row.get('success'))
    length=row.get('longest_white_moves_L',row.get('longest_white_moves'))
    if ok:
        assert isinstance(length,int) and 1<=length<=50
        success+=1;sum_l+=length;max_l=max(max_l or 0,length)
    else:assert length is None
    failures.update(row['failure_categories'])
    for name,value in row.items():
        if isinstance(value,bool) and value and name not in ('succeeded','success'):flags[name]+=1
result={'scope':'Legal-start/output integrity and arithmetic only; no selector imported and no candidate completeness or instruction-compliance verdict',
    'method':method,'source':relative,'sha256_raw':hashlib.sha256(source.read_bytes()).hexdigest(),
    'rows':len(seen),'unique_legal_starts':len(seen),'success_rows':success,
    'successful_cohort_sum_L':sum_l,'successful_cohort_denominator':success,
    'successful_cohort_mean_exact':str(Fraction(sum_l,success)) if success else None,
    'successful_cohort_max_L':max_l,'failure_categories':dict(failures),'flag_counts':dict(flags),
    'checker_sha256_raw':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
Path(output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
