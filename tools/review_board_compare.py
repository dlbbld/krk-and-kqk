"""Compare a review's result files, by board, with the author's method graph.

The two files come from the reviewer's reading alone, without the author's
code or figures. In an independent AI review tools/review_checker.py writes
them from the reviewer's frozen selector:

  per-start.tsv   FEN <tab> L <tab> moves
      one line per legal starting position; L is the longest permitted
      mating line in White moves, or "-" when the start does not always
      mate; moves are the White moves permitted at the start (UCI, separated
      by spaces).
  reached.tsv     FEN <tab> move:rule move:rule ...
      one line per board that occurs with White to move in any permitted
      game; the moves are those permitted there under any remembered state,
      each with the number of the rule that selects it.

This program derives the same two tables from the exported graph and reports
every difference. Boards are compared by piece placement. A rule's later
moves are counted under the rule's number: "2.F5(1)" is compared as "2.F5".

The move comparison decides the result. Rule numbers are compared and
reported separately, because a reviewer may name a rule's steps differently.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

EXAMPLES = 10


def rule_number(label):
    """'2.F5(1) Rook waiting move' and '2.F5' both give '2.F5'."""
    words = label.split()
    return re.sub(r'\(\d+\)$', '', words[0]) if words else ''


def placement(fen):
    fields = fen.split()
    if not fields or (len(fields) > 1 and fields[1] != 'w'):
        raise ValueError(f'not a White-to-move position: {fen!r}')
    return fields[0]


def author_tables(stream):
    """Per-start and per-board tables from an exported method graph."""
    nodes, moves = {}, defaultdict(set)
    for raw in stream:
        fields = raw.rstrip('\n').split('\t')
        if fields[0] == 'node':
            _, index, root, _, value, fen, _ = fields
            nodes[int(index)] = (root == '1', None if value == '-' else int(value), placement(fen))
        elif fields[0] == 'edge':
            _, parent, _, white, _, _, label = fields
            moves[int(parent)].add((white, rule_number(label)))
    starts, reached = {}, defaultdict(set)
    for index, (root, value, board) in nodes.items():
        reached[board] |= moves[index]
        if root:
            if board in starts:
                raise ValueError(f'duplicate starting position: {board}')
            starts[board] = (value, frozenset(move for move, _ in moves[index]))
    return starts, dict(reached)


def read_per_start(stream):
    starts = {}
    for number, raw in enumerate(stream, 1):
        line = raw.rstrip('\n')
        if not line.strip() or line.startswith('#'):
            continue
        fields = line.split('\t')
        if len(fields) != 3:
            raise ValueError(f'per-start line {number}: expected FEN, L and moves separated by tabs')
        board = placement(fields[0])
        if board in starts:
            raise ValueError(f'per-start line {number}: duplicate starting position')
        value = None if fields[1].strip() == '-' else int(fields[1])
        starts[board] = (value, frozenset(fields[2].split()))
    return starts


def read_reached(stream):
    reached = {}
    for number, raw in enumerate(stream, 1):
        line = raw.rstrip('\n')
        if not line.strip() or line.startswith('#'):
            continue
        fields = line.split('\t')
        if len(fields) != 2:
            raise ValueError(f'reached line {number}: expected FEN and moves separated by a tab')
        board = placement(fields[0])
        if board in reached:
            raise ValueError(f'reached line {number}: duplicate board')
        pairs = set()
        for item in fields[1].split():
            move, colon, rule = item.partition(':')
            if not colon or not rule:
                raise ValueError(f'reached line {number}: write each move as move:rule')
            pairs.add((move, rule_number(rule)))
        reached[board] = pairs
    return reached


def figures(starts):
    """Starts, starts that always mate, and the maximum and mean longest line."""
    values = [value for value, _ in starts.values() if value is not None]
    complete = len(values) == len(starts) and bool(values)
    return {
        'starts': len(starts),
        'mating_starts': len(values),
        'maximum': max(values) if complete else None,
        'mean': f'{sum(values) / len(values):.9f}' if complete else None,
    }


def _difference(name, count, examples):
    return {'kind': name, 'count': count, 'examples': examples[:EXAMPLES]}


def compare(author_starts, author_reached, review_starts, review_reached):
    differences = []

    def add(name, items):
        if items:
            differences.append(_difference(name, len(items), sorted(items)))

    def moves_of(table, board):
        # A set: one move under two rule labels is still one permitted move.
        return sorted({move for move, _ in table[board]})

    shared_starts = author_starts.keys() & review_starts.keys()
    add('start missing from the review', [[b] for b in author_starts.keys() - review_starts.keys()])
    add('start only in the review', [[b] for b in review_starts.keys() - author_starts.keys()])
    add('longest line differs', [[b, author_starts[b][0], review_starts[b][0]] for b in shared_starts
                                 if author_starts[b][0] != review_starts[b][0]])
    add('moves at the start differ', [[b, sorted(author_starts[b][1]), sorted(review_starts[b][1])]
                                      for b in shared_starts if author_starts[b][1] != review_starts[b][1]])
    shared_boards = author_reached.keys() & review_reached.keys()
    add('board missing from the review', [[b] for b in author_reached.keys() - review_reached.keys()])
    add('board only in the review', [[b] for b in review_reached.keys() - author_reached.keys()])
    add('permitted moves differ', [[b, moves_of(author_reached, b), moves_of(review_reached, b)]
                                   for b in shared_boards
                                   if moves_of(author_reached, b) != moves_of(review_reached, b)])
    rules = [[b, sorted(map(list, author_reached[b] - review_reached[b])),
              sorted(map(list, review_reached[b] - author_reached[b]))]
             for b in shared_boards
             if moves_of(author_reached, b) == moves_of(review_reached, b)
             and author_reached[b] != review_reached[b]]
    per_rule = defaultdict(lambda: [0, 0])
    for column, table in enumerate((author_reached, review_reached)):
        for pairs in table.values():
            for _, rule in pairs:
                per_rule[rule][column] += 1
    return {
        'passed': not differences,
        'rule_numbers_agree': not rules,
        'author': figures(author_starts),
        'review': figures(review_starts),
        'boards': {'author': len(author_reached), 'review': len(review_reached)},
        'board_move_pairs': {'author': sum(len({m for m, _ in p}) for p in author_reached.values()),
                             'review': sum(len({m for m, _ in p}) for p in review_reached.values())},
        'move_rule_pairs_by_rule': {rule: {'author': a, 'review': r}
                                    for rule, (a, r) in sorted(per_rule.items())},
        'differences': differences,
        'rule_number_differences': _difference('same moves, another rule number', len(rules), sorted(rules)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--graph', type=Path, required=True, help='Exported method graph of the author')
    parser.add_argument('--per-start', type=Path, required=True)
    parser.add_argument('--reached', type=Path, required=True)
    parser.add_argument('--output', type=Path, help='Write the full result as JSON')
    args = parser.parse_args()
    with args.graph.open(encoding='utf-8') as stream:
        author_starts, author_reached = author_tables(stream)
    with args.per_start.open(encoding='utf-8') as stream:
        review_starts = read_per_start(stream)
    with args.reached.open(encoding='utf-8') as stream:
        review_reached = read_reached(stream)
    result = compare(author_starts, author_reached, review_starts, review_reached)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    for side in ('author', 'review'):
        print(side, json.dumps(result[side]))
    print('boards', json.dumps(result['boards']), 'board-move pairs', json.dumps(result['board_move_pairs']))
    for difference in result['differences']:
        print(f"DIFFERENCE {difference['kind']}: {difference['count']}; first: {difference['examples'][0]}")
    rules = result['rule_number_differences']
    if rules['count']:
        print(f"rule numbers differ at {rules['count']} boards; first: {rules['examples'][0]}")
    print('moves and lengths agree' if result['passed'] else 'MOVES OR LENGTHS DIFFER')
    sys.exit(0 if result['passed'] else 1)


if __name__ == '__main__':
    main()
