"""Historical check of five reduction rules, guarded cages and the mating task.

This models runtime source ed05c9b06ff01c97, before the non-crossing R1
adoption. It refuses other builds. Reproduce with the source revision and
original checker recorded in decisions/krk-quarter-five-reduction-rules.md.
For today's method run tests/evidence_harness.py and krk_daniel --quarter audit.

The ordinary coordinate model is loaded from review12's function definitions.
The cage definition requires guarding; R1-R5 follow their written priority.
Every move, complete Black reply set, remembered state and mating bound is checked.
"""
import ast
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys

import chess

from graph_tools import solve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from method_tools import artifact_identity, command


def main():
    source, binary = artifact_identity('quarter')
    if source != 'ed05c9b06ff01c97':
        raise SystemExit(
            f'Historical five-reduction-rule model: this build is {source}, '
            'not ed05c9b06ff01c97. Reproduce the revision recorded in '
            'decisions/krk-quarter-five-reduction-rules.md. For the current method '
            'run tests/evidence_harness.py and krk_daniel --quarter audit.')
    model_path = ROOT/'tools/checks/review12_check.py'
    tree = ast.parse(model_path.read_text(encoding='utf-8'))
    m = {'Counter': Counter, 'defaultdict': defaultdict, 'lru_cache': lru_cache,
         'product': product,
         'FRAME_ORDER': [(fx, fy, swap) for fx in (0, 1) for fy in (0, 1) for swap in (0, 1)]}
    exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef)],
                            type_ignores=[]), str(model_path), 'exec'), m)

    def bounded(k, r, b, remaining):
        return [v for v in m['white_moves'](k, r, b)
                if remaining > 0 and m['forces_mate'](*v, b, remaining)]

    raw_cage = m['cage_size']
    @lru_cache(None)
    def cage(k, r, b):
        return raw_cage(k, r, b) if m['adj'](k, r) else None
    m['cage_size'] = cage

    def reduction(k, r, b, size):
        legal = m['white_moves'](k, r, b)
        shrinks = [v for v in legal if v[0] == k and cage(*v, b) is not None
                   and cage(*v, b) < size]
        if shrinks:
            return 'R1', shrinks
        targets = [m['square'](r % 8, r // 8 + (1 if b // 8 > r // 8 else -1)),
                   m['square'](r % 8 + (1 if b % 8 > r % 8 else -1), r // 8)]
        arrivals = [(t, r) for t in targets if (t, r) in legal]
        if arrivals:
            return 'R3', arrivals
        guards = [v for v in legal if v[1] == r and v[0] != k and m['adj'](v[0], r)]
        blocked = [t for t in targets if m['kdist'](k, t) == 1 and m['adj'](t, b)]
        if blocked:
            return 'R4', [v for v in guards if any(m['kdist'](v[0], t) == 1 for t in blocked)]
        near = min(m['kdist'](k, t) for t in targets)
        return 'R5', [v for t in targets if m['kdist'](k, t) == near
                      for v in guards if m['kdist'](v[0], t) == near - 1]
    m['phase_three'] = reduction

    m['quick_moves'] = lambda k, r, b: bounded(k, r, b, 3)
    original_connection = m['phase_one']
    def connection(k, r, b):
        label, moves = original_connection(k, r, b)
        if label == 'C2':
            moves = [(nk, nr) for nk, nr in m['white_moves'](k, r, b)
                     if nk == k and m['guarded'](k, nr) and m['cage_size'](k, nr, b)]
        return label, moves
    m['phase_one'] = connection

    scratch = ROOT/'target/quarter-five-reduction-rules'
    scratch.mkdir(exist_ok=True)
    graph = scratch/'graph.tsv'
    with graph.open('w', encoding='utf-8') as out:
        subprocess.run(command('quarter', 'graph'), stdout=out, check=True)
    nodes, edges, labels, reported, roots = [], [], [], [], []
    for row in graph.open(encoding='utf-8'):
        f = row.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == source
        elif f[0] == 'node':
            assert int(f[1]) == len(nodes) and f[3] == '0' and f[4] != '-'
            board = chess.Board(f[5])
            restore = 'restore_cage: true' in f[6]
            remaining = re.search(r'quick_remaining: (\d+)', f[6])
            assert remaining
            nodes.append((board.king(True), next(iter(board.pieces(chess.ROOK, True))),
                          board.king(False), 'quick_task: true' in f[6],
                          int(remaining.group(1)), restore))
            edges.append([])
            labels.append(None)
            reported.append(int(f[4]))
            if f[2] == '1':
                roots.append(len(nodes)-1)
        elif f[0] == 'edge':
            i = int(f[1])
            label = f[6].split()[0]
            assert labels[i] in (None, label)
            labels[i] = label
            edges[i].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(roots) == 175168 and len(set(nodes)) == len(nodes)
    index = {s: i for i, s in enumerate(nodes)}
    white_choices = 0
    c2_sizes, budgets = Counter(), Counter()
    restoration_states = 0
    for i, (k, r, b, active, remaining, restore) in enumerate(nodes):
        if active:
            assert 1 <= remaining <= 3 and not restore
            label, moves = 'Quick', bounded(k, r, b, remaining)
            following = (True, remaining-1, False)
            budgets[remaining] += 1
        else:
            assert remaining == 0
            if restore:
                assert cage(k, r, b) is None
                label = 'R2'
                moves = [v for v in m['white_moves'](k, r, b)
                         if v[0] == k and cage(*v, b) is not None]
                assert len(moves) == 1
                restoration_states += 1
            else:
                label, moves = m['instructed'](k, r, b, False, None)
            following = (True, 2, False) if label in ('C1', 'B1') else (False, 0, label == 'R3')
        assert label == labels[i], (nodes[i], label, labels[i])
        groups = defaultdict(list)
        for white, reply, child in edges[i]:
            groups[white].append((reply, child))
        options = {m['uci'](k, nk) if nk != k else m['uci'](r, nr): (nk, nr) for nk, nr in moves}
        assert options and groups.keys() == options.keys(), (nodes[i], groups.keys(), options.keys())
        for white, (nk, nr) in options.items():
            replies = m['black_moves'](nk, nr, b)
            if replies:
                assert not any(capture for _, capture in replies)
                wanted = {(m['uci'](b, nb), index[(nk, nr, nb, *following)]) for nb, _ in replies}
                assert len(groups[white]) == len(wanted) and set(groups[white]) == wanted
            else:
                assert m['rook_hits'](nr, b, nk) and groups[white] == [('-', None)]
            white_choices += 1
        if label == 'C2':
            c2_sizes[len({m['cage_size'](nk, nr, b) for nk, nr in moves})] += 1
        if i % 40000 == 0:
            print(f'Instruction alignment: {i}/{len(nodes)}', flush=True)
    values = solve(edges, [False]*len(nodes))
    assert values == reported and all(v is not None for v in values)
    task = solve(edges, [False]*len(nodes), active=[l in ('Quick', 'C1', 'B1') for l in labels])
    assert max(task) <= 3
    phases = {'connect': ('C2', 'C3', 'C4'), 'build': ('B2', 'B3', 'B4'),
              'reduce': ('R1', 'R2', 'R3', 'R4', 'R5'), 'final_cage': ('FR1', 'FR2', 'FF1', 'FF2'),
              'finish': ('MR1', 'MR2', 'MF1', 'MF2')}
    phase_bounds = {phase: max(solve(edges, [False]*len(nodes),
                                   active=[label in group for label in labels]))
                    for phase, group in phases.items()}
    result = {'source': source, 'executable_sha256': binary,
              'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'model_sha256': hashlib.sha256(model_path.read_bytes()).hexdigest(),
              'instructions_sha256': hashlib.sha256((ROOT/'docs/methods/krk-quarter-board-method.md').read_bytes()).hexdigest(),
              'legal_starts': len(roots), 'mating_starts': len(roots), 'states': len(nodes),
              'white_choices': white_choices, 'reply_edges': sum(map(len, edges)),
              'longest': max(values[i] for i in roots),
              'mean_longest': sum(values[i] for i in roots)/len(roots),
              'restoration_states_with_one_move': restoration_states,
              'rule_states': dict(Counter(labels)),
              'task_longest': max(task), 'task_remaining_states': dict(budgets),
              'ordinary_phase_maximum': phase_bounds,
              'c2_distinct_cage_sizes_states': dict(c2_sizes)}
    (ROOT/'decisions/evidence/krk-quarter-five-reduction-rules-results.json').write_text(
        json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
