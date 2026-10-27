"""Verify and retain the committed cloud harness checkpoint before full execution."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
base=Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8/cloud-knight-trial')
windows=Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
downloads=Path('/mnt/c/Users/danie/Downloads')
bundle=downloads/'stage2-preparation.bundle';ready=downloads/'measurement-ready.json'
assert hashlib.sha256(bundle.read_bytes()).hexdigest()=='d997246f656f744d105d3b446c8b0e3ab09da132d9b48ed45ac9ef626566bb04'
assert hashlib.sha256(ready.read_bytes()).hexdigest()=='559f8fc9bdb4f5872814cc3a4739daed80f05d6bd65f3d481f646259478b4db1'
manifest=json.loads(ready.read_text())
commit=manifest['preparation_commit']['sha1']
assert commit=='1d1a954787afd028986ed485c73fa60a252f4945'
work=base/'measurement-preparation-frozen-clone';assert not work.exists()
subprocess.run(['git','clone','--quiet',str(bundle),str(work)],check=True)
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=work,text=True).strip()==commit
subprocess.run(['git','fsck','--full'],cwd=work,check=True)
target=repo/'decisions/evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-preparation'
assert not target.exists();(target/'work').mkdir(parents=True);(target/'trace').mkdir()
first=target.parent/'cloud-reading'
first_manifest=json.loads((first/'manifest.json').read_text())
for name,row in first_manifest['files'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest()==row['sha256_raw'],name
files=subprocess.check_output(['git','ls-files'],cwd=work,text=True).splitlines()
assert set(files)==set(manifest['freeze_files'])
hashes={}
for name in files:
    source=work/name;data=source.read_bytes();expected=manifest['freeze_files'][name]
    assert len(data)==expected['bytes'] and hashlib.sha256(data).hexdigest()==expected['sha256'],name
    dest=target/'work'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    hashes[name]={'sha256_raw':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
for source,dest in ((bundle,target/'stage2-preparation.bundle'),(ready,target/'measurement-ready.json'),
                    (base/'coordinator/prepare-measurement.json',target/'trace/preparation-request.json'),
                    (windows/'coordinator/freeze-cloud-preparation.py',target/'trace/freeze-cloud-preparation.py')):
    dest.write_bytes(source.read_bytes())
record={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cloud_commit':commit,
        'source_sha256_raw':manifest['source_sha256_raw'],'files':hashes,
        'first_stage_unchanged':True,'author_code_available':False,'full_execution_started':False,
        'limitation':'Reviewer disclosed deleting original first v2 smoke output. Later versions and controls retained; no claim that deleted output was recovered.'}
(target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('Frozen cloud preparation',commit,'files',len(files))
