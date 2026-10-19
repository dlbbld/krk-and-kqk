"""Compare the R3 manoeuvre adoption, permitting only its step and memory names.

Independently replay the adopted graph and recompute universal mating values.
Run from the retained adoption commit identified by the accompanying record.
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


def identity(path, old=False):
    digest = hashlib.sha256()
    nodes = edges = 0
    with path.open(encoding='utf-8') as stream:
        header = stream.readline().strip().split('\t')
        assert len(header) == 2 and header[0] == 'source'
        for line in stream:
            fields = line.rstrip('\n').split('\t')
            nodes += fields[0] == 'node'
            if fields[0] == 'node' and old:
                fields[6] = fields[6].replace('restore_cage:', 'r3_rook_pending:')
            if fields[0] == 'edge':
                edges += 1
                if old:
                    fields[6] = {
                        'R2 Restore the cage': 'R3.2 Restore the cage',
                        'R3 Reach a shrink target': 'R3 Shrink with king and rook',
                    }.get(fields[6], fields[6])
            digest.update(('\t'.join(fields) + '\n').encode())
    return header[1], digest.hexdigest(), nodes, edges


def check(before, after, before_source):
    old, new = identity(before, old=True), identity(after)
    assert old[0] == before_source
    assert new[0] == source_digest()
    assert old[1:] == new[1:], (old, new)
    print('Complete graph agrees after only the accepted step/memory name mapping.', flush=True)
    with after.open(encoding='utf-8') as stream:
        roots, mates, longest = verify(stream, 'quarter')
    assert roots == mates == 175168
    return {
        'before_runtime_source_identity': old[0],
        'after_runtime_source_identity': new[0],
        'normalized_graph_sha256': new[1],
        'allowed_mapping': {'old R2': 'R3.2', 'old R3 title': 'R3 Shrink with king and rook',
                            'restore_cage': 'r3_rook_pending'},
        'nodes': new[2], 'reply_edges': new[3],
        'graph_differences_after_mapping': 0,
        'legal_starts': roots, 'universally_mating_starts': mates,
        'maximum_white_moves': longest,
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
