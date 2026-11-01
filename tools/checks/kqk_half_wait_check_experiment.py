"""Isolated wait-stage queen opposition checks; never edits production source.

WSL: --prepare reconstructs the pinned base plus the literal experimental patch.
Build the reconstructed tree separately, then run --measure. The checker, patch
and input must be committed before permanent results are written.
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
BASE = '8ec8da9'
EVIDENCE = 'decisions/evidence/kqk-half-wait-check-2026-10-31/'
PATCH = EVIDENCE + 'variant.patch'
CASES = EVIDENCE + 'cases.json'
SELF = 'tools/checks/kqk_half_wait_check_experiment.py'
WORK = ROOT / 'target/kqk-half-wait-check-2026-10-31'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def reconstruct():
    destination = WORK / 'source'
    assert not destination.exists(), 'Refuse to overwrite a reconstruction'
    archive = git('archive', '--format=zip', BASE, 'src', 'Cargo.toml', 'Cargo.lock',
                  'tools/method_graph.py', 'tools/method_tools.py')
    destination.mkdir(parents=True)
    with zipfile.ZipFile(io.BytesIO(archive)) as stream:
        stream.extractall(destination)
    subprocess.run(['git', 'apply', '--directory=' + destination.relative_to(ROOT).as_posix(), '-'],
                   input=(ROOT/PATCH).read_bytes().replace(b'\r\n',b'\n'), cwd=ROOT, check=True)
    return destination


def frame(square, rank_play, flip):
    x, y = chess.square_file(square), chess.square_rank(square)
    if not rank_play:
        x, y = y, x
    return x, 7-y if flip else y


def changed_moves(board, rank_play, opposite=False):
    """Literal proposal: king knight distance; queen checks at line distance two."""
    k, b = board.king(True), board.king(False)
    q = next(iter(board.pieces(chess.QUEEN, True)))
    if sorted((abs(chess.square_file(k)-chess.square_file(b)),
               abs(chess.square_rank(k)-chess.square_rank(b)))) != [1, 2]:
        return set()
    coordinate = chess.square_rank if rank_play else chess.square_file
    line = chess.square_file if rank_play else chess.square_rank
    return {m.uci() for m in board.legal_moves if m.from_square == q
            and coordinate(m.to_square) == coordinate(b)
            and abs(line(m.to_square)-line(b)) == 2
            and (not opposite or (line(m.to_square)-line(b)) * (line(k)-line(b)) < 0)}


def alignment_and_history(graph, opposite=False):
    from acyclic_board_history import controls, repetition_groups
    nodes, edges, roots = [], [], []
    with graph.open() as stream:
        for raw in stream:
            row = raw.rstrip('\n').split('\t')
            if row[0] == 'node':
                assert int(row[1]) == len(nodes)
                board = chess.Board(row[5])
                nodes.append((board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                              board.king(False), row[5], None if row[4] == '-' else int(row[4])))
                edges.append(defaultdict(list))
                if row[2] == '1':
                    roots.append(len(nodes)-1)
            elif row[0] == 'edge':
                edges[int(row[1])][row[3]].append((row[4], None if row[5] == '-' else int(row[5]), row[6]))
    counts = Counter()
    pushing = Counter()
    children = [set() for _ in nodes]
    white, black = defaultdict(dict), defaultdict(dict)
    for i, (k, q, b, fen, value) in enumerate(nodes):
        white[k, q, b][i] = children[i]
        row = edges[i]
        wait = bool(row) and all(replies[0][2].startswith(('2.R6 ', '2.F6 ')) for replies in row.values())
        if wait:
            board = chess.Board(fen)
            rank_play = next(iter(row.values()))[0][2].startswith('2.R')
            expected = changed_moves(board, rank_play, opposite)
            actual = set(row)
            if expected:
                assert actual == expected, (fen, expected, actual)
                counts['new_check_source_states'] += 1
                counts['new_check_choices'] += len(expected)
            else:
                counts['original_wait_source_states'] += 1
                assert len(actual) == 1
                flip = frame(k, rank_play, False)[1] > frame(q, rank_play, False)[1]
                qx, qy = frame(q, rank_play, flip)
                bx, by = frame(b, rank_play, flip)
                far = 7 if bx <= 3 else 0
                target = far if qx != far else (1 if far == 0 else 6)
                assert {frame(chess.Move.from_uci(m).to_square, rank_play, flip) for m in actual} == {(target,qy)}
            for move, replies in row.items():
                if move not in expected:
                    continue
                after = board.copy(stack=False)
                after.push_uci(move)
                assert after.is_check()
                if after.is_checkmate():
                    pushing['terminal_mating_checks'] += 1
                else:
                    flip = frame(k,rank_play,False)[1] > frame(q,rank_play,False)[1]
                    by = frame(b,rank_play,flip)[1]
                    pushes = all(frame(m.to_square,rank_play,flip)[1] > by for m in after.legal_moves)
                    pushing['forces_retreat' if pushes else 'does_not_force_retreat'] += 1
        for move, replies in row.items():
            after_q = chess.Move.from_uci(move).to_square if chess.Move.from_uci(move).from_square == q else q
            after_k = chess.Move.from_uci(move).to_square if chess.Move.from_uci(move).from_square == k else k
            targets = black[after_k,after_q,b].setdefault(i,set())
            for reply, child, label in replies:
                if child is not None:
                    children[i].add(child)
                    targets.add(child)
    history = None
    if all(n[4] is not None for n in nodes):
        order = sorted(range(len(nodes)), key=lambda i: -nodes[i][4])
        history = dict(controls=controls(), white=repetition_groups(children,white,order),
                       black=repetition_groups(children,black,order))
    lengths = [nodes[i][4] for i in roots]
    finite = [v for v in lengths if v is not None]
    worst = next((nodes[i][3] for i in roots if nodes[i][4] == max(finite)), None)
    return dict(roots=len(roots), mating_roots=len(finite), states=len(nodes),
                maximum_over_mating_roots=max(finite),
                mean_over_mating_roots=sum(finite)/len(finite),
                distribution=dict(sorted(Counter(finite).items())), worst_fen=worst,
                changed_rule_alignment=dict(counts), check_effects=dict(pushing), board_history=history)


def main():
    global WORK, PATCH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant', choices=('literal','opposite'), default='literal')
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--measure', action='store_true')
    parser.add_argument('--reuse', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.variant == 'opposite':
        WORK = WORK / 'opposite'
        PATCH = EVIDENCE + 'opposite-side.patch'
    if args.output is None:
        args.output = WORK/'results.json'
    if args.prepare:
        print(reconstruct())
        return
    assert args.measure
    base = git('rev-parse',BASE).decode().strip()
    checker_commit = git('rev-parse','HEAD').decode().strip()
    inputs = (SELF,PATCH,CASES,'tools/checks/acyclic_board_history.py', 'tools/method_graph.py', 'tools/method_tools.py')
    hashes = {}
    for name in inputs:
        data = (ROOT/name).read_bytes().replace(b'\r\n',b'\n')
        assert data == git('show',checker_commit+':'+name).replace(b'\r\n',b'\n'), name
        hashes[name] = sha(data)
    # Reconstruct again from base+patch at recording time and compare every
    # runtime file with the measured source before accepting its identity.
    archive = git('archive','--format=zip',base,'src','Cargo.toml','Cargo.lock','tools/method_tools.py')
    verify_dir = Path(tempfile.mkdtemp(prefix='identity-reconstruction-',dir=WORK))
    with zipfile.ZipFile(io.BytesIO(archive)) as stream:
        stream.extractall(verify_dir)
    subprocess.run(['git','apply','--directory='+verify_dir.relative_to(ROOT).as_posix(),'-'],
                   input=(ROOT/PATCH).read_bytes().replace(b'\r\n',b'\n'),cwd=ROOT,check=True)
    sys.path.insert(0,str(WORK/'source/tools'))
    import method_tools as mt
    import method_graph as mg
    sys.path.insert(0,str(ROOT/'tools/checks'))
    for name in mt.SOURCE_FILES:
        measured=(WORK/'source'/name).read_bytes().replace(b'\r\n',b'\n')
        assert measured==(verify_dir/name).read_bytes().replace(b'\r\n',b'\n')
        assert (ROOT/name).read_bytes().replace(b'\r\n',b'\n')==git('show',base+':'+name).replace(b'\r\n',b'\n')
    identity = mt.source_digest()
    binary = WORK/'build/release/kqk_daniel'
    assert subprocess.check_output([binary,'build-id'],text=True).strip()==identity
    graph=WORK/'graph.tsv'
    if not args.reuse:
        with graph.open('w') as stream:
            subprocess.run([binary,'--half','graph'],stdout=stream,check=True)
    print('Independent replay of every White choice and Black reply, and all-successor values.',flush=True)
    with graph.open() as stream:
        replay=mg.verify(stream,'queen-half')
    print('Replay: '+str(replay),flush=True)
    summary=alignment_and_history(graph,args.variant=='opposite')
    print('Changed-rule alignment and history: '+json.dumps(summary),flush=True)
    cases=json.loads((ROOT/CASES).read_text())
    checked=[]
    for case in cases['positions']:
        moves=subprocess.check_output([binary,'--half','moves',case['fen']],text=True)
        assert case['expected_uci'] in moves, (case,moves)
        checked.append(dict(case=case['name'],output=moves.strip()))
    sample=cases['start_fen']
    # A failing experiment still gets a complete receipt. Do not request a
    # longest mating game from a root for which no universal mate exists.
    root_values={}
    with graph.open() as stream:
        for line in stream:
            row=line.rstrip('\n').split('\t')
            if row[0]=='node' and row[2]=='1':
                root_values[row[5]]=None if row[4]=='-' else int(row[4])
    # Fresh producer values for the unchanged baseline; the experimental graph
    # above receives the independent full replay. This comparison does not
    # claim a new independent baseline audit.
    baseline_binary=ROOT/'target/wsl-tests/release/kqk_daniel'
    original_root=mt.ROOT
    mt.ROOT=ROOT
    baseline_identity=mt.source_digest()
    mt.ROOT=original_root
    assert subprocess.check_output([baseline_binary,'build-id'],text=True).strip()==baseline_identity
    baseline_graph=WORK/'baseline.tsv'
    if not args.reuse or not baseline_graph.exists():
        with baseline_graph.open('w') as stream:
            subprocess.run([baseline_binary,'--half','graph'],stdout=stream,check=True)
    baseline_values={}
    with baseline_graph.open() as stream:
        assert stream.readline().strip()=='source\t'+baseline_identity
        for line in stream:
            row=line.rstrip('\n').split('\t')
            if row[0]=='node' and row[2]=='1':
                baseline_values[row[5]]=int(row[4])
    assert root_values.keys()==baseline_values.keys()
    comparison=Counter()
    for fen,new in root_values.items():
        comparison['not_universally_mating' if new is None else
                   'shorter' if new<baseline_values[fen] else
                   'longer' if new>baseline_values[fen] else 'same']+=1
    baseline=dict(runtime_source=baseline_identity,binary_sha256=sha(baseline_binary.read_bytes()),
                  graph_sha256_lf=sha(baseline_graph.read_bytes()),maximum=max(baseline_values.values()),
                  mean=sum(baseline_values.values())/len(baseline_values),comparison=dict(comparison))
    examples=[]
    for fen in dict.fromkeys([sample,summary['worst_fen']]):
        if root_values.get(fen) is None:
            continue
        raw=subprocess.check_output([binary,'--half','game',fen],text=True).strip()
        start,tokens=mt.records(raw)[0]
        game=mt.build_game(start,tokens,'queen-half')
        game.headers['Event']='EXPERIMENTAL KQK half-board wait-stage check'
        game.headers['Source']=identity
        examples.append((str(game),(len(tokens)+1)//2,fen))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    games=args.output.with_suffix('.pgn')
    games.write_text('\n\n'.join(g[0] for g in examples)+'\n')
    receipt=dict(base_commit=base,checker_commit=checker_commit,inputs_sha256_lf=hashes,
                 reconstructed_runtime_source=identity,measured_runtime_source=identity,
                 binary_sha256=sha(binary.read_bytes()),graph_sha256_lf=sha(graph.read_bytes()),
                 execution='Ubuntu/WSL',variant=args.variant,adopted=False,independent_replay=replay,summary=summary,
                 baseline_producer_comparison=baseline,
                 supplied_positions=checked,
                 supplied_start_white_moves=root_values.get(sample),
                 example_lengths=[dict(fen=fen,white_moves=n) for _,n,fen in examples],
                 examples=games.name,examples_sha256=sha(games.read_bytes()))
    args.output.write_text(json.dumps(receipt,indent=2)+'\n')
    print('Saved '+str(args.output),flush=True)


if __name__=='__main__':
    main()
