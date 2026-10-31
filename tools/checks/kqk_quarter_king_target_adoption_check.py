"""Verify the adopted king-target controller against its measured experiment.

The complete reference graph was independently replayed before adoption. Only
four public rule titles/numbers change here; all board, memory, choice, reply
and value records must otherwise be byte-identical. The committed adopted
runtime source is checked before writing permanent evidence.
"""
import argparse
from collections import Counter
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from method_tools import SOURCE_FILES, source_digest
from rule_labels import MAPS, relabel_runtime_file

BASE = 'ddcd7f85b92efd5b7b0421c85d3352c9c9f3f10b'
EVIDENCE = ROOT/'decisions/evidence/kqk-quarter-king-target-2026-10-31'
TITLES = {
    b'3.K Step onto a queen shrink target (experiment)': b'3.3 Shrink with king and queen',
    b'3.Q Restore the quarter cage (experiment)': b'3.3(2) Restore the quarter cage',
    b'3.3 Approach a queen shrink target': b'3.4 Approach a queen shrink target',
    b'3.4 Keep supporting a queen shrink target': b'3.5 Keep supporting a queen shrink target',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def normalize(data):
    return data.replace(b'\r\n', b'\n')


def compare_graphs(reference, current):
    roots, uses, nodes, edges = [], Counter(), 0, 0
    digest = hashlib.sha256()
    with reference.open('rb') as old, current.open('rb') as new:
        before_header, after_header = old.readline().strip(), new.readline().strip()
        for number, pair in enumerate(zip_longest(old, new), 2):
            before, after = pair
            assert before is not None and after is not None, ('graph size differs', number)
            if before.startswith(b'edge\t'):
                fields = before.rstrip(b'\n').split(b'\t')
                fields[6] = TITLES.get(fields[6], fields[6])
                before = b'\t'.join(fields)+b'\n'
            assert before == after, ('graph changed beyond four public titles', number)
            digest.update(after)
            fields = after.rstrip(b'\n').split(b'\t')
            if fields[0] == b'node':
                nodes += 1
                assert fields[3] == b'0' and fields[4] != b'-', fields
                if fields[2] == b'1': roots.append(int(fields[4]))
            elif fields[0] == b'edge':
                edges += 1
                uses[fields[6].split()[0].decode()] += 1
    assert len(roots) == 144508
    return dict(reference_header=before_header.decode(), adopted_header=after_header.decode(),
                graph_payload_after_title_translation_sha256=digest.hexdigest(),
                all_records_equal_after_four_title_translations=True,
                starts=len(roots), mating_starts=len(roots), states=nodes, reply_edges=edges,
                maximum_white_moves=max(roots), mean_per_start_longest=sum(roots)/len(roots),
                reply_edges_by_rule=dict(uses))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT/'target/wsl-tests/release')
    parser.add_argument('--reference-graph', type=Path,
        default=ROOT/'target/kqk-quarter-king-target-2026-10-31/orthogonal-edge-opposition/graph.tsv')
    parser.add_argument('--graph', type=Path, default=ROOT/'target/king-target-adoption/graph.tsv')
    parser.add_argument('--reuse', action='store_true')
    parser.add_argument('--source-commit', help='Required for a permanent result; use the real adopted source commit')
    parser.add_argument('--output', type=Path, default=ROOT/'target/king-target-adoption/equivalence.json')
    args = parser.parse_args()
    identity = source_digest()
    binary = args.binary_dir.resolve()/'kqk_daniel'
    assert subprocess.check_output([binary, 'build-id'], text=True).strip() == identity
    permanent = args.output.resolve().is_relative_to((ROOT/'decisions').resolve())
    assert not permanent or args.source_commit, 'Commit the measured source before recording permanent evidence'
    if args.source_commit:
        commit = git('rev-parse', args.source_commit).decode().strip()
        for name in SOURCE_FILES:
            assert normalize((ROOT/name).read_bytes()) == normalize(git('show', commit+':'+name)), name
    else:
        commit = None
    unchanged = []
    for name in SOURCE_FILES:
        if name != 'src/kqk/quarter.rs':
            assert normalize((ROOT/name).read_bytes()) == normalize(git('show', BASE+':'+name)), name
            unchanged.append(name)
    old = normalize(git('show', BASE+':src/kqk/quarter.rs')).decode()
    current = (ROOT/'src/kqk/quarter.rs').read_text(encoding='utf-8')
    assert old.split('/// Finishing row', 1)[1] == current.split('/// Finishing row', 1)[1]
    receipt_data = (EVIDENCE/'orthogonal-edge-opposition-results.json').read_bytes()
    receipt = json.loads(receipt_data)
    reference_data = args.reference_graph.read_bytes()
    assert sha(reference_data) == receipt['graph_sha256_lf']
    assert reference_data.split(b'\n', 1)[0] == ('source\t'+receipt['runtime_source']).encode()
    if not args.reuse:
        args.graph.parent.mkdir(parents=True, exist_ok=True)
        with args.graph.open('w', encoding='utf-8') as stream:
            subprocess.run([binary, '--quarter', 'graph'], stdout=stream, check=True)
    data = args.graph.read_bytes()
    assert data.split(b'\n', 1)[0] == ('source\t'+identity).encode()
    comparison = compare_graphs(args.reference_graph, args.graph)
    assert comparison['maximum_white_moves'] == 30
    labels = subprocess.check_output([binary, '--quarter', 'labels'], text=True)
    actual = [line.split()[0] for line in labels.splitlines()]
    mapping = MAPS['kqk-quarter']
    assert len(actual) == len(mapping) and set(actual) == set(mapping.values())
    text = (ROOT/'docs/methods/kqk-quarter-board-method.md').read_text(encoding='utf-8')
    play = text.split('## Explanation', 1)[0]
    bullets = re.findall(r'^- \*\*([\w.()]+) ', play, re.M)
    assert set(bullets) == set(mapping.values())-{'3.3(2)'}
    result = dict(adopted=True, provisional=commit is None, source_commit=commit,
                  runtime_source=identity, reference_runtime_source=receipt['runtime_source'],
                  reference_receipt_sha256=sha(receipt_data),
                  checker_sha256_lf=sha(normalize(Path(__file__).read_bytes())),
                  binary_sha256=sha(binary.read_bytes()), graph_sha256_lf=sha(data),
                  verification='complete graph equality after public titles; experimental independent replay not repeated',
                  comparison=comparison, other_runtime_files_unchanged=unchanged,
                  quarter_finishing_source_unchanged=True, labels_match_instructions=True,
                  reference_history=receipt['summary']['history'], execution='Ubuntu/WSL')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
