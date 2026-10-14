"""Check equal R5 target distances and its guarded orthogonal-step equivalent."""
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import sys

import krk_quarter_minimum_manhattan_check as check

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from method_tools import source_digest


def main():
    m = check.old.model()
    distances, move_counts, comparisons = Counter(), Counter(), 0
    for k, r, b in product(range(64), repeat=3):
        if not m['legal_wtm'](k, r, b) or m['cage_size'](k, r, b) is None:
            continue
        if min(m['cage_shape'](r, b)) <= 1:
            continue
        chosen = check.old.choices(m, (k, r, b, False, 0, False), 'noncrossing')
        if chosen[0][0] != 'R5':
            continue
        targets = [m['square'](r % 8, r // 8+(1 if b // 8 > r // 8 else -1)),
                   m['square'](r % 8+(1 if b % 8 > r % 8 else -1), r // 8)]
        pair = tuple(m['kdist'](k, t) for t in targets)
        assert pair == (2, 2)
        distances[str(pair)] += 1
        current = {(nk, nr) for _, nk, nr in chosen}
        orthogonal = {v for v in m['white_moves'](k, r, b)
                      if v[0] != k and v[1] == r and m['adj'](v[0], r)
                      and (v[0] % 8 == k % 8 or v[0] // 8 == k // 8)}
        assert current == orthogonal and len(current) == 2
        move_counts[len(current)] += 1
        comparisons += 1
    result = {'source': source_digest(), 'r5_boards': comparisons,
              'target_distances': dict(distances), 'permitted_move_counts': dict(move_counts),
              'guarded_orthogonal_step_differences': 0,
              'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'model_sha256': hashlib.sha256((ROOT/'tools/checks/review12_check.py').read_bytes()).hexdigest()}
    (ROOT/'decisions/evidence/krk-quarter-r5-equal-targets-results.json').write_text(
        json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
