"""KRK quarter-board 2.3: the step to a square diagonally next to our king.

Reads the exported graph and checks, at every position where 2.3 is played:

- the rook shares our king's rank or file;
- the legal rook moves to a square diagonally next to our king are exactly
  the moves the program permits, and each is one square long;
- after Black's reply there is a valid quarter cage, or 2.1 applies, or 2.2
  supplies a move; 2.3 is never played a second time.

The cage is written from the definitions in the method document.

    target/release/krk_daniel --quarter graph > target/krk-quarter-graph.tsv
    python3 tools/checks/krk_quarter_step_off_shared_line.py target/krk-quarter-graph.tsv
"""

from collections import Counter, defaultdict
import hashlib
import json
import sys

import chess


def valid_cage(king, rook, black):
    """A quarter cage that does not consist of two times two squares."""
    rook_file, rook_rank = chess.square_file(rook), chess.square_rank(rook)
    black_file, black_rank = chess.square_file(black), chess.square_rank(black)
    if black_file == rook_file or black_rank == rook_rank:
        return False
    files = range(0, rook_file + 1) if black_file < rook_file else range(rook_file, 8)
    ranks = range(0, rook_rank + 1) if black_rank < rook_rank else range(rook_rank, 8)
    if chess.square_file(king) in files and chess.square_rank(king) in ranks:
        return False
    return (len(files), len(ranks)) != (2, 2)


def squares(fen):
    board = chess.Board(fen)
    rook, = board.pieces(chess.ROOK, chess.WHITE)
    return board, board.king(chess.WHITE), rook, board.king(chess.BLACK)


def main(path):
    nodes, edges = {}, defaultdict(list)
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for raw in stream:
            digest.update(raw.replace(b'\r\n', b'\n'))
            fields = raw.decode().rstrip('\r\n').split('\t')
            if fields[0] == 'source':
                source = fields[1]
            elif fields[0] == 'node':
                nodes[fields[1]] = fields[5]
            elif fields[0] == 'edge':
                edges[fields[1]].append((fields[3], fields[4], fields[5], fields[6].split()[0]))
    count = Counter()
    for node, fen in nodes.items():
        if not any(rule == '2.3' for _, _, _, rule in edges[node]):
            continue
        assert all(rule == '2.3' for _, _, _, rule in edges[node])
        board, king, rook, black = squares(fen)
        count['positions where 2.3 is played'] += 1
        assert chess.square_file(king) == chess.square_file(rook) \
            or chess.square_rank(king) == chess.square_rank(rook), fen
        diagonal = {move.uci() for move in board.legal_moves
                    if move.from_square == rook
                    and abs(chess.square_file(move.to_square) - chess.square_file(king)) == 1
                    and abs(chess.square_rank(move.to_square) - chess.square_rank(king)) == 1}
        assert diagonal == {move for move, _, _, _ in edges[node]}, fen
        assert all(chess.square_distance(rook, chess.parse_square(move[2:])) == 1
                   for move in diagonal), fen
        count['2.3 moves'] += len(diagonal)
        count[f'positions with {len(diagonal)} such squares'] += 1
        for _, reply, child, _ in edges[node]:
            assert reply != '-'
            _, next_king, next_rook, next_black = squares(nodes[child])
            rules = {rule.split('(')[0] for _, _, _, rule in edges[child]}
            assert len(rules) == 1 and rules != {'2.3'}, fen
            rule, = rules
            if valid_cage(next_king, next_rook, next_black):
                assert rule[0] in '345', fen
                count['after the reply: a valid quarter cage'] += 1
            else:
                assert rule in ('2.1', '2.2'), fen
                count[f'after the reply: no valid quarter cage, {rule} supplies the move'] += 1
    print(json.dumps({'source': source, 'graph sha256': digest.hexdigest(),
                      **dict(sorted(count.items()))}, indent=2))


if __name__ == '__main__':
    main(sys.argv[1])
