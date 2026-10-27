"""Freeze completed written-only Argon artifacts; never copy credential profiles."""
import datetime
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

method,last_label=sys.argv[1:]
assert method in ('kqk-half','kqk-quarter')
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
coord=base/'coordinator'/method
work=base/'work'/method/'reading'
profile=base/'profile'/method/'reading'
meta=json.loads((coord/'reading-access.json').read_text())
assert json.loads((coord/(last_label+'-access.json')).read_text()).get('exit_code')==0
for required in ('reading.md','games.md','usability.md','access.md'):assert (work/required).is_file(),required
assert any(work.glob('*.py')) or any(work.glob('src/*.py'))
for name,expected in meta['initial_inputs_sha256_raw'].items():assert hashlib.sha256((work/name).read_bytes()).hexdigest()==expected,name
token_file=profile/'.gemini/antigravity-cli/antigravity-oauth-token'
token_data=token_file.read_bytes()
secrets=[]
def collect(obj,key=''):
    if isinstance(obj,dict):
        for k,value in obj.items():collect(value,k)
    elif isinstance(obj,list):
        for value in obj:collect(value,key)
    elif isinstance(obj,str) and 'token' in key.lower() and len(obj)>30 and not obj.startswith('http'):
        secrets.append(obj.encode())
try:collect(json.loads(token_data))
except (ValueError,UnicodeDecodeError):secrets.append(token_data)
assert secrets,'Credential scanner must identify token values without printing them'
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
target=repo/'decisions/evidence/gemini-review-2026-10-26'/method/'reading'
assert not target.exists()
(target/'work').mkdir(parents=True);(target/'trace').mkdir()
def guard(data,name):
    assert all(secret not in data for secret in secrets),'Credential in '+name
    assert b'daniel.baechli@gmail.com' not in data.lower(),'Private account email in '+name
hashes={}
for path in sorted(work.rglob('*')):
    relative=path.relative_to(work)
    if not path.is_file() or '__pycache__' in relative.parts or path.suffix=='.pyc':continue
    assert not path.is_symlink(),str(relative)
    data=path.read_bytes();name=relative.as_posix();guard(data,name)
    stored=data;saved=name;storage='raw'
    if len(data)>1024*1024 and path.suffix!='.gz':
        stored=gzip.compress(data,mtime=0);saved=name+'.gz';storage='gzip'
    dest=target/'work'/saved;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(stored)
    hashes[name]={'sha256_raw':hashlib.sha256(data).hexdigest(),'bytes':len(data),
                  'stored_path':saved,'storage':storage,'sha256_stored':hashlib.sha256(stored).hexdigest()}
traces={}
for path in sorted(coord.rglob('*')):
    if not path.is_file() or path.suffix=='.pyc' or '__pycache__' in path.parts:continue
    relative=path.relative_to(coord);data=path.read_bytes();guard(data,str(relative))
    dest=target/'trace/coordinator'/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    traces['coordinator/'+relative.as_posix()]=hashlib.sha256(data).hexdigest()
events=[json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation=next(row['conversation_id'] for row in events if 'conversation_id' in row)
raw=profile/'.gemini/antigravity-cli/brain'/conversation/'.system_generated/logs/transcript_full.jsonl'
data=raw.read_bytes();private=coord/'private-original-transcript-at-reading-freeze.jsonl'
assert not private.exists();private.write_bytes(data)
rows=[json.loads(line) for line in data.splitlines()]
removed=0;replacements=0;public=[]
for row in rows:
    if 'thinking' in row:
        row.pop('thinking');row['coordinator_omitted_fields']=['thinking'];removed+=1
    encoded=json.dumps(row,ensure_ascii=False)
    encoded,n=re.subn(r'(?i)daniel\.baechli@gmail\.com','[REDACTED-ACCOUNT-EMAIL]',encoded);replacements+=n
    public.append(encoded+'\n')
clean=''.join(public).encode();guard(clean,'public transcript')
(target/'trace/public-transcript.jsonl').write_bytes(clean)
record={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'method':method,'stage':'completed-first-reading','input_instruction_commit':'2d007c8',
        'requested_model':'gemini-4-argon-high','requested_effort':'high','flash_fallback':False,
        'author_code_exposed':False,'files':hashes,'trace_sha256_raw':traces,
        'provider_result_statuses':{},
        'transcript':{'private_original_sha256_raw':hashlib.sha256(data).hexdigest(),
                      'private_original_bytes':len(data),'public_sha256_raw':hashlib.sha256(clean).hexdigest(),
                      'rows':len(rows),'reasoning_fields_omitted':removed,'account_email_replacements':replacements,
                      'policy':'Preserve public prompts, source/tool calls and results; omit provider thinking fields and credential configuration. Original remains private; do not claim public byte identity.'}}
for path in sorted(coord.glob('*-stream.jsonl')):
    for line in path.read_text().splitlines():
        row=json.loads(line)
        if row.get('event')=='result':record['provider_result_statuses'][path.name]={k:v for k,v in row.get('result',{}).items() if k in ('status','error','duration_seconds','num_turns','usage')}
(target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('Frozen Argon first reading',method,'files',len(hashes),'public transcript rows',len(rows))
