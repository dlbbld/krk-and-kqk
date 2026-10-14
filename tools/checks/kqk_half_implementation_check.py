"""Verify the Rust queen half-board baseline and unchanged existing methods.

Build the retained pre-adoption revision into a separate baseline directory,
and the committed adoption into another directory. On Windows the Linux
executables run through the approved Ubuntu/WSL environment. Output defaults
to ignored target/. Only explicitly supplied paths record permanent evidence.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_graph import verify
from method_tools import SOURCE_FILES, build_game, records, source_digest
from kqk_half_no_stalemate_check import filtered_policy
from kqk_half_startup_check import cages, outcome

BASELINE_COMMIT = '27377e33856961036c1d5bce7d932d20e0572f7a'
BASELINE_SOURCE = '4034ef255d2957b4'
DEPENDENCIES = (
    'tools/checks/kqk_half_implementation_check.py', 'tools/method_graph.py',
    'tools/method_tools.py', 'tools/checks/kqk_half_no_stalemate_check.py',
    'tools/checks/kqk_half_no_quick_check.py', 'tools/checks/kqk_half_build_check.py',
    'tools/checks/kqk_half_startup_check.py',
)


def executable(directory, name):
    path = (directory / name).resolve()
    if os.name == 'nt':
        linux = '/mnt/' + str(path)[0].lower() + '/' + str(path)[3:].replace('\\', '/')
        return ['wsl', '-d', 'Ubuntu', '--', linux]
    return [str(path)]


def run(directory, name, flags, mode, input_text=None):
    return subprocess.check_output(executable(directory, name) + flags + [mode],
                                   input=input_text, text=True, cwd=ROOT)


def graph(directory, name, flags, expected_source, destination=None):
    digest = hashlib.sha256()
    with subprocess.Popen(executable(directory, name) + flags + ['graph'], cwd=ROOT,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        first = process.stdout.readline()
        assert first.decode().strip() == 'source\t' + expected_source
        output = destination.open('wb') if destination else None
        try:
            if output:
                output.write(first)
            while chunk := process.stdout.read(1024 * 1024):
                digest.update(chunk)
                if output:
                    output.write(chunk)
        finally:
            if output:
                output.close()
        error = process.stderr.read().decode()
        assert process.wait() == 0 and not error, error
    return digest.hexdigest()


def axis_from_memory(memory):
    match = re.fullmatch(r'QueenHalf\(Play \{ axis: (None|Some\((Rank|File)\)) \}\)', memory)
    assert match, memory
    return match[2].lower() if match[2] else None


def align(path):
    expected, actual, memory, counts = {}, defaultdict(set), {}, Counter()
    roots = states = 0
    with path.open() as stream:
        for row in stream:
            f = row.rstrip('\n').split('\t')
            if f[0] != 'node':
                continue
            index = int(f[1])
            board = chess.Board(f[5])
            king, queen, black = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
            axis = axis_from_memory(f[6])
            memory[index] = axis
            axes = [axis] if axis else [a for a, _ in cages(king, queen, black)] or [None]
            allowed = set()
            for selected in axes:
                rule, moves = filtered_policy((king, queen, black, selected))
                counts[rule] += 1
                for move in moves:
                    allowed.add((move.uci(), rule, selected))
            assert allowed, f[5]
            expected[index] = allowed
            roots += int(f[2])
            states += 1
    with path.open() as stream:
        for row in stream:
            f = row.rstrip('\n').split('\t')
            if f[0] != 'edge':
                continue
            rule = f[6].split()[0]
            next_axis = 'rank' if rule.startswith('FR') else 'file' if rule.startswith('FF') else None
            actual[int(f[1])].add((f[3], rule, next_axis))
            if f[5] != '-':
                assert memory[int(f[5])] == next_axis, ('wrong continuation', row)
    assert dict(actual) == expected, next((i for i in expected if actual[i] != expected[i]), None)
    assert not counts['FR3'] and not counts['FF3']
    outcome.cache_clear()
    return {'states': states, 'roots': roots, 'move_and_rule_mismatches': 0,
            'continuation_mismatches': 0, 'reference_rule_states': dict(sorted(counts.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT / 'target/wsl-tests/release')
    parser.add_argument('--baseline-dir', type=Path, default=ROOT / 'target/wsl-baseline/release')
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-half-implementation.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in (*SOURCE_FILES, *DEPENDENCIES):
        retained = subprocess.check_output(['git', 'show', f'{commit}:{relative}'], cwd=ROOT)
        actual = (ROOT / relative).read_bytes().replace(b'\r\n', b'\n')
        assert retained.replace(b'\r\n', b'\n') == actual, relative
        if relative in DEPENDENCIES:
            hashes[relative] = hashlib.sha256(actual).hexdigest()
    identity = source_digest()
    assert run(args.binary_dir, 'kqk_daniel', ['--half'], 'build-id').strip() == identity
    assert run(args.baseline_dir, 'kqk_daniel', [], 'build-id').strip() == BASELINE_SOURCE
    labels = run(args.binary_dir, 'kqk_daniel', ['--half'], 'labels').splitlines()
    assert len(labels) == 15 and 'FR3 Evade queen' in labels and 'FF3 Evade queen' in labels
    assert all(not label.startswith(('Q1', 'Q2', 'Z1', 'FR0', 'FF0')) for label in labels)
    folder = ROOT / 'target/kqk-half-implementation'
    folder.mkdir(parents=True, exist_ok=True)
    regression = {}
    for name, program, flags in [
        ('half', 'krk_daniel', ['--half']),
        ('half-optimized', 'krk_daniel', ['--half-optimized']),
        ('quarter', 'krk_daniel', ['--quarter']),
        ('queen', 'kqk_daniel', []),
        ('one-strip', 'krk_one_strip_experiment', []),
    ]:
        before = graph(args.baseline_dir, program, flags, BASELINE_SOURCE)
        after = graph(args.binary_dir, program, flags, identity)
        assert before == after, name + ': existing method graph changed'
        before_audit = run(args.baseline_dir, program, flags, 'audit')
        after_audit = run(args.binary_dir, program, flags, 'audit')
        assert before_audit == after_audit, name + ': audit changed'
        regression[name] = {'graph_payload_sha256': after, 'exact_graph_and_audit_match': True,
                            'audit': after_audit.strip()}
        print(name + ': complete graph unchanged', flush=True)

    exported = folder / 'graph.tsv'
    payload = graph(args.binary_dir, 'kqk_daniel', ['--half'], identity, exported)
    alignment = align(exported)
    print('queen-half: all rule choices and continuations match the Python model', flush=True)
    with exported.open() as stream:
        total, mating, maximum = verify(stream, 'queen-half')
    assert (total, mating, maximum) == (144508, 144508, 47)
    fens = [
        '8/8/8/8/8/Q7/5k2/7K w - - 0 1',
        'k7/8/8/2Q5/8/8/8/K7 w - - 0 1',
        'k7/2Q5/8/8/8/8/8/K7 w - - 0 1',
        '8/8/8/8/8/K7/2Q5/k7 w - - 0 1',
        '8/8/8/8/k1K3Q1/8/8/8 w - - 0 1',
        '8/8/8/8/4k3/2Q5/8/K7 w - - 0 1',
    ]
    output = run(args.binary_dir, 'kqk_daniel', ['--half'], 'game', '\n'.join(fens) + '\n')
    games = records(output, fens)
    for fen, moves in games:
        build_game(fen, moves, 'queen-half')
    assert len(games[0][1]) == 93
    result = {
        'code_and_checker_commit': commit, 'runtime_source_identity': identity,
        'baseline_commit': BASELINE_COMMIT, 'baseline_runtime_source_identity': BASELINE_SOURCE,
        'execution': 'Linux executables through Ubuntu/WSL' if os.name == 'nt' else 'Linux',
        'checker_and_dependency_sha256_lf': hashes,
        'binary_sha256': hashlib.sha256((args.binary_dir / 'kqk_daniel').read_bytes()).hexdigest(),
        'python_chess_version': chess.__version__, 'retained_rule_labels': labels,
        'existing_method_regression': regression,
        'queen_half_graph_payload_sha256': payload, 'model_alignment': alignment,
        'independent_graph_replay': {'roots': total, 'mating_roots': mating, 'maximum_white_moves': maximum},
        'complete_games_replayed': len(games), 'audit': run(args.binary_dir, 'kqk_daniel', ['--half'], 'audit').strip(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
