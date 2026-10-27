"""Continue the same isolated Argon context after repeated stream-idle errors."""
import datetime
import json
import os
from pathlib import Path
import signal
import subprocess

base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
coord=base/'coordinator/kqk-half'
label='reading-recovery-1'
assert not (coord/(label+'-access.json')).exists()
stopped=[]
for proc in Path('/proc').iterdir():
    if not proc.name.isdigit():continue
    try:args=(proc/'cmdline').read_bytes().split(b'\0')
    except (FileNotFoundError,PermissionError,ProcessLookupError):continue
    if len(args)>=4 and args[1].endswith(b'/run-agy-stage.py') and args[2:4]==[b'kqk-half',b'reading']:
        os.kill(int(proc.name),signal.SIGTERM)
        stopped.append(proc.name)
assert stopped, 'Original coordinator must be identified exactly'
prompt=('Continue this SAME written-only review context, using Gemini 4 Argon HIGH. '
        'The coordinator observed two stream idle timeout retries after reading the inputs. '
        'No author code, tests, results or other reviews have been exposed. Keep the same isolation. '
        'Make progress incrementally to avoid another long response without saved work. '
        'For this turn ONLY, write reading.md with your current interpretation, precise uncertainty '
        'findings and a short plan for the independent implementation. Save a partial report if '
        'necessary. Do not implement the complete selector or play all games in this turn; those '
        'will follow in this same first-reading stage. Do not perform exhaustive measurement. '
        'Do not invent method repairs. Stop after saving reading.md and a concise public response.')
meta=json.loads((coord/'reading-access.json').read_text())
command=meta['command'][:]
i=command.index('--new-project')
command[i:i+1]=['--conversation','8bf3fcd8-b914-4573-991f-c73e189de395']
command[-1]=prompt
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'reason':'Two stream idle timeouts (5m0s), automatic retries; no report files saved. Preserve original trace and same isolated context; split first-stage deliverables.',
        'stopped_coordinator_pids':stopped,'command':command,'same_profile_workspace_context':True,
        'requested_model':'gemini-4-argon-high','requested_effort':'high','flash_fallback':False}
(coord/(label+'-access.json')).write_text(json.dumps(record,indent=2)+'\n')
print('Continuing same Argon High context, incremental reading report',flush=True)
with (coord/(label+'-stream.jsonl')).open('w') as out,(coord/(label+'-stderr.log')).open('w') as err:
    result=subprocess.run(command,stdout=out,stderr=err,text=True)
record.update(exit_code=result.returncode,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(coord/(label+'-access.json')).write_text(json.dumps(record,indent=2)+'\n')
print('Argon recovery turn ended:',result.returncode,flush=True)
