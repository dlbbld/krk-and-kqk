"""Control for paired_compare.py: the quarter-board adapter with ONE deliberate alteration at one state.

MUTATION=drop          removes one of several permitted moves at the first state that has more than one;
MUTATION=rule          gives one move another rule number;
MUTATION=continuation  sends one 1.3 move to a different continuation (same move, same rule number).
Coordinator code for testing the comparison only.
"""
import os

import grok_krk_quarter as A

MODE = os.environ['MUTATION']
chosen = {}
start_memory, after_reply = A.start_memory, A.after_reply


def decide(board, memory):
    options = A.decide(board, memory)
    key = (board.board_fen(), memory)
    if isinstance(options, dict) or chosen.get('key', key) != key:
        return options
    if MODE == 'drop' and len({o['move'] for o in options}) > 1:
        chosen['key'] = key
        return options[1:]
    if MODE == 'rule' and options[0]['rule'] == '1.4':
        chosen['key'] = key
        return [dict(options[0], rule='1.3')] + options[1:]
    if MODE == 'continuation' and options[0]['rule'] == '1.3':
        chosen['key'] = key
        fixed, lid = options[0]['token']
        return [dict(options[0], token=(('fixed', A.K.AT_11, A.K.NONE_LOCKS), lid))] + options[1:]
    return options
