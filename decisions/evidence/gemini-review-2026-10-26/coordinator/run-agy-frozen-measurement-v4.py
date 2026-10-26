"""Execute exact committed reviewer code without an AI call or author-code access."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import resource
import shlex
import subprocess
import sys
import time

method,commit=sys.argv[1:]
assert method in ('kqk-half','kqk-quarter')
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
work=base/'work'/method/'reading';coord=base/'coordinator'/method/'measurement-execution-v4'
assert not coord.exists();coord.mkdir()
all_files={};manifests={}
for stage in ('reading','reading-supplement','measurement-preparation-v3'):
    prefix='decisions/evidence/gemini-review-2026-10-26/'+method+'/'+stage+'/'
    data=subprocess.check_output(['git','show',commit+':'+prefix+'manifest.json'],cwd=repo)
    manifest=json.loads(data);manifests[stage]=manifest
    assert not manifest['author_code_exposed']
    for name,row in manifest['files'].items():
        raw=(work/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256_raw'],name
        stored=subprocess.check_output(['git','show',commit+':'+prefix+'work/'+row['stored_path']],cwd=repo)
        assert hashlib.sha256(stored).hexdigest()==row['sha256_stored'],name
        all_files[name]=row['sha256_raw']
prep=manifests['measurement-preparation-v3'];ready=prep['readiness'];assert ready['full_run_started'] is False
commands=ready['commands']
control_command=commands['control_command']
full_command=commands['intended_full_run_command']
for name,digest in (ready.get('measurement_files_sha256',{})|ready.get('harness_and_control_files',{})).items():
    relative=name.removeprefix('/work/');assert hashlib.sha256((work/relative).read_bytes()).hexdigest()==digest,name
full_args=shlex.split(full_command)
full_redirect=None
if '>' in full_args:
    marker=full_args.index('>');assert full_args[marker+2:]==['2>&1']
    target=full_args[marker+1];assert target.startswith('/work/measurement/')
    full_redirect=work/target.removeprefix('/work/')
    assert full_redirect.resolve().is_relative_to(work.resolve()) and not full_redirect.exists()
    full_args=full_args[:marker]
assert full_args[0] in ('python3','/usr/bin/python3') and full_args[1].startswith('/work/measurement/')
assert '--limit' not in full_args and '--limit-starts' not in full_args,'Full run must not be limited'
for arg in full_args:
    if arg.startswith('/work/') and arg.endswith(('.json','.jsonl')):assert not (work/arg.removeprefix('/work/')).exists(),arg
mounts=['bwrap','--unshare-user','--unshare-pid','--unshare-net','--die-with-parent','--new-session',
        '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib',
        '--symlink','usr/lib64','/lib64','--dir','/etc']
for name in ('ssl','resolv.conf','hosts','nsswitch.conf','passwd','group','ld.so.cache'):
    mounts+=['--ro-bind','/etc/'+name,'/etc/'+name]
mounts+=['--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/var/tmp','--dir','/home/reviewer',
         '--bind',str(work),'/work','--chdir','/work']
for name in all_files:mounts+=['--ro-bind',str(work/name),'/work/'+name]
mounts+=['--clearenv','--setenv','HOME','/home/reviewer','--setenv','USER','reviewer',
         '--setenv','PATH','/usr/local/bin:/usr/bin:/bin','--setenv','LANG','C.UTF-8',
         '--setenv','PYTHONDONTWRITEBYTECODE','1','--setenv','PYTHONPYCACHEPREFIX','/tmp/fresh-python-cache',
         '--setenv','PYTHONUNBUFFERED','1']
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
record={'started_utc':started,'method':method,'source_commit':commit,'files_sha256_raw':all_files,
        'author_code_available':False,'ai_call_during_execution':False,'network_isolated':True,
        'filesystem':'Only own reviewer workspace and standard OS, no host home/Windows/author checkout/profile',
        'max_address_space_bytes':5*1024**3,'time_limit':None,'commands':{},
        'coordinator_sha256_raw':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
meta_path=coord/'execution-access.json'
def save():meta_path.write_text(json.dumps(record,indent=2)+'\n')
def memory_limit():resource.setrlimit(resource.RLIMIT_AS,(5*1024**3,5*1024**3))
def run(label,command):
    argv=full_args if label=='full' else shlex.split(command)
    child_mounts=mounts[:]
    if label=='controls':
        capture=coord/'controls-output.json';capture.touch(exist_ok=False)
        child_mounts+=['--bind',str(capture),'/work/measurement/controls_output.json']
        record['controls_output_mapping']='Fixed checker output redirected to new private controls-output.json; original committed preparation output remains unchanged'
        if method=='kqk-half':
            names=('controls_output_cache_prep.json','controls_per_start_sample_cache_prep.jsonl',
                   'controls_c9_unbounded.jsonl','controls_c9_evicted.jsonl')
            for name in names:
                sample=coord/name;sample.touch(exist_ok=False)
                child_mounts+=['--bind',str(sample),'/work/measurement/'+name]
            record['controls_per_start_output_mapping']='All fixed reporting/cache-control output paths redirected to fresh captures; original committed samples remain unchanged'
    start=datetime.datetime.now(datetime.timezone.utc).isoformat();t=time.monotonic()
    record['commands'][label]={'command':command,'argv':child_mounts+argv,'started_utc':start};save()
    print('Running committed reviewer command:',method,label,flush=True)
    if label=='full' and full_redirect is not None:
        with full_redirect.open('wb') as out:
            os.link(full_redirect,coord/'full-stdout.log')
            record['commands'][label]['redirection']={'stdout':str(full_redirect),'stderr':'merged into stdout, as in planned shell command'};save()
            result=subprocess.run(child_mounts+argv,stdout=out,stderr=out,preexec_fn=memory_limit)
    else:
        with (coord/(label+'-stdout.log')).open('wb') as out,(coord/(label+'-stderr.log')).open('wb') as err:
            result=subprocess.run(child_mounts+argv,stdout=out,stderr=err,preexec_fn=memory_limit)
    record['commands'][label].update(exit_code=result.returncode,elapsed_seconds=time.monotonic()-t,
        finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    save();return result.returncode
save()
code=run('controls',control_command)
if code==0:
    output=json.loads((coord/'controls-stdout.log').read_text())
    assert output.get('all_controls_passed') is True,'Controls must report success before full run'
    if commands.get('count_starts_command'):code=run('count-starts',commands['count_starts_command'])
if code==0:code=run('full',full_command)
record['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
record['exit_code']=code
record['all_committed_inputs_unchanged']=all(hashlib.sha256((work/name).read_bytes()).hexdigest()==digest for name,digest in all_files.items())
record['namespace_wrapper_child_peak_rss_kib_not_traversal_peak']=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
save();assert record['all_committed_inputs_unchanged']
print('Committed reviewer execution ended:',method,code,flush=True)
raise SystemExit(code)
