"""Continue one isolated Argon review, preserving every preceding source version."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

method,previous,label,prompt_path,model=sys.argv[1:]
assert method == 'krk-half'
assert '/' not in label and '\\' not in label
base=Path('/home/danie/independent-reviews/gemini-2026-11-01-6255fe1-krk-half-restricted')
coord=base/'coordinator'/method
initial=json.loads((coord/'reading-access.json').read_text())
prev=json.loads((coord/(previous+'-access.json')).read_text())
assert 'exit_code' in prev, 'Wait for actual preceding process exit'
assert not (coord/(label+'-access.json')).exists()
prompt=Path(prompt_path).read_text()
events=[json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation=next(row['conversation_id'] for row in events if 'conversation_id' in row)
command=initial['command'][:]
i=command.index('--new-project')
command[i:i+1]=['--conversation',conversation]
command[-1]=prompt
for frozen_name in ('reading.md','access.md','selector.py','API.md','implementation-errata.md','implementation-access.md','test_smoke.py','generate_games.py','games.md','games.json','games.log','usability.md','games-access.md','02-measure.md','harness.py','controls.py','measurement-ready.json','measurement-plan.md','measurement-access.md','harness_v2.py','controls_v2.py','measurement-plan-v2.md','measurement-access-v2.md','measurement-ready-v2.json','harness_v3.py','controls_v3.py','measurement-plan-v3.md','measurement-access-v3.md','measurement-ready-v3.json','coordinator_audit_control.py','coordinator-v3-audit-control.json','harness_v4.py','controls_v4.py','measurement-plan-v4.md','measurement-access-v4.md','measurement-ready-v4.json','coordinator-v4-audit-control.json','selector_revised.py','harness_revised.py','controls_revised.py','implementation-revision.md','revised-plan.md','revised-ready.json','revised-access.md','coordinator_audit_control_revised.py'):
    if (base/'work'/method/'reading'/frozen_name).is_file():
        i=command.index('--clearenv'); command[i:i]=['--ro-bind',str(base/'work'/method/'reading'/frozen_name),'/work/'+frozen_name]
i=command.index('--clearenv'); command[i:i]=['--ro-bind',str(base/'work'/method/'reading/original-measurement'),'/work/original-measurement']
command[command.index('--model')+1]=model
work=base/'work'/method/'reading'
snapshot=coord/(label+'-before')
snapshot.mkdir()
hashes={}
for path in sorted(work.rglob('*')):
    relative=path.relative_to(work)
    if not path.is_file() or 'chess' in relative.parts or '__pycache__' in relative.parts:continue
    data=path.read_bytes()
    dest=snapshot/relative
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
    hashes[relative.as_posix()]=hashlib.sha256(data).hexdigest()
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'command':command,'previous_turn':previous,'same_isolated_profile_workspace_context':True,
        'before_sha256_raw':hashes,'requested_model':model,
        'requested_effort':'high','flash_fallback':model=='gemini-3.8-flash-high','author_code_exposed':False,'settings':json.loads((base/'profile'/method/'reading/.gemini/antigravity-cli/settings.json').read_text())}
(coord/(label+'-access.json')).write_text(json.dumps(record,indent=2)+'\n')
print('Continuing isolated high-effort review:',method,label,model,flush=True)
with (coord/(label+'-stream.jsonl')).open('w') as out,(coord/(label+'-stderr.log')).open('w') as err:
    result=subprocess.run(command,stdout=out,stderr=err,text=True)
record.update(exit_code=result.returncode,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(coord/(label+'-access.json')).write_text(json.dumps(record,indent=2)+'\n')
print('Reviewer turn ended:',result.returncode,flush=True)
