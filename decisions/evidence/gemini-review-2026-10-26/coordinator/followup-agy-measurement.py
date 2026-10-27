"""Continue only generic reporting preparation in the same isolated Argon context."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

method=sys.argv[1]
assert method in ('kqk-half','kqk-quarter')
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
coord=base/'coordinator'/method
work=base/'work'/method/'reading'
label='measurement-preparation-followup'
prior=json.loads((coord/'measurement-preparation-access.json').read_text())
assert prior['exit_code']==0
assert not (coord/(label+'-access.json')).exists()
snapshot=coord/(label+'-before');snapshot.mkdir()
for path in work.rglob('*'):
    relative=path.relative_to(work)
    if not path.is_file() or 'chess' in relative.parts or '__pycache__' in relative.parts:continue
    target=snapshot/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
baseline={}
for stage in ('reading','reading-supplement'):
    manifest=json.loads((repo/'decisions/evidence/gemini-review-2026-10-26'/method/stage/'manifest.json').read_text())
    baseline.update(manifest['files'])
for name,row in baseline.items():assert hashlib.sha256((work/name).read_bytes()).hexdigest()==row['sha256_raw'],name
specific=(
    'The committed control rerun passed and independent start count ran, but your intended full command '
    'was rejected at argparse before traversal: --save-per-start is unsupported. No full run began. '
    if method=='kqk-half' else
    'No full-domain run has begun. Your current plan/harness retains aggregate results but does not '
    'retain one output record for each start. '
)
prompt=(
    'Continue this SAME isolated review using Gemini 4 Argon HIGH, never Flash. Preparation follow-up ONLY. '
    'No author code/results or other reviews are available. All original first-stage artifacts remain '
    'read-only, and your exact previous preparation is already committed in 1113a92. '
    +specific+
    'Make the smallest GENERIC HARNESS REPORTING revision, preserving your unchanged selector, '
    'traversal semantics, candidate choices, continuations, history handling and failure handling. '
    'Retain old harness/controls/plan/readiness versions and old outputs under distinct names; do not '
    'overwrite or delete failures. Add --save-per-start PATH. Write incrementally a JSONL record for '
    'EVERY start, including failures: stable start index/FEN, success, longest White length when '
    'universally successful, failure categories, gap/star/continuation flags, and repetition indicator '
    'where available. Keep all existing aggregate evidence and witnesses. Retain exact integer sum '
    'of successful starting lengths and denominator in summary (define failed-start treatment). '
    'Check parsing and rows using only small explicitly limited smoke runs and meaningful controls; '
    'DO NOT run a full traversal or start any background full run. Update measurement-plan.md, '
    'measurement-ready.json (all copies consistently) with exact new source raw SHA256 identities '
    'and a full command including --save-per-start plus summary output. State full_run_started=false. '
    'Explain precisely what changed; if a reporting-only change is impossible without semantic '
    'changes, report that rather than silently fixing your selector or traversal. Preserve the provider '
    'stream-interruption limitation. Save a dated access addendum and STOP after readiness. '
    'Coordinator will freeze the exact revision in Git before separate execution. Never delegate.'
)
command=prior['command'][:];command[-1]=prompt
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'first_reading_commit':prior['first_reading_commit'],'prior_preparation_commit':'1113a92',
        'author_code_exposed':False,'first_stage_files_read_only':True,
        'requested_model':'gemini-4-argon-high','requested_effort':'high','flash_fallback':False,
        'full_run_authorized':False,'command':command}
path=coord/(label+'-access.json');path.write_text(json.dumps(record,indent=2)+'\n')
print('Starting reporting-only preparation:',method,flush=True)
with (coord/(label+'-stream.jsonl')).open('w') as out,(coord/(label+'-stderr.log')).open('w') as err:
    result=subprocess.run(command,stdout=out,stderr=err,text=True)
record.update(exit_code=result.returncode,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
record['first_stage_files_unchanged']=all(hashlib.sha256((work/name).read_bytes()).hexdigest()==row['sha256_raw'] for name,row in baseline.items())
path.write_text(json.dumps(record,indent=2)+'\n');assert record['first_stage_files_unchanged']
print('Reporting-only preparation ended:',method,result.returncode,flush=True)
