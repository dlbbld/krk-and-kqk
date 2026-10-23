"""Pair every production state/transition with the retained document-only model.

Each side keeps its own continuation memory. Only phase-zero root labels are
normalized: the controller calls its active task Quick, the model Q1/Q2/Q3.
Every later label, every White choice and every Black reply must agree exactly.
No code is loaded from the disposable review exchange.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, artifact_identity, command
import krk_quarter_instruction_model as model
from krk_instruction_chess import apply, black_in_check, black_moves, fen, name, uci
from acyclic_board_history import controls, repetition_groups


def history_check(nodes, edges):
    children = [set() for _ in nodes]
    white, black = defaultdict(dict), defaultdict(dict)
    for parent, choices in edges.items():
        king, rook, bk = nodes[parent][2]
        for movement, replies in choices.items():
            targets = {t for _, t, _ in replies if t is not None}
            children[parent].update(targets)
            to = (ord(movement[2]) - ord('a'), int(movement[3]) - 1)
            origin = (ord(movement[0]) - ord('a'), int(movement[1]) - 1)
            assert origin in (king, rook)
            after = (to, rook, bk) if origin == king else (king, to, bk)
            black[after].setdefault(parent, set()).update(targets)
        white[nodes[parent][2]][parent] = children[parent]
    order = sorted(nodes, key=lambda i: -nodes[i][1])
    assert all(nodes[p][1] > nodes[c][1] for p, cs in enumerate(children) for c in cs)
    result = dict(controls=controls(),
                  white=repetition_groups(children, white, order),
                  black=repetition_groups(children, black, order))
    assert all(result[turn]['groups_with_a_third_visit_on_one_path'] == 0
               for turn in ('white', 'black')), result
    return result


def position(text):
    pieces = {}
    for rank, row in zip(range(7, -1, -1), text.split()[0].split('/')):
        file = 0
        for symbol in row:
            if symbol.isdigit():
                file += int(symbol)
            else:
                pieces[symbol] = (file, rank)
                file += 1
    return pieces['K'], pieces['R'], pieces['k']


def compare():
    source, binary = artifact_identity('quarter')
    nodes, edges = {}, defaultdict(lambda: defaultdict(list))
    payload = hashlib.sha256()
    with subprocess.Popen(command('quarter', 'graph'), stdout=subprocess.PIPE) as process:
        assert process.stdout.readline().decode().strip() == 'source\t' + source
        assert process.stdout.readline().decode().strip() == 'method\tKRK quarter-board'
        for raw in process.stdout:
            raw = raw.replace(b'\r\n', b'\n')
            payload.update(raw)
            f = raw.decode().rstrip('\n').split('\t')
            if f[0] == 'node':
                assert f[3] == '0' and f[4] != '-'
                nodes[int(f[1])] = (f[2] == '1', int(f[4]), position(f[5]))
            else:
                assert f[0] == 'edge'
                edges[int(f[1])][f[3]].append((f[4], None if f[5] == '-' else int(f[5]), f[6].split()[0]))
        assert process.wait() == 0
    roots = {i for i, n in nodes.items() if n[0]}
    assert {nodes[i][2] for i in roots} == set(model.legal_starts())
    stack = [(i, ('start',)) for i in roots]
    seen, matched, normalized = set(), set(), set()
    transitions = 0
    model.GAPS.clear()
    while stack:
        key = stack.pop()
        if key in seen:
            continue
        seen.add(key)
        parent, memory = key
        matched.add(parent)
        pos = nodes[parent][2]
        choices = model.candidates(pos, memory)
        expected = {uci(m): (m, rule, nxt) for m, rule, nxt in choices}
        assert len(expected) == len(choices) and expected, (fen(pos), memory, choices)
        assert expected.keys() == edges[parent].keys(), (fen(pos), memory, expected, edges[parent])
        for white, (move, rule, nxt) in expected.items():
            actual = edges[parent][white]
            labels = {label for _, _, label in actual}
            if memory == ('start',) and model.zero_entry(pos):
                assert parent in roots and rule in {'Q1', 'Q2', 'Q3'}
                assert labels == {'Quick'}, (fen(pos), rule, labels)
                normalized.add(parent)
            else:
                assert labels == {rule}, (fen(pos), memory, rule, labels)
            after = apply(pos, move)
            replies = black_moves(*after)
            transitions += len(actual)
            if not replies:
                assert black_in_check(*after), (fen(pos), white, 'stalemate')
                assert [(b, target) for b, target, _ in actual] == [('-', None)]
                assert rule in {'Q1', 'Q2', 'Q3', 'Quick', 'C1', 'B1', 'MR1', 'MF1'}
                continue
            assert nxt != ('done',), (fen(pos), memory, 'announced mate has replies')
            reply_names = {name(pos[2]) + name(b): b for b in replies}
            assert len(actual) == len(reply_names)
            assert {b for b, _, _ in actual} == reply_names.keys()
            for black, target, _ in actual:
                assert target is not None
                destination = reply_names[black]
                assert destination != after[1], ('rook capture', fen(pos), white)
                assert nodes[target][2] == (after[0], after[1], destination)
                stack.append((target, nxt))
    assert matched == nodes.keys(), len(nodes.keys() - matched)
    assert not model.GAPS, dict(model.GAPS)
    lengths = [nodes[i][1] for i in roots]
    return dict(source=source, binary_sha256=binary, roots=len(roots),
                controller_states=len(nodes), paired_states=len(seen),
                paired_transition_checks=transitions, normalized_startup_nodes=len(normalized),
                graph_payload_sha256=payload.hexdigest(), discrepancies=0,
                maximum=max(lengths), sum_root_lengths=sum(lengths),
                board_history=history_check(nodes, edges),
                note='Lengths are the paired controller graph values; independently replay with method_graph.verify.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    dependencies = (*SOURCE_FILES, 'tools/method_tools.py',
                    'tools/checks/krk_instruction_chess.py',
                    'tools/checks/krk_quarter_instruction_model.py',
                    'tools/checks/krk_quarter_continuation_check.py',
                    'tools/checks/acyclic_board_history.py')
    hashes = {}
    for path in dependencies:
        data = (ROOT / path).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{path}']).replace(b'\r\n', b'\n'), path
        hashes[path] = hashlib.sha256(data).hexdigest()
    result = dict(commit=commit, dependency_sha256_lf=hashes, result=compare())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result['result'], indent=2))


if __name__ == '__main__':
    main()
