"""Pinned one-square diagonal-first trial; never changes adopted source.

Reconstruct with --prepare, build the reconstructed source separately, then
run the complete independent replay, instruction-model alignment and history.
"""
import argparse
from collections import Counter,defaultdict
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import chess
import chess.pgn

ROOT=Path(__file__).resolve().parents[2]
BASE='1eabb75'
FOLDER='decisions/evidence/kqk-quarter-diagonal-priority-2026-10-31/'
PATCH=FOLDER+'variant.patch'
SELF='tools/checks/kqk_quarter_diagonal_priority_check.py'
WORK=ROOT/'target/kqk-quarter-diagonal-priority-2026-10-31'
EXTRA=('tools/checks/kqk_quarter_document_model.py','tools/rule_labels.py',
       'docs/methods/kqk-quarter-board-method.md','tests/kqk_quarter_reduction.rs')


def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def sha(data):return hashlib.sha256(data).hexdigest()


def reconstruct(destination):
    assert not destination.exists()
    destination.mkdir(parents=True)
    archive=git('archive','--format=zip',BASE,'src','Cargo.toml','Cargo.lock',
                'tools/method_graph.py','tools/method_tools.py',*EXTRA)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:z.extractall(destination)
    subprocess.run(['git','apply','--directory='+destination.relative_to(ROOT).as_posix(),'-'],
                   input=(ROOT/PATCH).read_bytes().replace(b'\r\n',b'\n'),cwd=ROOT,check=True)


def analyze(graph,model):
    from acyclic_board_history import controls,repetition_groups
    nodes=[];edges=[];roots={};counts=Counter();gaps=Counter();diffs=[]
    with graph.open() as f:
        for raw in f:
            r=raw.rstrip('\n').split('\t')
            if r[0]=='node':
                assert int(r[1])==len(nodes)
                b=chess.Board(r[5]);row=(b.king(True),next(iter(b.pieces(chess.QUEEN,True))),b.king(False),
                    model.rust_memory(r[6]),r[5],None if r[4]=='-' else int(r[4]))
                nodes.append(row);edges.append(defaultdict(list))
                if r[2]=='1':roots[r[5]]=row[5]
                counts['local_failures']+=r[3]=='1'
            elif r[0]=='edge':
                edges[int(r[1])][int(r[2]),r[3]].append((r[4],None if r[5]=='-' else int(r[5]),r[6]))
    children=[set() for _ in nodes];wg,bg=defaultdict(dict),defaultdict(dict)
    for i,(k,q,b,mem,fen,value) in enumerate(nodes):
        found=[];rule,moves,nmem=model.rules_for(mem,k,q,b,found);gaps.update(found)
        expected={(model.name(k)+model.name(nk) if nk!=k else model.name(q)+model.name(nq),rule) for nk,nq in moves}
        actual={(m,model.legacy('kqk-quarter',replies[0][2].split()[0])) for (_,m),replies in edges[i].items()}
        if expected!=actual and len(diffs)<12:diffs.append(dict(fen=fen,expected=sorted(expected),actual=sorted(actual)))
        wg[k,q,b][i]=children[i]
        for (_,move),replies in edges[i].items():
            movement=chess.Move.from_uci(move)
            nk,nq=(movement.to_square,q) if movement.from_square==k else (k,movement.to_square)
            targets=bg[nk,nq,b].setdefault(i,set())
            if replies[0][2].startswith('3.2 '):
                diagonal=chess.square_file(q)!=chess.square_file(nq) and chess.square_rank(q)!=chess.square_rank(nq)
                counts['diagonal_shrink_choices' if diagonal else 'orthogonal_fallback_choices']+=1
            for reply,child,label in replies:
                if child is not None:
                    assert nodes[child][3]==nmem,(fen,rule,nodes[child][3],nmem)
                    children[i].add(child);targets.add(child)
    lengths=[v for v in roots.values() if v is not None];maximum=max(lengths)
    history=None
    if all(n[5] is not None for n in nodes):
        order=sorted(range(len(nodes)),key=lambda i:-nodes[i][5])
        history=dict(controls=controls(),white=repetition_groups(children,wg,order),black=repetition_groups(children,bg,order))
    return roots,dict(starts=len(roots),mating_starts=len(lengths),states=len(nodes),maximum=maximum,
                      mean=sum(lengths)/len(lengths),counts=dict(counts),model_differences=diffs,
                      model_gaps=dict(gaps),history=history,
                      worst_fen=next(f for f,v in roots.items() if v==maximum))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prepare',action='store_true');ap.add_argument('--reuse',action='store_true')
    ap.add_argument('--output',type=Path,default=WORK/'results.json');args=ap.parse_args()
    if args.prepare:reconstruct(WORK/'source');return
    base=git('rev-parse',BASE).decode().strip();commit=git('rev-parse','HEAD').decode().strip()
    inputs=(SELF,PATCH,FOLDER+'request.pgn','tools/checks/acyclic_board_history.py','tools/method_graph.py','tools/method_tools.py')
    hashes={}
    for name in inputs:
        data=(ROOT/name).read_bytes().replace(b'\r\n',b'\n')
        assert data==git('show',commit+':'+name).replace(b'\r\n',b'\n'),name
        hashes[name]=sha(data)
    verification=Path(tempfile.mkdtemp(prefix='recording-reconstruction-',dir=WORK))/'source'
    reconstruct(verification)
    sys.path.insert(0,str(WORK/'source/tools'));sys.path.insert(0,str(ROOT/'tools/checks'))
    import method_tools as mt
    import method_graph as mg
    for name in (*mt.SOURCE_FILES,*EXTRA):
        measured=(WORK/'source'/name).read_bytes().replace(b'\r\n',b'\n')
        assert measured==(verification/name).read_bytes().replace(b'\r\n',b'\n')
        assert (ROOT/name).read_bytes().replace(b'\r\n',b'\n')==git('show',base+':'+name).replace(b'\r\n',b'\n')
    path=WORK/'source/tools/checks/kqk_quarter_document_model.py'
    spec=importlib.util.spec_from_file_location('diagonal_trial_model',path)
    model=importlib.util.module_from_spec(spec);spec.loader.exec_module(model)
    model.TABLE=model.finish_table((WORK/'source/docs/methods/kqk-quarter-board-method.md').read_text())
    identity=mt.source_digest();binary=WORK/'build/release/kqk_daniel'
    assert subprocess.check_output([binary,'build-id'],text=True).strip()==identity
    graph=WORK/'graph.tsv'
    if not args.reuse:
        with graph.open('w') as f:subprocess.run([binary,'--quarter','graph'],stdout=f,check=True)
    print('Replaying every choice/reply and recomputing all-successor bounds.',flush=True)
    with graph.open() as f:replay=mg.verify(f,'queen-quarter')
    print('Independent replay: '+str(replay),flush=True)
    roots,summary=analyze(graph,model)
    print('Model/continuations/history: '+json.dumps(summary),flush=True)
    # Current baseline producer comparison, without claiming a fresh independent
    # baseline audit; the changed graph above gets the full independent replay.
    baseline_binary=ROOT/'target/wsl-tests/release/kqk_daniel'
    saved=mt.ROOT;mt.ROOT=ROOT;base_identity=mt.source_digest();mt.ROOT=saved
    assert subprocess.check_output([baseline_binary,'build-id'],text=True).strip()==base_identity
    baseline_graph=WORK/'baseline.tsv'
    if not args.reuse or not baseline_graph.exists():
        with baseline_graph.open('w') as f:subprocess.run([baseline_binary,'--quarter','graph'],stdout=f,check=True)
    prior={}
    with baseline_graph.open() as f:
        assert f.readline().strip()=='source\t'+base_identity
        for raw in f:
            r=raw.rstrip('\n').split('\t')
            if r[0]=='node' and r[2]=='1':prior[r[5]]=int(r[4])
    assert prior.keys()==roots.keys()
    comparison=Counter('fail' if n is None else 'same' if n==prior[f] else 'shorter' if n<prior[f] else 'longer' for f,n in roots.items())
    with (ROOT/(FOLDER+'request.pgn')).open() as f:request=chess.pgn.read_game(f)
    assert not request.errors;cases=[]
    for node in request.mainline():
        if node.parent.board().turn and len(node.parent.variations)>1:
            b=node.parent.board();k=b.king(True);q=next(iter(b.pieces(chess.QUEEN,True)));black=b.king(False)
            rule,moves,mem=model.rules_for(('R',),k,q,black,[])
            alternative=node.parent.variations[1].move
            assert rule=='R2' and moves==[(k,alternative.to_square)]
            cases.append(dict(move_number=b.fullmove_number,fen=b.fen(),preferred=alternative.uci()))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    examples=[]
    for fen in dict.fromkeys([request.headers['FEN'],summary['worst_fen']]):
        raw=subprocess.check_output([binary,'--quarter','game',fen],text=True)
        start,moves=mt.records(raw)[0];g=mt.build_game(start,moves,'queen-quarter')
        g.headers['Event']='EXPERIMENTAL KQK quarter-board diagonal-first shrink';g.headers['Source']=identity
        examples.append((str(g),fen,(len(moves)+1)//2))
    pgn=args.output.with_suffix('.pgn');pgn.write_text('\n\n'.join(x[0] for x in examples)+'\n')
    passed=(replay[:2]==(144508,144508) and not summary['model_differences'] and not summary['model_gaps']
            and summary['history'] is not None and all(summary['history'][s]['groups_with_a_third_visit_on_one_path']==0 for s in ('white','black')))
    receipt=dict(base_commit=base,checker_commit=commit,inputs_sha256_lf=hashes,runtime_source=identity,
                 reconstructed_runtime_source=identity,binary_sha256=sha(binary.read_bytes()),graph_sha256_lf=sha(graph.read_bytes()),
                 execution='Ubuntu/WSL',adopted=False,passed=passed,independent_replay=replay,summary=summary,
                 baseline_producer=dict(runtime_source=base_identity,graph_sha256_lf=sha(baseline_graph.read_bytes()),
                    maximum=max(prior.values()),mean=sum(prior.values())/len(prior),comparison=dict(comparison)),
                 supplied_positions=cases,examples=pgn.name,examples_sha256=sha(pgn.read_bytes()),
                 example_lengths=[dict(fen=f,white_moves=n) for _,f,n in examples])
    args.output.write_text(json.dumps(receipt,indent=2)+'\n');print('Saved '+str(args.output),flush=True)
    raise SystemExit(0 if passed else 1)


if __name__=='__main__':main()
