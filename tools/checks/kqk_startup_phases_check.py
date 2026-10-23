"""Compare the split KQK startup phases with an exact pre-change graph.

Normalize quarter-board's renamed startup labels and finishing continuation:
ZBMate (formerly PMate/ZMate), M and Proceed(5) address the same reached finish. Require
every node sharing a normalized state to have identical moves, replies,
successors and longest-line value. Compare the resulting complete graphs.
No move, priority, corner memory or phase-start state is normalized away.
This is regression evidence, not an independent instruction-only review.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, artifact_identity, command
from method_graph_fingerprint import fingerprint, METHOD_KEYS
from explicit_continuations_check import rule_bullets
from kqk_half_external_corner_finish_check import final, wording as half_wording

DOCUMENTS = ('kqk-half-board-method.md', 'kqk-quarter-board-method.md',
             'kqk-knight-approach-method.md', 'krk-half-board-method.md',
             'krk-quarter-board-method.md')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wording():
    guidance = []
    for name in DOCUMENTS:
        text = (ROOT / 'docs/methods' / name).read_text(encoding='utf-8')
        guidance.append(re.split(r'^#{3,4} Phase zero',
                        text.split('### How to perform the instructions\n')[1],
                        maxsplit=1, flags=re.M)[0])
    assert all(g == guidance[0] for g in guidance)
    assert guidance[0].startswith('\nStart with the first phase.')
    for name in DOCUMENTS[:2]:
        text = (ROOT / 'docs/methods' / name).read_text(encoding='utf-8')
        a = text.split('### Phase zero A: corner opposition\n')[1]
        a, b = a.split('### Phase zero B: corner finish\n', 1)
        b = b.split('### Phase one:')[0]
        assert '**Enter if:** Black\'s king is in a corner and the kings are in opposition.' in a
        assert ' '.join(b.split()).startswith(
            "**Enter if:** Black's king is in a corner and our queen is at knight distance from Black.")
        assert '**Result:** mate.' in a and '**Result:** mate.' in b
        assert 'proceed to phase' not in a + b
        assert 'Corner finish procedure' not in text
        if name.startswith('kqk-half'):
            assert set(rule_bullets(a)) == {'ZA1'}
            assert set(rule_bullets(b)) == {'ZB1', 'ZB2', 'ZB3', 'ZB4', 'ZB5', 'ZB6'}
        else:
            assert set(rule_bullets(a)) == {'ZA1'}
            assert set(rule_bullets(b)) == {'ZB1', 'ZB2', 'ZB3', 'ZB4', 'ZB5'}
            bullets = rule_bullets(text)
            assert bullets['ZB4'].replace('with ZB4.', 'with M1.') == bullets['M1']
            assert bullets['ZB5'] == bullets['M2']
    return dict(shared_reading_guidance_identical=True,
                both_startup_parts_end_in_mate=True, half=half_wording(),
                quarter_startup_and_ordinary_mating_bodies_identical=True)


def state_key(fields):
    memory = fields[6].replace('next: P3 {', 'next: Z4 {').replace('next: ZB3 {', 'next: Z4 {')
    memory = re.sub(r'next: (?:Proceed\(5\)|M|ZMate|PMate|ZBMate)(?= \})',
                    'next: Finish', memory)
    return fields[5], memory


def graph(path):
    nodes, roots = [], {}
    with path.open(encoding='utf-8') as stream:
        source = stream.readline().strip().split('\t')[1]
        assert stream.readline().strip() == 'method\tKQK quarter-board development draft'
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] != 'node':
                continue
            assert int(f[1]) == len(nodes) and f[3] == '0' and f[4] != '-'
            key = state_key(f)
            nodes.append((key, int(f[4]), f[6]))
            if f[2] == '1':
                assert f[5] not in roots
                roots[f[5]] = (key, int(f[4]))
    signatures, startup_children, terminal = {}, {}, Counter()
    pending, index, edge_count = [], None, 0
    startup_roots = set()
    payload = hashlib.sha256()
    labels = {'ZA1': 'Z1', 'ZB1': 'Z2', 'ZB2': 'Z3', 'ZB3': 'Z4',
              'ZB4': 'M1', 'ZB5': 'M2', 'P1': 'Z2', 'P2': 'Z3', 'P3': 'Z4',
              'P4': 'M1', 'P5': 'M2', 'Z5': 'M1', 'Z6': 'M2'}

    def finish():
        if index is None:
            return
        assert pending
        key, value, _ = nodes[index]
        signature = digest(json.dumps((value, sorted(pending)), separators=(',', ':')).encode())
        assert signatures.setdefault(key, signature) == signature, ('unequal merged states', key)

    with path.open(encoding='utf-8') as stream:
        next(stream); next(stream)
        for line in stream:
            payload.update(line.replace('\r\n', '\n').encode())
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                finish()
                index, pending = int(f[1]), []
                if f[2] == '1':
                    board = chess.Board(f[5])
                    black, king = board.king(chess.BLACK), board.king(chess.WHITE)
                    queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
                    corner = black in (chess.A1, chess.H1, chess.A8, chess.H8)
                    opposition = (king % 8 == black % 8 or king // 8 == black // 8) and chess.square_distance(king, black) == 2
                    knight = sorted((abs(queen % 8-black % 8), abs(queen // 8-black // 8))) == [1, 2]
                    if corner and (opposition or knight):
                        startup_roots.add(index)
                continue
            assert f[0] == 'edge' and int(f[1]) == index
            edge_count += 1
            label = f[6].split()[0]
            child = None if f[5] == '-' else int(f[5])
            target = ('-', '-') if child is None else nodes[child][0]
            pending.append((f[3], f[4], labels.get(label, label), target))
            startup_children.setdefault(index, set()).add((child, label))
            if child is None:
                terminal[label] += 1
            # The old phase-five entry must hold after every corner-preparation reply.
            if label in ('Z2', 'Z4', 'P1', 'P3', 'ZB1', 'ZB3'):
                assert child is not None
                after = chess.Board(nodes[child][0][0])
                assert any(final(after, corner) for corner in (chess.A1, chess.H1, chess.A8, chess.H8))
        finish()
    assert len(roots) == 144508 and len(startup_roots) == 832
    seen, stack = set(), list(startup_roots)
    startup_terminal = Counter()
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        for child, label in startup_children[current]:
            assert label in ('Z1', 'Z2', 'Z3', 'Z4', 'Z5', 'Z6',
                             'P1', 'P2', 'P3', 'P4', 'P5', 'M1', 'M2',
                             'ZA1', 'ZB1', 'ZB2', 'ZB3', 'ZB4', 'ZB5')
            if child is None:
                startup_terminal[label] += 1
            else:
                stack.append(child)
    return dict(source=source, nodes=len(nodes), edges=edge_count,
                roots=roots, signatures=signatures,
                raw_graph_sha256=digest(path.read_bytes()),
                graph_payload_sha256=payload.hexdigest(),
                startup_states=len(seen), startup_terminal_rules=dict(startup_terminal),
                maximum=max(value for _, value in roots.values()),
                sum_root_lengths=sum(value for _, value in roots.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline-graph', required=True, type=Path)
    parser.add_argument('--baseline-commit', required=True)
    parser.add_argument('--baseline-fingerprints', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    dependencies = (*SOURCE_FILES, *(f'docs/methods/{n}' for n in DOCUMENTS),
                    'tools/checks/kqk_startup_phases_check.py', 'tools/method_tools.py',
                    'tools/checks/method_graph_fingerprint.py',
                    'tools/checks/kqk_half_external_corner_finish_check.py',
                    'tools/checks/explicit_continuations_check.py')
    hashes = {}
    for name in dependencies:
        data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{name}']).replace(b'\r\n', b'\n'), name
        hashes[name] = digest(data)
    baseline = json.loads(args.baseline_fingerprints.read_text(encoding='utf-8'))
    assert baseline['commit'] == args.baseline_commit
    value = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in subprocess.check_output(['git', 'show', f'{args.baseline_commit}:{name}']).replace(b'\r\n', b'\n'):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    before = graph(args.baseline_graph)
    assert before['source'] == f'{value:016x}' == baseline['methods']['queen-quarter']['source']
    assert before['graph_payload_sha256'] == baseline['methods']['queen-quarter']['graph_payload_sha256']
    print('Baseline complete graph read.', flush=True)
    source, binary = artifact_identity('queen-quarter')
    with tempfile.TemporaryDirectory(dir=ROOT / 'target') as folder:
        path = Path(folder) / 'quarter.tsv'
        with path.open('wb') as stream:
            subprocess.run(command('queen-quarter', 'graph'), stdout=stream, check=True)
        after = graph(path)
    assert after['source'] == source
    assert before['roots'] == after['roots'], 'root state or per-start bound changed'
    assert before['signatures'] == after['signatures'], 'normalized moves/replies/successors changed'
    assert set(after['startup_terminal_rules']) == {'ZA1', 'ZB5'}
    print('Quarter-board complete graphs agree after explicit finish normalization.', flush=True)
    unchanged = {}
    for method in METHOD_KEYS:
        if method == 'queen-quarter':
            continue
        label_renames = ({
            'ZA1 Corner opposition mate': 'Z1 Corner opposition mate',
            'ZB1 Create the final cage': 'P1 Create the final cage',
            'ZB2 Prepare the queen': 'P2 Prepare the queen',
            'ZB3 Create the final cage': 'P3 Create the final cage',
            'ZB4 Prepare with the king': 'P4 Prepare with the king',
            'ZB5 Reach the support mating square': 'M1 Reach the support mating square',
            'ZB6 Mate': 'M2 Mate',
        } if method == 'queen-half' else {})
        receipt = fingerprint(method, label_renames)
        for field in ('graph_payload_sha256', 'nodes', 'edges', 'roots'):
            assert receipt[field] == baseline['methods'][method][field], (method, field)
        unchanged[method] = receipt
        print(method + ': complete graph unchanged.', flush=True)
    for row in (before, after):
        row.pop('roots'); row.pop('signatures')
    result = dict(commit=commit, baseline_commit=args.baseline_commit,
                  baseline_fingerprints_sha256=digest(args.baseline_fingerprints.read_bytes()),
                  dependency_sha256_lf=hashes, source=source, binary_sha256=binary,
                  wording=wording(), quarter_before=before, quarter_after=after,
                  all_quarter_moves_replies_successors_and_root_bounds_identical=True,
                  unchanged_graphs=unchanged)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2, sort_keys=True) + '\n').encode())
    print('PASS -> ' + str(args.output), flush=True)


if __name__ == '__main__':
    main()
