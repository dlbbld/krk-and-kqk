"""Check the supplied R2 example paths and the proposed local king instruction.

Run with python-chess. This checks the examples, not the whole revised method.
"""
import chess


def distance(a, b):
    return max(abs(chess.square_file(a) - chess.square_file(b)),
               abs(chess.square_rank(a) - chess.square_rank(b)))


def pieces(board):
    return (board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))),
            board.king(chess.BLACK))


def area(board):
    king, rook, black = pieces(board)
    kx, ky = chess.square_file(king), chess.square_rank(king)
    rx, ry = chess.square_file(rook), chess.square_rank(rook)
    bx, by = chess.square_file(black), chess.square_rank(black)
    if rx == bx or ry == by:
        return None
    files = range(rx) if bx < rx else range(rx + 1, 8)
    ranks = range(ry) if by < ry else range(ry + 1, 8)
    if (kx in files and ky in ranks) or (kx == rx and ky in ranks) or (ky == ry and kx in files):
        return None
    return len(files) * len(ranks)


def smaller_rook_moves(board, before):
    king, rook, _ = pieces(board)
    result = []
    for move in list(board.legal_moves):
        if move.from_square != rook or distance(king, move.to_square) != 1:
            continue
        after = board.copy()
        after.push(move)
        size = area(after)
        if size is not None and size < before:
            result.append(move)
    return result


def r2_moves(board):
    king, rook, black = pieces(board)
    rx, ry = chess.square_file(rook), chess.square_rank(rook)
    bx, by = chess.square_file(black), chess.square_rank(black)
    targets = [chess.square(rx, ry + (1 if by > ry else -1)),
               chess.square(rx + (1 if bx > rx else -1), ry)]
    nearest = min(distance(king, target) for target in targets)
    targets = [target for target in targets if distance(king, target) == nearest]
    king_moves = [move for move in board.legal_moves
                  if move.from_square == king and distance(move.to_square, rook) == 1]
    result = set()
    for target in targets:
        best = min(distance(move.to_square, target) for move in king_moves)
        result.update(move for move in king_moves if distance(move.to_square, target) == best)
    return result


cases = [
    ("8/8/8/4k3/3R4/2K5/8/8 w - - 2 2", "Kc4 Kf5 Kd5"),
    ("8/8/8/5k2/3R4/2K5/8/8 w - - 0 1", "Kc4 Ke5 Kc5 Kf5 Kd5 Kf6 Re4"),
    ("8/8/8/5k2/3R4/2K5/8/8 w - - 0 1", "Kc4 Ke5 Kc5 Ke6 Rd5 Kf6 Kd6"),
    ("8/8/8/5k2/3R4/2K5/8/8 w - - 0 1", "Kc4 Ke5 Kc5 Ke6 Rd5 Ke7 Rd6"),
    ("8/8/8/4k3/8/2KR4/8/8 w - - 2 2", "Rd4 Ke6 Kc4 Ke5 Kc5 Kf5 Kd5 Kf6 Re4"),
    ("8/8/8/4k3/8/2KR4/8/8 w - - 2 2", "Rd4 Kf6 Kc4 Kf5 Kd5 Kf6 Re4"),
    ("8/8/8/4k3/8/2KR4/8/8 w - - 2 2", "Rd4 Kf6 Kc4 Ke5 Kc5 Kf5 Kd5 Kg5 Re4"),
    ("8/8/8/4k3/8/2KR4/8/8 w - - 2 2", "Rd4 Kf5 Kd3 Ke5 Ke3 Ke6 Ke4 Kf6 Rd5"),
]

king_steps = 0
forced_shrinks = 0
for fen, path in cases:
    board = chess.Board(fen)
    assert board.is_valid(), fen
    prior_size = None
    for san in path.split():
        move = board.parse_san(san)
        if board.turn == chess.WHITE and board.piece_type_at(move.from_square) == chess.KING:
            size = area(board)
            if size is not None:
                assert not smaller_rook_moves(board, size), (fen, san, "R1 should act first")
                prior_size = size
            assert move in r2_moves(board), (fen, san, "does not follow R2")
            king_steps += 1
            _, rook_before, black_before = pieces(board)
            rx, ry = chess.square_file(rook_before), chess.square_rank(rook_before)
            bx, by = chess.square_file(black_before), chess.square_rank(black_before)
            facing = [chess.square(rx, ry + (1 if by > ry else -1)),
                      chess.square(rx + (1 if bx > rx else -1), ry)]
            board.push(move)
            king, rook, black = pieces(board)
            if king in facing:
                for reply in list(board.legal_moves):
                    after = board.copy()
                    after.push(reply)
                    assert smaller_rook_moves(after, prior_size), (fen, san, reply.uci(), "no smaller cage")
                    forced_shrinks += 1
        else:
            board.push(move)
    print("PASS", fen, "|", path)
print(f"PASS: {len(cases)} supplied paths, {king_steps} R2 king moves; {forced_shrinks} replies after reaching the orthogonal square all permit a smaller cage.")
