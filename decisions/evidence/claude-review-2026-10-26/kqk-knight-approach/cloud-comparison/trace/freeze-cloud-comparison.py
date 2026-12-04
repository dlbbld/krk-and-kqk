"""Verify and retain the completed cloud comparison and its complete state archive."""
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
downloads=windows/'cloud-comparison-downloads'
expected={
 'stage3-comparison.bundle':'23ac7c2a8949c25774374e27b3c2a51d3e23305008475cbea297d2adb2c32327',
 'stage3-comparison-evidence.tar':'9acc2c6b284e93e475b6a21b4588a271929748c4cb26068ff10ec93a0228c416',
 'stage3-comparison-manifest.json':'81f78084b8f7ce07f97852535a23dcf4515370dee08670a14223f47e530adb0f',
 'session-transcript-continuation-redacted.tar.gz':'041dab3b7b27ecab807a0d57fce494c30c6b2b7d5ec44e150ddac7ae57c8ea34'}
for name,digest in expected.items():assert hashlib.sha256((downloads/name).read_bytes()).hexdigest()==digest,name
manifest=json.loads((downloads/'stage3-comparison-manifest.json').read_text())
commit=manifest['comparison_commit']['sha1'];assert commit=='c140f394048e170484308c4141473537211bfb8a'
clone=base/'comparison-frozen-clone';assert not clone.exists()
subprocess.run(['git','clone','--quiet',str(downloads/'stage3-comparison.bundle'),str(clone)],check=True)
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=clone,text=True).strip()==commit
subprocess.run(['git','fsck','--full'],cwd=clone,check=True)
target=repo/'decisions/evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-comparison'
assert not target.exists();(target/'work').mkdir(parents=True);(target/'trace').mkdir()
previous=json.loads((target.parent/'cloud-measurement/manifest.json').read_text())
for name,row in previous['files'].items():assert hashlib.sha256((clone/name).read_bytes()).hexdigest()==row['sha256_raw'],name
files=subprocess.check_output(['git','ls-files'],cwd=clone,text=True).splitlines()
assert set(files)==set(manifest['files'])
hashes={}
for name in files:
    data=(clone/name).read_bytes();row=manifest['files'][name]
    assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],name
    assert b'[private account e-mail removed]' not in data.lower(),name
    saved=name;storage='raw';stored=data
    if len(data)>1024*1024 and not name.endswith('.gz'):
        saved=name+'.gz';storage='gzip';stored=gzip.compress(data,mtime=0)
    dest=target/'work'/saved;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(stored)
    hashes[name]={'sha256_raw':hashlib.sha256(data).hexdigest(),'bytes':len(data),'stored_path':saved,
                  'storage':storage,'sha256_stored':hashlib.sha256(stored).hexdigest()}
verified=[]
with tarfile.open(downloads/'stage3-comparison-evidence.tar','r:') as archive:
    actual={member.name:member for member in archive.getmembers() if member.isfile()}
    assert set(actual)==set(manifest['evidence_files'])
    for name,row in manifest['evidence_files'].items():
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        data=archive.extractfile(actual[name]).read()
        assert len(data)==row['compressed_bytes'] and hashlib.sha256(data).hexdigest()==row['compressed_sha256'],name
        digest=hashlib.sha256();size=0;rows=0
        with gzip.GzipFile(fileobj=archive.extractfile(actual[name])) as handle:
            while chunk:=handle.read(1024*1024):digest.update(chunk);size+=len(chunk);rows+=chunk.count(b'\n')
        assert digest.hexdigest()==row['raw_sha256'] and size==row['raw_bytes'] and rows==row['raw_rows'],name
        verified.append(name)
with tarfile.open(downloads/'session-transcript-continuation-redacted.tar.gz','r:gz') as archive:
    for member in archive.getmembers():
        assert not Path(member.name).is_absolute() and '..' not in Path(member.name).parts
        if member.isfile():assert b'[private account e-mail removed]' not in archive.extractfile(member).read().lower(),member.name
for name in [*expected,'SHA256SUMS.txt','session-transcript-continuation-redacted.tar.gz.sha256']:
    (target/name).write_bytes((downloads/name).read_bytes())
for source,name in [(windows/'coordinator/cloud-compare-message.md','code-comparison-handoff.md'),
                    (windows/'cloud-trial-proof/completed-comparison-state.txt','browser-state.txt'),
                    (windows/'coordinator/freeze-cloud-comparison.py','freeze-cloud-comparison.py')]:
    (target/'trace'/name).write_bytes(source.read_bytes())
record={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cloud_commit':commit,
        'artifacts_sha256_raw':expected,'files':hashes,'all_measurement_and_earlier_files_unchanged':True,
        'verified_full_archived_evidence_files':verified,'author_code_available':True,
        'input_instruction_commit':'2d007c8','author_source_commit':'8778492','runtime_source_identity':'e4e7d81c5b593e36',
        'trace':'Continuation records 855-1167; previous 854 records verified unchanged by provider. Same redaction script removes account identifiers and over-redacts 70 CLI-name occurrences; actual commands remain in comparison.md.',
        'complete_states':'Every per-state file is preserved compressed inside the exact evidence tar, with raw/stored hashes, row counts and sizes in the provider manifest.'}
(target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('Frozen cloud comparison',commit,'tracked files',len(files),'complete archived evidence files',len(verified))
