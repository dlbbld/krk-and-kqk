from pathlib import Path
import sys,json,hashlib,shutil,gzip,datetime,subprocess
label=sys.argv[1];repo=Path.cwd()
root=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
run=root/'executions'/label;s=json.loads((run/'status.json').read_text());assert 'exit_code' in s
out=repo/'decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18'/label;out.mkdir(exist_ok=False)
sha=lambda b:hashlib.sha256(b).hexdigest()
for name,h in s['source_sha256_raw'].items():
 assert sha((run/'work'/name).read_bytes())==h,name
 path='decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18/'+s['source_snapshot']+'/work/'+name
 assert sha(subprocess.check_output(['git','show',s['source_commit']+':'+path]))==h,name
files={}
for p in run.rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(run)
 if 'chess' in rel.parts or '__pycache__' in rel.parts:continue
 if rel.parts[0]=='work' and rel.relative_to('work').as_posix() in s['source_sha256_raw']:continue
 data=p.read_bytes();dest=out/rel
 if len(data)>1000000:dest=dest.with_name(dest.name+'.gz');packed=gzip.compress(data,mtime=0)
 else:packed=data
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(packed)
 files[dest.relative_to(out).as_posix()]={'raw_bytes':len(data),'raw_sha256':sha(data),'stored_sha256':sha(packed)}
(out/'manifest.json').write_text(json.dumps({'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_commit':s['source_commit'],'source_snapshot':s['source_snapshot'],'source_reconstructed_verified':True,'coordinator_execution':True,'files':files},indent=2)+'\n')
print('Collected',label,len(files),'files')
