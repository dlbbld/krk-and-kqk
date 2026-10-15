"""Verify the half-board special/standard check split from committed sources.

Compare all choices and continuations with the Python document model, replay
the complete changed graph independently, and preserve the other four graphs.
This is implementation alignment, not an isolated publication review.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from method_graph import verify
from method_tools import SOURCE_FILES, source_digest
from kqk_half_corner_model import choices, initial, memory

BASELINE = 'decisions/evidence/standard-reading-continuations.json'
QUARTER_BASELINE = 'decisions/evidence/kqk-quarter-fixed-finish-results.json'
INPUTS = (
    'tools/checks/kqk_half_split_check_check.py',
    'tools/checks/kqk_half_corner_model.py',
    'tools/checks/kqk_half_no_stalemate_check.py',
    'tools/checks/kqk_half_no_quick_check.py',
    'tools/checks/kqk_half_build_check.py',
    'tools/checks/kqk_half_startup_check.py',
    'tools/checks/explicit_continuations_check.py',
    'tools/method_graph.py', 'tools/method_tools.py',
    'docs/methods/kqk-half-board-method.md', 'tests/kqk_half_instructions.rs',
    BASELINE, QUARTER_BASELINE,
)


def command(directory, binary, flag, mode):
    path = (directory/binary).resolve()
    if os.name == 'nt':
        linux = '/mnt/' + str(path)[0].lower() + '/' + str(path)[3:].replace('\\', '/')
        return ['wsl', '-d', 'Ubuntu', '--', linux, flag, mode]
    return [str(path), flag, mode]


def run(directory, binary, flag, mode):
    return subprocess.check_output(command(directory, binary, flag, mode), text=True, cwd=ROOT)


def graph(directory, binary, flag, identity, destination=None):
    digest = hashlib.sha256()
    with subprocess.Popen(command(directory, binary, flag, 'graph'), cwd=ROOT,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        first = process.stdout.readline()
        assert first.decode().strip() == 'source\t'+identity
        output = destination.open('wb') if destination else None
        try:
            if output:
                output.write(first)
            while chunk := process.stdout.read(1024*1024):
                digest.update(chunk)
                if output:
                    output.write(chunk)
        finally:
            if output:
                output.close()
        error = process.stderr.read().decode()
        assert process.wait() == 0 and not error, error
    return digest.hexdigest()


def alignment(path):
    nodes, actual = {}, defaultdict(set)
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                board = chess.Board(f[5])
                p = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
                assert f[3] == '0' and f[4] != '-', ('nonmating state', f[5:])
                nodes[f[1]] = p, memory(f[6]), f[2] == '1'
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'edge':
                actual[f[1]].add((f[3], f[6].split()[0],
                                  nodes[f[5]][1] if f[5] != '-' else None))
    counts = Counter()
    for index, (p, held, root) in nodes.items():
        if root:
            assert held == initial(*p), ('startup memory', p, held)
        expected = choices(*p, held)
        observed = actual[index]
        projected = {(uci, rule, next_memory if any(a == uci and c is not None
                     for a, _, c in observed) else None)
                     for uci, rule, next_memory in expected}
        assert projected == observed, (p, held, projected, observed)
        counts.update({rule for _, rule, _ in expected})
    expected_rules = {'Z1', 'Z2', 'Z3', 'Z4', 'Z5', 'Z6', 'B1', 'B2', 'B3'} | {
        prefix+str(number) for prefix in ('FR', 'FF') for number in (1, 2, 4, 5, 6, 7)}
    assert set(counts) == expected_rules, counts
    return dict(states=len(nodes), roots=sum(n[2] for n in nodes.values()),
                move_rule_and_continuation_mismatches=0,
                rule_state_counts=dict(sorted(counts.items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT/'target/wsl-tests/release')
    parser.add_argument('--output', type=Path, default=ROOT/'target/kqk-half-split-check.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for name in (*SOURCE_FILES, *INPUTS):
        data = (ROOT/name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT).replace(b'\r\n', b'\n'), name
        hashes[name] = hashlib.sha256(data).hexdigest()
    identity = source_digest()
    baseline = json.loads((ROOT/BASELINE).read_text(encoding='utf-8'))['methods']
    baseline['KQK quarter-board draft'] = json.loads((ROOT/QUARTER_BASELINE).read_text(encoding='utf-8'))['draft']
    other_methods = {}
    for name, binary, flag in (
        ('KRK half-board', 'krk_daniel', '--half'),
        ('KRK quarter-board', 'krk_daniel', '--quarter'),
        ('KQK cage-knight', 'kqk_daniel', '--cage-knight'),
        ('KQK quarter-board draft', 'kqk_daniel', '--quarter'),
    ):
        assert run(args.binary_dir, binary, flag, 'build-id').strip() == identity
        payload = graph(args.binary_dir, binary, flag, identity)
        audit = run(args.binary_dir, binary, flag, 'audit').strip().splitlines()
        assert payload == baseline[name]['graph_payload_sha256'] and audit == baseline[name]['audit'], name
        other_methods[name] = dict(graph_payload_sha256=payload, graph_and_audit_unchanged=True)
        print(name+': unchanged.', flush=True)
    path = ROOT/'target/kqk-half-split-check.tsv'
    payload = graph(args.binary_dir, 'kqk_daniel', '--half', identity, path)
    aligned = alignment(path)
    print('All half-board choices and continuations match the Python document model.', flush=True)
    with path.open(encoding='utf-8') as stream:
        roots, mating, maximum = verify(stream, 'queen-half')
    assert roots == mating == 144508
    result = dict(measured_source_and_checker_commit=commit, runtime_source_identity=identity,
                  checker_and_input_sha256_lf=hashes, python_chess_version=chess.__version__,
                  execution='Ubuntu/WSL Rust binaries; Python independent replay',
                  other_methods=other_methods, model_alignment=aligned,
                  independent_replay=dict(roots=roots, mating_roots=mating, maximum_white_moves=maximum),
                  graph_payload_sha256=payload,
                  audit=run(args.binary_dir, 'kqk_daniel', '--half', 'audit').strip().splitlines(),
                  isolated_publication_review=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print('PASS:', roots, 'starts; maximum', maximum, 'White moves ->', args.output)


if __name__ == '__main__':
    main()
