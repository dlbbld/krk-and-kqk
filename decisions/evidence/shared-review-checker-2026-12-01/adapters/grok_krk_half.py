"""Adapter: Grok's frozen KRK half-board program of 2026-11-30 behind the pilot selector interface.

Coordinator code. It contains no playing rule: every move, rule number,
one-move mark, stated ending and remembered value is taken from the frozen
program's evaluate().
"""
import chess

from _load import frozen

K = frozen('krk_half', 'decisions/evidence/grok-high-level-2026-11-30/krk-half/workspace/krk_half.py')


def start_memory(board):
    return K.BEGIN


def decide(board, memory):
    wk, bk = board.king(chess.WHITE), board.king(chess.BLACK)
    wr = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    result = K.evaluate(wk, wr, bk, memory)
    if result['bads']:
        tag, rule = result['bads'][0]
        return {'gap': rule, 'reason': tag}
    return [{'move': K.uci(wk if mover == 'K' else wr, dest), 'rule': rule, 'step': step,
             'one_move': rule in K.STAR, 'expect': 'mate' if kind == K.CLAIM else 'reply', 'token': nxt}
            for dest, mover, rule, step, nxt, kind in result['moves']]


def after_reply(board, token):
    return token
