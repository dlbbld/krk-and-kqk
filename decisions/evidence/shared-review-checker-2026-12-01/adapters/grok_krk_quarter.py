"""Adapter: Grok's frozen KRK quarter-board program of 2026-11-30 behind the pilot selector interface.

Coordinator code. It contains no playing rule: moves, rule numbers and
continuations come from the frozen program's generate(),
continuation_after_white() and child_after_reply(); the remembered value is
its program counter with its lock-square identifier.
"""
import chess

from _load import frozen

K = frozen('krk_quarter', 'decisions/evidence/grok-high-level-2026-11-30/krk-quarter/workspace/krk_quarter.py')
STEP = {K.S32_2: 2, K.S5R_2: 2, K.S5F_2: 2, K.A2_11: 2, K.B2_11: 2, K.A2_21: 2, K.B2_21: 2,
        K.A3_11: 3, K.B3_11: 3, K.A3_21: 3, K.B3_21: 3}


def pieces(board):
    return board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK)


def start_memory(board):
    return K.unpack(K.initial_state(*pieces(board)))[3:]


def decide(board, memory):
    wk, wr, bk = pieces(board)
    pc, lid = memory
    moves, issues = K.generate(wk, wr, bk, pc, lid)
    for kind, rule, quote, step_id in issues:
        if kind in ('gap', 'nomove', 'zero'):
            return {'gap': rule, 'reason': f'{kind} at {step_id}'}
    options = []
    for dest, piece, rule, cont in moves:
        nwk, nwr = (dest, wr) if piece == 0 else (wk, dest)
        fixed = K.continuation_after_white(cont, nwk, nwr, bk, lid)
        step = STEP.get(pc)
        step_id = f'{rule}/{step}' if step and rule not in ('1.1', '2.1') else rule
        options.append({'move': K.uci(wk if piece == 0 else wr, dest), 'rule': rule, 'step': step,
                        'one_move': rule in ('1.1', '2.1') or step_id in K.STARRED,
                        'expect': 'mate' if 'mate' in (cont[0], fixed[0]) else 'reply', 'token': (fixed, lid)})
    return options


def after_reply(board, token):
    fixed, lid = token
    return K.unpack(K.child_after_reply(fixed, lid, *pieces(board)))[3:]
