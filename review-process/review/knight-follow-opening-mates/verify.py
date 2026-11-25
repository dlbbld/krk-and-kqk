"""Check the opening phase with python-chess and the saved L and O graph exports.

Usage: python verify.py reading-l.tsv reading-o.tsv
"""
from collections import Counter
from itertools import permutations
import sys

import chess


def board(king, queen, black, turn):
    result = chess.Board(None)
    for square, piece in ((king, 'K'), (queen, 'Q'), (black, 'k')):
        result.set_piece_at(square, chess.Piece.from_symbol(piece))
    result.turn = turn
    return result


def family(king, queen, black):
    """Classify the final board relative to the edge along which the queen checks."""
    if chess.square_distance(queen, black) == chess.square_distance(queen, king) == 1:
        return 'guarded contact'
    for along, across in ((chess.square_rank, chess.square_file),
                          (chess.square_file, chess.square_rank)):
        if across(black) not in (0, 7) or across(queen) != across(black):
            continue
        assert abs(across(king) - across(black)) == 2
        offset = along(king) - along(black)
        if offset == 0:
            return 'opposition'
        assert abs(offset) == 1
        if along(black) in (0, 7):
            return 'offset at corner'
        assert along(queen) - along(black) == -2 * offset
        return 'offset away from corner'
    raise AssertionError((king, queen, black))


def opening_mates():
    terminal = {}
    for king, queen, black in permutations(chess.SQUARES, 3):
        position = board(king, queen, black, chess.BLACK)
        if position.is_valid() and position.is_checkmate():
            terminal[king, queen, black] = family(king, queen, black)
    black_squares = {black for _, _, black in terminal}
    assert all(chess.square_file(s) in (0, 7) or chess.square_rank(s) in (0, 7)
               for s in black_squares)
    starts = set()
    corner_starts = set()
    total = only_offset = 0
    families = Counter()
    for king, queen, black in permutations(chess.SQUARES, 3):
        position = board(king, queen, black, chess.WHITE)
        if not position.is_valid():
            continue
        total += 1
        if black not in black_squares:
            continue
        available = set()
        for move in position.legal_moves:
            after = ((king, move.to_square, black) if move.from_square == queen
                     else (move.to_square, queen, black))
            if after in terminal:
                assert move.from_square == queen
                available.add(terminal[after])
                families[terminal[after]] += 1
                if (chess.BB_SQUARES[black] & chess.BB_CORNERS
                        and abs(chess.square_file(move.to_square) - chess.square_file(black)) == 1
                        and abs(chess.square_rank(move.to_square) - chess.square_rank(black)) == 1):
                    assert terminal[after] == 'guarded contact'
                    corner_starts.add(position.board_fen())
        if available:
            starts.add(position.board_fen())
            only_offset += available == {'offset away from corner'}
    print('Legal starts, mate starts, only off-corner offset:', total, len(starts), only_offset)
    print('Mating moves by family:', dict(families))
    print('Guarded diagonal corner mate starts:', len(corner_starts))
    return starts, corner_starts


def overlay(path, mates, require_no_return=False):
    values, early, reached_from_start, incoming = {}, set(), set(), set()
    with open(path, encoding='utf-8') as graph:
        for line in graph:
            fields = line.rstrip().split('\t')
            if fields[0] == 'source':
                print('Patched identity:', fields[1])
            elif fields[0] == 'node':
                _, node, root, failed, value, fen, _ = fields
                assert failed == '0' and value != '-'
                placement = fen.split()[0]
                play_on = root == '1' and placement not in mates
                if root == '1':
                    values[placement] = int(value) if play_on else 1
            elif fields[0] == 'edge':
                _, parent, _, _, _, child, label = fields
                assert parent == node
                if child == '-' and label.startswith(('1.', '2.')):
                    early.add(parent)
                elif child != '-':
                    incoming.add(child)
                    if play_on:
                        reached_from_start.add(child)
    assert len(values) == 144508 and mates <= values.keys()
    if require_no_return:
        assert not early & incoming
    print(path, 'max, mean:', max(values.values()), sum(values.values()) / len(values))
    print('Early mating states reached directly from a continuing start:',
          len(early & reached_from_start))
    return values


if __name__ == '__main__':
    mates, corners = opening_mates()
    assert overlay(sys.argv[1], mates) == overlay(sys.argv[2], mates, require_no_return=True)
    overlay(sys.argv[2], corners, require_no_return=True)
