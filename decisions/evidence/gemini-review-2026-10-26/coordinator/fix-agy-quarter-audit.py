"""Prepare a separately frozen memory-bounded generic harness, not a method change."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

method,commit=sys.argv[1:]
assert method=='kqk-quarter'
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
work=base/'work'/method/'reading';coord=base/'coordinator'/method
prior=json.loads((coord/'measurement-cache-preparation-access.json').read_text());assert prior['exit_code']==0
execution=json.loads((coord/'measurement-execution-v3/execution-access.json').read_text());assert execution['exit_code']==1
label='measurement-audit-preparation';record_path=coord/(label+'-access.json');assert not record_path.exists()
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
command[-1]='Continue the SAME isolated Gemini 4 Argon HIGH review, never Flash. Your cache preparation has been retained before execution; no author code/results or other reviews have been exposed. This turn is ONLY a generic measurement-audit correction. Your own measurement-plan.md Transparent Disclosure 2 says a memoized winning subtree can discard descendant starred-rule or DEEP RED events because only local events are stored. Disclosure alone is insufficient for a complete audit. Preserve the current harness, controls, plan/readiness and outputs under distinct names. Do not change the frozen selector, candidates, move priorities, continuations, board-history/repetition or fifty-move evaluation. Correct only audit preservation under subtree memoization: either conservatively refuse to cache any subtree containing an audit event, or propagate all descendant events correctly. Keep bounded between-start eviction and per-start reporting. Explain the exact invariant. Add a small meaningful negative control where an initially winning ancestor has a starred-rule or continuation warning at a deeper descendant, and a later different start reuses that ancestor. Show the old harness loses the flag, while the corrected harness preserves it and agrees with uncached traversal; test both event types. Preserve failed controls and all versions. Run prior controls and explicitly limited smoke only. Do NOT run any full traversal or background full run. Save audit-cache-correction.md and access-audit-prep.md, update all measurement-ready.json copies, exact raw source hashes and NEW full output paths, full_run_started=false. If this needs more than a generic audit fix, report it instead of silently changing the playing algorithm. STOP after preparation; coordinator will inspect and commit exact sources before a separate full execution.'
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'prior_preparation_commit':commit,'first_reading_commit':prior['first_reading_commit'],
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
