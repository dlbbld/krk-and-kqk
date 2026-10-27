"""Collect already received results only; do not run a model, selector or traversal."""
import collections
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
target=repo/'decisions/evidence/received-review-findings-2026-10-26';target.mkdir(exist_ok=False)
imac_commit='ae0d0e8'
imac=subprocess.check_output(['git','show',imac_commit+':review-process/review/round-three-summary.md'],cwd=repo)
(target/'imac-round-three-summary.md').write_bytes(imac)
result={'collected_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'scope':'Analysis of existing reports and saved outputs only; no new AI call or game traversal',
    'instruction_candidate':'2d007c8e884efe8bca06291231c2d8e6636bd5e8',
    'author_comparison_candidate':'8778492432ca0435911caef249572f2a01650d99',
    'imac_summary':{'source_commit':imac_commit,'sha256_raw_lf':hashlib.sha256(imac).hexdigest(),
        'raw_reviewer_artifacts_inspected':False,'status':'Received coordinator summary only; raw archives reported on iMac'},'gemini':{}}
for method,execution,filename in (
    ('kqk-half','measurement-execution-v4','per_start_results_v2.jsonl'),
    ('kqk-quarter','measurement-execution-v5','full_per_start_audit.jsonl')):
    work=base/'work'/method/'reading';coord=base/'coordinator'/method
    metadata=json.loads((coord/execution/'execution-access.json').read_text())
    assert 'exit_code' in metadata and metadata['all_committed_inputs_unchanged']
    raw=(work/'measurement'/filename).read_bytes();rows=[json.loads(line) for line in raw.splitlines()]
    flags=collections.Counter();failed=0
    for row in rows:
        if not row.get('succeeded',row.get('success')):failed+=1
        for name,value in row.items():
            if isinstance(value,bool) and value and name not in ('succeeded','success'):flags[name]+=1
    data={'source_commit':metadata['source_commit'],'execution_exit_code':metadata['exit_code'],
        'source_inputs_unchanged':True,'saved_rows':len(rows),'saved_failed_rows':failed,
        'saved_flag_counts':dict(flags),'per_start_sha256_raw':hashlib.sha256(raw).hexdigest(),
        'complete_full_run':method=='kqk-half','stopped_at_user_request':method=='kqk-quarter',
        'ai_final_measurement_assessment_received':False,'author_code_comparison_received':False}
    if method=='kqk-half':
        summary=json.loads((work/'measurement/full_run_summary_v2.json').read_text())
        data['full_summary_indicators']={key:summary[key] for key in (
            'legal_starting_positions_examined','starts_that_mate_under_every_choice_and_reply',
            'failed_starts_count','all_starts_sum_L','all_starts_denominator','all_starts_max_L',
            'all_starts_mean_L','twofold_board_occurrence_affected_starts',
            'deep_red_continuation_mismatches','one_move_claim_violations','instruction_gap_results')}
        for name in ('full-output-audit.json','longest-line-audit.json','cache-prefix-comparison.json'):
            (target/('half-'+name)).write_bytes((coord/name).read_bytes())
    result['gemini'][method]=data
processes=subprocess.check_output(['ps','-eo','args'],text=True).splitlines()
assert not any(line.startswith(('python3 /work/measurement/harness.py','/opt/agy/agy ',
    '/home/danie/codex-verification/agy-cli/1.4.7/agy ')) for line in processes)
result['reviewer_and_measurement_processes_running']=False
(target/'existing-result-status.json').write_text(json.dumps(result,indent=2)+'\n')
(target/'collect-received-review-evidence.py').write_bytes(Path(__file__).read_bytes())
print(json.dumps(result,indent=2))
