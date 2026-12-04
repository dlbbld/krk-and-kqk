"""Retain the exact cloud measurement and redacted trace before any author-code access."""
import datetime
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
base=Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8/cloud-knight-trial')
windows=Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
downloads=Path('/mnt/c/Users/danie/Downloads')
expected={'stage2-measurement.bundle':'7bf283a233b647bc81b4e9d026f3be6126be39b2d2229e18dd2b6e77077cadc8',
          'stage2-measurement-manifest.json':'0f7145e20346529b21c69d5178552c2ba48e49fcac21d994e713d2d973dd821d',
          'stage2-measurement-raw-results.tar.gz':'80442f6c0b7fbb907fdc57e3177aab981038f5a41d29dfc22600749657b02902',
          'session-transcript-redacted.tar.gz':'f591964fe4c8262bcc54dde5282694fa5d35a0bf0351e2a644ad089dd28ab320'}
for name,digest in expected.items():assert hashlib.sha256((downloads/name).read_bytes()).hexdigest()==digest,name
manifest=json.loads((downloads/'stage2-measurement-manifest.json').read_text())
commit=manifest['measurement_commit']['sha1'];assert commit=='c61ca2890eae76a33271f14d25859b627b4a13c1'
work=base/'measurement-frozen-clone';assert not work.exists()
subprocess.run(['git','clone','--quiet',str(downloads/'stage2-measurement.bundle'),str(work)],check=True)
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=work,text=True).strip()==commit
subprocess.run(['git','fsck','--full'],cwd=work,check=True)
target=repo/'decisions/evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-measurement'
assert not target.exists();(target/'work').mkdir(parents=True);(target/'trace').mkdir()
first=json.loads((target.parent/'cloud-reading/manifest.json').read_text())
prep=json.loads((target.parent/'cloud-preparation/manifest.json').read_text())
for name,row in prep['files'].items():assert hashlib.sha256((work/name).read_bytes()).hexdigest()==row['sha256_raw'],name
files=subprocess.check_output(['git','ls-files'],cwd=work,text=True).splitlines()
assert set(files)==set(manifest['files'])
hashes={}
for name in files:
    data=(work/name).read_bytes();row=manifest['files'][name]
    assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],name
    assert b'[private account e-mail removed]' not in data.lower(),name
    saved=name;storage='raw';stored=data
    if len(data)>1024*1024 and not name.endswith('.gz'):
        saved=name+'.gz';storage='gzip';stored=gzip.compress(data,mtime=0)
    dest=target/'work'/saved;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(stored)
    hashes[name]={'sha256_raw':hashlib.sha256(data).hexdigest(),'bytes':len(data),'stored_path':saved,
                  'storage':storage,'sha256_stored':hashlib.sha256(stored).hexdigest()}
for name in expected:(target/name).write_bytes((downloads/name).read_bytes())
with tarfile.open(downloads/'session-transcript-redacted.tar.gz','r:gz') as archive:
    for member in archive.getmembers():
        assert not Path(member.name).is_absolute() and '..' not in Path(member.name).parts
        if member.isfile():
            data=archive.extractfile(member).read()
            assert b'[private account e-mail removed]' not in data.lower(),'Private account email in redacted trace'
for source,name in [(base/'coordinator/run-measurement.json','run-measurement-request.json'),
                    (windows/'cloud-trial-proof/completed-measurement-state.txt','browser-state.txt'),
                    (windows/'coordinator/freeze-cloud-measurement.py','freeze-cloud-measurement.py')]:
    (target/'trace'/name).write_bytes(source.read_bytes())
record={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cloud_commit':commit,
        'artifacts_sha256_raw':expected,'files':hashes,'all_preparation_and_first_stage_files_unchanged':True,
        'author_code_available':False,'input_instruction_commit':'2d007c8','comparison_target':'8778492',
        'trace':'Provider export redacts account identifiers; exact replacements and private-original hash are disclosed in its REDACTIONS.md. Snapshot precedes final reply, which browser evidence retains.',
        'limitation':'Deleted original first v2 smoke output remains unavailable; later completed runs are original and retained.'}
(target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('Frozen cloud measurement',commit,'files',len(files))
