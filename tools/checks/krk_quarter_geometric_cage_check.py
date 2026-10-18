"""Verify the geometric-cage adoption and exact graph equivalence.

Generate before/after exports from the committed builds with
krk_daniel --quarter graph. This checker compares the entire payload,
then independently checks every new move, Black reply and mating value
with method_graph/python-chess. It does not modify either graph.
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


def graph_identity(path):
    payload = hashlib.sha256()
    nodes = edges = 0
    with path.open('rb') as stream:
        source = stream.readline().decode().strip().split('\t')
        assert len(source) == 2 and source[0] == 'source'
        for line in stream:
            payload.update(line)
            nodes += line.startswith(b'node\t')
            edges += line.startswith(b'edge\t')
    return source[1], payload.hexdigest(), nodes, edges


def check(before, after, before_source):
    old = graph_identity(before)
    new = graph_identity(after)
    assert old[0] == before_source, old
    assert new[0] == source_digest(), new
    assert old[1:] == new[1:], (old, new)
    print('Every node, move, label, memory, reply, successor and value is unchanged.', flush=True)
    with after.open(encoding='utf-8') as stream:
        roots, mates, longest = verify(stream, 'quarter')
    assert roots == mates == 175168
    return {
        'scope': 'Exact complete graph payload equality plus independent legality, reply coverage and universal mating fixpoint.',
        'before_runtime_source_identity': old[0],
        'after_runtime_source_identity': new[0],
        'graph_payload_sha256': new[1],
        'graph_nodes': new[2], 'reply_edges': new[3],
        'legal_starts': roots, 'universally_mating_starts': mates,
        'maximum_white_moves': longest,
        'graph_payload_differences': 0,
        'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--before-source', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.before, args.after, args.before_source)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
