"""Verify the corner-only queen half-board condition against its filtered baseline.

The production method may not leave the queen a knight's move from a cornered
Black king, including after a king move. Compare all four complete graph payloads
with the retained baseline, compare half-board choices with the historical
stalemate-filtered Python model, and independently replay every choice and reply.
This checker imports no review-exchange files and writes to ignored target/ by
default. Commit measured sources and this checker before retaining results.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

from kqk_half_implementation_check import (
    DEPENDENCIES as MODEL_DEPENDENCIES, ROOT, SOURCE_FILES, align, graph, run,
    source_digest, verify,
)

BASELINE_COMMIT = 'f07f3bfb2f0b0f631e713b498ea4f554e4602d8f'
BASELINE_RECORD = 'decisions/evidence/krk-quarter-king-opposition-results.json'
SELF = 'tools/checks/kqk_half_corner_condition_check.py'
METHODS = (
    ('KRK quarter-board', 'krk_daniel', ['--quarter']),
    ('KRK half-board', 'krk_daniel', ['--half']),
    ('KQK cage-knight', 'kqk_daniel', ['--cage-knight']),
    ('KQK half-board', 'kqk_daniel', ['--half']),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT / 'target/wsl-tests/release')
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-half-corner-condition.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in dict.fromkeys((*SOURCE_FILES, *MODEL_DEPENDENCIES, SELF, BASELINE_RECORD)):
        retained = subprocess.check_output(['git', 'show', f'{commit}:{relative}'], cwd=ROOT)
        actual = (ROOT / relative).read_bytes().replace(b'\r\n', b'\n')
        assert retained.replace(b'\r\n', b'\n') == actual, relative
        if relative not in SOURCE_FILES:
            hashes[relative] = hashlib.sha256(actual).hexdigest()
    allowed_changes = {'src/board.rs', 'src/kqk/half.rs', 'src/kqk/cage_knight.rs'}
    for relative in set(SOURCE_FILES) - allowed_changes:
        previous = subprocess.check_output(['git', 'show', f'{BASELINE_COMMIT}:{relative}'], cwd=ROOT)
        assert previous.replace(b'\r\n', b'\n') == (ROOT / relative).read_bytes().replace(b'\r\n', b'\n'), relative
    identity = source_digest()
    baseline = json.loads((ROOT / BASELINE_RECORD).read_text())['methods']
    folder = ROOT / 'target/kqk-half-corner-condition'
    folder.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, binary, flags in METHODS:
        assert run(args.binary_dir, binary, flags, 'build-id').strip() == identity
        destination = folder / 'queen-half.tsv' if name == 'KQK half-board' else None
        payload = graph(args.binary_dir, binary, flags, identity, destination)
        assert payload == baseline[name]['graph_payload_sha256'], name
        audit = run(args.binary_dir, binary, flags, 'audit').strip().splitlines()
        assert audit == baseline[name]['audit'], name
        results[name] = dict(graph_payload_sha256=payload, audit=audit,
                             graph_and_audit_equal_to_baseline=True)
        print(name + ': complete graph and audit unchanged.', flush=True)
    exported = folder / 'queen-half.tsv'
    alignment = align(exported)
    assert alignment['states'] == 194492 and alignment['roots'] == 144508
    print('All half-board choices and continuations match the historical filtered model.', flush=True)
    with exported.open() as stream:
        roots, mating, maximum = verify(stream, 'queen-half')
    assert (roots, mating, maximum) == (144508, 144508, 47)
    result = dict(code_and_checker_commit=commit, runtime_source_identity=identity,
                  baseline_commit=BASELINE_COMMIT, baseline_record=BASELINE_RECORD,
                  checker_and_dependency_sha256_lf=hashes,
                  execution='Ubuntu/WSL Linux binaries; Windows Python' if os.name == 'nt' else 'Linux',
                  python_chess_version=__import__('chess').__version__,
                  methods=results, model_alignment=alignment,
                  independent_graph_replay=dict(roots=roots, mating_roots=mating,
                                                maximum_white_moves=maximum))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
