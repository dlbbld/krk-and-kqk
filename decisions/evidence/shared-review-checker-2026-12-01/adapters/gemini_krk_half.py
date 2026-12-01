"""Adapter: Gemini's frozen KRK half-board selector of 2026-11-30 behind the pilot selector interface.

Coordinator code. It contains no playing rule: every move, rule number, step,
one-move mark, continuation flag and next remembered state is taken from the
frozen selector's get_permitted_moves().
"""
import re

from _load import frozen_from_zip

K = frozen_from_zip('krk_method', 'decisions/evidence/gemini-high-level-2026-11-30/krk-half/review.zip', 'krk_method.py')


def start_memory(board):
    return 'START'


def decide(board, memory):
    options = []
    for candidate in K.get_permitted_moves(board, K.MethodState(memory)):
        step = re.search(r'\((\d+)\)$', candidate.detailed_rule)
        options.append({'move': candidate.move.uci(), 'rule': candidate.rule, 'step': int(step.group(1)) if step else None,
                        'one_move': candidate.is_star_rule, 'expect': 'reply' if candidate.requires_continuation else 'mate',
                        'token': candidate.next_state.mode if candidate.next_state else None})
    return options


def after_reply(board, token):
    return token
