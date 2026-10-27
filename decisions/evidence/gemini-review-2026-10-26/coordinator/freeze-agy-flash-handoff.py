"""Freeze the explicit mixed-model handoff without copying growing measurement outputs."""
import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
method=sys.argv[1]
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
work=base/'work'/method/'reading';coord=base/'coordinator'/method;profile=base/'profile'/method/'reading'
parent=repo/'decisions/evidence/gemini-review-2026-10-26'/method
meta=json.loads((coord/'flash-handoff-access.json').read_text());assert meta['exit_code']==0 and meta['all_prior_root_files_unchanged']
token=json.loads((profile/'.gemini/antigravity-cli/antigravity-oauth-token').read_bytes());secrets=[]
def collect(obj,key=''):
    if isinstance(obj,dict):
        for k,v in obj.items():collect(v,k)
    elif isinstance(obj,list):
        for v in obj:collect(v,key)
    elif isinstance(obj,str) and 'token' in key.lower() and len(obj)>30 and not obj.startswith('http'):secrets.append(obj.encode())
collect(token);assert secrets
def guard(data,name):
    assert all(s not in data for s in secrets),'Credential in '+name
    assert b'daniel.baechli@gmail.com' not in data.lower(),'Account email in '+name
target=parent/'flash-handoff';assert not target.exists();(target/'work').mkdir(parents=True);(target/'trace').mkdir()
files={}
for name in ('flash-handoff.md','access-flash-handoff.md'):
    data=(work/name).read_bytes();guard(data,name);(target/'work'/name).write_bytes(data)
    files[name]={'bytes':len(data),'sha256_raw':hashlib.sha256(data).hexdigest(),
        'stored_path':name,'storage':'raw','sha256_stored':hashlib.sha256(data).hexdigest()}
for name in ('flash-handoff-access.json','flash-handoff-stream.jsonl','flash-handoff-stderr.log'):
    data=(coord/name).read_bytes();guard(data,name);(target/'trace'/name).write_bytes(data)
events=[json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation=next(row['conversation_id'] for row in events if 'conversation_id' in row)
raw=(profile/'.gemini/antigravity-cli/brain'/conversation/'.system_generated/logs/transcript_full.jsonl').read_bytes()
(coord/'private-original-transcript-at-flash-handoff-freeze.jsonl').write_bytes(raw)
rows=[json.loads(line) for line in raw.splitlines()];public=[];omitted=0
for row in rows:
    if 'thinking' in row:row.pop('thinking');row['coordinator_omitted_fields']=['thinking'];omitted+=1
    public.append(re.sub(r'(?i)daniel\.baechli@gmail\.com','[REDACTED-ACCOUNT-EMAIL]',json.dumps(row,ensure_ascii=False))+'\n')
clean=''.join(public).encode();guard(clean,'public transcript');(target/'trace/public-transcript.jsonl').write_bytes(clean)
prep='measurement-preparation-v3' if method=='kqk-half' else 'measurement-preparation-v4'
old=(parent/prep/'trace/public-transcript.jsonl').read_bytes()
record={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':method,
    'stage':'explicit-model-handoff-before-author-code','files':files,'author_code_exposed':False,
    'previous_model':'gemini-4-argon-high','model':'gemini-3.8-flash-high','effort':'high',
    'user_authorized_model_switch':True,'fresh_independent_review':False,'measurement_was_still_running':True,
    'public_transcript_sha256_raw':hashlib.sha256(clean).hexdigest(),'public_transcript_rows':len(rows),
    'public_transcript_extends_prior_export_byte_exactly':clean.startswith(old),
    'private_original_transcript_sha256_raw':hashlib.sha256(raw).hexdigest(),'reasoning_fields_omitted':omitted}
(target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('Frozen Flash High handoff',method)
