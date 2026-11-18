"""Count inversion types along every path of the current Knight Follow DAG.

Export with kqk_daniel --knight-follow graph. This analysis supplies no moves
or playing conditions; it determines which teaching features can coexist.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest
from krk_half_edge_push_experiment import graph_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--graph', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    with args.graph.open() as stream:
        assert stream.readline().strip() == 'source\t'+source_digest()
        assert stream.readline().strip() == 'method\tKQK knight follow method'
    roots, values, _, _, edges, _ = graph_data(args.graph)
    assert len(roots) == 144508
    # Bit n denotes an attainable suffix whose inversion-type mask is n:
    # 0 neither, 1 rank only, 2 file only, 3 both.
    possible = [0]*len(values)
    maximum = [0]*len(values)
    for i in sorted(range(len(values)), key=values.__getitem__):
        assert edges[i]
        for _, _, child, label in edges[i]:
            assert child is None or values[child] < values[i]
            flag = 1 if label.startswith('3.2 ') else 2 if label.startswith('3.3 ') else 0
            suffix = 1 if child is None else possible[child]
            for mask in range(4):
                if suffix & (1 << mask):
                    possible[i] |= 1 << (mask | flag)
            maximum[i] = max(maximum[i], bool(flag)+(0 if child is None else maximum[child]))
    result = dict(runtime_source_identity=source_digest(),
                  graph_sha256_raw=hashlib.sha256(args.graph.read_bytes()).hexdigest(),
                  legal_starts=len(roots), method_states=len(values),
                  starts_allowing_both_inversion_types=sum(bool(possible[i] & 8) for i in roots.values()),
                  maximum_inversions_in_one_game=max(maximum[i] for i in roots.values()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
