"""Check the opening condition of KRK half-board rules 2.R2 and 2.F2.

Earlier condition: moving the rook one square towards Black's king would
tighten the cage, but Black's king attacks that square.
Adopted condition (2026-11-28): Black's king is a knight's move from the rook
and there is one rank between them (2.R2), or one file between them (2.F2).
In the output "present" is the earlier condition and "proposed" the adopted one.

Part one counts board placements with python-chess for legality and attacks.
Part two reads the adopted sentence in the rule order on the program's
exported graph: at every position where a rank or file rule is chosen, the
adopted condition must hold exactly where the program plays 2.R2 or 2.F2.

    python3 review-process/review/tightening_square_check.py target/krk-half-graph.tsv
"""

from collections import Counter, defaultdict
import itertools
import json
import sys

import chess


def placements():
    for king, rook, black in itertools.permutations(chess.SQUARES, 3):
        board = chess.Board(None)
        board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
        board.set_piece_at(rook, chess.Piece(chess.ROOK, chess.WHITE))
        board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
        board.turn = chess.WHITE
        if board.is_valid():
            yield board, king, rook, black


def geometry():
    """Count per orientation: 'file' is a file cage (2.F2), 'rank' a rank cage (2.R2)."""
    line = {'file': chess.square_file, 'rank': chess.square_rank}
    other = {'file': chess.square_rank, 'rank': chess.square_file}
    counts = {name: Counter() for name in line}
    examples = {name: [] for name in line}
    total = 0
    for board, king, rook, black in placements():
        total += 1
        for name in line:
            along, across = line[name], other[name]
            if not min(along(king), along(black)) < along(rook) < max(along(king), along(black)):
                continue
            count = counts[name]
            count['cage placements'] += 1
            step = 1 if along(black) > along(rook) else -1
            # Present wording: imagine the rook one line nearer Black's king.
            coordinates = {name: along(rook) + step, 'file' if name == 'rank' else 'rank': across(rook)}
            destination = chess.square(coordinates['file'], coordinates['rank'])
            still_between = min(along(king), along(black)) < along(destination) < max(along(king), along(black))
            present = still_between and board.is_attacked_by(chess.BLACK, destination)
            # Adopted wording: a knight's move, with one line of the cage direction between.
            knight = sorted((abs(along(black) - along(rook)), abs(across(black) - across(rook)))) == [1, 2]
            one_line_between = abs(along(black) - along(rook)) == 2
            proposed = knight and one_line_between
            count['present condition'] += present
            count['proposed condition'] += proposed
            if present != proposed:
                count['disagreements'] += 1
                examples[name].append(board.fen())
            count['proposed condition holds but rule 1 could tighten'] += 0
            if proposed:
                # Rule 1 must not apply: no tightening move to a square Black does not attack.
                for move in board.legal_moves:
                    if move.from_square != rook or across(move.to_square) != across(rook):
                        continue
                    target = move.to_square
                    tighter = (target - rook) * step > 0 and \
                        min(along(king), along(black)) < along(target) < max(along(king), along(black))
                    if tighter and not board.is_attacked_by(chess.BLACK, target):
                        count['proposed condition holds but rule 1 could tighten'] += 1
                count['proposed condition holds and Black attacks the rook'] += \
                    board.is_attacked_by(chess.BLACK, rook)
            # The same knight's move read the wrong way round.
            count['other knight offset (one line of the cage direction, two across)'] += \
                abs(along(black) - along(rook)) == 1 and abs(across(black) - across(rook)) == 2
    return {'legal placements, White to move': total,
            **{name: dict(count) for name, count in counts.items()},
            'counterexamples': examples}


def pieces(fen):
    found = {}
    for row_index, row in enumerate(fen.split()[0].split('/')):
        file_index = 0
        for char in row:
            if char.isdigit():
                file_index += int(char)
                continue
            found[char] = (file_index, 7 - row_index)
            file_index += 1
    return found['K'], found['R'], found['k']


def graph(path):
    """In rule order: the proposed condition holds exactly where the program plays rule 2."""
    positions, rules = {}, defaultdict(set)
    with open(path) as stream:
        for text in stream:
            fields = text.rstrip('\n').split('\t')
            if fields[0] == 'node':
                positions[fields[1]] = pieces(fields[5])
            elif fields[0] == 'edge':
                rules[fields[1]].add(fields[6].split()[0])
    result = {}
    for family, cage_axis in (('R', 1), ('F', 0)):
        first_moves = {f'2.{family}{number}' for number in range(1, 8)}
        count, wrong = Counter(), []
        for node, labels in rules.items():
            chosen = labels & first_moves
            if not chosen:
                continue
            king, rook, black = positions[node]
            count['positions where a rule of this direction is chosen'] += 1
            assert min(king[cage_axis], black[cage_axis]) < rook[cage_axis] < max(king[cage_axis], black[cage_axis]), \
                'no cage in the playing direction'
            knight = sorted((abs(black[0] - rook[0]), abs(black[1] - rook[1]))) == [1, 2]
            proposed = knight and abs(black[cage_axis] - rook[cage_axis]) == 2
            plays_rule_two = chosen == {f'2.{family}2'}
            assert len(chosen) == 1
            count['program plays rule 2'] += plays_rule_two
            count['proposed condition holds'] += proposed
            for rule in chosen:
                count[f'proposed condition holds where the program plays {rule}'] += proposed
            if proposed != plays_rule_two:
                wrong.append(node)
        count['differences'] = len(wrong)
        result[f'2.{family}2'] = dict(sorted(count.items()))
    return result


if __name__ == '__main__':
    report = {'placements': geometry()}
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as stream:
            report['graph source'] = stream.readline().split('\t')[1].strip()
        report['in rule order on the graph'] = graph(sys.argv[1])
    print(json.dumps(report, indent=2))
