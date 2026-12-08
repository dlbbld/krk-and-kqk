#!/usr/bin/env python3
"""Compare two pairs of per-start.tsv / reached.tsv files line by line, ignoring order (pilot 2026-12-01).

Usage: compare_tables.py DIR_A DIR_B
"""
import json
from pathlib import Path
import sys


def table(path, parts):
    rows = {}
    for raw in Path(path).read_text().splitlines():
        fields = raw.split('\t')
        board = fields[0].split()[0]
        rest = fields[1:] + [''] * (parts - len(fields))
        rows[board] = tuple(rest[:-1]) + (tuple(sorted(rest[-1].split())),)
    return rows


def main():
    a, b = map(Path, sys.argv[1:3])
    report, same = {}, True
    for name, parts in (('per-start.tsv', 3), ('reached.tsv', 2)):
        left, right = table(a / name, parts), table(b / name, parts)
        different = [board for board in left.keys() & right.keys() if left[board] != right[board]]
        report[name] = {'rows in first': len(left), 'rows in second': len(right),
                        'only in first': len(left.keys() - right.keys()), 'only in second': len(right.keys() - left.keys()),
                        'rows that differ': len(different), 'examples': sorted(different)[:5]}
        same = same and left == right
    report['identical'] = same
    print(json.dumps(report, indent=2))
    return 0 if same else 1


if __name__ == '__main__':
    sys.exit(main())
