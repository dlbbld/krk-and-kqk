"""Check guarded cages, shorter B2/B3/R1 and explicit continuations.

Uses the independently validated open-C2/task graph as the unchanged-play
baseline. Exports the current graph, checks every row and explicitly derives
the shortened move tests from the guarded-cage definition.
"""
import ast
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from itertools import product, zip_longest
import json
from pathlib import Path
import re
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from method_tools import artifact_identity, command


def main():
    source, binary = artifact_identity('quarter')
    m = {'Counter': Counter, 'defaultdict': defaultdict, 'lru_cache': lru_cache,
         'product': product,
         'FRAME_ORDER': [(fx, fy, swap) for fx in (0, 1) for fy in (0, 1) for swap in (0, 1)]}
    path = ROOT/'review/review12_check.py'
    tree = ast.parse(path.read_text(encoding='utf-8'))
    exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef)],
                            type_ignores=[]), str(path), 'exec'), m)
    def cage(k, r, b):
        return m['cage_size'](k, r, b) if m['adj'](k, r) else None

    scratch = ROOT/'target/quarter-guarded-cage'
    scratch.mkdir(exist_ok=True)
    current = scratch/'graph.tsv'
    with current.open('w', encoding='utf-8') as out:
        subprocess.run(command('quarter', 'graph'), stdout=out, check=True)
    baseline = ROOT/'target/quarter-open-cage-task/graph.tsv'
    nodes, labels, options, continuations, roots = [], {}, defaultdict(set), [], []
    with baseline.open(encoding='utf-8') as old, current.open(encoding='utf-8') as new:
        for before, after in zip_longest(old, new):
            assert before is not None and after is not None
            a, f = before.rstrip('\n').split('\t'), after.rstrip('\n').split('\t')
            if f[0] == 'source':
                assert a == ['source', '79daf9b7af4e5813'] and f == ['source', source]
            else:
                assert a == f, (a, f)
            if f[0] == 'node':
                assert int(f[1]) == len(nodes) and f[3] == '0' and f[4] != '-'
                board = chess.Board(f[5])
                nodes.append((board.king(True), next(iter(board.pieces(chess.ROOK, True))),
                              board.king(False), f[6], int(f[4])))
                if f[2] == '1':
                    roots.append(len(nodes)-1)
            elif f[0] == 'edge':
                i, label = int(f[1]), f[6].split()[0]
                labels[i] = label
                options[i].add(f[3])
                if f[5] != '-':
                    continuations.append((i, label, int(f[5])))

    shortened = Counter()
    for i, (k, r, b, memory, value) in enumerate(nodes):
        label = labels[i]
        if label in ('B2', 'B3', 'R1', 'C2'):
            size = cage(k, r, b)
            moves = []
            for nk, nr in m['white_moves'](k, r, b):
                area = cage(nk, nr, b)
                if area is None:
                    continue
                if label in ('B2', 'C2') and nk == k:
                    moves.append((nk, nr))
                elif label == 'B3' and nr == r and nk != k:
                    moves.append((nk, nr))
                elif label == 'R1' and nk == k and area < size:
                    moves.append((nk, nr))
            wanted = {m['uci'](k, nk) if nk != k else m['uci'](r, nr) for nk, nr in moves}
            assert wanted == options[i], (nodes[i], label, wanted, options[i])
            shortened[label] += 1
    outcomes = defaultdict(Counter)
    for parent, label, child in continuations:
        k, r, b, memory, _ = nodes[child]
        next_label = labels[child]
        outcomes[label][next_label] += 1
        if label in ('B2', 'B3'):
            assert cage(k, r, b) is not None
        if label == 'B4':
            assert next_label in ('B1', 'B2', 'B3', 'B4') or cage(k, r, b) is not None
        if label == 'R2' and 'shrink_from: Some' in memory:
            assert next_label == 'R2'
        if label in ('FR1', 'FR2'):
            assert next_label in ('FR1', 'FR2', 'MR1', 'MR2')
        if label in ('FF1', 'FF2'):
            assert next_label in ('FF1', 'FF2', 'MF1', 'MF2')
        if label in ('MR2', 'MF2'):
            assert next_label == ('MR1' if label == 'MR2' else 'MF1')

    # Enumerate every legal placement: guarding is part of the definition,
    # independently of whether Black attacks the rook.
    excluded, accepted = 0, 0
    for k, r, b in product(range(64), repeat=3):
        if m['legal_wtm'](k, r, b) and m['cage_size'](k, r, b) is not None:
            if m['adj'](k, r):
                assert cage(k, r, b) == m['cage_size'](k, r, b)
                accepted += 1
            else:
                assert cage(k, r, b) is None
                excluded += 1
    data = {'baseline_source': '79daf9b7af4e5813', 'source': source,
            'executable_sha256': binary,
            'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'instructions_sha256': hashlib.sha256((ROOT/'docs/krk-quarter-board-method.md').read_bytes()).hexdigest(),
            'all_graph_rows_preserved_except_source': True, 'states': len(nodes),
            'legal_starts': len(roots), 'mating_starts': len(roots),
            'white_choices': sum(map(len, options.values())),
            'longest': max(nodes[i][4] for i in roots),
            'mean_longest': sum(nodes[i][4] for i in roots)/len(roots),
            'guarded_cage_placements': accepted, 'unguarded_rectangles_excluded': excluded,
            'shortened_rule_states': dict(shortened),
            'continuation_reply_counts': {l: dict(v) for l, v in outcomes.items()
                                         if l in ('B2', 'B3', 'B4', 'R1', 'R2', 'FR1', 'FR2',
                                                  'FF1', 'FF2', 'MR2', 'MF2')}}
    (ROOT/'review/krk-quarter-guarded-cage-results.json').write_text(
        json.dumps(data, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(data, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
