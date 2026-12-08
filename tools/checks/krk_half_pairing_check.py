"""Pair every KRK half-board state and transition with the document-only model.

The controller's exported graph and tools/checks/krk_half_instruction_model.py
are walked together from every legal start. Each side keeps its own memory.
At every paired state the rule numbers, every permitted White move and every
Black reply must agree, a mate must come from a move whose text announces
mate, and the longest line computed from the model's own play must equal the
graph's value. Rejection controls then alter the model or the graph and
require each alteration to be reported.

Usage: krk_half_pairing_check.py --output receipt.json [--producer BINARY]
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, artifact_identity, command, checked_run, source_digest
import krk_half_instruction_model as model
from krk_instruction_chess import apply, black_in_check, black_moves, fen, name, uci

MATING = {'0.1(3)', '0.2(3)', '2.R4', '2.F4', '2.R5(2)', '2.F5(2)'}


class Difference(Exception):
    pass


def require(condition, *detail):
    if not condition:
        raise Difference(detail)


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


def read_graph(producer=None):
    if producer is None:
        source, binary = artifact_identity('half')
        graph_command = command('half', 'graph')
    else:
        producer = Path(producer).resolve()
        source = source_digest()
        assert checked_run([str(producer), '--half', 'build-id']).strip() == source
        binary = hashlib.sha256(producer.read_bytes()).hexdigest()
        graph_command = [str(producer), '--half', 'graph']
    nodes, edges = {}, defaultdict(lambda: defaultdict(list))
    payload = hashlib.sha256()
    with subprocess.Popen(graph_command, stdout=subprocess.PIPE) as process:
        assert process.stdout.readline().decode().strip() == 'source\t' + source
        assert process.stdout.readline().decode().strip() == 'method\tKRK half-board'
        for raw in process.stdout:
            raw = raw.replace(b'\r\n', b'\n')
            payload.update(raw)
            f = raw.decode().rstrip('\n').split('\t')
            if f[0] == 'node':
                assert f[3] == '0' and f[4] != '-'
                node = int(f[1])
                require(node not in nodes, 'duplicate node ID', node)
                nodes[node] = (f[2] == '1', int(f[4]), position(f[5]))
            else:
                assert f[0] == 'edge'
                target = None if f[5] == '-' else int(f[5])
                edges[int(f[1])][(f[3], f[6].split()[0])].append((f[4], target))
        assert process.wait() == 0
    return source, binary, payload.hexdigest(), nodes, edges


def compare(nodes, edges):
    """Walk all pairs of a graph node and a model memory. Raise Difference at the first mismatch."""
    roots = {i for i, n in nodes.items() if n[0]}
    start_boards = {nodes[i][2] for i in roots}
    require(len(roots) == len(start_boards), 'duplicate start', len(roots), len(start_boards))
    require(start_boards == set(model.legal_starts()), 'starts')
    start = [(i, ('start',)) for i in sorted(roots)]
    children, order, stack = {}, [], list(start)
    decisions, transitions = Counter(), 0
    while stack:
        key = stack.pop()
        if key in children:
            continue
        node, memory = key
        pos = nodes[node][2]
        choices = model.candidates(pos, memory)
        expected = {(uci(m), rule): (m, nxt) for m, rule, nxt in choices}
        require(expected and len(expected) == len(choices), 'no or repeated move', fen(pos), memory)
        require(expected.keys() == edges[node].keys(), 'moves or rules', fen(pos), memory,
                sorted(expected), sorted(edges[node]))
        following = []
        for (white, rule), (move, nxt) in expected.items():
            decisions[rule] += 1
            actual = edges[node][(white, rule)]
            transitions += len(actual)
            after = apply(pos, move)
            replies = black_moves(*after)
            if not replies:
                require(black_in_check(*after), 'stalemate', fen(pos), white)
                require(actual == [('-', None)], 'mate not exported', fen(pos), white)
                require(nxt == ('done',) and rule in MATING, 'mate without announcement', fen(pos), rule)
                continue
            require(nxt != ('done',), 'announced mate has replies', fen(pos), memory, white)
            names = {name(pos[2]) + name(b): b for b in replies}
            require(len(actual) == len(names) and {b for b, _ in actual} == names.keys(),
                    'replies', fen(pos), white)
            for black, target in actual:
                require(target is not None and names[black] != after[1], 'rook capture', fen(pos), white)
                require(nodes[target][2] == (after[0], after[1], names[black]), 'next board', fen(pos), white)
                following.append((target, nxt))
        children[key] = following
        order.append(key)
        stack.extend(following)
    require({node for node, _ in children} == nodes.keys(), 'graph nodes never paired')
    # Longest lines from the model's own play, compared with the graph's values.
    value, pending = {}, list(start)
    while pending:
        key = pending[-1]
        if key in value:
            pending.pop()
            continue
        missing = [child for child in children[key] if child not in value]
        if missing:
            pending.extend(missing)
            continue
        value[key] = 1 + max((value[child] for child in children[key]), default=0)
        pending.pop()
    for key, longest in value.items():
        require(nodes[key[0]][1] == longest, 'longest line', fen(nodes[key[0]][2]), key[1], longest)
    lengths = [value[key] for key in start]
    return dict(roots=len(roots), controller_states=len(nodes), paired_states=len(children),
                paired_transition_checks=transitions, decisions_by_rule=dict(sorted(decisions.items())),
                maximum=max(lengths), sum_root_lengths=sum(lengths))


def reported(nodes, edges):
    try:
        compare(nodes, edges)
    except Difference:
        return True
    return False


def controls(nodes, edges):
    """Each alteration of the model or of the graph must be reported as a difference."""
    results = {}
    original = model.rank_play

    def without_trap(pos):
        choices = original(pos)
        if choices and choices[0][1] == '2.R5':
            return [(m, '2.R7', ('rank',)) for m in model.edge_or_inward(pos)]
        return choices

    def evade_after_check(pos):
        choices = original(pos)
        wk, wr, bk = pos
        check = model.rook_to(pos, (wr[0], bk[1]))
        if choices and choices[0][1] == '2.R3' and model.opposition(wk, bk) and check:
            return [(m, '2.R4', ('done',) if bk[1] in (0, 7) else ('rank',)) for m in check]
        return choices

    for label, altered in (('model that waits where 2.R5 or 2.F5 applies', without_trap),
                           ('model with 2.R4 before 2.R3', evade_after_check)):
        model.rank_play = altered
        try:
            results[label] = reported(nodes, edges)
        finally:
            model.rank_play = original

    guarded = model.guarded
    model.guarded = lambda square, wk: False
    try:
        results['model without "or that our king guards" in 1.1'] = reported(nodes, edges)
    finally:
        model.guarded = guarded

    node = next(i for i in sorted(edges) if any(rule == '2.R6' for _, rule in edges[i]))
    key = next(k for k in edges[node] if k[1] == '2.R6')
    changed = dict(edges)
    changed[node] = {(k if k != key else (key[0], '2.R7')): v for k, v in edges[node].items()}
    results['graph with one rule number changed'] = reported(nodes, defaultdict(dict, changed))
    changed[node] = {k: v for k, v in edges[node].items() if k != key}
    results['graph with one move removed'] = reported(nodes, defaultdict(dict, changed))
    assert all(results.values()), results
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--producer', type=Path, help='Explicit native executable, e.g. a WSL build')
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True, cwd=ROOT).strip()
    dependencies = (*SOURCE_FILES, 'tools/method_tools.py',
                    'tools/checks/krk_instruction_chess.py',
                    'tools/checks/krk_half_instruction_model.py',
                    'tools/checks/krk_half_pairing_check.py')
    hashes = {}
    for path in dependencies:
        data = (ROOT / path).read_bytes().replace(b'\r\n', b'\n')
        committed = subprocess.check_output(['git', 'show', f'{commit}:{path}'], cwd=ROOT)
        assert data == committed.replace(b'\r\n', b'\n'), path
        hashes[path] = hashlib.sha256(data).hexdigest()
    source, binary, payload, nodes, edges = read_graph(args.producer)
    try:
        result = compare(nodes, edges)
    except Difference as difference:
        print('DIFFERENCE', *difference.args[0], sep='\n  ')
        sys.exit(1)
    result = dict(source=source, binary_sha256=binary, graph_payload_sha256=payload, **result,
                  discrepancies=0, rejection_controls=controls(nodes, edges))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(dict(commit=commit, dependency_sha256_lf=hashes, result=result),
                                        indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
