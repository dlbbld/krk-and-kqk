from pathlib import Path
import json,hashlib,shutil,datetime,sys
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow');c=r/'coordinator'
local=Path.cwd()/'target/independent-kqk-knight-follow-gemini-2026-11-18'
e=Path.cwd()/'decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18'
e.mkdir(parents=True,exist_ok=True)
if not (e/'packet').exists():shutil.copytree(local/'packet',e/'packet')
(e/'coordinator').mkdir(exist_ok=True)
for p in local.glob('*.py'):shutil.copyfile(p,e/'coordinator'/p.name)
for name in ('environment.json','cli-capabilities.json','isolation-probe.json','model-inventory.txt','launch-prompt.txt','argon-status.json','argon-launch-command.json','launch-command.json'):
 if (c/name).exists() and not (e/name).exists():shutil.copyfile(c/name,e/name)
for p in c.glob('*-prompt.txt'):
 if not (e/p.name).exists():shutil.copyfile(p,e/p.name)
for p in c.glob('*-interruption.json'):
 if not (e/p.name).exists():shutil.copyfile(p,e/p.name)
if (r/'private/argon-stderr.log').exists() and not (e/'argon-provider-error.log').exists():
 shutil.copyfile(r/'private/argon-stderr.log',e/'argon-provider-error.log')
if (c/'supervision.jsonl').exists():shutil.copyfile(c/'supervision.jsonl',e/'supervision.jsonl')
if len(sys.argv)==1:sys.exit()
label=sys.argv[1];stage=c/'status.json'
status=json.loads(stage.read_text());assert status.get('exit_code')==0 or ('--partial' in sys.argv[2:] and 'exit_code' in status),status
out=e/label;out.mkdir(exist_ok=False)
manifest=json.loads((local/'packet/manifest.json').read_text())
for name,h in manifest['initial_inputs_sha256_lf'].items():
 assert hashlib.sha256((r/'work'/name).read_bytes()).hexdigest()==h,name
files={}
for p in sorted((r/'work').rglob('*')):
 rel=p.relative_to(r/'work')
 if not p.is_file() or 'chess' in rel.parts or '__pycache__' in rel.parts:continue
 assert not p.is_symlink()
 dest=out/'work'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 files[str(rel)]={'sha256_raw':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
audit=[]
for line in (r/'private/stream.jsonl').read_text().splitlines():
 try:row=json.loads(line)
 except ValueError:continue
 if row.get('event')=='init':
  audit.append(row);(c/'conversation-id.txt').write_text(row['conversation_id'])
 if row.get('event')=='step_update':
  st=row['step_update'];safe={k:v for k,v in st.items() if k in ('conversation_id','step_index','state','step_type','tool_name','duration_seconds')}
  if isinstance(st.get('tool_info'),dict):
   info=st['tool_info'];safe['tool_info']={k:v for k,v in info.items() if k in ('name','parameters')}
  audit.append({'event':'step_update','step_update':safe})
(out/'access-events.json').write_text(json.dumps(audit,indent=2)+'\n')
shutil.copyfile(stage,out/'execution-status.json')
(out/'manifest.json').write_text(json.dumps({'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate':manifest['source_commit'],'files':files,'inputs_verified':True,'author_source_exposed':(r/'work/author-comparison').exists(),'trace_policy':'Access/tool metadata only; model response and private reasoning omitted. Original retained privately outside repository.','private_stream_sha256':hashlib.sha256((r/'private/stream.jsonl').read_bytes()).hexdigest()},indent=2)+'\n')
print('Frozen',label,len(files),'files')
