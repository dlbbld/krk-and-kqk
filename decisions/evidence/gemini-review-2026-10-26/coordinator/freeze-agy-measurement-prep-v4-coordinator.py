"""Retain exact generic harness before any full-domain execution."""
import datetime
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
method=sys.argv[1]
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
coord=base/'coordinator'/method;work=base/'work'/method/'reading';profile=base/'profile'/method/'reading'
parent=repo/'decisions/evidence/gemini-review-2026-10-26'/method
initial=json.loads((parent/'reading/manifest.json').read_text())
supplement=json.loads((parent/'reading-supplement/manifest.json').read_text())
baseline=initial['files']|supplement['files']
for name,row in baseline.items():assert hashlib.sha256((work/name).read_bytes()).hexdigest()==row['sha256_raw'],name
meta=json.loads((coord/'measurement-audit-preparation-access.json').read_text());assert 'exit_code' in meta
ready_paths=[work/'measurement/coordinator-audit-ready.json'];assert ready_paths[0].exists()
assert len({path.read_bytes() for path in ready_paths})==1,'Multiple different readiness files'
ready=json.loads(ready_paths[0].read_text());assert ready.get('full_run_started') is False
token=json.loads((profile/'.gemini/antigravity-cli/antigravity-oauth-token').read_bytes());secrets=[]
def collect(obj,key=''):
    if isinstance(obj,dict):
        for k,v in obj.items():collect(v,k)
    elif isinstance(obj,list):
        for v in obj:collect(v,key)
    elif isinstance(obj,str) and 'token' in key.lower() and len(obj)>30 and not obj.startswith('http'):secrets.append(obj.encode())
collect(token);assert secrets
def guard(data,name):
    assert all(secret not in data for secret in secrets),'Credential in '+name
    assert b'daniel.baechli@gmail.com' not in data.lower(),'Private account email in '+name
target=parent/'measurement-preparation-v4';assert not target.exists();(target/'work').mkdir(parents=True);(target/'trace').mkdir()
files={}
for path in sorted(work.rglob('*')):
    relative=path.relative_to(work);name=relative.as_posix()
    if not path.is_file() or name in baseline or '__pycache__' in relative.parts or path.suffix=='.pyc':continue
    assert not path.is_symlink(),name
    data=path.read_bytes();guard(data,name);stored=data;saved=name;storage='raw'
    if len(data)>1024*1024 and path.suffix!='.gz':stored=gzip.compress(data,mtime=0);saved=name+'.gz';storage='gzip'
    assert len(stored)<90*1024*1024,'Separate large-artifact retention needed: '+name
    dest=target/'work'/saved;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(stored)
    files[name]={'sha256_raw':hashlib.sha256(data).hexdigest(),'bytes':len(data),'stored_path':saved,
                 'storage':storage,'sha256_stored':hashlib.sha256(stored).hexdigest()}
for name in ('measurement-audit-preparation-access.json','measurement-audit-preparation-stream.jsonl','measurement-audit-preparation-stderr.log'):
    data=(coord/name).read_bytes();guard(data,name);(target/'trace'/name).write_bytes(data)
events=[json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation=next(row['conversation_id'] for row in events if 'conversation_id' in row)
raw=(profile/'.gemini/antigravity-cli/brain'/conversation/'.system_generated/logs/transcript_full.jsonl').read_bytes()
(coord/'private-original-transcript-at-preparation-v4-freeze.jsonl').write_bytes(raw)
rows=[json.loads(line) for line in raw.splitlines()];public=[];omitted=0
for row in rows:
    if 'thinking' in row:row.pop('thinking');row['coordinator_omitted_fields']=['thinking'];omitted+=1
    public.append(re.sub(r'(?i)daniel\.baechli@gmail\.com','[REDACTED-ACCOUNT-EMAIL]',json.dumps(row,ensure_ascii=False))+'\n')
clean=''.join(public).encode();guard(clean,'public transcript');(target/'trace/public-transcript.jsonl').write_bytes(clean)
old=(parent/'measurement-preparation-v3/trace/public-transcript.jsonl').read_bytes()
record={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':method,
        'stage':'generic-measurement-preparation-v4-audit-preservation','first_stage_commit':meta['first_reading_commit'],
        'all_first_stage_files_unchanged':True,'author_code_exposed':False,'full_run_started':False,
        'ready_path':ready_paths[0].relative_to(work).as_posix(),'readiness':ready,'readiness_author':'Coordinator after Gemini quota interruption','reviewer_readiness_incomplete':True,'files':files,
        'identical_ready_paths':[path.relative_to(work).as_posix() for path in ready_paths],
        'public_transcript_sha256_raw':hashlib.sha256(clean).hexdigest(),'public_transcript_rows':len(rows),
        'public_transcript_extends_prior_export_byte_exactly':clean.startswith(old),
        'private_original_transcript_sha256_raw':hashlib.sha256(raw).hexdigest(),'reasoning_fields_omitted':omitted,
        'model':'gemini-4-argon-high','effort':'high','flash_fallback':False,
        'execution_gate':'Commit this exact preparation before any full-domain run; reconstruct baseline plus these files and verify raw source identities.'}
(target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('Frozen generic Argon preparation',method,'new files',len(files),'full run not started')
