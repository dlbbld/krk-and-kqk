"""Separate experimental refinement: skip the edge push on Black's final line.

Pinned producer base e17384b; uses the retained original experiment generator.
This adds an explicitly labelled experimental condition, not an adopted rule.
"""
import argparse
import difflib
import gc
import io
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

import krk_half_edge_push_experiment as original

ROOT = original.ROOT
WORK = ROOT / 'target/krk-half-edge-push-interior-2026-11-01'
SELF = 'tools/checks/krk_half_edge_push_interior_experiment.py'


def source():
    text = original.variant_source('priority').decode()
    return original.once(text,
        '    if !flank || rank_of(b) != rank_of(k) + 2 || rank_of(r) + 1 != rank_of(b) {',
        '    if rank_of(b) == 7 || !flank || rank_of(b) != rank_of(k) + 2 || rank_of(r) + 1 != rank_of(b) {').encode()


def prepare():
    WORK.mkdir(parents=True, exist_ok=False)
    archive = subprocess.check_output(['git','archive','--format=zip',original.BASE,'src','Cargo.toml','Cargo.lock'],cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(archive)) as stream:
        assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in stream.namelist())
        stream.extractall(WORK)
    (WORK/'src/krk/half.rs').write_bytes(source())
    patch = ''.join(difflib.unified_diff(original.blob('src/krk/half.rs').decode().splitlines(True),
                    source().decode().splitlines(True),fromfile='a/src/krk/half.rs',tofile='b/src/krk/half.rs'))
    (WORK/'interior.patch').write_text(patch)
    print('Prepared separate interior-only experiment',original.identity(source()),flush=True)


def measure():
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    hashes={}
    for name in (SELF,original.SELF,'tools/method_tools.py','tools/method_graph.py','tools/live_checks.py',
                 'tools/checks/acyclic_board_history.py','tools/checks/exit_state_check.py'):
        data=(ROOT/name).read_bytes().replace(b'\r\n',b'\n')
        assert data==subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT).replace(b'\r\n',b'\n'),name
        hashes[name]=original.sha(data)
    expected=original.identity(source())
    for name in original.mt.SOURCE_FILES:
        assert (WORK/name).read_bytes().replace(b'\r\n',b'\n')==(source() if name=='src/krk/half.rs' else original.blob(name)),name
    with tempfile.TemporaryDirectory(prefix='krk-edge-interior-reconstruct-') as temporary:
        folder=Path(temporary)/'src/krk';folder.mkdir(parents=True)
        (folder/'half.rs').write_bytes(original.blob('src/krk/half.rs'))
        subprocess.run(['git','apply',str(WORK/'interior.patch')],cwd=temporary,check=True)
        assert (folder/'half.rs').read_bytes()==source()
        assert original.identity((folder/'half.rs').read_bytes())==expected
    binary=WORK/'build/release/krk_daniel'
    assert subprocess.check_output([str(binary),'build-id'],text=True).strip()==expected
    result={'base_commit':original.BASE,'checker_commit':commit,'checker_and_dependencies_sha256_lf':hashes,
            'runtime_source_identity':expected,'reconstruction_verified':True,
            'patch_sha256_lf':original.sha((WORK/'interior.patch').read_bytes()),
            'binary_sha256_raw':original.sha(binary.read_bytes()),
            'scope':'Separate experimental final-line exclusion; not adopted','environment':'Linux/WSL','methods':{}}
    root=original.mt.ROOT
    for method in ('half','half-optimized'):
        graph=WORK/(method+'.tsv')
        with graph.open('wb') as f:subprocess.run([str(binary),'--'+method,'graph'],stdout=f,check=True)
        print('interior',method,'graph exported; replaying every choice/reply',flush=True)
        original.mt.ROOT=WORK
        with graph.open() as f:total,mates,maximum=original.method_graph.verify(f,method)
        original.mt.ROOT=root
        assert total==mates==175168
        data=original.graph_data(graph);roots,values,positions,memories,edges,labels=data
        bound={fen:values[index] for fen,index in roots.items()}
        baseline={r['fen']:r['longest'] for r in map(json.loads,(original.WORK/'baseline'/(method+'-root-bounds.jsonl')).read_text().splitlines())}
        assert bound.keys()==baseline.keys()
        original.live_checks.GRAPHS=WORK
        passed,history=original.live_checks.board_history(method);assert passed,history
        details={'legal_starts':total,'universally_mating_starts':mates,'maximum_white_moves':maximum,
                 'exact_sum_longest_lines':sum(bound.values()),'mean_longest_line':sum(bound.values())/total,
                 'states':len(values),'edges':sum(map(len,edges)),'rule_edge_counts':dict(labels),
                 'graph_sha256_raw':original.sha(graph.read_bytes()),'board_history':history,
                 'user_start_longest':bound[original.START],
                 'root_comparison_to_baseline':{'shorter':sum(v<baseline[f] for f,v in bound.items()),
                     'equal':sum(v==baseline[f] for f,v in bound.items()),'longer':sum(v>baseline[f] for f,v in bound.items()),
                     'largest_saving':max(baseline[f]-v for f,v in bound.items()),'largest_increase':max(v-baseline[f] for f,v in bound.items())}}
        with (WORK/(method+'-root-bounds.jsonl')).open('w') as f:
            for fen,value in bound.items():f.write(json.dumps({'fen':fen,'longest':value})+'\n')
        longest=next(f for f,v in bound.items() if v==maximum)
        for title,fen in [('longest',longest),('user-start',original.START),('pattern-one',original.EXAMPLES[0]),('pattern-two',original.EXAMPLES[1])]:
            game,trace=original.replay_line(data,fen)
            (WORK/(method+'-'+title+'.pgn')).write_text(game)
            (WORK/(method+'-'+title+'-trace.json')).write_text(json.dumps(trace,indent=2)+'\n')
            if title=='longest':details['longest_start']=fen
            if title.startswith('pattern'):details[title+'_remaining_white_moves']=bound[fen]
        result['methods'][method]=details
        (WORK/'results.json').write_text(json.dumps(result,indent=2)+'\n')
        print('interior',method,mates,'mates; max',maximum,'mean',details['mean_longest_line'],details['root_comparison_to_baseline'],flush=True)
        del data,roots,values,positions,memories,edges,bound;gc.collect()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--prepare',action='store_true')
    args=parser.parse_args();prepare() if args.prepare else measure()
