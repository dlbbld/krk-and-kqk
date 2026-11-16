"""Pair every production state/transition with the retained document-only model.

Each side keeps its own continuation memory. KRK quarter-board has no phase
zero since 2026-10-27. Every label, every White choice and every Black reply must agree exactly.
No code is loaded from the disposable review exchange.
"""
import argparse
from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, artifact_identity, command, checked_run, source_digest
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


def phase_two_bound():
    """All connected legal entries, every choice/reply, until a valid cage or mate."""
    roots=[pos for pos in model.legal_starts() if model.connected(pos) and model.cage(pos) is None]
    states=[];ids={};children=[];parents=[];cage_exits=mate_exits=0

    def add(key):
     if key not in ids:
      ids[key]=len(states);states.append(key);children.append(set());parents.append([])
     return ids[key]
    root_ids=[add((pos,('proceed',2))) for pos in roots]
    i=0
    while i<len(states):
     pos,memory=states[i];choices=model.candidates(pos,memory)
     assert choices
     for move,rule,nxt in choices:
      assert rule in ('B1','B2','B4','Quick')
      after=apply(pos,move);replies=black_moves(*after)
      if not replies:
       assert black_in_check(*after);mate_exits+=1
      for black in replies:
       assert black!=after[1]
       end=(after[0],after[1],black)
       if nxt==('proceed',3) or (nxt==('B4 after',) and model.cage(end)):
        assert model.cage(end);cage_exits+=1
       else:children[i].add(add((end,nxt)))
     for child in children[i]:parents[child].append(i)
     i+=1
    remaining=list(map(len,children));values=[None]*len(states);maximum=[1]*len(states)
    queue=deque(i for i,cs in enumerate(children) if not cs)
    for i in queue:values[i]=1
    while queue:
     child=queue.popleft()
     for parent in parents[child]:
      remaining[parent]-=1;maximum[parent]=max(maximum[parent],values[child]+1)
      if remaining[parent]==0:values[parent]=maximum[parent];queue.append(parent)
    assert all(v is not None for v in values)
    result={'phase_two_entry_boards':len(roots),'phase_two_states':len(states),'maximum_white_moves_to_valid_cage_or_mate':max(values[i] for i in root_ids),'valid_cage_exits':cage_exits,'mating_exits':mate_exits}
    assert result["maximum_white_moves_to_valid_cage_or_mate"] == 4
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


def compare(producer=None):
    if producer is None:
        source, binary = artifact_identity('quarter')
        graph_command = command('quarter', 'graph')
    else:
        producer = Path(producer).resolve()
        source = source_digest()
        assert checked_run([str(producer), '--quarter', 'build-id']).strip() == source
        binary = hashlib.sha256(producer.read_bytes()).hexdigest()
        graph_command = [str(producer), '--quarter', 'graph']
    nodes, edges = {}, defaultdict(lambda: defaultdict(list))
    payload = hashlib.sha256()
    with subprocess.Popen(graph_command, stdout=subprocess.PIPE) as process:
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
                edges[int(f[1])][f[3]].append((f[4], None if f[5] == '-' else int(f[5]), legacy("krk-quarter", f[6].split()[0])))
        assert process.wait() == 0
    roots = {i for i, n in nodes.items() if n[0]}
    assert {nodes[i][2] for i in roots} == set(model.legal_starts())
    stack = [(i, ('start',)) for i in roots]
    seen, matched, normalized = set(), set(), set()
    transitions = 0
    model.GAPS.clear()
    model.R3_FORMS.clear()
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
            assert labels == {rule}, (fen(pos), memory, rule, labels)
            after = apply(pos, move)
            replies = black_moves(*after)
            transitions += len(actual)
            if not replies:
                assert black_in_check(*after), (fen(pos), white, 'stalemate')
                assert [(b, target) for b, target, _ in actual] == [('-', None)]
                assert rule in {'Quick', 'C1', 'B1', 'MR1', 'MF1', 'MR2.2', 'MF2.2'}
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
                if rule.startswith(('FR', 'FF')) and nxt[0] == 'F':
                    assert model.final_targets(pos) == model.final_targets(nodes[target][2]), (
                        'phase-four targets changed', fen(pos), white, black)
                stack.append((target, nxt))
    assert matched == nodes.keys(), len(nodes.keys() - matched)
    assert not model.GAPS, dict(model.GAPS)
    assert model.R3_FORMS['compared'] and not model.R3_FORMS['differ'], dict(model.R3_FORMS)
    lengths = [nodes[i][1] for i in roots]
    return dict(source=source, binary_sha256=binary, roots=len(roots),
                controller_states=len(nodes), paired_states=len(seen),
                paired_transition_checks=transitions, normalized_startup_nodes=len(normalized),
                graph_payload_sha256=payload.hexdigest(), discrepancies=0,
                maximum=max(lengths), sum_root_lengths=sum(lengths),
                board_history=history_check(nodes, edges),
                phase_two=phase_two_bound(), phase_four_target_invariance=True,
                rule_3_3_written_cases_compared_with_earlier_wording=model.R3_FORMS['compared'],
                note='Lengths are the paired controller graph values; independently replay with method_graph.verify.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--producer', type=Path, help='Explicit native executable, e.g. a WSL build')
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    dependencies = (*SOURCE_FILES, 'tools/method_tools.py', 'tools/rule_labels.py',
                    'tools/checks/krk_instruction_chess.py',
                    'tools/checks/krk_quarter_instruction_model.py',
                    'tools/checks/krk_quarter_continuation_check.py',
                    'tools/checks/acyclic_board_history.py')
    hashes = {}
    for path in dependencies:
        data = (ROOT / path).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{path}']).replace(b'\r\n', b'\n'), path
        hashes[path] = hashlib.sha256(data).hexdigest()
    result = dict(commit=commit, dependency_sha256_lf=hashes, result=compare(args.producer))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result['result'], indent=2))


if __name__ == '__main__':
    main()
