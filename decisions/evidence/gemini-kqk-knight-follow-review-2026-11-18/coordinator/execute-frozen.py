"""Coordinator execution of committed reviewer programs without profile/network."""
from pathlib import Path
import subprocess,json,hashlib,sys,os,resource,datetime,shutil
repo=Path.cwd();local=repo/'target/independent-kqk-knight-follow-gemini-2026-11-18'
root=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
label,snapshot,*program=sys.argv[1:]
assert program
e=repo/'decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18'/snapshot
dest=root/'executions'/label;dest.mkdir(parents=True,exist_ok=False)
work=dest/'work';work.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=json.loads((e/'manifest.json').read_text())
commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
hashes={}
for name,entry in manifest['files'].items():
 if Path(name).suffix not in ('.py','.md') and Path(name).parts[0] not in ('independent-results','author-comparison'):continue
 src=e/'work'/name
 data=subprocess.check_output(['git','show',commit+':'+src.relative_to(repo).as_posix()])
 assert sha(data)==entry['sha256_raw'],name
 p=work/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);hashes[name]=sha(data)
shutil.copytree(root/'work/chess',work/'chess',ignore=shutil.ignore_patterns('__pycache__'))
cmd=['bwrap','--unshare-user','--unshare-pid','--unshare-net','--die-with-parent','--new-session','--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--bind',str(work),'/work','--chdir','/work']
for name in list(hashes)+['chess']:cmd+=['--ro-bind',str(work/name),'/work/'+name]
cmd+=['--clearenv','--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/tmp','--setenv','LANG','C.UTF-8','--setenv','PYTHONPATH','/work','python3','-u']+program
status={'label':label,'source_commit':commit,'source_snapshot':snapshot,'source_sha256_raw':hashes,'command':cmd,'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'environment':'Ubuntu WSL, network/PID/filesystem isolated, no credential/profile mounts','address_space_limit_bytes':6*1024**3}
def save():(dest/'status.json').write_text(json.dumps(status,indent=2)+'\n')
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3));os.nice(5)
save()
with (dest/'stdout.log').open('w') as out,(dest/'stderr.log').open('w') as err:
 p=subprocess.Popen(cmd,stdout=out,stderr=err,preexec_fn=limits);status['pid']=p.pid;save();status['exit_code']=p.wait()
status['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
status['source_unchanged']=all(sha((work/n).read_bytes())==h for n,h in hashes.items())
save();print(json.dumps({k:v for k,v in status.items() if k not in ('command','source_sha256_raw')},indent=2))
sys.exit(status['exit_code'])
