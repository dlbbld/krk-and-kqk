"""Prepare a separately frozen memory-bounded generic harness, not a method change."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

method,commit=sys.argv[1:]
assert method=='kqk-half'
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
work=base/'work'/method/'reading';coord=base/'coordinator'/method
prior=json.loads((coord/'measurement-preparation-followup-access.json').read_text());assert prior['exit_code']==0
execution=json.loads((coord/'measurement-execution-v3/execution-access.json').read_text());assert execution['exit_code']==1
label='measurement-cache-preparation';record_path=coord/(label+'-access.json');assert not record_path.exists()
snapshot=coord/(label+'-before');snapshot.mkdir();before={}
editable={'measurement/harness.py','measurement/controls.py','measurement/measurement-plan.md',
          'measurement/measurement-ready.json','measurement-ready.json'}
command=prior['command'][:];i=command.index('--clearenv');binds=[]
for path in work.rglob('*'):
    relative=path.relative_to(work);name=relative.as_posix()
    if not path.is_file() or 'chess' in relative.parts or '__pycache__' in relative.parts:continue
    data=path.read_bytes();before[name]=hashlib.sha256(data).hexdigest()
    target=snapshot/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
    if name not in editable:binds+=['--ro-bind',str(path),'/work/'+name]
binds+=['--ro-bind',str(coord/'measurement-execution-v3'),'/work/coordinator-execution-incomplete']
command[i:i]=binds
command[-1]=(
    'Continue the same isolated Gemini 4 Argon HIGH review; never Flash. Coordinator execution '
    'of your exact bfee5fb harness exhausted its five-GiB address-space limit after 41,810 '
    'completed starts. Python MemoryError occurred at reachable.update(child_sum.reachable_board_positions) '
    'inside _get_subtree_summary. Original incomplete logs and rows are frozen in Git '+commit+'. '
    'They are read-only at /work/coordinator-execution-incomplete and measurement/per_start_results.jsonl. '
    'No author code/results or other reviewers are available. All first-stage sources remain frozen. '
    'This turn is ONLY generic harness memory preparation. Preserve your current harness, controls, '
    'plan/readiness under distinct names before editing. Save a short incomplete-run.md stating '
    'that no final all-start outcome or mean exists. Implement the smallest conservative bounded-cache '
    'revision: evict reusable completed subtree/selector caches ONLY BETWEEN fully evaluated starts '
    'at a modest threshold, so recursive evaluation, history/cycle/repetition handling, branching, '
    'rule audits and each start result are unchanged. Do not drop board-history sets or invent '
    'shortcuts. Keep exact per-start output and sums. Preserve meaningful distinct-state counts '
    'separately if eviction changes the meaning of a cache-size statistic, and label telemetry honestly. '
    'Avoid changing the selector or recursive evaluation. Add small controls forcing multiple '
    'cache evictions and comparing exact outputs with the original unbounded engine on a limited '
    'set, plus prior controls and limited smoke. Do not run full-domain traversal or any background '
    'full run. Use NEW output filenames for the future full summary/per-start JSONL so partial '
    'evidence cannot be overwritten. Update all readiness copies with raw hashes, intended commands '
    'and full_run_started=false. Save access-cache-prep.md with exact changes and isolation. '
    'If bounded between-start eviction is insufficient or changes semantics, report that instead '
    'of silently repairing it. Explain why results are identical with and without eviction. '
    'STOP after preparation; coordinator must commit exact source before another execution.'
)
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'incomplete_result_commit':commit,'first_reading_commit':prior['first_reading_commit'],
    'author_code_exposed':False,'model':'gemini-4-argon-high','effort':'high','flash_fallback':False,
    'full_run_authorized':False,'before_sha256_raw':before,'command':command}
record_path.write_text(json.dumps(record,indent=2)+'\n')
print('Preparing bounded cache only:',method,flush=True)
with (coord/(label+'-stream.jsonl')).open('w') as out,(coord/(label+'-stderr.log')).open('w') as err:
    result=subprocess.run(command,stdout=out,stderr=err,text=True)
record.update(exit_code=result.returncode,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
record['frozen_inputs_unchanged']=all(hashlib.sha256((work/name).read_bytes()).hexdigest()==digest for name,digest in before.items() if name not in editable)
record_path.write_text(json.dumps(record,indent=2)+'\n');assert record['frozen_inputs_unchanged']
print('Cache preparation ended:',result.returncode,flush=True)
