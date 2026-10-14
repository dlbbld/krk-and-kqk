"""Exhaustive equivalence of target-based king choices and minimum Manhattan.

Prerequisites: run krk_quarter_noncrossing_adoption_check.py, then
krk_quarter_minimum_manhattan_check.py, which supplies model.pickle.

Run after krk_quarter_minimum_manhattan_check.py. This also recomputes the
phase-three bound from its verified experimental graph.
"""
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import pickle
import sys

import krk_quarter_minimum_manhattan_check as check
from graph_tools import solve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from method_tools import source_digest


def main():
    m = check.old.model()
    rules, comparisons = Counter(), 0
    for k, r, b in product(range(64), repeat=3):
        if not m['legal_wtm'](k, r, b) or m['cage_size'](k, r, b) is None:
            continue
        if min(m['cage_shape'](r, b)) <= 1:
            continue
        s = (k, r, b, False, 0, False)
        target = check.old.choices(m, s, 'noncrossing')
        if target[0][0] == 'R1':
            continue
        minimum = check.choices(m, s)
        assert {(nk, nr) for _, nk, nr in target} == {(nk, nr) for _, nk, nr in minimum}, s
        rules[target[0][0]] += 1
        comparisons += 1
    with (ROOT/'target/quarter-minimum-manhattan/model.pickle').open('rb') as stream:
        nodes, edges, bad, values = pickle.load(stream)
    active = [check.choices(m, s)[0][0] in ('R1', 'R2', 'R3') for s in nodes]
    phase = solve(edges, bad, active=active)
    assert all(v is not None for v in phase)
    result = {'source': source_digest(), 'king_move_boards': comparisons,
              'different_move_sets': 0, 'current_king_rule_counts': dict(rules),
              'phase_three_maximum': max(phase),
              'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'minimum_checker_sha256': hashlib.sha256((ROOT/'tools/checks/krk_quarter_minimum_manhattan_check.py').read_bytes()).hexdigest()}
    (ROOT/'decisions/evidence/krk-quarter-minimum-manhattan-equivalence-results.json').write_text(
        json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
