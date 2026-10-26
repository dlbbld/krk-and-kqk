"""Explicit user-approved model handoff, preserving isolated frozen derivation."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
method=sys.argv[1];assert method in ('kqk-half','kqk-quarter')
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
work=base/'work'/method/'reading';coord=base/'coordinator'/method
prior_label='measurement-cache-preparation' if method=='kqk-half' else 'measurement-audit-preparation'
prior=json.loads((coord/(prior_label+'-access.json')).read_text());assert 'exit_code' in prior
command=prior['command'][:]
command[command.index('--model')+1]='gemini-3.8-flash-high'
command[command.index('--effort')+1]='high'
i=command.index('--clearenv');binds=[];before={}
for path in work.iterdir():
    if path.is_file():
        before[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        binds+=['--ro-bind',str(path),'/work/'+path.name]
    elif path.is_dir() and path.name!='__pycache__':binds+=['--ro-bind',str(path),'/work/'+path.name]
command[i:i]=binds
command[-1]=(
    'MODEL HANDOFF: Daniel explicitly approved Gemini 3.8 Flash High '
    '(gemini-3.8-flash-high, effort high) after Argon quota exhaustion. This supersedes '
    'earlier instructions against Flash. Continue the SAME isolated method context, '
    'not a fresh independent review and not another model counted as a separate reviewer. '
    'Argon wrote the frozen first reading, selector, games and generic harness. '
    'No author code/results or other reviews are available. All current files and '
    'measurement directory are read-only; local coordinator full CPU measurement is '
    'STILL RUNNING. Do not treat growing per-start files as complete results. Do not '
    'run another full traversal, start background work, change any source, or expose '
    'other material. This turn is a bounded HANDOFF CHECK ONLY: read the saved first '
    'reading/selector API, measurement plan, latest controls and generic cache changes. '
    'For quarter-board include audit-cache-correction.md and coordinator-audit-ready.json: '
    'Argon saved corrected source, eight passing controls and its correction report, '
    'then stopped HTTP 429 before final readiness/access; the coordinator completed '
    'separately labelled metadata without source edits. For half-board its nine '
    'bounded-cache controls and readiness were completed by Argon. Check that cache '
    'eviction and memo reuse preserve outcomes, repetitions and all instruction-audit '
    'flags. Identify any material remaining defect or unsupported claim with exact '
    'source lines; do not silently repair it. Save flash-handoff.md and '
    'access-flash-handoff.md at /work root. Record the Argon-to-Flash transition, '
    'requested/current model and high effort, prior stream errors/quota interruption, '
    'files read, scope and what remains pending. No final measurement or equivalence '
    'verdict yet; full results and code comparison are later stages. STOP after saving.'
)
label='flash-handoff';path=coord/(label+'-access.json');assert not path.exists()
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'method':method,'previous_model':'gemini-4-argon-high','model':'gemini-3.8-flash-high',
    'effort':'high','user_authorized_model_switch':True,'fresh_independent_review':False,
    'author_code_exposed':False,'first_reading_commit':'c52a48e88e4461609b2728f75158ed02f9b3d063',
    'full_measurement_running':True,'root_files_sha256_before':before,'command':command}
path.write_text(json.dumps(record,indent=2)+'\n')
print('Starting approved Flash High handoff:',method,flush=True)
with (coord/(label+'-stream.jsonl')).open('w') as out,(coord/(label+'-stderr.log')).open('w') as err:
    result=subprocess.run(command,stdout=out,stderr=err,text=True)
record.update(exit_code=result.returncode,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
record['all_prior_root_files_unchanged']=all(hashlib.sha256((work/name).read_bytes()).hexdigest()==digest for name,digest in before.items())
path.write_text(json.dumps(record,indent=2)+'\n');assert record['all_prior_root_files_unchanged']
print('Flash handoff ended:',method,result.returncode,flush=True)
