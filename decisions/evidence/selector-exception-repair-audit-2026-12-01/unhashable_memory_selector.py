"""B2: the memory is an ordinary dataclass, which Python cannot hash.

From White Kh6 Ra1 against Kh8 it mates at once with Ra8. From White Kg6 Rf1
against Kh8 it plays Rf2, Rf1 and mates with Rf8. Every move is legal and
both games end in mate; only the form of the memory is wrong.
"""
from dataclasses import dataclass

import chess


@dataclass
class Memory:
    moves_played: int


def start_memory(board):
    return Memory(0)


def after_reply(board, token):
    return Memory(token)


def decide(board, memory):
    rook = board.pieces(chess.ROOK, chess.WHITE).pop()
    if rook == chess.A1:
        return [dict(move='a1a8', rule='T.mate', step=None, one_move=True, expect='mate', token=None)]
    if memory.moves_played >= 2:
        return [dict(move=chess.Move(rook, chess.F8).uci(), rule='T.mate', step=None, one_move=True,
                     expect='mate', token=None)]
    move = 'f1f2' if rook == chess.F1 else 'f2f1'
    return [dict(move=move, rule='T.wait', step=None, one_move=False, expect='reply', token=memory.moves_played + 1)]
