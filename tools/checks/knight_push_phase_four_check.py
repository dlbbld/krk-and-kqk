"""Audit Knight Push phase-four reachability and move-cardinality markers.

Pure graph analysis complementing the chess replay and document-model pairing.
Use audit(graph, document) as a library, or run this module with explicit paths.
"""
from pathlib import Path
from collections import defaultdict, Counter
import argparse
import hashlib
import json
import re
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest
from knight_push_review_check import placement, rectangle, span

def audit(graph, document):
    """Count complete paths through phase four and check all (*) assertions."""
    graph, document = (Path(graph), Path(document))
    with graph.open(encoding='utf-8') as stream:
        assert stream.readline().strip() == 'source\t' + source_digest()
        assert stream.readline().strip() == 'method\tKQK knight push method'
    nodes = []
    children = []
    terminal = []
    phase4 = set()
    phases = []
    roots = []
    counts = defaultdict(Counter)
    current = -1
    groups = {}
    phase3states = set()
    inversions = set()

    def finish():
        if current < 0:
            return
        for label, moves in groups.items():
            counts[label][len(moves)] += 1
        labels = set(groups)
        phases[current] = 4 if any((s.startswith('4.') for s in labels)) else 0
        if phases[current] == 4:
            phase4.add(current)
        if any((s.startswith('3.') for s in labels)):
            phase3states.add(current)
            rect = rectangle(*nodes[current][2])
            assert rect is not None and span(rect, True) > 2 and (span(rect, False) > 2)
        if any((s in ('3.R3', '3.F3') for s in labels)):
            inversions.add(current)
    with graph.open(encoding='utf-8') as f:
        for line in f:
            row = line.rstrip('\n').split('\t')
            if row[0] == 'node':
                finish()
                current = int(row[1])
                assert current == len(nodes)
                nodes.append((int(row[4]), row[2] == '1', placement(row[5])))
                children.append(set())
                terminal.append(False)
                phases.append(0)
                groups = {}
                if row[2] == '1':
                    roots.append(current)
            elif row[0] == 'edge':
                groups.setdefault(row[6].split()[0], set()).add(row[3])
                if row[5] == '-':
                    terminal[current] = True
                else:
                    children[current].add(int(row[5]))
    finish()
    marked = set(re.findall('(?m)^- \\*\\*([^ ]+) .*?\\*\\* \\*', document.read_text(encoding='utf-8')))
    unique = {label for label, cardinality in counts.items() if set(cardinality) == {1}}
    assert marked == unique, (marked, unique)
    any4 = [False] * len(nodes)
    all4 = [False] * len(nodes)
    for i in sorted(range(len(nodes)), key=lambda i: nodes[i][0]):
        any4[i] = i in phase4 or any((any4[c] for c in children[i]))
        all4[i] = i in phase4 or (bool(children[i]) and (not terminal[i]) and all((all4[c] for c in children[i])))
    result = dict(runtime_source_identity=source_digest(), nodes=len(nodes), phase_four_states=len(phase4), phase_four_first_move_roots=sum((phases[i] == 4 for i in roots)), roots_with_some_phase_four_path=sum((any4[i] for i in roots)), roots_with_phase_four_on_every_path=sum((all4[i] for i in roots)), phase_three_states=len(phase3states), phase_three_one_line_violations=0, inversion_states=len(inversions), inversion_one_line_violations=0, unique_move_rules=sorted(unique), rules={label: dict(cardinality) for label, cardinality in sorted(counts.items())})
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--graph', type=Path, required=True)
    parser.add_argument('--document', type=Path, default=ROOT / 'docs/methods/kqk-knight-push-method.md')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), 'Refusing to overwrite a receipt'
    result = audit(args.graph, args.document)
    result.update(source_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(), checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(), graph_sha256=hashlib.sha256(args.graph.read_bytes()).hexdigest())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'rules'}, indent=2))
if __name__ == '__main__':
    main()
