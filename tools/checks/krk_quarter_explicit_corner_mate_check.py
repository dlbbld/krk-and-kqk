"""Check the proposed explicit corner mate, not the whole KRK method.

Enumerate every legal White-to-move position with Black in a corner and
White's king in edge opposition. The rook may be anywhere. Follow the draft's
one- or three-move recipe, require each intervening Black reply to be unique,
and check mate using python-chess. No production controller is consulted.
"""
from collections import Counter

import chess


def coordinate(square):
    return chess.square_file(square), chess.square_rank(square)


def destinations(king, rook, black):
    kf, kr = coordinate(king)
    rf, rr = coordinate(rook)
    bf, br = coordinate(black)
    if kf == bf:  # phase zero A: kings on a file
        if abs(rf - bf) > 1:
            return [chess.square(rf, br)]
        target_file = bf + (2 if bf == 0 else -2)
        direction = 1 if br == 0 else -1
        wait_rank = rr + direction
        if not 0 <= wait_rank < 8:
            wait_rank = rr - direction
        return [chess.square(target_file, rr),
                chess.square(target_file, wait_rank), chess.square(target_file, br)]
    assert kr == br  # phase zero B: exact rank/file transpose
    if abs(rr - br) > 1:
        return [chess.square(bf, rr)]
    target_rank = br + (2 if br == 0 else -2)
    direction = 1 if bf == 0 else -1
    wait_file = rf + direction
    if not 0 <= wait_file < 8:
        wait_file = rf - direction
    return [chess.square(rf, target_rank),
            chess.square(wait_file, target_rank), chess.square(bf, target_rank)]


def main():
    counts, forced = Counter(), 0
    for black in (chess.A1, chess.H1, chess.A8, chess.H8):
        bf, br = coordinate(black)
        kings = [chess.square(bf, br + (2 if br == 0 else -2)),
                 chess.square(bf + (2 if bf == 0 else -2), br)]
        for king in kings:
            for rook in chess.SQUARES:
                if rook in (king, black):
                    continue
                board = chess.Board(None)
                for square, piece in ((king, chess.Piece(chess.KING, chess.WHITE)),
                                      (rook, chess.Piece(chess.ROOK, chess.WHITE)),
                                      (black, chess.Piece(chess.KING, chess.BLACK))):
                    board.set_piece_at(square, piece)
                if not board.is_valid():
                    continue
                fen = board.fen()
                plan = destinations(king, rook, black)
                for i, target in enumerate(plan):
                    current_rook, = board.pieces(chess.ROOK, chess.WHITE)
                    move = chess.Move(current_rook, target)
                    assert move in board.legal_moves, (fen, i + 1, move.uci())
                    board.push(move)
                    assert board.king(chess.WHITE) == king
                    if i + 1 == len(plan):
                        assert board.is_checkmate(), (fen, 'not mate', board.fen())
                    else:
                        replies = list(board.legal_moves)
                        assert len(replies) == 1, (fen, 'reply not forced', replies)
                        assert not board.is_capture(replies[0]), (fen, 'rook captured')
                        board.push(replies[0])
                        forced += 1
                counts['A' if coordinate(king)[0] == bf else 'B', len(plan)] += 1
    assert counts == {('A', 1): 168, ('A', 3): 48,
                      ('B', 1): 168, ('B', 3): 48}, counts
    print('PASS: all 432 legal corner/opposition starts; rook anywhere.')
    print('336 mate in one; 96 follow the explicit three-move sequence.')
    print(f'All {forced} intermediate Black replies are forced; our king never moves.')
    print('Scope: this draft mating routine only, not a modified full-method verification.')


if __name__ == '__main__':
    main()
