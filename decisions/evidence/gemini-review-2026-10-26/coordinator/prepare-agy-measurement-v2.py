"""Begin generic harness preparation only after the exact first reading is in Git."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

method,freeze_commit=sys.argv[1:]
assert method in ('kqk-half','kqk-quarter')
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
coord=base/'coordinator'/method
work=base/'work'/method/'reading'
windows=Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
evidence_relative='decisions/evidence/gemini-review-2026-10-26/'+method+'/reading/'
manifest_raw=subprocess.check_output(['git','show',freeze_commit+':'+evidence_relative+'manifest.json'],cwd=repo)
manifest=json.loads(manifest_raw)
assert manifest['author_code_exposed'] is False
supplement_relative='decisions/evidence/gemini-review-2026-10-26/'+method+'/reading-supplement/'
supplement_raw=subprocess.check_output(['git','show',freeze_commit+':'+supplement_relative+'manifest.json'],cwd=repo)
supplement=json.loads(supplement_raw)
assert supplement['all_original_first_stage_files_unchanged'] and not supplement['author_code_exposed']
all_frozen_files=manifest['files']|supplement['files']
initial=json.loads((coord/'reading-access.json').read_text())
last=json.loads((coord/'reading-games-errata-access.json').read_text());assert last.get('exit_code')==0
for name,row in all_frozen_files.items():
    data=(work/name).read_bytes();assert hashlib.sha256(data).hexdigest()==row['sha256_raw'],name
    source_relative=evidence_relative if name in manifest['files'] else supplement_relative
    committed=subprocess.check_output(['git','show',freeze_commit+':'+source_relative+'work/'+row['stored_path']],cwd=repo)
    assert hashlib.sha256(committed).hexdigest()==row['sha256_stored'],name
packet=(windows/'coordinator'/method/'02-measure.md').read_text()
prompt=('Continue the same isolated review with Gemini 4 Argon HIGH. The complete written-only '
        'first reading is now retained in real Git commit '+freeze_commit+'. Every first-stage '
        'file is verified unchanged and mounted read-only. No author code, results, prior reviews '
        'or other method implementation is available. Your earlier CLI results reported stream '
        'interruption after saving deliverables; keep that limitation disclosed.\n\n'
        'THIS TURN IS PREPARATION ONLY. Read the generic measurement requirements below. Write '
        'a generic exhaustive harness that calls your unchanged selector, small meaningful controls '
        'and a measurement-plan.md. Use a new measurement/ folder. Run only controls and explicitly '
        'limited smoke tests; retain all versions and original outputs, including failures. Do not '
        'run a full-domain method traversal or start a background full run. Do not rewrite your '
        'selector or silently replace its interpretation with a faster controller. If optimization '
        'is needed, explain the issue and preserve original source/results.\n\n'
        'Before exhaustive execution, save measurement-ready.json naming every harness/control '
        'source file with raw SHA-256, the exact intended full-run and control commands, and '
        'full_run_started=false. Include toolchain/library identities and the dated access addendum. '
        'Then STOP this turn. The coordinator must retain the exact harness in another real Git '
        'commit before sending a separate explicit full-run instruction. Do not wait/poll for a '
        'sentinel or keep the model session open. Never switch model or delegate.\n\n'+packet)
events=[json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation=next(row['conversation_id'] for row in events if 'conversation_id' in row)
command=initial['command'][:]
i=command.index('--new-project');command[i:i+1]=['--conversation',conversation]
i=command.index('--clearenv')
binds=[]
for name in all_frozen_files:
    if name in initial['initial_inputs_sha256_raw'] or name.startswith('chess/'):continue
    binds+=['--ro-bind',str(work/name),'/work/'+name]
command[i:i]=binds
command[-1]=prompt
label='measurement-preparation';assert not (coord/(label+'-access.json')).exists()
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'first_reading_commit':freeze_commit,'first_reading_manifest_sha256_raw':hashlib.sha256(manifest_raw).hexdigest(),
        'first_reading_supplement_manifest_sha256_raw':hashlib.sha256(supplement_raw).hexdigest(),
        'first_stage_files_verified_unchanged':True,'first_stage_files_read_only':True,
        'author_code_exposed':False,'requested_model':'gemini-4-argon-high','requested_effort':'high',
        'flash_fallback':False,'full_run_authorized':False,'command':command}
(coord/(label+'-access.json')).write_text(json.dumps(record,indent=2)+'\n')
print('Preparing generic Argon harness only:',method,flush=True)
with (coord/(label+'-stream.jsonl')).open('w') as out,(coord/(label+'-stderr.log')).open('w') as err:
    result=subprocess.run(command,stdout=out,stderr=err,text=True)
record.update(exit_code=result.returncode,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(coord/(label+'-access.json')).write_text(json.dumps(record,indent=2)+'\n')
print('Argon preparation ended:',result.returncode,flush=True)
