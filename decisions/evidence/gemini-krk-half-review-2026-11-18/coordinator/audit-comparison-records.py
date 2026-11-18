"""Reconcile the retained mismatch records with the comparison summary."""
from pathlib import Path
from collections import Counter
import gzip,hashlib,json,subprocess
root=Path('decisions/evidence/gemini-krk-half-review-2026-11-18')
summary_path=root/'full-comparison/work/comparison-summary.json'
records_path=root/'full-comparison/work/comparison-states.jsonl.gz'
summary=json.loads(summary_path.read_text());counts=Counter();records=0;differences=0
with gzip.open(records_path,'rt') as stream:
 for line in stream:
  row=json.loads(line);records+=1
  assert row['record_type']=='paired_state'
  assert all(x.startswith(('Raw rule mismatch','Normalized rule mismatch')) for x in row['mismatches']),row['mismatches']
  for candidate in row['candidates']:
   if not candidate['norm_rule_matched']:
    key=candidate['author_normalized_rule']+' <- '+candidate['indep_rule']
    counts[key]+=1;differences+=1
   for reply in candidate['black_replies']:
    assert reply['dest_fen_matched'] and reply['dest_memory_matched'],reply
assert records==summary['total_records_in_states_file']
assert differences==summary['rule_labels']['normalized_mismatches']
assert set(counts)=={'2.R3 <- 2.R2','2.F3 <- 2.F2'},counts
result={'coordinator_analysis':True,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'script_sha256_raw':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'summary_sha256_raw':hashlib.sha256(summary_path.read_bytes()).hexdigest(),'records_gzip_sha256':hashlib.sha256(records_path.read_bytes()).hexdigest(),'paired_state_records':records,'normalized_rule_discrepancies':differences,'author_label_from_independent_label':dict(sorted(counts.items())),'every_recorded_reply_board_and_memory_matches':True}
(root/'comparison-record-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
