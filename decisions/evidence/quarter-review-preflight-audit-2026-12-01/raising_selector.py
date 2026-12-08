"""B1: a selector that raises at one reachable state.

From White Kh6 Ra1 against Kh8 it mates at once with Ra8. From White Kg6 Rf1
against Kh8 it plays Rf2 and Rf1 and then raises where it should mate.
"""
import chess


def start_memory(board):
    return 0


def after_reply(board, token):
    return token


def decide(board, memory):
    rook = board.pieces(chess.ROOK, chess.WHITE).pop()
    if rook == chess.A1:
        return [dict(move='a1a8', rule='T.mate', step=None, one_move=True, expect='mate', token=None)]
    if memory == 2:
        raise KeyError('no entry for this position')
    move = 'f1f2' if memory == 0 else 'f2f1'
    return [dict(move=move, rule='T.wait', step=None, one_move=False, expect='reply', token=memory + 1)]
