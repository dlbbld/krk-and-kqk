"""Compare the geometric quarter-board adoption, allowing only M1/M2 renaming.

Graph payloads must agree in every other field. Independently replay all
new choices/replies and solve the universal mating values with python-chess.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_graph import verify
from method_tools import source_digest


def identity(path, *, old=False):
    payload = hashlib.sha256()
    nodes = edges = 0
    with path.open(encoding='utf-8') as stream:
        header = stream.readline().strip().split('\t')
        assert len(header) == 2 and header[0] == 'source'
        for line in stream:
            fields = line.rstrip('\n').split('\t')
            nodes += fields[0] == 'node'
            if fields[0] == 'edge':
                edges += 1
                if old:
                    fields[6] = {
                        'M1 Mate': 'M2 Mate',
                        'M2 Reach the support mating square': 'M1 Reach the support mating square',
                    }.get(fields[6], fields[6])
            payload.update(('\t'.join(fields) + '\n').encode())
    return header[1], payload.hexdigest(), nodes, edges


def check(before, after, before_source):
    old, new = identity(before, old=True), identity(after)
    assert old[0] == before_source
    assert new[0] == source_digest()
    assert old[1:] == new[1:], (old, new)
    print('Complete graph unchanged apart from the requested M1/M2 labels.', flush=True)
    with after.open(encoding='utf-8') as stream:
        roots, mates, longest = verify(stream, 'queen-quarter')
    assert roots == mates == 144508
    return {
        'before_runtime_source_identity': old[0],
        'after_runtime_source_identity': new[0],
        'normalized_graph_sha256': new[1],
        'normalization': {'old M1': 'M2', 'old M2': 'M1'},
        'nodes': new[2], 'reply_edges': new[3],
        'graph_payload_differences_after_mapping': 0,
        'legal_starts': roots, 'universally_mating_starts': mates,
        'maximum_white_moves': longest,
        'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--before', type=Path, required=True)
    p.add_argument('--after', type=Path, required=True)
    p.add_argument('--before-source', required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    result = check(args.before, args.after, args.before_source)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
