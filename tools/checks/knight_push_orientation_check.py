"""Check Knight Push's direction-specific first rules and board history.

Use committed sources, an already built matching executable and the current
document-model/length receipts. Also reconstruct the retained isolated trial.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import method_tools as mt
import live_checks
from explicit_continuations_check import pieces

SELF = 'tools/checks/knight_push_orientation_check.py'
DEPENDENCIES = (*mt.SOURCE_FILES, SELF, 'tools/method_tools.py', 'tools/live_checks.py',
                'tools/checks/acyclic_board_history.py', 'tools/checks/exit_state_check.py',
                'tools/checks/explicit_continuations_check.py',
                'tools/checks/kqk_knight_push_document_model.py',
                'docs/methods/kqk-knight-push-method.md',
                'decisions/evidence/knight-push-specific-orientation-2026-10-28.patch')
TRIAL_REF = '5bc770c33106bd3741acff105456804bcb97b1bc'
TRIAL_ID = '25dd8e8b2a061248'
PATCH = 'decisions/evidence/knight-push-specific-orientation-2026-10-28.patch'


def snapshot(commit):
    result = {}
    for name in DEPENDENCIES:
        data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n'), name
        result[name] = hashlib.sha256(data).hexdigest()
    return result


def trial_identity():
    base = subprocess.check_output(['git', 'rev-parse', TRIAL_REF], cwd=ROOT, text=True).strip()
    with tempfile.TemporaryDirectory(prefix='knight-push-orientation-') as folder:
        temporary = Path(folder)
        for name in mt.SOURCE_FILES:
            path = temporary / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(subprocess.check_output(['git', 'show', base + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n'))
        subprocess.run(['git', 'apply', str(ROOT / PATCH)], cwd=temporary, check=True)
        value = 0xcbf29ce484222325
        for name in mt.SOURCE_FILES:
            for byte in (temporary / name).read_bytes().replace(b'\r\n', b'\n'):
                value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
        assert f'{value:016x}' == TRIAL_ID
    return dict(base_commit=base, runtime_source_identity=TRIAL_ID,
                patch_sha256_lf=hashlib.sha256((ROOT / PATCH).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                reconstruction_verified=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, required=True)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--lengths', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = snapshot(commit)
    identity = mt.source_digest()
    binary = args.binary_dir.resolve() / 'kqk_daniel'
    assert subprocess.check_output([str(binary), 'build-id'], text=True).strip() == identity
    model = json.loads(args.model.read_text())
    lengths = json.loads(args.lengths.read_text())
    assert model['passed'] and model['source'] == lengths['runtime_source_identity'] == identity
    assert model['checker_sha256_lf'] == hashes['tools/checks/kqk_knight_push_document_model.py']
    assert model['document_sha256_lf'] == hashes['docs/methods/kqk-knight-push-method.md']
    work = ROOT / 'target/knight-push-direction-check'
    work.mkdir(parents=True, exist_ok=True)
    graph = work / 'kqk-knight-push.tsv'
    with graph.open('wb') as stream:
        subprocess.run([str(binary), '--knight-push', 'graph'], stdout=stream, check=True)
    assert hashlib.sha256(graph.read_bytes()).hexdigest() == model['graph_sha256']
    counts = defaultdict(Counter)
    selected = defaultdict(set)
    checked = Counter()
    def finish():
        for label, moves in selected.items():
            counts[label][len(moves)] += 1
    with graph.open() as stream:
        for line in stream:
            parts = line.rstrip('\n').split('\t')
            if parts[0] == 'node':
                finish()
                selected = defaultdict(set)
                position = pieces(parts[5])
            elif parts[0] == 'edge':
                label, move = parts[6].split()[0], parts[3]
                if move not in selected[label] and label in ('FR1', 'FF1'):
                    q = (ord(move[2]) - ord('a'), int(move[3]) - 1)
                    b = position[2]
                    axis = 1 if label == 'FR1' else 0
                    corner = 0 if b // 8 < q[1] else 7
                    if axis == 0:
                        corner = 0 if b % 8 < q[0] else 7
                    assert abs(q[axis] - corner) + 1 == 2
                    checked[label] += 1
                selected[label].add(move)
    finish()
    markdown = (ROOT / 'docs/methods/kqk-knight-push-method.md').read_text()
    marked = set(re.findall(r'^- \*\*([A-Z]+\d+)\b[^\n]*\*\* \*', markdown.split('## Explanations', 1)[0], re.M))
    assert marked == {label for label, dist in counts.items() if set(dist) == {1}}
    live_checks.GRAPHS = work
    passed, history = live_checks.board_history('kqk-knight-push')
    assert passed
    trial = trial_identity()
    assert snapshot(commit) == hashes
    result = dict(source_commit=commit, runtime_source_identity=identity, source_sha256_lf=hashes,
                  graph_sha256=model['graph_sha256'], direction_specific_choices_checked=dict(checked),
                  unique_rule_markers=sorted(marked), board_history=history, trial=trial,
                  platform='Ubuntu through WSL; separate target/wsl-tests build', passed=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k != 'source_sha256_lf'}, indent=2))


if __name__ == '__main__':
    main()
