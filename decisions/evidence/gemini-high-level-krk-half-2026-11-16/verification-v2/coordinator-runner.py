"""Coordinator runner for a frozen independent-review computation (no agent)."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,resource,subprocess,time
parser=argparse.ArgumentParser()
parser.add_argument('config',type=Path)
args=parser.parse_args()
cfg=json.loads(args.config.read_text())
folder=args.config.resolve().parent
work=Path(cfg['work'])
def hashes():
 return {name:hashlib.sha256((work/name).read_bytes()).hexdigest() for name in cfg['source_sha256']}
assert hashes()==cfg['source_sha256'],'frozen source changed before execution'
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
status={'status':'running','runner_pid':os.getpid(),'started_utc':started,'source_commit':cfg['source_commit'],'source_sha256':cfg['source_sha256'],'command':cfg['command'],'coordinator_execution':True,'memory_limit_bytes':cfg['memory_limit_bytes']}
(folder/'status.json').write_text(json.dumps(status,indent=2)+'\n')
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(cfg['memory_limit_bytes'],cfg['memory_limit_bytes']))
 os.nice(5)
with (folder/'stdout.log').open('w') as out,(folder/'stderr.log').open('w') as err:
 p=subprocess.Popen(cfg['namespace_command']+cfg['command'],stdin=subprocess.DEVNULL,stdout=out,stderr=err,preexec_fn=limits)
 status['process_pid']=p.pid
 (folder/'status.json').write_text(json.dumps(status,indent=2)+'\n')
 code=p.wait()
status.update(status='completed' if code==0 else 'failed',exit_code=code,ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,source_unchanged=hashes()==cfg['source_sha256'])
status['outputs_sha256']={p.relative_to(work).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in work.rglob('*') if p.is_file() and p.suffix in ('.tsv','.json','.md') and p.relative_to(work).parts[0] not in ('chess','companion')}
(folder/'status.json').write_text(json.dumps(status,indent=2)+'\n')
