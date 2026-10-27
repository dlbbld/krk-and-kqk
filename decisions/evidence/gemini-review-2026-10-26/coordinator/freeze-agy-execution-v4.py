"""Preserve original execution artifacts, including incomplete attempts."""
import datetime
import gzip
import hashlib
import json
from pathlib import Path
import sys

method=sys.argv[1]
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
coord=base/'coordinator'/method/'measurement-execution-v4'
work=base/'work'/method/'reading'
meta=json.loads((coord/'execution-access.json').read_text())
assert 'exit_code' in meta,'Execution has not ended'
assert meta['all_committed_inputs_unchanged']
parent=repo/'decisions/evidence/gemini-review-2026-10-26'/method
target=parent/'measurement-execution-v4';assert not target.exists();target.mkdir()
files={}
def retain(path,relative):
    data=path.read_bytes();stored=data;name=relative;storage='raw'
    if len(data)>1024*1024 and path.suffix!='.gz':
        stored=gzip.compress(data,mtime=0);name+='.gz';storage='gzip'
    assert len(stored)<90*1024*1024,'Large-artifact retention required'
    dest=target/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(stored)
    files[relative]={'bytes':len(data),'sha256_raw':hashlib.sha256(data).hexdigest(),
        'stored_path':name,'storage':storage,'sha256_stored':hashlib.sha256(stored).hexdigest()}
    if path.suffix=='.jsonl':files[relative]['rows']=len(data.splitlines())
for path in sorted(coord.iterdir()):
    assert path.is_file();retain(path,'coordinator/'+path.name)
new_files=[]
for path in sorted(work.rglob('*')):
    relative=path.relative_to(work);name=relative.as_posix()
    if not path.is_file() or '__pycache__' in relative.parts or name in meta['files_sha256_raw']:continue
    if name.startswith('chess/'):continue
    new_files.append(name);retain(path,'work/'+name)
manifest={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'method':method,'source_commit':meta['source_commit'],'execution_exit_code':meta['exit_code'],
    'all_committed_inputs_unchanged':True,'author_code_exposed':False,
    'ai_call_during_execution':False,'network_isolated':True,
    'execution_attribution':'Coordinator execution of exact committed Gemini-derived harness and selector',
    'files':files,'new_workspace_files':new_files,
    'result_scope':'A zero process exit is not by itself evidence of chess success or instruction compliance; read the summary and retained per-start results.'}
(target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Frozen original execution:',method,'exit',meta['exit_code'],'files',len(files),'new',new_files)
