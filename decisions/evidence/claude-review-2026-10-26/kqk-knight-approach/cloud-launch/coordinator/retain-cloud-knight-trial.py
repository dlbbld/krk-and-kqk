"""Retain cloud launch provenance and exact two-file input; exclude auth config."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
base=Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8/cloud-knight-trial')
windows=Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
target=repo/'decisions/evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-launch'
assert not target.exists()
target.mkdir(parents=True)
oauth=json.loads((base/'private-config/.credentials.json').read_text())['claudeAiOauth']
def copy(source,dest):
    data=source.read_bytes()
    for key in ('accessToken','refreshToken'):
        assert not oauth.get(key) or oauth[key].encode() not in data, source.name
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
for source in (base/'coordinator').iterdir():
    if source.is_file() and source.name!='terminal-input': copy(source,target/'trace'/source.name)
for name in ('prompt.md','instructions.md'): copy(base/'packet'/name,target/'input'/name)
subprocess.run(['git','bundle','create',str(target/'input.git.bundle'),'--all'],cwd=base/'packet',check=True)
for name in ('start-cloud-knight.py','retry-cloud-knight-tty.py','cloud-terminal-input.py','cloud-knight-followup.py','retain-cloud-knight-trial.py'):
    copy(windows/'coordinator'/name,target/'coordinator'/name)
for source in (windows/'cloud-trial-proof').iterdir(): copy(source,target/'browser'/source.name)
manifest={'session_id':'session_01JJzA5quodWmgxr3HJWh66t',
          'url':'https://claude.ai/code/session_01JJzA5quodWmgxr3HJWh66t',
          'instruction_source_commit':'2d007c8e884efe8bca06291231c2d8e6636bd5e8',
          'input_git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=base/'packet',text=True).strip(),
          'model_ui':'Opus 5.5 High','status':'Session created, first input reads initiated, blocked by account session limit',
          'reset_local':'2026-10-26 11:10 Europe/Zurich',
          'followup_delivery':'Official CLI returned ok:true; no completed reviewer reply yet',
          'scope':'Separate repository containing two input files and one commit, no remotes. Default cloud environment context still requires reviewer access audit.',
          'not_retained':'Private authentication config intentionally excluded. No completed review artifacts exist yet.',
          'launcher_versions':'Initial launcher and final terminal driver retained; earlier terminal driver revisions were overwritten during terminal setup, while their original logs remain.',
          'sha256_raw':{p.relative_to(target).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in target.rglob('*') if p.is_file()}}
(target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Retained cloud launch:',manifest['session_id'],'files',len(manifest['sha256_raw']))
