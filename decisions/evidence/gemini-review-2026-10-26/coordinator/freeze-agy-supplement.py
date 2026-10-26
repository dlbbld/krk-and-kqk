"""Retain first-stage errata while proving every originally frozen file unchanged."""
import datetime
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
for name,row in initial['files'].items():assert hashlib.sha256((work/name).read_bytes()).hexdigest()==row['sha256_raw'],name
meta=json.loads((coord/'reading-games-errata-access.json').read_text());assert meta.get('exit_code')==0
validation=(coord/'coordinator-games-supplement-replay.json').read_bytes()
checks=json.loads(validation)['games'];assert len(checks)==5 and all(row.get('valid_start') and row.get('checkmate') for row in checks)
token=json.loads((profile/'.gemini/antigravity-cli/antigravity-oauth-token').read_bytes())
secrets=[]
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
target=parent/'reading-supplement';assert not target.exists();(target/'work').mkdir(parents=True);(target/'trace').mkdir()
files={}
for path in sorted(work.rglob('*')):
    relative=path.relative_to(work);name=relative.as_posix()
    if not path.is_file() or name in initial['files'] or '__pycache__' in relative.parts or path.suffix=='.pyc':continue
    data=path.read_bytes();guard(data,name)
    dest=target/'work'/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    files[name]={'sha256_raw':hashlib.sha256(data).hexdigest(),'bytes':len(data),'stored_path':name,'storage':'raw','sha256_stored':hashlib.sha256(data).hexdigest()}
for name in ('first-stage-errata.md','games-supplement.md','access-supplement.md'):assert name in files,name
for name in ('reading-games-errata-access.json','reading-games-errata-stream.jsonl','reading-games-errata-stderr.log'):
    data=(coord/name).read_bytes();guard(data,name);(target/'trace'/name).write_bytes(data)
events=[json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation=next(row['conversation_id'] for row in events if 'conversation_id' in row)
data=(profile/'.gemini/antigravity-cli/brain'/conversation/'.system_generated/logs/transcript_full.jsonl').read_bytes()
(coord/'private-original-transcript-at-supplement-freeze.jsonl').write_bytes(data)
rows=[json.loads(line) for line in data.splitlines()];clean_rows=[];omitted=0
for row in rows:
    if 'thinking' in row:row.pop('thinking');row['coordinator_omitted_fields']=['thinking'];omitted+=1
    clean_rows.append(re.sub(r'(?i)daniel\.baechli@gmail\.com','[REDACTED-ACCOUNT-EMAIL]',json.dumps(row,ensure_ascii=False))+'\n')
clean=''.join(clean_rows).encode();guard(clean,'public transcript')
(target/'trace/public-transcript.jsonl').write_bytes(clean)
old=(parent/'reading/trace/public-transcript.jsonl').read_bytes()
guard(validation,'coordinator validation');(target/'coordinator-games-replay.json').write_bytes(validation)
record={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':method,
        'stage':'first-reading-example-errata','all_original_first_stage_files_unchanged':True,
        'original_first_stage_commit':'d5dcd66','author_code_exposed':False,'files':files,
        'coordinator_games_replay_sha256_raw':hashlib.sha256(validation).hexdigest(),
        'public_transcript_sha256_raw':hashlib.sha256(clean).hexdigest(),'public_transcript_rows':len(rows),
        'public_transcript_extends_prior_export_byte_exactly':clean.startswith(old),
        'private_original_transcript_sha256_raw':hashlib.sha256(data).hexdigest(),'reasoning_fields_omitted':omitted,
        'additional_input':'Coordinator ordinary chess-legality replay of the reviewer own examples; no author material',
        'model':'gemini-4-argon-high','effort':'high','flash_fallback':False}
(target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('Frozen first-stage supplement',method,'new files',len(files),'all originals unchanged, five games replay')
