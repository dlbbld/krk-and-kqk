"""Freeze exact local quarter-board run outputs and their original logs."""
import gzip
import hashlib
import json
from pathlib import Path

base=Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')/'pro'
coord=base/'coordinator'/'krk-quarter'
work=base/'work'/'krk-quarter'/'coordinator-measure'
meta=json.loads((coord/'coordinator-measure-access.json').read_text())
assert 'finished_utc' in meta
frozen=coord/'coordinator-measure-frozen'
assert not frozen.exists()
(frozen/'work'/'full-v1').mkdir(parents=True)
(frozen/'trace').mkdir()
files={}
for path in sorted((work/'full-v1').rglob('*')):
    if not path.is_file(): continue
    relative=path.relative_to(work).as_posix()
    data=path.read_bytes()
    row={'sha256_raw':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
    if len(data)>1024*1024 and path.suffix!='.gz':
        stored=gzip.compress(data,mtime=0)
        name=relative+'.gz'
        row.update(storage='gzip',stored_path=name,sha256_stored=hashlib.sha256(stored).hexdigest())
    else:
        stored,name=data,relative
        row.update(storage='raw',stored_path=name)
    target=frozen/'work'/name
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(stored)
    files[relative]=row
derived={}
witness_path=work/'full-v1'/'witnesses.json'
if witness_path.exists():
    witnesses=json.loads(witness_path.read_text())
    for key,row in witnesses.items():
        if key.startswith('longest') and isinstance(row,dict) and row.get('pgn'):
            name='full-v1/longest.pgn'
            value=row['pgn']
            if not isinstance(value,str): continue
            data=(value+'\n').encode()
            (frozen/'work'/name).write_bytes(data)
            files[name]={'sha256_raw':hashlib.sha256(data).hexdigest(),'bytes':len(data),'storage':'raw','stored_path':name}
            derived[name]='Coordinator extracted the pgn string from witnesses.json entry '+key
            break
trace={}
for name in ('coordinator-measure-access.json','coordinator-measure-count-stdout.log','coordinator-measure-count-stderr.log',
             'coordinator-measure-full-stdout.log','coordinator-measure-full-stderr.log'):
    data=(coord/name).read_bytes()
    (frozen/'trace'/name).write_bytes(data)
    trace[name]=hashlib.sha256(data).hexdigest()
manifest={'stage':'Coordinator execution of unchanged independently derived quarter-board source',
          'method':'krk-quarter','source_git_commit':'5d7d846','files':files,'trace_sha256_raw':trace,
          'derived_artifacts':derived,'author_code_available':False,
          'graph_retention':'Original harness analyses each chunk then discards its in-memory graph; reproduce via recorded command',
          'ai_assessment_pending':True}
(frozen/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Frozen local quarter-board output files:',len(files))
