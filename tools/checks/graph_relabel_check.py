"""Compare two exported method graphs that should differ only in rule labels.

Usage: graph_relabel_check.py BEFORE.tsv AFTER.tsv [--expect OLD=NEW ...]

The graphs come from `krk_daniel ... graph` or `kqk_daniel ... graph`. The check
passes when node records and the parent, choice, White move, Black reply and
target of every edge are identical, and each changed label maps as expected.
It prints the label mapping with edge counts. Use it when a rule is split,
renamed or renumbered without any intended change of play.
"""
import argparse
from collections import Counter
import hashlib
import json
import sys


def load(path):
    nodes, edges = [], []
    with open(path, encoding='utf-8') as stream:
        for raw in stream:
            fields = raw.rstrip('\n').split('\t')
            if fields[0] == 'node':
                nodes.append(tuple(fields[1:]))
            elif fields[0] == 'edge':
                edges.append(tuple(fields[1:]))
    return nodes, edges


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('--expect', action='append', default=[],
                        help='OLD=NEW rule-number mapping, e.g. FR2=FR3; unlisted labels must stay')
    args = parser.parse_args()
    expected = {}
    for item in args.expect:
        old, new = item.split('=')
        expected.setdefault(old, set()).update(new.split('|'))
    before_nodes, before_edges = load(args.before)
    after_nodes, after_edges = load(args.after)
    problems = []
    if before_nodes != after_nodes:
        problems.append('node records differ')
    if len(before_edges) != len(after_edges):
        problems.append(f'edge counts differ: {len(before_edges)} and {len(after_edges)}')
    moved = sum(1 for b, a in zip(before_edges, after_edges) if b[:5] != a[:5])
    if moved:
        problems.append(f'{moved} edges differ in parent, choice, move, reply or target')
    mapping = Counter((b[5].split(' ')[0], a[5].split(' ')[0])
                      for b, a in zip(before_edges, after_edges))
    for (old, new), count in mapping.items():
        allowed = expected.get(old, {old})
        if new not in allowed:
            problems.append(f'label {old} became {new} on {count} edges')
    result = {
        'before_sha256': hashlib.sha256(open(args.before, 'rb').read()).hexdigest(),
        'after_sha256': hashlib.sha256(open(args.after, 'rb').read()).hexdigest(),
        'checker_sha256_lf': hashlib.sha256(open(__file__, 'rb').read().replace(b'\r\n', b'\n')).hexdigest(),
        'nodes': len(after_nodes),
        'edges': len(after_edges),
        'label_mapping': {f'{old} -> {new}': count for (old, new), count in sorted(mapping.items())
                          if old != new or old in expected},
        'problems': problems,
        'passed': not problems,
    }
    print(json.dumps(result, indent=2))
    sys.exit(0 if not problems else 1)


if __name__ == '__main__':
    main()
