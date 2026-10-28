"""Pair adopted B0 play with the already independently verified experiment.

No new full-domain chess search: complete candidate/reply/successor pairing
reuses the retained literal experiment, allowing different continuation memory.
"""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import method_tools as mt
import explicit_continuations_check as ec


def load(path):
    roots, nodes, edges = {}, [], []
    with path.open() as stream:
        source = stream.readline().strip().split('\t')[1]
        stream.readline()
        for line in stream:
            row = line.rstrip('\n').split('\t')
            if row[0] == 'node':
                assert int(row[1]) == len(nodes) and row[3] == '0'
                if row[2] == '1':
                    roots[row[5]] = len(nodes)
                nodes.append((row[5], int(row[4]), row[6]))
                edges.append({})
            else:
                assert row[0] == 'edge'
                key = row[6].split()[0], row[3], row[4]
                assert key not in edges[int(row[1])]
                edges[int(row[1])][key] = None if row[5] == '-' else int(row[5])
                if key[0] == 'B0':
                    assert row[6] == 'B0 Stalemate trap' or row[6] == 'B0 Reach the opposite empty edge line'
    return source, roots, nodes, edges


def compare(actual, reference):
    source, ar, an, ae = load(actual)
    old_source, br, bn, be = load(reference)
    assert ar.keys() == br.keys() and len(ar) == 175168
    pairs = {(ar[fen], br[fen]) for fen in ar}
    queue = deque(pairs)
    while queue:
        a, b = queue.popleft()
        assert an[a][:2] == bn[b][:2], (an[a], bn[b])
        assert ae[a].keys() == be[b].keys(), (an[a], ae[a], be[b])
        for key, child in ae[a].items():
            other = be[b][key]
            assert (child is None) == (other is None)
            if child is not None and (child, other) not in pairs:
                pairs.add((child, other))
                queue.append((child, other))
    assert {a for a, _ in pairs} == set(range(len(an)))
    assert {b for _, b in pairs} == set(range(len(bn)))
    labels = [{key[0] for key in row} for row in ae]
    b0 = [i for i, row in enumerate(labels) if 'B0' in row]
    assert len(b0) == 48
    for node in b0:
        assert len(ae[node]) == 1
        assert all(labels[c] == {'B1'} for c in ae[node].values())
    for node, row in enumerate(ae):
        for (rule, _, _), child in row.items():
            if rule in ('B0', 'B2', 'B3', 'B4'):
                assert child is not None and 'BuildFromB1' in an[child][2]
    return {'source': source, 'reference_source': old_source, 'legal_starts': len(ar),
            'paired_states': len(pairs), 'production_states': len(an),
            'maximum_white_moves': max(an[i][1] for i in ar.values()),
            'mean_per_start_longest_white_moves': sum(an[i][1] for i in ar.values()) / len(ar),
            'b0_states': len(b0), 'all_choices_replies_successors_and_values_match': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    dependencies = (*mt.SOURCE_FILES, 'tools/checks/krk_half_b0_adoption_check.py',
                    'tools/checks/explicit_continuations_check.py', 'docs/methods/krk-half-board-method.md')
    hashes = {}
    for name in dependencies:
        data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n')
        hashes[name] = hashlib.sha256(data).hexdigest()
    identity = mt.source_digest()
    binary = args.binary_dir.resolve() / 'krk_daniel'
    assert subprocess.check_output([str(binary), 'build-id'], text=True).strip() == identity
    retained = json.loads((ROOT / 'decisions/evidence/krk-half-phase-one-options-2026-10-28/results.json').read_text())['variants']['b0-edge']
    work = ROOT / 'target/krk-half-b0-adopted'
    work.mkdir(exist_ok=True)
    results = {}
    for method in ('half', 'half-optimized'):
        graph = work / (method + '.tsv')
        with graph.open('wb') as stream:
            subprocess.run([str(binary), '--' + method, 'graph'], stdout=stream, check=True)
        reference = ROOT / 'target/krk-half-phase-one-options/b0-edge' / (method + '.tsv')
        assert hashlib.sha256(reference.read_bytes()).hexdigest() == retained['methods'][method]['graph_sha256']
        row = compare(graph, reference)
        assert row['source'] == identity and row['reference_source'] == retained['runtime_source_identity']
        raw = graph.read_text()
        _, fens, labels, edges = ec.read_graph(raw)
        table = dict(ec.KRK_HALF)
        if method == 'half-optimized':
            rank = ec.FR | {'FR0'}
            file = ec.FF | {'FF0'}
            table.update({r: rank for r in rank})
            table.update({r: file for r in file})
            table.update(B1=rank | file, FR0=file, FF0=rank)
        gaps = ec.gaps(table, fens, labels, edges)[0]
        assert not gaps
        text = (ROOT / 'docs/methods/krk-half-board-method.md').read_text()
        assert not ec.text_problems(text, ec.TEXT['KRK half-board'])
        row['written_continuations_match'] = True
        row['graph_sha256'] = hashlib.sha256(graph.read_bytes()).hexdigest()
        results[method] = row
        print(method, ': exact play pairing and continuations pass', flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps({'commit': commit, 'runtime_source_identity': identity,
        'dependency_sha256_lf': hashes, 'methods': results, 'passed': True}, indent=2) + '\n').encode())


if __name__ == '__main__':
    main()
