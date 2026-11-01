"""Retain and validate the completed, isolated edge-push experiment outputs."""
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import krk_half_edge_push_experiment as primary
import krk_half_edge_push_interior_experiment as interior

ROOT = primary.ROOT
OUT = ROOT / 'decisions/evidence/krk-half-edge-push-2026-11-01'


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while block:=f.read(1024*1024):h.update(block)
    return h.hexdigest()


def main():
    own=Path(__file__).read_bytes().replace(b'\r\n',b'\n')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    name=Path(__file__).relative_to(ROOT).as_posix()
    assert own==subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT).replace(b'\r\n',b'\n')
    manifest={'collector_commit':commit,'collector_sha256_lf':primary.sha(own),
              'base_commit':primary.BASE,'original_graphs_not_retained':'Regenerate with the exact committed experiment checkers; raw graph hashes are in results.',
              'raw_logs_not_recreated':True,'files':{},'reconstruction':{},'root_vector_checks':{}}
    baseline={}
    for job,work in [('primary',primary.WORK),('interior',interior.WORK)]:
        execution=json.loads((work/'execution.json').read_text());assert execution['exit_code']==0
        results=json.loads((work/'results.json').read_text())
        for filename,expected in results['checker_and_dependencies_sha256_lf'].items():
            actual=(ROOT/filename).read_bytes().replace(b'\r\n',b'\n')
            assert primary.sha(actual)==expected
            assert actual==subprocess.check_output(['git','show',results['checker_commit']+':'+filename],cwd=ROOT).replace(b'\r\n',b'\n')
        destination=OUT/job;destination.mkdir(exist_ok=False)
        selected=[]
        for path in work.rglob('*'):
            rel=path.relative_to(work)
            if not path.is_file() or 'build' in rel.parts or 'src' in rel.parts:continue
            if path.suffix in ('.patch','.json','.jsonl','.pgn','.log'):selected.append(path)
        for path in selected:
            rel=path.relative_to(work);target=destination/rel
            compressed=path.suffix=='.jsonl'
            if compressed:target=target.with_suffix(target.suffix+'.gz')
            target.parent.mkdir(parents=True,exist_ok=True)
            if compressed:
                with path.open('rb') as src,target.open('wb') as dst:
                    with gzip.GzipFile(filename='',mode='wb',fileobj=dst,mtime=0) as z:shutil.copyfileobj(src,z)
                h=hashlib.sha256()
                with gzip.open(target,'rb') as stream:
                    while block:=stream.read(1024*1024):h.update(block)
                assert h.hexdigest()==digest(path)
            else:shutil.copyfile(path,target)
            manifest['files'][(Path(job)/rel).as_posix()]={'retained_file':target.relative_to(OUT).as_posix(),
                'original_bytes':path.stat().st_size,'original_sha256_raw':digest(path),
                'lossless_gzip':compressed,'retained_sha256_raw':digest(target)}
        variants=results['variants'].items() if job=='primary' else [('interior',results)]
        for variant,row in variants:
            folder=work/variant if job=='primary' else work
            source=primary.variant_source(variant) if job=='primary' else interior.source()
            patch=destination/(variant+'.patch')
            with tempfile.TemporaryDirectory(prefix='krk-edge-recording-reconstruct-') as temporary:
                p=Path(temporary)/'src/krk';p.mkdir(parents=True)
                (p/'half.rs').write_bytes(primary.blob('src/krk/half.rs'))
                if variant!='baseline':subprocess.run(['git','apply',str(patch)],cwd=temporary,check=True)
                restored=(p/'half.rs').read_bytes();assert restored==source
                assert primary.identity(restored)==row['runtime_source_identity']
            for filename in primary.mt.SOURCE_FILES:
                assert (folder/filename).read_bytes().replace(b'\r\n',b'\n')==(source if filename=='src/krk/half.rs' else primary.blob(filename))
            binary=folder/'build/release/krk_daniel'
            assert digest(binary)==row['binary_sha256_raw']
            assert subprocess.check_output([str(binary),'build-id'],text=True).strip()==row['runtime_source_identity']
            manifest['reconstruction'][variant]={'verified_at_recording_time':True,
                'runtime_source_identity':row['runtime_source_identity'],'half_source_sha256_lf':primary.sha(source),
                'source_files_checked':len(primary.mt.SOURCE_FILES)}
            for method,detail in row['methods'].items():
                path=folder/(method+'-root-bounds.jsonl')
                rows=[json.loads(line) for line in path.read_text().splitlines()]
                bounds={r['fen']:r['longest'] for r in rows}
                assert len(rows)==len(bounds)==detail['legal_starts']==detail['universally_mating_starts']==175168
                assert max(bounds.values())==detail['maximum_white_moves']<=50
                assert sum(bounds.values())==detail['exact_sum_longest_lines']
                assert digest(folder/(method+'.tsv'))==detail['graph_sha256_raw']
                if variant=='baseline':baseline[method]=bounds
                else:
                    previous=baseline[method];assert bounds.keys()==previous.keys()
                    observed={'shorter':sum(v<previous[f] for f,v in bounds.items()),'equal':sum(v==previous[f] for f,v in bounds.items()),
                        'longer':sum(v>previous[f] for f,v in bounds.items()),'largest_saving':max(previous[f]-v for f,v in bounds.items()),
                        'largest_increase':max(v-previous[f] for f,v in bounds.items())}
                    assert observed==detail['root_comparison_to_baseline']
                edge='k7/7R/2K5/8/8/8/8/8 w - - 0 1'
                manifest['root_vector_checks'][variant+'/'+method]={'passed':True,'rows':len(bounds),
                    'maximum_white_moves':max(bounds.values()),'exact_sum_longest_lines':sum(bounds.values()),
                    'edge_boundary_example':{'fen':edge,'longest':bounds[edge]}}
    (OUT/'collection.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Retained',len(manifest['files']),'outputs; all eight complete root vectors and four source reconstructions verified.',flush=True)


if __name__=='__main__':main()
