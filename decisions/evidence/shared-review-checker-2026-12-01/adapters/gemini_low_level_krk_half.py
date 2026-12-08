"""Adapter: Gemini's frozen selector of the instruction-first KRK half-board review of 2026-12-01.

Coordinator code. It contains no playing rule: every move, rule number,
one-move mark, stated ending and next remembered state is taken from the
frozen selector's select_candidates(). The selector already has nearly the
shape of the pilot interface.
"""
import re

from _load import frozen

K = frozen('selector', 'decisions/evidence/gemini-strict-three-2026-12-01/krk-half/initial/selector.py')


def start_memory(board):
    return K.MethodMemory()


def decide(board, memory):
    result = K.select_candidates(board, memory)
    if result.gap is not None:
        return {'gap': result.gap.rule, 'reason': result.gap.reason}
    options, notes = [], []
    for candidate in result.candidates:
        # This selector writes a manoeuvre step as a third number: '2.F5.1' is step 1 of 2.F5.
        step = re.fullmatch(r'(\d+\.[A-Z]?\d+)\.(\d+)', candidate.rule)
        options.append({'move': candidate.uci, 'rule': step.group(1) if step else candidate.rule,
                        'step': int(step.group(2)) if step else None, 'one_move': candidate.starred,
                        'expect': 'mate' if candidate.authorizes_termination else 'reply', 'token': candidate.next_memory})
        notes += [f'{candidate.uci} {flag}' for flag in candidate.compliance_flags if not flag.startswith('DEEP_RED')]
    return {'options': options, 'notes': notes} if notes else options


def after_reply(board, token):
    return token
