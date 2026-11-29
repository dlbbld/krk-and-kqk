"""KRK quarter-board rules 3.3 Approach and 3.4 King waiting move, read from the document.

Wording of 2026-11-29: the approach comes first with its own condition, and
the king waiting move is described by the opposition. The reading below is
written from the playing instructions. It is compared with the program's
exported graph, whose labels still carry the earlier numbers: the program's
"3.4 Approach" is the document's 3.3, and its "3.3 King waiting move" is the
document's 3.4.

    python3 review-process/review/quarter_board_king_rules_check.py target/krk-quarter-graph.tsv
"""

from collections import Counter, defaultdict
import json
import sys

import chess

PROGRAM_TO_DOCUMENT = {'3.4': '3.3', '3.3': '3.4'}


def pieces(board):
    rook, = board.pieces(chess.ROOK, chess.WHITE)
    return board.king(chess.WHITE), rook, board.king(chess.BLACK)


def shrink_targets(rook, black):
    """The two squares next to the rook towards the quarter cage's corner."""
    file_step = 1 if chess.square_file(black) > chess.square_file(rook) else -1
    rank_step = 1 if chess.square_rank(black) > chess.square_rank(rook) else -1
    return (chess.square(chess.square_file(rook) + file_step, chess.square_rank(rook)),
            chess.square(chess.square_file(rook), chess.square_rank(rook) + rank_step))


def opposition(king, black):
    """The kings share a rank or file with one square between them."""
    files = abs(chess.square_file(king) - chess.square_file(black))
    ranks = abs(chess.square_rank(king) - chess.square_rank(black))
    return (files, ranks) in ((0, 2), (2, 0))


def document(board):
    """Rule number and permitted king destinations once 3.1 and 3.2 supply no move."""
    king, rook, black = pieces(board)
    moves = [move.to_square for move in board.legal_moves if move.from_square == king]
    targets = shrink_targets(rook, black)
    # 3.3: king distance two from both king shrink targets.
    if all(chess.square_distance(king, target) == 2 for target in targets):
        along_rank = {t for t in moves if chess.square_rank(t) == chess.square_rank(king)
                      and chess.square_file(t) == chess.square_file(rook)}
        along_file = {t for t in moves if chess.square_file(t) == chess.square_file(king)
                      and chess.square_rank(t) == chess.square_rank(rook)}
        return '3.3', along_rank | along_file
    # 3.4: out of opposition to the square next to the rook, otherwise into opposition.
    if opposition(king, black):
        return '3.4', {t for t in moves if chess.square_distance(t, rook) == 1}
    return '3.4', {t for t in moves if opposition(t, black)}


def check(path):
    nodes, edges = {}, defaultdict(list)
    with open(path) as stream:
        source = stream.readline().split('\t')[1].strip()
        stream.readline()
        for text in stream:
            fields = text.rstrip('\n').split('\t')
            if fields[0] == 'node':
                nodes[fields[1]] = fields[5]
            elif fields[0] == 'edge':
                edges[fields[1]].append((fields[3], fields[6].split()[0]))
    count = Counter()
    for node, found in edges.items():
        rules = {rule for _, rule in found}
        if not rules & set(PROGRAM_TO_DOCUMENT):
            continue
        program_rule, = rules
        board = chess.Board(nodes[node])
        king, rook, black = pieces(board)
        rule, destinations = document(board)
        assert rule == PROGRAM_TO_DOCUMENT[program_rule], nodes[node]
        program = {chess.parse_square(move[2:]) for move, _ in found}
        assert all(chess.parse_square(move[:2]) == king for move, _ in found)
        assert destinations == program, (nodes[node], rule)
        count[f'document {rule}: positions'] += 1
        count[f'document {rule}: positions with {len(destinations)} permitted moves'] += 1
        if rule == '3.4':
            targets = shrink_targets(rook, black)
            near = [t for t in targets if chess.square_distance(king, t) == 1]
            assert len(near) == 1 and chess.square_distance(near[0], black) == 1
            # The explanation: Black's king is diagonally next to the rook.
            assert chess.square_distance(black, rook) == 1
            assert chess.square_file(black) != chess.square_file(rook)
            assert chess.square_rank(black) != chess.square_rank(rook)
            if opposition(king, black):
                count['document 3.4: kings in opposition'] += 1
                # The explanation: the attacked target lies between the kings.
                assert chess.square_distance(near[0], king) == 1
                assert near[0] == (king + black) // 2
            else:
                count['document 3.4: kings not in opposition'] += 1
    return {'source': source, **dict(sorted(count.items()))}


if __name__ == '__main__':
    print(json.dumps(check(sys.argv[1]), indent=2))
