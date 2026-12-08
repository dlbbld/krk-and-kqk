"""Fingerprint complete play graphs, excluding verified source/name headers.

For presentation or namespace maintenance, compare snapshots from exact
committed sources. Every node/edge byte remains in the fingerprint except an
explicit rule-title mapping when requested. Source identity and displayed-name
headers are verified separately. This is a regression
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

METHOD_KEYS = ('half', 'half-optimized', 'quarter', 'queen')


def fingerprint(method, label_renames):
    identity, binary_hash = artifact_identity(method)
    digest = hashlib.sha256()
    nodes = edges = roots = renamed_edges = 0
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
                label = fields[6].decode('utf-8')
                if label in label_renames:
                    fields[6] = label_renames[label].encode('utf-8')
                    line = b'\t'.join(fields) + b'\n'
                    renamed_edges += 1
            digest.update(line)
        assert process.wait() == 0
    assert nodes > 0 and edges > 0 and roots > 0
    return dict(source=identity, displayed_method=METHODS[method],
                binary_sha256=binary_hash, graph_payload_sha256=digest.hexdigest(),
                nodes=nodes, edges=edges, roots=roots, renamed_edges=renamed_edges)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--compare', type=Path)
    parser.add_argument('--rename-label', nargs=2, action='append', default=[],
                        metavar=('OLD', 'NEW'), help='Normalize an explicitly renamed rule title')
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
    label_renames = dict(args.rename_label)
    assert len(label_renames) == len(args.rename_label)
    assert all(old and new and old.split()[0] == new.split()[0]
               for old, new in label_renames.items()), 'Only rule titles may be normalized'
    result = dict(commit=commit, dependency_sha256_lf=hashes,
                  label_renames=label_renames, methods={})
    for method in METHOD_KEYS:
        result['methods'][method] = fingerprint(method, label_renames)
        print(f'{method}: graph fingerprint complete', flush=True)
    if args.compare:
        before = json.loads(args.compare.read_text(encoding='utf-8'))
        assert before['label_renames'] == label_renames
        assert set(before['methods']) == set(result['methods'])
        for method, after in result['methods'].items():
            for field in ('graph_payload_sha256', 'nodes', 'edges', 'roots'):
                assert before['methods'][method][field] == after[field], (method, field)
        result['comparison'] = dict(
            before_commit=before['commit'],
            before_snapshot_sha256=hashlib.sha256(args.compare.read_bytes()).hexdigest(),
            compared_methods=sorted(result['methods']),
            all_compared_graph_payloads_identical=True,
            excluded_headers=['source', 'method'])
        print(f"All {len(result['methods'])} compared complete play graph payloads are identical: "
              + ', '.join(sorted(result['methods'])) + '.', flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
