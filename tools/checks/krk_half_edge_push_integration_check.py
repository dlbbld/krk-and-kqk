"""Reuse the retained KRK edge-push evidence without a new graph measurement.

Compare the entire integrated controller with the measured source, allowing
only declared display changes and preservation of the old axis-switch policy.
Check the current written continuations against the exact retained core graph.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess

import krk_half_edge_push_experiment as original
import krk_half_edge_push_interior_experiment as interior
import explicit_continuations_check as ec

ROOT = original.ROOT
SELF = 'tools/checks/krk_half_edge_push_integration_check.py'
LABELS = {
    '2.R4 Check': '2.R4 Check in king opposition',
    '2.F4 Check': '2.F4 Check in king opposition',
    '2.R5 King approach': '2.R6 King approach',
    '2.F5 King approach': '2.F6 King approach',
    '2.R6 Wait': '2.R7 Wait', '2.F6 Wait': '2.F7 Wait',
    'EX.RCheck Experimental edge push': '2.R5(1) Check with mate trap',
    'EX.FCheck Experimental edge push': '2.F5(1) Check with mate trap',
    'EX.RWait Experimental refusal wait': '2.R5(2) Refusal wait',
    'EX.FWait Experimental refusal wait': '2.F5(2) Refusal wait',
    'EX.RMate Experimental refusal mate': '2.R5(3) Refusal mate',
    'EX.FMate Experimental refusal mate': '2.F5(3) Refusal mate',
}


def tokens(text):
    # Preserve string literals; ignore comments and formatting only. Compilation
    # is checked separately, so whitespace cannot conceal invalid Rust syntax.
    return [m[0] for m in re.finditer(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/|\S', text, re.S)
            if not m[0].startswith(('//', '/*'))]


def expected_source():
    text = interior.source().decode()
    # Replace complete quoted labels, avoiding cascading numbering changes.
    for before, after in LABELS.items():
        text = original.once(text, '"' + before + '"', '"' + after + '"')
    text = original.once(text,
        '    chosen.extend(follow_cage(king, rook, black, axis, orientation, &legal));',
        '''    chosen.extend(if policy == SwitchPolicy::Never {
        follow_cage(king, rook, black, axis, orientation, &legal)
    } else {
        follow_cage_base(king, rook, black, axis, orientation, &legal)
    });''')
    text = text.replace('let mut ordinary =', 'let ordinary =')
    text = text.replace('experimental push retains its direction', 'edge push retains its direction')
    return text.replace('geometric push must supply its exact move', 'edge-push condition must supply its exact move')


def legacy_label(label):
    token = label.split()[0]
    if token.startswith('EX.'):
        axis = token[3]
        step = 1 if 'Check' in token else 2 if 'Wait' in token else 3
        return 'F' + axis + '7.' + str(step)
    if token.startswith('1.'):
        return 'B' + token[2:]
    assert token.startswith('2.'), token
    return 'F' + token[2:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    dependencies = (*original.mt.SOURCE_FILES, SELF, original.SELF, interior.SELF,
                    'tools/rule_labels.py', 'tools/checks/explicit_continuations_check.py',
                    'docs/methods/krk-half-board-method.md')
    hashes = {}
    for name in dependencies:
        data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n'), name
        hashes[name] = hashlib.sha256(data).hexdigest()
    measured = interior.source()
    assert original.identity(measured) == '8a6b430200e3cfdc'
    formatted = subprocess.run(['rustfmt', '--edition', '2024', '--emit', 'stdout'],
                               input=expected_source(), text=True, capture_output=True, check=True).stdout
    assert tokens((ROOT / 'src/krk/half.rs').read_text()) == tokens(formatted)
    for name in original.mt.SOURCE_FILES:
        if name not in ('src/krk/half.rs', 'src/bin/support/cli.rs'):
            assert (ROOT / name).read_bytes().replace(b'\r\n', b'\n') == original.blob(name), name
    # CLI changes are restricted to its rule-list display function.
    def without_labels(text):
        start = text.index('fn labels(')
        end = re.search(r'\nfn ', text[start + 1:]).start() + start + 1
        return text[:start] + text[end:]
    assert tokens(without_labels((ROOT / 'src/bin/support/cli.rs').read_text())) == tokens(without_labels(original.blob('src/bin/support/cli.rs').decode()))
    source = original.mt.source_digest()
    assert subprocess.check_output([str(args.binary.resolve()), 'build-id'], text=True).strip() == source
    core_labels = subprocess.check_output([str(args.binary.resolve()), '--half', 'labels'], text=True).splitlines()
    assert '2.R4 Check in king opposition' in core_labels
    assert '2.R5(1) Check with mate trap' in core_labels
    assert '2.F5(3) Refusal mate' in core_labels
    old_labels = subprocess.check_output([str(args.binary.resolve()), '--half-optimized', 'labels'], text=True)
    assert 'Mate trap' not in old_labels and 'Refusal' not in old_labels

    document = (ROOT / 'docs/methods/krk-half-board-method.md').read_text()
    assert not ec.text_problems(document, ec.TEXT['KRK half-board'])
    assert not ec.body_symmetry_problems('KRK half-board', document)[0]
    graph = interior.WORK / 'half.tsv'
    receipt_path = ROOT / 'decisions/evidence/krk-half-edge-push-2026-11-01/interior/results.json'
    receipt = json.loads(receipt_path.read_text())
    graph_hash = hashlib.sha256(graph.read_bytes()).hexdigest()
    assert graph_hash == receipt['methods']['half']['graph_sha256_raw']
    fens, labels, edges = {}, defaultdict(set), []
    with graph.open() as stream:
        assert stream.readline().strip() == 'source\t8a6b430200e3cfdc'
        for line in stream:
            row = line.rstrip('\n').split('\t')
            if row[0] == 'node':
                fens[row[1]] = row[5]
            elif row[0] == 'edge':
                label = legacy_label(row[6])
                labels[row[1]].add(label)
                edges.append((row[1], row[3], row[4], row[5], label))
    gaps = ec.gaps(ec.KRK_HALF, fens, labels, edges)
    assert not gaps[0], gaps[0]
    assert not ec.ending_problems(ec.TEXT['KRK half-board'], labels, edges)
    assert not ec.table_problems('KRK half-board', ec.KRK_HALF, ec.TEXT['KRK half-board'], labels)
    inverted = ec.gaps(ec.KRK_HALF, fens, labels, edges, invert=True)
    conditional_edges = gaps[2]['FR7.1'] + gaps[2]['FF7.1']
    assert inverted[4] == conditional_edges == 3040
    result = dict(commit=commit, runtime_source_identity=source, dependency_sha256_lf=hashes,
                  measured_reference_identity='8a6b430200e3cfdc', reference_graph_sha256_raw=graph_hash,
                  entire_controller_source_equivalence=True, other_methods_source_unchanged=True,
                  existing_axis_switch_policy_preserved=True, cli_labels_checked=True,
                  current_written_continuations_checked=True,
                  reused_graph_states=len(fens), reused_reply_edges=len(edges),
                  inverted_branch_negative_control_edges=conditional_edges,
                  retained_experiment_core_maximum=37,
                  validation='Focused source-equivalence, current-text continuation and label checks under Linux/WSL. Retained graph reused; no new graph search, full replay or fresh whole-method measurement.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS: measured core source reused; existing switch policy preserved; current text, terminal steps and 3040 branch controls checked. No graph remeasurement.', flush=True)


if __name__ == '__main__':
    main()
