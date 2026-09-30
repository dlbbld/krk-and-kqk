"""Independent checks of proposed Q1 extensions; no controller is modified.

Run: python review/q1_extension_check.py
"""
import chess
import chess.pgn


def transform(square, orientation):
    x, y = chess.square_file(square), chess.square_rank(square)
    if orientation & 1:
        x = 7 - x
    if orientation & 2:
        y = 7 - y
    if orientation & 4:
        x, y = y, x
    return chess.square(x, y)


def start(rank, orientation):
    board = chess.Board(None)
    for square, kind, color in (
        (chess.A1, chess.KING, chess.BLACK),
        (chess.A3, chess.KING, chess.WHITE),
        (chess.square(1, rank - 1), chess.ROOK, chess.WHITE),
    ):
        board.set_piece_at(transform(square, orientation), chess.Piece(kind, color))
    board.turn = chess.WHITE
    assert board.is_valid()
    return board


def verify(rank, orientation, variant):
    board = start(rank, orientation)
    initial = board.fen()
    if variant == 'edge_exception':
        second_rank = rank + 1 if rank < 8 else rank - 1
    elif variant == 'centre_step':
        second_rank = rank + 1 if rank <= 4 else rank - 1
    else:
        raise ValueError(variant)
    route = [chess.square(2, rank - 1), chess.square(2, second_rank - 1), chess.C1]
    game = chess.pgn.Game()
    game.setup(board)
    game.headers['Event'] = 'Experimental Q1 extension: ' + variant
    game.headers['Result'] = '1-0'
    node = game
    for step, target in enumerate(route):
        move = chess.Move(next(iter(board.pieces(chess.ROOK, chess.WHITE))),
                          transform(target, orientation))
        assert move in board.legal_moves, (initial, variant, step, move)
        board.push(move)
        node = node.add_variation(move)
        assert board.is_valid()
        assert not board.is_stalemate()
        replies = list(board.legal_moves)
        assert not any(board.is_capture(m) for m in replies), (initial, variant, step)
        if step < 2:
            assert len(replies) == 1, (initial, variant, step, replies)
            assert not board.is_checkmate()
            board.push(replies[0])
            node = node.add_variation(replies[0])
        else:
            assert board.is_checkmate() and not replies
    return initial, game


def main():
    for variant in ['edge_exception', 'centre_step']:
        roots = set()
        original = set()
        edge_cases = set()
        for rank in range(2, 9):
            for orientation in range(8):
                fen, game = verify(rank, orientation, variant)
                assert fen not in roots
                roots.add(fen)
                if rank >= 3:
                    original.add(fen)
                if rank == 8:
                    edge_cases.add(fen)
                if orientation == 0 and rank in (2, 8):
                    print(game, '\n')
        assert (len(roots), len(original), len(edge_cases)) == (56, 48, 8)
        print(f'{variant}: {len(roots)} verified roots; {len(original)} old, '
              f'{len(roots-original)} new; {len(edge_cases)} far-edge cases; '
              'exactly three White moves; every Black reply forced.')
    # Negative control: the old two-out, one-back sequence fails at B2.
    b = start(2, 0)
    for san in ['Rd2', 'Kb1', 'Rc2']:
        b.push_san(san)
    assert chess.Move.from_uci('b1c2') in b.legal_moves
    assert b.is_capture(chess.Move.from_uci('b1c2'))
    print('Negative control: old sequence on new B2 case allows rook capture.')


if __name__ == '__main__':
    main()
