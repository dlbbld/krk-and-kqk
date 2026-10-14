"""Historical check of open C2 and a complete three-White-move mating task.

This models runtime source 79daf9b7af4e5813, before subsequent quarter-board
changes. It refuses other builds. Reproduce with the source revision and
original checker recorded in decisions/krk-quarter-open-cage-task.md.
For today's method run tests/evidence_harness.py and krk_daniel --quarter audit.

The ordinary coordinate model is loaded from review12's function definitions.
Only C2's minimum filter and Quick's remaining allowance are replaced here.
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
    if source != '79daf9b7af4e5813':
        raise SystemExit(
            f'Historical open-cage/mating-task model: this build is {source}, '
            'not 79daf9b7af4e5813. Reproduce the revision recorded in '
            'decisions/krk-quarter-open-cage-task.md. For the current method run '
            'tests/evidence_harness.py and krk_daniel --quarter audit.')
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

    m['quick_moves'] = lambda k, r, b: bounded(k, r, b, 3)
    original_connection = m['phase_one']
    def connection(k, r, b):
        label, moves = original_connection(k, r, b)
        if label == 'C2':
            moves = [(nk, nr) for nk, nr in m['white_moves'](k, r, b)
                     if nk == k and m['guarded'](k, nr) and m['cage_size'](k, nr, b)]
        return label, moves
    m['phase_one'] = connection

    scratch = ROOT/'target/quarter-open-cage-task'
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
            shrink = re.search(r'shrink_from: Some\((\d+)\)', f[6])
            remaining = re.search(r'quick_remaining: (\d+)', f[6])
            assert remaining
            nodes.append((board.king(True), next(iter(board.pieces(chess.ROOK, True))),
                          board.king(False), 'quick_task: true' in f[6],
                          int(remaining.group(1)), int(shrink.group(1)) if shrink else None))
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
    for i, (k, r, b, active, remaining, shrink) in enumerate(nodes):
        if active:
            assert 1 <= remaining <= 3 and shrink is None
            label, moves = 'Quick', bounded(k, r, b, remaining)
            following = (True, remaining-1, None)
            budgets[remaining] += 1
        else:
            assert remaining == 0
            label, moves = m['instructed'](k, r, b, False, shrink)
            next_shrink = None
            if label == 'R2' and shrink is None and moves and all(
                    m['cage_size'](*v, b) is None for v in moves):
                next_shrink = m['cage_size'](k, r, b)
            following = (True, 2, None) if label in ('C1', 'B1') else (False, 0, next_shrink)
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
              'reduce': ('R1', 'R2'), 'final_cage': ('FR1', 'FR2', 'FF1', 'FF2'),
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
              'task_longest': max(task), 'task_remaining_states': dict(budgets),
              'ordinary_phase_maximum': phase_bounds,
              'c2_distinct_cage_sizes_states': dict(c2_sizes)}
    (ROOT/'decisions/evidence/krk-quarter-open-cage-task-results.json').write_text(
        json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
