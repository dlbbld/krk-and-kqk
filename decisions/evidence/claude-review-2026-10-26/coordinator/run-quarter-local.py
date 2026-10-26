"""Run the exact committed interrupted quarter-board harness, without AI access."""
import datetime
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import time
import chess

base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')/'pro'
coord = base/'coordinator'/'krk-quarter'
frozen = coord/'measurement-frozen'
manifest = json.loads((frozen/'manifest.json').read_text())
work = base/'work'/'krk-quarter'/'coordinator-measure'
assert not work.exists()
work.mkdir(parents=True)
protected=[]
for name,row in manifest['files'].items():
    data=(frozen/'work'/row['stored_path']).read_bytes()
    if row['storage']=='gzip': data=gzip.decompress(data)
    assert hashlib.sha256(data).hexdigest()==row['sha256_raw'],name
    target=work/name
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(data)
    protected.append(target)
controls=json.loads((work/'stage2/controls/controls_result.json').read_text())
assert controls['all_pass'] and all(c['pass'] for c in controls['controls'])
mechanics=Path(chess.__file__).parent
prefix=['bwrap','--unshare-user','--unshare-pid','--unshare-net','--die-with-parent','--new-session',
        '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib',
        '--symlink','usr/lib64','/lib64','--dir','/etc','--ro-bind','/etc/ld.so.cache','/etc/ld.so.cache',
        '--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/home/danie',
        '--bind',str(work),'/work','--ro-bind',str(mechanics),'/mechanics/chess','--chdir','/work']
for path in protected:
    prefix += ['--ro-bind',str(path),'/work/'+path.relative_to(work).as_posix()]
prefix += ['--clearenv','--setenv','HOME','/home/danie','--setenv','LANG','C.UTF-8',
           '--setenv','PATH','/usr/local/bin:/usr/bin:/bin','--setenv','PYTHONPATH','/mechanics',
           '--setenv','PYTHONDONTWRITEBYTECODE','1']
commands=[['/usr/bin/python3','stage2/harness/count_starts.py'],
          ['/usr/bin/python3','-u','stage2/harness/krk_exhaust.py','--out','/work/full-v1',
           '--workers','4','--chunk','bkwk']]
meta={'stage':'Coordinator execution of frozen independent quarter-board harness; no AI call',
      'source_git_commit':'5d7d846','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'selector_or_harness_changes':'None; four workers selected as execution resource setting only',
      'author_code_available':False,'network':'Disabled in namespace; no credentials mounted or forwarded',
      'python_chess_version':chess.__version__,
      'input_files_sha256_raw':{p.relative_to(work).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in protected},
      'commands':[prefix+command for command in commands]}
(coord/'coordinator-measure-access.json').write_text(json.dumps(meta,indent=2)+'\n')
print('Starting local full quarter-board measurement of unchanged Claude source.',flush=True)
t=time.monotonic()
results=[]
for label,command in zip(('count','full'),commands):
    with (coord/('coordinator-measure-'+label+'-stdout.log')).open('w') as out, (coord/('coordinator-measure-'+label+'-stderr.log')).open('w') as err:
        result=subprocess.run(prefix+command,stdout=out,stderr=err)
    results.append({'command':label,'exit_code':result.returncode})
    print(label,'ended:',result.returncode,flush=True)
    if result.returncode: break
meta.update(finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            seconds=round(time.monotonic()-t,3),results=results)
for name,want in meta['input_files_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest()==want,name
(coord/'coordinator-measure-access.json').write_text(json.dumps(meta,indent=2)+'\n')
raise SystemExit(results[-1]['exit_code'])
