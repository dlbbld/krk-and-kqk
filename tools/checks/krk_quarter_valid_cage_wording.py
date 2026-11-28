"""KRK quarter-board: what rules 1.2, 1.3 and 2.2 do to the quarter cage.

Written for the wording proposal in
decisions/experiments-not-adopted-2026-11-23-to-25.md: phase two heading
"build a valid quarter cage", phase two entry "there is no valid quarter
cage", and the heading "Build a valid quarter cage." for rules 1.2 and 2.2.
On 2026-11-28 rule 1.2 received the heading "Connect with a valid quarter
cage" instead: before most of its moves a valid quarter cage already exists.

The cage below is written from the definitions in the method document. It is
evaluated on every legal placement and on every position of the program's
exported graph where rule 1.2, 1.3, 2.2 or 2.3 is played.

    python3 tools/checks/krk_quarter_valid_cage_wording.py target/krk-quarter-graph.tsv
"""

from collections import Counter, defaultdict
import itertools
import json
import sys

import chess


def cages(king, rook, black):
    """All quarter cages of a placement as (corner, files, ranks)."""
    found = []
    rf, rr = chess.square_file(rook), chess.square_rank(rook)
    for cf, cr in ((0, 0), (0, 7), (7, 0), (7, 7)):
        files = range(min(rf, cf), max(rf, cf) + 1)
        ranks = range(min(rr, cr), max(rr, cr) + 1)

        def inside(square):
            return chess.square_file(square) in files and chess.square_rank(square) in ranks
        # Black's king on a square of the block that is not on the rook's rank
        # or file; our king outside the whole block.
        if inside(black) and chess.square_file(black) != rf and chess.square_rank(black) != rr \
                and not inside(king):
            found.append((chess.square(cf, cr), len(files), len(ranks)))
    return found


def describe(king, rook, black):
    found = cages(king, rook, black)
    assert len(found) <= 1
    if not found:
        return 'no quarter cage', None
    corner, files, ranks = found[0]
    if files == 2 and ranks == 2:
        return 'invalid quarter cage', (corner, 4)
    return 'valid quarter cage', (corner, files * ranks)


def connected(king, rook):
    return chess.square_distance(king, rook) == 1


def squares(fen):
    board = chess.Board(fen)
    rook, = board.pieces(chess.ROOK, chess.WHITE)
    return board.king(chess.WHITE), rook, board.king(chess.BLACK)


def placements():
    count = Counter()
    for king, rook, black in itertools.permutations(chess.SQUARES, 3):
        board = chess.Board(None)
        board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
        board.set_piece_at(rook, chess.Piece(chess.ROOK, chess.WHITE))
        board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
        if not board.is_valid():
            continue
        count['legal placements'] += 1
        count[f'placements with {len(cages(king, rook, black))} quarter cages'] += 1
        kind, _ = describe(king, rook, black)
        present = kind in ('no quarter cage', 'invalid quarter cage')
        proposed = kind != 'valid quarter cage'
        count['entry sentences disagree'] += present != proposed
        if connected(king, rook):
            count[f'connected, {kind}'] += 1
    return dict(sorted(count.items()))


def graph(path):
    nodes, edges = {}, defaultdict(list)
    with open(path) as stream:
        source = stream.readline().split('\t')[1].strip()
        stream.readline()
        for text in stream:
            fields = text.rstrip('\n').split('\t')
            if fields[0] == 'node':
                nodes[fields[1]] = (fields[2] == '1', fields[5])
            elif fields[0] == 'edge':
                edges[fields[1]].append((fields[3], fields[4], fields[5], fields[6]))
    count = Counter()
    examples = {}
    for node, (root, fen) in nodes.items():
        king, rook, black = squares(fen)
        before, before_cage = describe(king, rook, black)
        rules = {label.split()[0] for _, _, _, label in edges[node]}
        numbers = {rule.split('(')[0] for rule in rules}
        if numbers & {'2.1', '2.2', '2.3'} and not any('(' in rule and not rule.endswith('(1)')
                                                      for rule in rules):
            # A position where phase two's rules are consulted.
            count['positions where a phase-two rule is played'] += 1
            assert connected(king, rook), fen
            assert before != 'valid quarter cage', fen
            count[f'  of these, {before}'] += 1
        if root and connected(king, rook):
            # Entry at a legal start: phase two is entered exactly without a valid cage.
            in_two = bool(numbers & {'2.1', '2.2', '2.3'})
            assert in_two == (before != 'valid quarter cage'), fen
        for rule in ('1.2', '1.3', '2.2'):
            if rule not in numbers:
                continue
            assert numbers == {rule}
            for move in sorted({move for move, _, _, _ in edges[node]}):
                target = chess.parse_square(move[2:])
                after, after_cage = describe(king, target, black)
                assert connected(king, target), fen
                if rule == '1.3':
                    assert after != 'valid quarter cage', fen
                    count[f'1.3 moves from a position with {before}'] += 1
                    continue
                assert after == 'valid quarter cage', fen
                count[f'{rule} moves'] += 1
                if before != 'valid quarter cage':
                    key = f'{rule} moves from a position with {before}'
                elif after_cage[0] != before_cage[0]:
                    key = f'{rule} moves from a valid quarter cage to one with another corner'
                elif after_cage[1] < before_cage[1]:
                    key = f'{rule} moves from a valid quarter cage to a smaller one, same corner'
                elif after_cage[1] == before_cage[1]:
                    key = f'{rule} moves from a valid quarter cage to one of the same size, same corner'
                else:
                    key = f'{rule} moves from a valid quarter cage to a larger one, same corner'
                count[key] += 1
                examples.setdefault(key, f'{fen} {move}')
    return {'source': source, **dict(sorted(count.items())), 'examples': examples}


if __name__ == '__main__':
    report = {'every legal placement': placements()}
    if len(sys.argv) > 1:
        report['on the graph'] = graph(sys.argv[1])
    print(json.dumps(report, indent=2))
