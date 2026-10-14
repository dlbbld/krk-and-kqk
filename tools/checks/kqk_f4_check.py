"""Development F4 experiment; exhaustive choices, replies, memory and bounds.

Run after `cargo build --release --bin kqk_daniel`:
    python tools/checks/kqk_f4_check.py

Uses python-chess and the pure instruction-model functions from review07_check.py.
Those functions are loaded by AST, without running that script's audit driver.
The existing executable supplies the baseline graph only. Alternative F4 choices,
their complete Black replies, and all longest-line values are derived here.
Graph exports stay in ignored target/kqk-f4-research; retained output is small.
"""
import ast
from collections import Counter, deque
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest, executable as method_executable


def instruction_model():
    source = ROOT / 'tools/checks/review07_check.py'
    tree = ast.parse(source.read_text(encoding='utf-8'))
    functions = [item for item in tree.body if isinstance(item, ast.FunctionDef)]
    scope = {'chess': chess, 'lru_cache': lru_cache}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), 'exec'), scope)
    return scope


def solve(edges, bad, active=None, weights=None):
    """Universal maximum: unresolved successors include cycles and failures."""
    n = len(edges)
    parents = [[] for _ in range(n)]
    remaining = [0] * n
    longest = [0] * n
    values = [None] * n
    ready = deque()
    for i, options in enumerate(edges):
        if active is not None and not active[i]:
            values[i] = 0
            ready.append(i)
            continue
        for _, _, child in options:
            if child is not None:
                parents[child].append(i)
                remaining[i] += 1
        if not bad[i] and remaining[i] == 0:
            values[i] = 1 if weights is None else int(weights[i])
            ready.append(i)
    while ready:
        child = ready.popleft()
        for parent in parents[child]:
            remaining[parent] -= 1
            longest[parent] = max(longest[parent], values[child])
            if remaining[parent] == 0 and not bad[parent]:
                values[parent] = longest[parent] + (1 if weights is None else int(weights[parent]))
                ready.append(parent)
    return values


def main():
    scratch = ROOT / 'target/kqk-f4-research'
    scratch.mkdir(parents=True, exist_ok=True)
    executable = method_executable('queen')
    source = source_digest()
    if source != 'c9bda8d47ee924c4':
        raise SystemExit('Historical F4 comparison: check out research commit 1931ae7 to reproduce it.')
    assert subprocess.check_output([executable, 'build-id'], text=True).strip() == source
    graph = scratch / 'current.tsv'
    with graph.open('w', encoding='utf-8') as output:
        subprocess.run([executable, 'graph'], stdout=output, check=True)
    model = instruction_model()
    board_at, expected = model['board_at'], model['expected']
    black_options, band = model['black_options'], model['band']
    inside, rectangle, cage = model['inside'], model['rectangle'], model['cage']
    dist, taxidist = model['kingdist'], model['taxidist']
    nodes, original, roots, reported, rules, bad = [], [], [], [], [], []
    with graph.open(encoding='utf-8') as stream:
        for row in stream:
            f = row.rstrip('\n').split('\t')
            if f[0] == 'source':
                assert f[1] == source
            elif f[0] == 'node':
                assert int(f[1]) == len(nodes)
                b = chess.Board(f[5])
                s = (b.king(True), next(iter(b.pieces(chess.QUEEN, True))), b.king(False),
                     re.search(r'phase: (.+?) \}', f[6]).group(1))
                nodes.append(s)
                original.append([])
                reported.append(int(f[4]) if f[4] != '-' else None)
                rules.append(None)
                bad.append(f[3] == '1')
                if f[2] == '1':
                    assert s[3] == model['initial'](*s[:3])
                    roots.append(len(nodes) - 1)
            elif f[0] == 'edge':
                i = int(f[1])
                label = f[6].split()[0]
                assert rules[i] in (None, label)
                rules[i] = label
                original[i].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(roots) == 144508 and len(set(nodes)) == len(nodes)
    index = {s: i for i, s in enumerate(nodes)}
    print(f'Baseline source {source}; {len(nodes)} states; {len(roots)} legal starts.', flush=True)

    # Verify every baseline instruction, complete reply set, successor and memory.
    white_choices = 0
    for i, (k, q, b, phase) in enumerate(nodes):
        label, options = expected(k, q, b, phase)
        assert label == rules[i]
        groups = {}
        for white, reply, child in original[i]:
            groups.setdefault(white, []).append((reply, child))
        assert groups.keys() == options.keys(), (nodes[i], groups.keys(), options.keys())
        assert not bad[i] and reported[i] is not None
        for white, next_phase in options.items():
            move = chess.Move.from_uci(white)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            replies, check = black_options(nk, nq, b)
            if not replies:
                assert check and groups[white] == [('-', None)]
            else:
                wanted = {(chess.square_name(b) + chess.square_name(nb), index[(nk, nq, nb, next_phase)])
                          for nb, capture in replies if not capture}
                assert not any(capture for _, capture in replies)
                assert set(groups[white]) == wanted and len(groups[white]) == len(wanted)
            white_choices += 1
        if i % 40000 == 0:
            print(f'Baseline instruction and reply alignment: {i}/{len(nodes)} states.', flush=True)
    baseline = solve(original, bad)
    assert baseline == reported
    active = [label in ('F1', 'F2', 'F3', 'F4') for label in rules]
    base_phase = solve(original, bad, active)
    base_root_phase = solve(original, bad, weights=active)
    print(f'Baseline verified: {white_choices} White choices, {sum(map(len, original))} complete reply edges.', flush=True)
    f4 = [i for i, label in enumerate(rules) if label == 'F4']
    assert all(model['knight'](nodes[i][1], nodes[i][2]) and not model['edge'](nodes[i][1]) for i in f4)
    print(f'F4: {len(f4)} memory states; {len({nodes[i][:3] for i in f4})} distinct boards.', flush=True)

    def alternatives(i, policy):
        k, q, b, _ = nodes[i]
        legal = [m for m in board_at(k, q, b).legal_moves
                 if m.from_square == k and not inside(m.to_square, rectangle(q, b))]
        current = {w for w, _, _ in original[i]}
        if policy == 'current':
            return [m for m in legal if m.uci() in current]
        if policy == 'any-outside':
            return legal
        if policy == 'nonincrease-black':
            return [m for m in legal if dist(m.to_square, b) <= dist(k, b)]
        if policy == 'queen-distance':
            closer = [m for m in legal if dist(m.to_square, q) < dist(k, q)]
            return closer or [m for m in legal if dist(m.to_square, q) == dist(k, q)]
        if policy in ('queen-sum', 'current-queen', 'current-black-sum'):
            if policy.startswith('current-'):
                legal = [m for m in legal if m.uci() in current]
            score = (lambda m: dist(m.to_square, q)) if policy == 'current-queen' else (
                lambda m: taxidist(m.to_square, b if policy == 'current-black-sum' else q))
            best = min(map(score, legal))
            return [m for m in legal if score(m) == best]
        if policy in ('queen-direction', 'queen-straight'):
            x, y = k % 8, k // 8
            qx, qy = q % 8, q // 8
            sign = lambda a: (a > 0) - (a < 0)
            diagonal = [m for m in legal if qx != x and qy != y
                        and m.to_square % 8 == x + sign(qx-x)
                        and m.to_square // 8 == y + sign(qy-y)]
            if policy == 'queen-direction' and diagonal:
                return diagonal
            return [m for m in legal if (
                m.to_square % 8 == x and qy != y and m.to_square // 8 == y + sign(qy-y)) or (
                m.to_square // 8 == y and qx != x and m.to_square % 8 == x + sign(qx-x))]
        raise ValueError(policy)

    results = {}
    any_edges = None
    for policy in ('current', 'any-outside', 'nonincrease-black', 'queen-distance',
                   'queen-sum', 'current-queen', 'current-black-sum', 'queen-direction', 'queen-straight'):
        edges = original.copy()
        failures = bad.copy()
        immediate_final = 0
        direction_types = Counter()
        for i in f4:
            k, q, b, _ = nodes[i]
            moves = alternatives(i, policy)
            edges[i] = []
            failures[i] = not moves
            for move in moves:
                nk = move.to_square
                assert cage(nk, q, b) is not None
                target = band(nk, q, b)
                immediate_final += bool(target)
                next_phase = ('Mate' if nk in target else 'ReachBand') if target else 'ReachFinalCage'
                replies, check = black_options(nk, q, b)
                if not replies:
                    failures[i] |= not check
                    edges[i].append((move.uci(), '-', None))
                for nb, capture in replies:
                    assert not capture
                    state = (nk, q, nb, next_phase)
                    assert state in index, ('new state outside baseline population', policy, state)
                    edges[i].append((move.uci(), chess.square_name(b) + chess.square_name(nb), index[state]))
                direction_types['diagonal' if nk % 8 != k % 8 and nk // 8 != k // 8 else 'straight'] += 1
        reached = set(roots)
        queue = deque(roots)
        while queue:
            i = queue.popleft()
            for _, _, child in edges[i]:
                if child is not None and child not in reached:
                    reached.add(child)
                    queue.append(child)
        values = solve(edges, failures)
        phase_values = solve(edges, failures, active)
        root_phase = solve(edges, failures, weights=active)
        root_deltas = Counter(values[i] - baseline[i] for i in roots if values[i] is not None)
        phase_deltas = Counter(phase_values[i] - base_phase[i] for i in reached
                               if active[i] and phase_values[i] is not None)
        data = dict(failing_starts=sum(values[i] is None for i in roots),
                    longest=max(values[i] for i in roots if values[i] is not None),
                    mean_longest=sum(values[i] for i in roots if values[i] is not None) / len(roots),
                    phase_three_longest=max(phase_values[i] for i in reached if active[i] and phase_values[i] is not None),
                    phase_three_unresolved=sum(phase_values[i] is None for i in reached if active[i]),
                    reachable_states=len(reached), active_phase_three_states=sum(active[i] for i in reached),
                    f4_states=sum(i in reached for i in f4),
                    f4_choice_counts=dict(Counter(len({w for w, _, _ in edges[i]}) for i in f4 if i in reached)),
                    root_delta_counts=dict(sorted(root_deltas.items())),
                    phase_three_delta_counts=dict(sorted(phase_deltas.items())),
                    mean_longest_phase_three_from_starts=sum(root_phase[i] for i in roots) / len(roots),
                    root_phase_three_delta_counts=dict(sorted(Counter(root_phase[i]-base_root_phase[i] for i in roots).items())),
                    f4_creates_final_cage=immediate_final, f4_direction_counts=dict(direction_types))
        results[policy] = data
        print(policy, json.dumps(data, sort_keys=True), flush=True)
        if policy == 'any-outside':
            any_edges = edges
            any_values = values
            any_phase = phase_values
        if policy == 'queen-direction':
            assert all({m.uci() for m in alternatives(i, policy)} == {m.uci() for m in alternatives(i, 'queen-sum')} for i in f4)

    # Inspect the mechanism under the broadest proposal, including every reply.
    f4_next = Counter(rules[child] for i in f4 for _, _, child in any_edges[i] if child is not None)
    results['any_outside_next_rule_counts'] = dict(f4_next)
    print('After unrestricted F4, next-rule reply edges:', dict(f4_next), flush=True)

    # Lower bound for changing F4 alone: use perfect future knowledge at F4,
    # while retaining every permitted choice at all other White instructions.
    ideal = [None] * len(nodes)
    ideal_phase = [None] * len(nodes)
    for i in sorted(range(len(nodes)), key=any_values.__getitem__):
        groups = {}
        for white, _, child in any_edges[i]:
            assert child is None or any_values[child] < any_values[i]
            groups.setdefault(white, []).append(child)
        costs = [1 + max((ideal[c] if c is not None else 0 for c in children))
                 for children in groups.values()]
        phase_costs = [int(active[i]) + max((ideal_phase[c] if c is not None else 0 for c in children))
                       for children in groups.values()]
        ideal[i] = min(costs) if rules[i] == 'F4' else max(costs)
        ideal_phase[i] = min(phase_costs) if rules[i] == 'F4' else max(phase_costs)
    results['ideal_f4_lower_bound'] = {'overall_maximum': max(ideal[i] for i in roots),
                                     'phase_three_maximum': max(ideal_phase[i] for i in range(len(nodes)) if active[i])}
    print('Perfect-future-knowledge F4 lower bound:', results['ideal_f4_lower_bound'], flush=True)

    def witness(start, edges, values, filename, phase_only=False, policy='any-outside'):
        s = nodes[start]
        game = chess.pgn.Game()
        board = board_at(*s[:3])
        game.setup(board)
        game.headers['Event'] = f'Development F4 {policy} experiment'
        game.headers['Date'] = '2026.10.10'
        game.headers['White'] = 'Every permitted White choice'
        game.headers['Black'] = 'Longest legal reply'
        game.headers['Result'] = '*'
        game.comment = f'Initial method memory: {s[3]}. Expected bound: {values[start]} White moves.'
        cursor, node = start, game
        count = 0
        while not phase_only or active[cursor]:
            edge = max(edges[cursor], key=lambda e: values[e[2]] if e[2] is not None else 0)
            white, reply, child = edge
            move = chess.Move.from_uci(white)
            assert move in board.legal_moves
            board.push(move)
            node = node.add_variation(move)
            node.comment = rules[cursor]
            count += 1
            if reply != '-':
                move = chess.Move.from_uci(reply)
                assert move in board.legal_moves
                board.push(move)
                node = node.add_variation(move)
            if child is None:
                assert board.is_checkmate()
                game.headers['Result'] = '1-0'
                break
            cursor = child
        assert count == values[start]
        if phase_only:
            node.comment = 'Phase three complete; final cage verified.'
            assert band(*nodes[cursor][:3])
        (ROOT / 'decisions/evidence' / filename).write_text(str(game) + '\n', encoding='utf-8')
        return board_at(*s[:3]).fen()

    maximum_delta = max(any_values[i] - baseline[i] for i in roots)
    worst_delta = next(i for i in roots if any_values[i] - baseline[i] == maximum_delta)
    longest_start = next(i for i in roots if any_values[i] == 32)
    longest_phase = next(i for i in range(len(nodes)) if active[i] and any_phase[i] == 23)
    results['witnesses'] = {
        'largest_start_cost': {'fen': witness(worst_delta, any_edges, any_values, 'kqk-f4-any-largest-cost.pgn'),
                               'current': baseline[worst_delta], 'any_outside': any_values[worst_delta]},
        'overall_longest': witness(longest_start, any_edges, any_values, 'kqk-f4-any-longest.pgn'),
        'phase_three_longest': witness(longest_phase, any_edges, any_phase, 'kqk-f4-any-phase-three-longest.pgn', True),
    }
    witness(worst_delta, original, baseline, 'kqk-f4-current-largest-cost.pgn', policy='current')
    results['identity'] = {'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                           'runtime_source': source,
                           'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                           'instruction_model_sha256': hashlib.sha256((ROOT/'tools/checks/review07_check.py').read_bytes()).hexdigest()}
    (ROOT / 'decisions/evidence/kqk-f4-results.json').write_text(json.dumps(results, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print('Witnesses:', json.dumps(results['witnesses']), flush=True)


if __name__ == '__main__':
    main()
