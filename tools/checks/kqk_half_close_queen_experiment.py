"""Pinned, isolated close-queen experiments. No production source is edited.

Reconstruct base+patch with --prepare, build the reconstructed source separately,
then --measure. Use --variant closest for the untiebroken diagnostic and
--variant smallest for the separately proposed quarter-area tie-break.
The later edge-between and valid-quarter variants retain the stated king-between
condition; valid-quarter excludes six-square quarter rectangles when relocating.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
BASE = '22e6600'
FOLDER = 'decisions/evidence/kqk-half-close-queen-2026-10-31/'
WORK = ROOT/'target/kqk-half-close-queen-2026-10-31'
SELF = 'tools/checks/kqk_half_close_queen_experiment.py'


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def reconstruct(destination, patch):
    assert not destination.exists(), 'Choose a fresh reconstruction directory'
    destination.mkdir(parents=True)
    data=git('archive','--format=zip',BASE,'src','Cargo.toml','Cargo.lock',
             'tools/method_graph.py','tools/method_tools.py')
    with zipfile.ZipFile(io.BytesIO(data)) as stream:
        stream.extractall(destination)
    subprocess.run(['git','apply','--directory='+destination.relative_to(ROOT).as_posix(),'-'],
                   input=(ROOT/patch).read_bytes().replace(b'\r\n',b'\n'),cwd=ROOT,check=True)


def coordinate(square,rank_play):
    return (chess.square_file(square),chess.square_rank(square)) if rank_play else (
        chess.square_rank(square),chess.square_file(square))


def depth(k,q,b,rank_play):
    ky,qy,by=[coordinate(s,rank_play)[1] for s in (k,q,b)]
    if (ky-qy)*(by-qy)>=0:
        return None
    if b in (chess.A1,chess.H1,chess.A8,chess.H8) and sorted((abs(chess.square_file(q)-chess.square_file(b)),
                                     abs(chess.square_rank(q)-chess.square_rank(b))))==[1,2]:
        return None
    return 7-qy if by>qy else qy


def area(q,b):
    qx,qy=chess.square_file(q),chess.square_rank(q)
    bx,by=chess.square_file(b),chess.square_rank(b)
    assert qx!=bx and qy!=by
    return (8-qx if bx>qx else qx+1)*(8-qy if by>qy else qy+1)


def mate_target(board,rank_play):
    """Prescribed protected target; no enumeration of arbitrary mating moves."""
    k,b=board.king(True),board.king(False)
    q=next(iter(board.pieces(chess.QUEEN,True)))
    kx,ky=coordinate(k,rank_play);qx,qy=coordinate(q,rank_play);bx,by=coordinate(b,rank_play)
    direction=1 if by>qy else -1
    if by!=(7 if direction==1 else 0) or ky!=by-2*direction:
        return None
    separation=abs(kx-bx)
    if separation<=1:
        tx=bx
    elif separation==2 and bx in (0,7):
        tx=bx+(1 if kx>bx else -1)
    else:
        return None
    ty=by-direction
    target=chess.square(tx,ty) if rank_play else chess.square(ty,tx)
    movement=chess.Move(q,target)
    return movement.uci() if movement in board.legal_moves else None


def expected(board,rank_play,number,smallest,between=False,valid_quarter=False):
    k,b=board.king(True),board.king(False)
    q=next(iter(board.pieces(chess.QUEEN,True)))
    queens=[m for m in board.legal_moves if m.from_square==q]
    kx,ky=coordinate(k,rank_play)
    qx,qy=coordinate(q,rank_play)
    bx,by=coordinate(b,rank_play)
    if number==1:
        current=depth(k,q,b,rank_play)
        assert current is not None
        moves=[m for m in queens if chess.square_distance(m.to_square,b)>1
               and depth(k,m.to_square,b,rank_play) is not None
               and depth(k,m.to_square,b,rank_play)<current]
        minimum=min(depth(k,m.to_square,b,rank_play) for m in moves)
        moves=[m for m in moves if depth(k,m.to_square,b,rank_play)==minimum]
        nearest=min(chess.square_distance(m.to_square,b) for m in moves)
        return {m.uci() for m in moves if chess.square_distance(m.to_square,b)==nearest}, 'shrink'
    if number==6 and sorted((abs(kx-bx),abs(ky-by)))==[1,2]:
        checks=[m for m in queens if coordinate(m.to_square,rank_play)[1]==by
                and abs(coordinate(m.to_square,rank_play)[0]-bx)==2
                and (coordinate(m.to_square,rank_play)[0]-bx)*(kx-bx)<0]
        if checks:
            return {m.uci() for m in checks}, 'opposition_check'
    if between and number==6 and (kx-qx)*(kx-bx)>=0:
        far=7 if bx<=3 else 0
        tx=far if qx!=far else (1 if far==0 else 6)
        target=chess.square(tx,qy) if rank_play else chess.square(qy,tx)
        return {chess.Move(q,target).uci()}, 'original_wait'
    # Same held line, off Black's other line: the king remains outside the
    # resulting quarter rectangle. No safety/stalemate filtering is added.
    moves=[m for m in queens if coordinate(m.to_square,rank_play)[1]==qy
           and coordinate(m.to_square,rank_play)[0]!=bx]
    if valid_quarter:
        moves=[m for m in moves if area(m.to_square,b)!=6]
    nearest=min(chess.square_distance(m.to_square,k) for m in moves)
    moves=[m for m in moves if chess.square_distance(m.to_square,k)==nearest]
    if smallest:
        minimum=min(area(m.to_square,b) for m in moves)
        moves=[m for m in moves if area(m.to_square,b)==minimum]
    return {m.uci() for m in moves}, 'close_relocation'


def analyze(graph,smallest,edge_mate=False,between=False,valid_quarter=False):
    from acyclic_board_history import controls,repetition_groups
    nodes=[];edges=[];roots={};counts=Counter();first_bad=None
    with graph.open() as stream:
        for raw in stream:
            r=raw.rstrip('\n').split('\t')
            if r[0]=='node':
                assert int(r[1])==len(nodes)
                board=chess.Board(r[5])
                row=(board.king(True),next(iter(board.pieces(chess.QUEEN,True))),board.king(False),
                     r[5],None if r[4]=='-' else int(r[4]),r[6])
                nodes.append(row);edges.append(defaultdict(list))
                if r[2]=='1':roots[r[5]]=row[4]
                if r[3]=='1':
                    counts['local_failing_states']+=1
                    if first_bad is None:first_bad=int(r[1])
            elif r[0]=='edge':
                edges[int(r[1])][int(r[2]),r[3]].append((r[4],None if r[5]=='-' else int(r[5]),r[6]))
    children=[set() for _ in nodes]
    wg,bg=defaultdict(dict),defaultdict(dict)
    for i,(k,q,b,fen,v,memory) in enumerate(nodes):
        wg[k,q,b][i]=children[i]
        choices=edges[i]
        labels={replies[0][2].split()[0] for replies in choices.values()}
        if edge_mate:
            board=chess.Board(fen)
            if 'phase: Build }' in memory:
                axes=[]
            elif 'axis: Some(Rank)' in memory:
                axes=[True]
            elif 'axis: Some(File)' in memory:
                axes=[False]
            else:
                axes=[rank for rank in (True,False) if depth(k,q,b,rank) is not None]
            want={move for rank in axes if (move:=mate_target(board,rank)) is not None}
            actual={m for (_,m),replies in choices.items() if replies[0][2].split()[0]=='2.M'}
            assert actual==want,(fen,memory,actual,want)
            if actual:
                counts['priority_edge_mate_states']+=1
                counts['priority_edge_mate_choices']+=len(actual)
        # Axis selection may expose both directions on the same turn, including
        # identical White moves with different continuation memories.
        for label in labels:
            if label in ('2.R1','2.F1','2.R2','2.F2','2.R6','2.F6'):
                actual={m for (_,m),replies in choices.items() if replies[0][2].split()[0]==label}
                want,kind=expected(chess.Board(fen),label[2]=='R',int(label[3:]),smallest,between,valid_quarter)
                assert actual==want,(fen,label,actual,want)
                counts[kind+'_source_axis_states']+=1
                counts[kind+'_choices']+=len(want)
        for (_,move),replies in choices.items():
            m=chess.Move.from_uci(move)
            nk,nq=(m.to_square,q) if m.from_square==k else (k,m.to_square)
            target=bg[nk,nq,b].setdefault(i,set())
            for reply,child,label in replies:
                if child is not None:children[i].add(child);target.add(child)
    history=None
    if all(n[4] is not None for n in nodes):
        order=sorted(range(len(nodes)),key=lambda i:-nodes[i][4])
        history=dict(controls=controls(),white=repetition_groups(children,wg,order),
                     black=repetition_groups(children,bg,order))
    lengths=[v for v in roots.values() if v is not None]
    maximum=max(lengths)
    worst=next(f for f,v in roots.items() if v==maximum)
    failure=None if first_bad is None else dict(fen=nodes[first_bad][3],choices=[
        dict(choice=c,move=m,replies=replies) for (c,m),replies in edges[first_bad].items()])
    return roots,dict(starts=len(roots),mating_starts=len(lengths),states=len(nodes),
                      maximum_over_mating_starts_only=maximum,mean_over_mating_starts_only=sum(lengths)/len(lengths),
                      counts=dict(counts),history=history,worst_fen=worst,first_local_failure=failure)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--variant',choices=('closest','smallest','edge-mate','edge-between','valid-quarter'),default='smallest')
    ap.add_argument('--prepare',action='store_true')
    ap.add_argument('--reuse',action='store_true')
    ap.add_argument('--output',type=Path)
    args=ap.parse_args()
    work=WORK if args.variant=='closest' else WORK/args.variant
    patch=FOLDER+{'closest':'variant.patch','smallest':'smallest-quarter.patch',
                  'edge-mate':'edge-mate.patch','edge-between':'edge-mate-between.patch',
                  'valid-quarter':'valid-quarter.patch'}[args.variant]
    if args.prepare:
        reconstruct(work/'source',patch);return
    base=git('rev-parse',BASE).decode().strip()
    commit=git('rev-parse','HEAD').decode().strip()
    inputs=(SELF,patch,FOLDER+'request.pgn',FOLDER+'cases.json','tools/checks/acyclic_board_history.py',
            'tools/method_graph.py','tools/method_tools.py')
    if args.variant.startswith('edge-') or args.variant=='valid-quarter':
        inputs+= (FOLDER+'edge-mate-cases.json',)
    hashes={}
    for name in inputs:
        data=(ROOT/name).read_bytes().replace(b'\r\n',b'\n')
        assert data==git('show',commit+':'+name).replace(b'\r\n',b'\n'),name
        hashes[name]=sha(data)
    verification=Path(tempfile.mkdtemp(prefix='reconstructed-',dir=work))/'source'
    reconstruct(verification,patch)
    sys.path.insert(0,str(work/'source/tools'))
    sys.path.insert(0,str(ROOT/'tools/checks'))
    import method_tools as mt
    import method_graph as mg
    for name in mt.SOURCE_FILES:
        assert (ROOT/name).read_bytes().replace(b'\r\n',b'\n')==git('show',base+':'+name).replace(b'\r\n',b'\n')
        assert (work/'source'/name).read_bytes().replace(b'\r\n',b'\n')==(verification/name).read_bytes().replace(b'\r\n',b'\n')
    identity=mt.source_digest()
    binary=work/'build/release/kqk_daniel'
    assert subprocess.check_output([binary,'build-id'],text=True).strip()==identity
    graph=work/'graph.tsv'
    if not args.reuse:
        with graph.open('w') as stream:subprocess.run([binary,'--half','graph'],stdout=stream,check=True)
    print(args.variant+': independent full graph replay and value recomputation',flush=True)
    with graph.open() as stream:replay=mg.verify(stream,'queen-half')
    print(args.variant+': '+str(replay),flush=True)
    roots,summary=analyze(graph,args.variant!='closest',
                          args.variant.startswith('edge-') or args.variant=='valid-quarter',
                          args.variant in ('edge-between','valid-quarter'),args.variant=='valid-quarter')
    print(args.variant+': '+json.dumps(summary),flush=True)
    cases=json.loads((ROOT/(FOLDER+'cases.json')).read_text())
    if args.variant.startswith('edge-') or args.variant=='valid-quarter':
        cases['positions']+=json.loads((ROOT/(FOLDER+'edge-mate-cases.json')).read_text())['positions']
    checked=[]
    for case in cases['positions']:
        text=subprocess.check_output([binary,'--half','moves',case['fen']],text=True)
        checked.append(dict(**case,permitted=case['expected_uci'] in text,output=text.strip()))
    # Record example mismatches honestly rather than changing the experiment.
    with (ROOT/(FOLDER+'request.pgn')).open() as stream:request=chess.pgn.read_game(stream)
    assert not request.errors
    examples=[]
    for fen in dict.fromkeys([cases['start_fen'],summary['worst_fen']]):
        if roots.get(fen) is None:continue
        raw=subprocess.check_output([binary,'--half','game',fen],text=True).strip()
        start,moves=mt.records(raw)[0]
        game=mt.build_game(start,moves,'queen-half')
        game.headers['Event']='EXPERIMENTAL close-queen half-board: '+args.variant
        game.headers['Source']=identity
        examples.append((str(game),fen,(len(moves)+1)//2))
    output=args.output or work/'results.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    pgn=output.with_suffix('.pgn');pgn.write_text('\n\n'.join(x[0] for x in examples)+'\n')
    receipt=dict(base_commit=base,checker_commit=commit,inputs_sha256_lf=hashes,
                 variant=args.variant,adopted=False,runtime_source=identity,
                 reconstructed_runtime_source=identity,binary_sha256=sha(binary.read_bytes()),
                 graph_sha256_lf=sha(graph.read_bytes()),execution='Ubuntu/WSL',
                 independent_replay=replay,summary=summary,supplied_positions=checked,
                 supplied_start_white_moves=roots.get(cases['start_fen']),
                 example_lengths=[dict(fen=f,white_moves=n) for _,f,n in examples],
                 examples=pgn.name,examples_sha256=sha(pgn.read_bytes()))
    output.write_text(json.dumps(receipt,indent=2)+'\n')
    print('Saved '+str(output),flush=True)


if __name__=='__main__':main()
