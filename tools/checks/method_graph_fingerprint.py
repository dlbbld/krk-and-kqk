"""Fingerprint complete play graphs, excluding verified source/name headers.

For presentation or namespace maintenance, compare snapshots from exact
committed sources. Every node/edge byte remains in the fingerprint; only the
source identity and displayed method name may differ. This is a regression
comparison, not an independent derivation of the playing instructions.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import METHODS, SOURCE_FILES, artifact_identity, command

METHOD_KEYS = ('half', 'half-optimized', 'quarter', 'queen', 'queen-half', 'queen-quarter')


def fingerprint(method):
    identity, binary_hash = artifact_identity(method)
    digest = hashlib.sha256()
    nodes = edges = roots = 0
    with subprocess.Popen(command(method, 'graph'), stdout=subprocess.PIPE) as process:
        first = process.stdout.readline().decode().strip().split('\t')
        second = process.stdout.readline().decode().strip().split('\t')
        assert first == ['source', identity], first
        assert second == ['method', METHODS[method]], second
        for raw in process.stdout:
            line = raw.replace(b'\r\n', b'\n')
            fields = line.rstrip(b'\n').split(b'\t')
            if fields[0] == b'node':
                assert int(fields[1]) == nodes
                nodes += 1
                roots += int(fields[2])
            else:
                assert fields[0] == b'edge', fields[0]
                edges += 1
            digest.update(line)
        assert process.wait() == 0
    assert nodes > 0 and edges > 0 and roots > 0
    return dict(source=identity, displayed_method=METHODS[method],
                binary_sha256=binary_hash, graph_payload_sha256=digest.hexdigest(),
                nodes=nodes, edges=edges, roots=roots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--compare', type=Path)
    args = parser.parse_args()
    assert not args.output.exists(), 'Refusing to overwrite a snapshot'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    checker = Path(__file__).relative_to(ROOT).as_posix()
    dependencies = (*SOURCE_FILES, checker, 'tools/method_tools.py')
    hashes = {}
    for name in dependencies:
        data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        committed = subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT)
        assert data == committed.replace(b'\r\n', b'\n'), name
        hashes[name] = hashlib.sha256(data).hexdigest()
    result = dict(commit=commit, dependency_sha256_lf=hashes, methods={})
    for method in METHOD_KEYS:
        result['methods'][method] = fingerprint(method)
        print(f'{method}: graph fingerprint complete', flush=True)
    if args.compare:
        before = json.loads(args.compare.read_text(encoding='utf-8'))
        assert set(before['methods']) == set(result['methods'])
        for method, after in result['methods'].items():
            for field in ('graph_payload_sha256', 'nodes', 'edges', 'roots'):
                assert before['methods'][method][field] == after[field], (method, field)
        result['comparison'] = dict(
            before_commit=before['commit'],
            before_snapshot_sha256=hashlib.sha256(args.compare.read_bytes()).hexdigest(),
            all_six_graph_payloads_identical=True,
            excluded_headers=['source', 'method'])
        print('All six complete play graph payloads are identical.', flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
