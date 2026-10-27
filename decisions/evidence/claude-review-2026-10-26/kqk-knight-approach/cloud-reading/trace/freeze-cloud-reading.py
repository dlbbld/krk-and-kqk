"""Verify downloaded cloud export and retain exact first-reading commit before measurement."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
base=Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8/cloud-knight-trial')
windows=Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
downloads=Path('/mnt/c/Users/danie/Downloads')
bundle=downloads/'first-stage.bundle'
manifest_path=downloads/'first-stage.manifest.json'
assert hashlib.sha256(bundle.read_bytes()).hexdigest()=='e5c98d1ba70d4fea782267af143489a940c739b8fb4d5d8c38b07d5e5fa761a3'
assert hashlib.sha256(manifest_path.read_bytes()).hexdigest()=='7ebf4bee74e6df4daeb7851d241d0160ef860f6e1649bc75b67f47f87c082e49'
work=base/'first-reading-frozen-clone'
assert not work.exists()
subprocess.run(['git','clone','--quiet',str(bundle),str(work)],check=True)
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=work,text=True).strip()
assert commit=='dc10c35fa0ef916db85f326b8aa26e5b073fd8de'
subprocess.run(['git','fsck','--full'],cwd=work,check=True)
target=repo/'decisions/evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-reading'
assert not target.exists()
(target/'work').mkdir(parents=True)
(target/'trace').mkdir()
secrets=[]
for cfg in (base/'private-config/.credentials.json',Path('/mnt/c/Users/danie/.claude/.credentials.json')):
    oauth=json.loads(cfg.read_text()).get('claudeAiOauth',{})
    secrets.extend(v.encode() for k,v in oauth.items() if k in ('accessToken','refreshToken') and v)
def copy(source,dest):
    data=source.read_bytes()
    assert all(s not in data for s in secrets)
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
for name in ('prompt.md','instructions.md'):
    assert (work/name).read_bytes()==(windows/'reviewer/kqk-knight-approach'/name).read_bytes(),name
files=subprocess.check_output(['git','ls-files'],cwd=work,text=True).splitlines()
hashes={}
for name in files:
    path=work/name
    assert path.is_file() and not path.is_symlink()
    copy(path,target/'work'/name)
    hashes[name]={'sha256_raw':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size}
copy(bundle,target/'first-stage.bundle')
copy(manifest_path,target/'reviewer-export-manifest.json')
copy(base/'coordinator/export-first-stage.json',target/'trace/export-request.json')
copy(windows/'coordinator/freeze-cloud-reading.py',target/'trace/freeze-cloud-reading.py')
for name in ('reading.md','games.md','usability.md','access.md'):assert (target/'work'/name).exists()
record={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'session_id':'session_01JJzA5quodWmgxr3HJWh66t','cloud_commit':commit,
        'input_instruction_commit':'2d007c8','author_code_available':False,
        'model_effort':'Cloud UI Opus 5.5 High; service-side model identity not independently attested',
        'bundle_sha256_raw':hashlib.sha256(bundle.read_bytes()).hexdigest(),
        'reviewer_manifest_sha256_raw':hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        'files':hashes,'raw_hash_convention':'exact downloaded Git blob bytes, no line-ending conversion',
        'trace_limit':'Browser-visible conversation and downloaded source retained; complete structured cloud API/tool event stream is not exposed by the supported CLI.'}
(target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('Frozen cloud reading:',commit,'files:',len(files))
