"""Check the constructive chase measure against one round of the written rules.

Reflect and transpose the initial board to put Black one file right and two
ranks above the queen. Every knight-distance orientation has this form.
"""
from collections import Counter

import chess

import kqk_knight_document_model as model


def coordinates(square):
    return chess.square_file(square), chess.square_rank(square)


def countdown(white, queen, black):
    if model.final_cage(white, queen, black):
        return 0
    cage = model.cage(white, queen, black)
    assert cage and model.knight(queen, black)
    king_xy, queen_xy, black_xy = map(coordinates, (white, queen, black))
    gap_sum = sum(abs(b - c) for b, c in zip(black_xy, coordinates(cage.corner)))
    room = []
    for axis, (q, b) in enumerate(zip(queen_xy, black_xy)):
        toward_corner = 1 if b > q else -1
        if abs(b - q) == 1:
            direction = toward_corner
            king_ahead = (king_xy[axis] - q) * toward_corner > 0
        else:
            direction = -toward_corner
        room.append(7 - q if direction == 1 else q)
    return 1 + 16 * gap_sum + 8 * king_ahead + min(room)


def main():
    positions = 0
    branches = Counter()
    for queen in chess.SQUARES:
        file, rank = coordinates(queen)
        if file + 1 > 7 or rank + 2 > 7:
            continue
        black = chess.square(file + 1, rank + 2)
        for white in chess.SQUARES:
            if not model.cage(white, queen, black) or model.final_cage(white, queen, black):
                continue
            board = model.board(white, queen, black)
            board.turn = chess.BLACK
            assert board.is_valid() and any(board.legal_moves)
            before = countdown(white, queen, black)
            positions += 1
            for reply in list(board.legal_moves):
                board.push(reply)
                rule, moves, _ = model.decide("F1", white, queen, reply.to_square)
                assert moves, board.fen()
                for move in moves:
                    board.push_uci(move)
                    assert countdown(*model.squares(board.fen())) < before, (board.fen(), rule)
                    branches[rule] += 1
                    board.pop()
                board.pop()
    print(f"{positions} positions up to symmetry, {sum(branches.values())} reply-and-response pairs.")
    print("Branches by rule:", dict(sorted(branches.items())))


if __name__ == "__main__":
    main()
