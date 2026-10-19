"""Replay Grok's frozen KRK quarter-board loop and diagnose R3-to-R2 memory.

The selector is hash-pinned and never edited. The optional had_cage=True
probe changes only a copied state for one turn; it is not an adopted method
change or an exhaustive measurement of a corrected implementation.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import chess

SELECTOR_SHA256 = 'e04d0a779f502adbed769d52695dd179ff7c9a785817e2dc0324822cf523fb4b'


def check(snapshot):
    selector = snapshot / 'krk_quarter.py'
    assert hashlib.sha256(selector.read_bytes()).hexdigest() == SELECTOR_SHA256
    report = json.loads((snapshot / 'measure_result.json').read_bytes())
    spec = importlib.util.spec_from_file_location('frozen_grok_krk_quarter', selector)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    board = chess.Board(report['example']['fen'])
    assert board.is_valid()
    state = module.initial_state()
    trace = []
    diagnostic = None

    def replay(step, index):
        nonlocal state, diagnostic
        before = board.fen()
        result = module.resolve(board, state)
        assert result['rule'] == step['rule'], (index, result['rule'], step['rule'])
        choices = {candidate['uci']: candidate for candidate in result['candidates']}
        assert step['uci'] in choices, (index, step['uci'])
        selected = choices[step['uci']]
        move = chess.Move.from_uci(step['uci'])
        assert move in board.legal_moves
        if index == 3:
            assert state['mode'] == 'continue' and state['rule'] == 'R2'
            assert state['had_cage'] is False and module.find_cage(board) is None
            assert module.rule_r2(board, state) == []
            probe_state = copy.deepcopy(state)
            probe_state['had_cage'] = True
            probe = module.resolve(board, probe_state)
            assert probe['rule'] == 'R2'
            assert [candidate['uci'] for candidate in probe['candidates']] == ['c3c2']
            restored = board.copy(stack=False)
            restored.push_uci('c3c2')
            assert module.find_cage(restored) is not None
            diagnostic = {
                'fen': before,
                'original_state': copy.deepcopy(state),
                'original_selected_rule': result['rule'],
                'original_r2_candidates': [],
                'copied_state_probe': {'had_cage': True},
                'probe_rule': probe['rule'],
                'probe_candidates': ['c3c2'],
                'probe_restores_geometric_cage': True,
                'scope': 'One-turn copied-state diagnostic only; original selector and full-run results unchanged.',
            }
        board.push(move)
        state = copy.deepcopy(selected['state'])
        after_white_cage = module.find_cage(board) is not None
        black = chess.Move.from_uci(step['black_uci'])
        assert black in board.legal_moves
        board.push(black)
        assert board.is_valid()
        trace.append({
            'white_move_number': index, 'rule': result['rule'],
            'white_uci': step['uci'], 'black_uci': step['black_uci'],
            'fen_before': before, 'fen_after': board.fen(),
            'cage_after_white': after_white_cage,
            'next_state': copy.deepcopy(state),
        })

    steps = report['example']['steps']
    assert len(steps) == 9
    for index, step in enumerate(steps, 1):
        replay(step, index)
    first = trace[0]
    ninth = trace[8]
    assert first['fen_after'].split()[:4] == ninth['fen_after'].split()[:4]
    assert first['next_state'] == ninth['next_state']
    for index, step in enumerate(steps[1:], 10):
        replay(step, index)
    assert board.is_repetition(3)
    assert diagnostic is not None
    longest = report['cohort_longest_example']
    longest_board = chess.Board(longest['fen'])
    longest_state = module.initial_state()
    for step in longest['steps']:
        result = module.resolve(longest_board, longest_state)
        assert result['rule'] == step['rule']
        choices = {candidate['uci']: candidate for candidate in result['candidates']}
        assert step['uci'] in choices
        move = chess.Move.from_uci(step['uci'])
        assert move in longest_board.legal_moves
        longest_board.push(move)
        longest_state = copy.deepcopy(choices[step['uci']]['state'])
        if step.get('black_uci'):
            reply = chess.Move.from_uci(step['black_uci'])
            assert reply in longest_board.legal_moves
            longest_board.push(reply)
    assert len(longest['steps']) == 15 and longest_board.is_checkmate()
    return {
        'selector_sha256_raw': SELECTOR_SHA256,
        'report_sha256_raw': hashlib.sha256((snapshot / 'measure_result.json').read_bytes()).hexdigest(),
        'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        'reported_loop_replayed_against_frozen_selector': True,
        'all_replayed_moves_legal_and_selected': True,
        'same_board_and_method_state_after_white_moves': [1, 9],
        'third_board_occurrence_verified_after_white_move': 17,
        'threefold_verified_by_python_chess': True,
        'trace': trace,
        'restoration_diagnostic': diagnostic,
        'reported_successful_cohort_example_replayed': True,
        'successful_cohort_example_white_moves': 15,
        'successful_cohort_example_ends_in_checkmate': True,
        'reported_aggregate_counts_independently_rerun': False,
        'no_corrected_selector_full_domain_result_claimed': True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.snapshot)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps({key: value for key, value in result.items() if key != 'trace'}, indent=2))


if __name__ == '__main__':
    main()
