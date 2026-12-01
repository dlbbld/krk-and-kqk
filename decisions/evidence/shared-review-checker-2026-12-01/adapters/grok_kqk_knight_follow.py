"""Adapter: Grok's frozen KQK Knight Follow program of 2026-11-30 behind the pilot selector interface.

Coordinator code. It contains no playing rule: moves, rule numbers and the
next remembered value come from the frozen program's decide(); the one-move
marks and the rules that require a reply come from its STAR_RULES and
REQUIRES_REPLY tables.
"""
import chess

from _load import frozen

K = frozen('kqk_knight_follow', 'decisions/evidence/grok-high-level-2026-11-30/kqk-knight-follow/workspace/kqk_knight_follow.py')
STATES_MATE = ('0.1', '4.1')


def start_memory(board):
    return K.M_START


def decide(board, memory):
    wk, bk = board.king(chess.WHITE), board.king(chess.BLACK)
    wq = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
    actions, notes, error = K.decide(wk, wq, bk, memory)
    if error is not None:
        return {'gap': error[1], 'reason': f'{error[0]}: {error[2]}'}
    options = [{'move': K.uci(frm, dest), 'rule': rule, 'step': None, 'one_move': rule in K.STAR_RULES,
                'expect': 'mate' if rule in STATES_MATE else 'reply' if rule in K.REQUIRES_REPLY else 'either',
                'token': nxt}
               for frm, dest, rule, kind, nxt in actions]
    # The checker counts several moves and early endings itself; pass the program's other notes on.
    kept = [' '.join(map(str, note)) for note in notes if note[0] not in ('star_multi', 'end_reply', 'claim_not_mate')]
    return {'options': options, 'notes': kept} if kept else options


def after_reply(board, token):
    return token
