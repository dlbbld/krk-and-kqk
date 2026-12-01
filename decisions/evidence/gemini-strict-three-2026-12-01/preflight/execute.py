"""Run a frozen reviewer command with network and credentials removed. Capture original output and execution identity."""
from pathlib import Path
import subprocess,sys,datetime,json,hashlib,shutil,os,pwd
c=Path(__file__).resolve().parent
z=Path('/var/tmp/gemini-three-3323d740')
m,stage,script,*snapshots=sys.argv[1:]
kind='review' if m=='krk-half' else m
work=z/kind/'work'
evname='decisions/evidence/gemini-strict-three-2026-12-01'
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=c/'tree',text=True).strip()
assert (work/script).is_file() and snapshots and not Path(script).is_absolute()
verified={}
for snap in snapshots:
 p=f'{evname}/{m}/{snap}'
 for line in subprocess.check_output(['git','show',f'{commit}:{p}/SHA256SUMS'],cwd=c/'tree',text=True).splitlines():
  digest,name=line.split('  ',1)
  stored=(z/kind/'input'/name if name in ('prompt.md','instructions.md') else work/name)
  assert hashlib.file_digest(stored.open('rb'),'sha256').hexdigest()==digest,name
  verified[name]=digest
assert script in verified
out=c/'evidence'/m/stage;out.mkdir()
if stage=='control-execution':
 # Replaying a small control may update its output timestamps. Keep the reviewer's original files intact.
 scratch=z/(kind+'-controls');scratch.mkdir();shutil.copytree(z/kind/'input',scratch/'input')
 scratchwork=scratch/'work';scratchwork.mkdir()
 for name in verified:
  dst=scratchwork/name
  if name in ('prompt.md','instructions.md'):
   dst.touch();continue
  dst.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(work/name,dst)
 (scratchwork/'chess').mkdir()
 account=pwd.getpwnam('kqkreview')
 for d in [scratchwork,*scratchwork.rglob('*')]:os.chown(d,account.pw_uid,account.pw_gid)
 kind+='-controls'
cmd=['runuser','-u','kqkreview','--',str(z/'offline'),kind,'/usr/bin/bash','/work/'+script]
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
meta=dict(inputs_commit=commit,command=cmd,started=now(),environment='offline WSL, private PID and network namespace, temporary home without reviewer profile',verified_inputs=verified)
status=out/'receipt.json'
status.write_text(json.dumps(meta,indent=2)+'\n')
with (out/'run.log').open('xb') as log:
 proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL);rc=proc.wait()
meta.update(ended=now(),exit_code=rc,stdout_stderr_sha256=hashlib.file_digest((out/'run.log').open('rb'),'sha256').hexdigest())
status.write_text(json.dumps(meta,indent=2)+'\n')
if stage=='measurement-execution' and (work/'measurement.md').is_file() and (work/'blind-results').is_dir():
 destination=work/'blind-results'/'harness-generated-measurement.md'
 assert not destination.exists()
 (work/'measurement.md').rename(destination)
print(stage,rc,flush=True)
sys.exit(rc)
