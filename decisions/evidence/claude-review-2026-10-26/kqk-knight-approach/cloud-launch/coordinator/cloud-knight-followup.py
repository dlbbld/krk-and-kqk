"""Exercise supported follow-up delivery without supplying author information."""
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
base=Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8/cloud-knight-trial')
logs=base/'coordinator'
env={k:v for k,v in os.environ.items() if not k.startswith(('ANTHROPIC_','CLAUDE_'))}
env['CLAUDE_CONFIG_DIR']=str(base/'private-config')
message=('Coordinator follow-up: keep the initial-stage boundary in prompt.md. '
         'Only the two supplied files and ordinary chess mechanics are authorized inputs. '
         'If the account usage limit prevents work, preserve partial artifacts and report the blocker; '
         'do not purchase usage, change account billing or switch models. '
         'This is a delivery test and adds no method clarification.')
filename='followup.json'
if len(sys.argv)>1 and sys.argv[1]=='continue-now':
    filename='continue-now.json'
    message=('Please continue the KQK knight approach first-reading review now. '
             'Carry out the actual task in prompt.md using instructions.md: independently derive '
             'and implement the written rules, run the requested three to five complete local games, '
             'and save reading.md, games.md, usability.md, access.md and all independent source. '
             'Use Opus 5.5 at high effort. Do not stop merely because the interface displays a usage '
             'banner; attempt the work and report any actual request rejection. Keep the two input '
             'files unchanged. Do not fetch author code, tests, previous reviews or results. '
             'No exhaustive measurement yet. Commit completed first-stage artifacts to this isolated '
             'repository and report their commit and hashes, then await the next stage. '
             'This message adds no playing instruction or intended interpretation.')
assert not (logs/filename).exists(), 'Preserve original follow-up log'
command=['/home/danie/codex-verification/claude-cli/2.1.310/claude','--safe-mode','-p',
         '--cloud','session_01JJzA5quodWmgxr3HJWh66t','--output-format','json']
record={'sent_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':command,'message':message}
result=subprocess.run(command,input=message,text=True,env=env,cwd=base/'packet',capture_output=True)
record.update(exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr)
oauth=json.loads((base/'private-config/.credentials.json').read_text())['claudeAiOauth']
data=json.dumps(record,indent=2)+'\n'
for key in ('accessToken','refreshToken'):
    assert not oauth.get(key) or oauth[key] not in data
(logs/filename).write_text(data)
print(data)
raise SystemExit(result.returncode)
