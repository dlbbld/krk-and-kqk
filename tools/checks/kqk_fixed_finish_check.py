"""Compare the fixed-square finish with every exported choice and continuation.

Preparation uses the retained Python instruction model; the changed finish is
derived here from the eight coordinate rows and ordinary chess legality.
Then independently replay the complete graph and recompute universal bounds.
This implementation check is not an isolated publication review.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_graph import verify
from method_tools import SOURCE_FILES, source_digest
from explicit_continuations_check import run
from kqk_model import proposal_model

MODEL, PREPARATION = proposal_model()
DEPENDENCIES = (
    'tools/checks/kqk_fixed_finish_check.py', 'tools/checks/kqk_model.py',
    'tools/checks/explicit_continuations_check.py', 'tools/method_graph.py',
    'tools/method_tools.py', 'docs/methods/kqk-knight-approach-method.md',
)


def finish_squares(k, q, b):
    if MODEL['band'](k, q, b) is None:
        return None
    cf, cr = (0 if b % 8 < q % 8 else 7), (0 if b // 8 < q // 8 else 7)
    df, dr = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
    at = lambda f, r: cf + df * f + 8 * (cr + dr * r)
    if q == at(3, 1):
        return at(1, 2), at(1, 1)
    assert q == at(1, 3), ('unlisted final cage', k, q, b)
    return at(2, 1), at(1, 1)


def following(k, q, b, phase):
    if phase not in ('Mate', 'ReachBand'):
        return {'PrepareEntry': 'ReachKnightDistance',
                'PrepareRepeat': 'ContinuePreparation'}.get(phase, phase)
    support, _ = finish_squares(k, q, b)
    return 'Mate' if k == support else 'ReachSupport'


def initial(k, q, b):
    return following(k, q, b, PREPARATION['initial'](k, q, b))


def choices(k, q, b, phase):
    squares = finish_squares(k, q, b)
    if phase != 'Quick' and squares:
        support, mating = squares
        legal = list(MODEL['board_at'](k, q, b).legal_moves)
        if k == support:
            return 'M1', {m.uci(): 'Mate' for m in legal
                          if m.from_square == q and m.to_square == mating}
        rect = MODEL['rectangle'](q, b)
        steps = [m for m in legal if m.from_square == k
                 and not MODEL['inside'](m.to_square, rect)]
        minimum = min(chess.square_distance(m.to_square, support) for m in steps)
        return 'T1', {m.uci(): 'Mate' if m.to_square == support else 'ReachSupport'
                      for m in steps if chess.square_distance(m.to_square, support) == minimum}
    old_phase = {'ReachKnightDistance': 'PrepareEntry',
                 'ContinuePreparation': 'PrepareRepeat'}.get(phase, phase)
    label, moves = PREPARATION['moves_at'](k, q, b, old_phase)
    result = {}
    for uci, next_phase in moves.items():
        move = chess.Move.from_uci(uci)
        nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
        result[uci] = following(nk, nq, b, next_phase) if label != 'Z1' else 'Mate'
    return label, result


def alignment(path):
    nodes, observed = {}, defaultdict(set)
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                board = chess.Board(f[5])
                p = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
                phase = re.fullmatch(r'Queen\(Play \{ phase: (\w+) \}\)', f[6])[1]
                nodes[f[1]] = p, phase, f[2] == '1', int(f[4])
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'edge':
                observed[f[1]].add((f[3], f[6].split()[0],
                                    nodes[f[5]][1] if f[5] != '-' else None))
    counts, maxima = Counter(), defaultdict(int)
    for index, (p, phase, root, value) in nodes.items():
        if root:
            assert phase == initial(*p), ('startup', p, phase)
        label, moves = choices(*p, phase)
        expected = {(uci, label, next_phase if label not in ('M1', 'Z1') else None)
                    for uci, next_phase in moves.items()}
        assert expected == observed[index], (p, phase, expected, observed[index])
        counts[label] += 1
        maxima[label] = max(maxima[label], value)
    assert set(counts) == {'Z1', 'C1', 'C2', 'C3', 'K1', 'K2', 'K3',
                           'F1', 'F2', 'F3', 'F4', 'T1', 'M1'}
    return dict(states=len(nodes), mismatches=0, rule_state_counts=dict(counts),
                maximum_finish_white_moves=maxima['T1'], maximum_m1_white_moves=maxima['M1'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT/'target/wsl-tests/release')
    parser.add_argument('--output', type=Path, default=ROOT/'target/kqk-fixed-finish.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    hashes = {}
    for name in (*SOURCE_FILES, *DEPENDENCIES):
        data = (ROOT/name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{name}']).replace(b'\r\n', b'\n'), name
        hashes[name] = hashlib.sha256(data).hexdigest()
    source = source_digest()
    binary = args.binary_dir/'kqk_daniel'
    assert run(binary, '--knight-approach', 'build-id').strip() == source
    text = run(binary, '--knight-approach', 'graph')
    graph = ROOT/'target/kqk-fixed-finish.tsv'
    graph.write_text(text, encoding='utf-8', newline='\n')
    aligned = alignment(graph)
    print('Every move, rule and continuation matches the Python model.', flush=True)
    with graph.open(encoding='utf-8') as stream:
        roots, mating, maximum = verify(stream, 'queen')
    assert roots == mating == 144508
    result = dict(code_and_checker_commit=commit, runtime_source_identity=source,
                  checker_and_dependency_sha256_lf=hashes,
                  graph_payload_sha256=hashlib.sha256(text.split('\n', 1)[1].encode()).hexdigest(),
                  model_alignment=aligned,
                  independent_replay=dict(roots=roots, mating_roots=mating, maximum_white_moves=maximum),
                  audit=run(binary, '--knight-approach', 'audit').strip().splitlines(),
                  execution='Ubuntu/WSL Rust binaries; Python chess replay',
                  python_chess_version=chess.__version__, isolated_publication_review=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print('PASS:', roots, 'starts; maximum', maximum, 'White moves ->', args.output)


if __name__ == '__main__':
    main()
