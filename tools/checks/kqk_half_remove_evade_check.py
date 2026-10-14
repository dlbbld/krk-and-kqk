"""Verify removal of the queen half-board evasion rules and count rule use.

Compare the complete graph with the retained implementation measurement,
independently replay it, and check every move against the earlier Python model.
The historical implementation checker and reference model remain unchanged.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import subprocess

import chess

from kqk_half_implementation_check import (
    DEPENDENCIES, ROOT, SOURCE_FILES, align, cages, graph, run, source_digest, verify,
)

BASELINE_RECORD = 'decisions/evidence/kqk-half-implementation-results.json'
SELF = 'tools/checks/kqk_half_remove_evade_check.py'


def counts(path, labels):
    """Count distinct source states per playing rule, not moves or Black replies.

    S1--S3 do not label graph edges: count their selection at legal initial
    positions, including the single-axis selections folded into Play::new.
    """
    selected = defaultdict(set)
    selection = Counter({'S1': 0, 'S2': 0, 'S3': 0})
    uncaged = 0
    with path.open() as stream:
        for row in stream:
            f = row.rstrip('\n').split('\t')
            if f[0] == 'edge':
                selected[int(f[1])].add(f[6].split()[0])
            elif f[0] == 'node' and int(f[2]):
                board = chess.Board(f[5])
                axes = {a for a, _ in cages(board.king(True),
                        next(iter(board.pieces(chess.QUEEN, True))), board.king(False))}
                if not axes:
                    uncaged += 1
                else:
                    selection['S3' if len(axes) == 2 else
                              'S1' if 'rank' in axes else 'S2'] += 1
    playing = Counter({label.split()[0]: 0 for label in labels})
    for rules in selected.values():
        assert rules <= playing.keys(), rules
        playing.update(rules)
    assert uncaged + sum(selection.values()) == 144508
    return {
        'playing_rule_distinct_source_states': dict(playing),
        'axis_selection_legal_initial_positions': dict(selection),
        'initial_positions_needing_preparation': uncaged,
        'remaining_rules_never_selected': sorted(
            rule for rule, count in {**playing, **selection}.items() if not count),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT / 'target/wsl-tests/release')
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-half-remove-evade.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in (*SOURCE_FILES, *DEPENDENCIES, SELF, BASELINE_RECORD):
        retained = subprocess.check_output(['git', 'show', f'{commit}:{relative}'], cwd=ROOT)
        actual = (ROOT / relative).read_bytes().replace(b'\r\n', b'\n')
        assert retained.replace(b'\r\n', b'\n') == actual, relative
        if relative not in SOURCE_FILES:
            hashes[relative] = hashlib.sha256(actual).hexdigest()
    baseline = json.loads((ROOT / BASELINE_RECORD).read_text())
    prior = baseline['code_and_checker_commit']
    # No common mechanics or other method controller changed in this follow-up.
    for relative in SOURCE_FILES:
        if relative != 'src/kqk/half.rs':
            before = subprocess.check_output(['git', 'show', f'{prior}:{relative}'], cwd=ROOT)
            assert before.replace(b'\r\n', b'\n') == (ROOT / relative).read_bytes().replace(b'\r\n', b'\n'), relative
    identity = source_digest()
    assert run(args.binary_dir, 'kqk_daniel', ['--half'], 'build-id').strip() == identity
    labels = run(args.binary_dir, 'kqk_daniel', ['--half'], 'labels').splitlines()
    assert labels == [label for label in baseline['retained_rule_labels']
                      if label.split()[0] not in ('FR3', 'FF3')]
    assert len(labels) == 13
    folder = ROOT / 'target/kqk-half-remove-evade'
    folder.mkdir(parents=True, exist_ok=True)
    exported = folder / 'graph.tsv'
    payload = graph(args.binary_dir, 'kqk_daniel', ['--half'], identity, exported)
    assert payload == baseline['queen_half_graph_payload_sha256']
    audit = run(args.binary_dir, 'kqk_daniel', ['--half'], 'audit').strip()
    assert audit == baseline['audit']
    print('Complete graph payload and audit unchanged from the retained baseline.', flush=True)
    coverage = counts(exported, labels)
    print(json.dumps(coverage, indent=2), flush=True)
    alignment = align(exported)
    print('All rule choices and continuations match the independent Python model.', flush=True)
    with exported.open() as stream:
        total, mating, maximum = verify(stream, 'queen-half')
    assert (total, mating, maximum) == (144508, 144508, 47)
    result = {
        'code_and_checker_commit': commit, 'runtime_source_identity': identity,
        'baseline_code_commit': prior,
        'baseline_runtime_source_identity': baseline['runtime_source_identity'],
        'baseline_record': BASELINE_RECORD,
        'checker_and_dependency_sha256_lf': hashes,
        'execution': 'Linux executables through Ubuntu/WSL' if os.name == 'nt' else 'Linux',
        'binary_sha256': hashlib.sha256((args.binary_dir / 'kqk_daniel').read_bytes()).hexdigest(),
        'python_chess_version': chess.__version__, 'remaining_rule_labels': labels,
        'queen_half_graph_payload_sha256': payload,
        'complete_graph_and_audit_unchanged': True,
        'other_runtime_source_files_unchanged': True,
        'coverage': coverage, 'model_alignment': alignment,
        'independent_graph_replay': {'roots': total, 'mating_roots': mating,
                                     'maximum_white_moves': maximum},
        'audit': audit,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
