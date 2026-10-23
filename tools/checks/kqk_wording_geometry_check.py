"""Check the geometry behind two equivalent KQK wording simplifications.

The calculations below do not call either playing controller. Phase-three
cages have two shrink targets. Compare ordinary nearest-target king distance
with an outside-cage breadth-first route, for every such rectangle and every
outside king square. Separately compare forbidden sizes with the old >6 test.
"""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest


def king_distance(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def forbidden_sizes():
    areas = [width * height for width in range(2, 9) for height in range(2, 9)]
    assert all((area > 6) == (area not in (4, 6)) for area in areas)
    return dict(dimension_pairs=len(areas), differences=0)


def nearest_target_distances():
    squares = {(f, r) for f in range(8) for r in range(8)}
    shapes = placements = 0
    for queen in squares:
        for corner in ((0, 0), (0, 7), (7, 0), (7, 7)):
            if min(abs(queen[i] - corner[i]) for i in (0, 1)) <= 1:
                continue
            dx, dy = (1 if corner[i] > queen[i] else -1 for i in (0, 1))
            targets = ((queen[0] + dx, queen[1]), (queen[0], queen[1] + dy))
            def inside(s):
                return all(min(queen[i], corner[i]) <= s[i] <= max(queen[i], corner[i])
                           for i in (0, 1))
            outside = {s for s in squares if not inside(s)}
            routes = {s: 1 for s in outside if any(king_distance(s, t) == 1 for t in targets)}
            pending = deque(routes)
            while pending:
                s = pending.popleft()
                for t in outside:
                    if t not in routes and king_distance(s, t) == 1:
                        routes[t] = routes[s] + 1
                        pending.append(t)
            for king in outside:
                ordinary = min(king_distance(king, t) for t in targets)
                assert routes.get(king) == ordinary, (queen, corner, king, routes.get(king), ordinary)
                placements += 1
            shapes += 1
    assert shapes == 144 and placements == 4860
    return dict(two_target_rectangles=shapes, outside_king_placements=placements, differences=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), 'Refusing to overwrite a geometry receipt'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    checker = Path(__file__).relative_to(ROOT).as_posix()
    for name in (*SOURCE_FILES, checker, 'tools/method_tools.py'):
        committed = subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT)
        assert committed.replace(b'\r\n', b'\n') == (ROOT / name).read_bytes().replace(b'\r\n', b'\n'), name
    result = dict(commit=commit, runtime_source_identity=source_digest(),
                  checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                  forbidden_sizes=forbidden_sizes(), nearest_target_distances=nearest_target_distances())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2, sort_keys=True) + '\n').encode('utf-8'))
    print('Forbidden-size equivalence and nearest-target king-distance checks pass.')


if __name__ == '__main__':
    main()
