"""Check Grok's separately frozen restoration rerun and reported witnesses.

Pin the original and revised selectors and the measured harness. Compare all
non-R3 playing code, run the harness's synthetic controls without writing logs,
and independently replay the reported examples. No full-domain rerun or new
adopted playing instruction is implied.
"""
import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys

import chess

ORIGINAL = 'e04d0a779f502adbed769d52695dd179ff7c9a785817e2dc0324822cf523fb4b'
REVISED = '4e11b3fb8ed194b7197f16d4dde73da7e3d5294ef8e1bb337e7b0bee5c31cc7a'
HARNESS = 'ca3c7b0c5ce30e7fd86f79c4ff1840b5311a911a07797358d88ca0396587fd91'
RESULT = '8c8788eab9cb2ebae7b606156edbc6be0181ec78941f25dc6786d39419bc7b63'
ARRIVAL = 'ed533720b7fd98b319abc85f56ce73e64a442549c7578905e12e7e29e2f0d941'


def pinned(path, expected):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, path
    return data


def load(path, name, expected):
    pinned(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def unchanged_other_code(original, revised):
    """Compare executable AST outside the declared R3 and self-check changes."""
    def parts(path):
        tree = ast.parse(path.read_text(encoding='utf-8-sig'))
        # Only the first module statement is documentation in these files.
        assert isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant)
        return tree.body[1:]
    before, after = parts(original), parts(revised)
    assert len(before) == len(after)
    changed = []
    for a, b in zip(before, after):
        if ast.dump(a) != ast.dump(b):
            assert isinstance(a, ast.FunctionDef) and isinstance(b, ast.FunctionDef)
            assert a.name == b.name and a.name in ('rule_r3', 'self_check')
            changed.append(a.name)
    assert set(changed) == {'rule_r3', 'self_check'}, changed
    return changed


def replay(module, fen, steps, expected_mate):
    board = chess.Board(fen)
    assert board.is_valid()
    state = module.initial_state()
    trace = []
    for index, step in enumerate(steps, 1):
        result = module.resolve(board, state)
        assert result['rule'] == step['rule'], (index, result['rule'], step['rule'])
        choices = {candidate['uci']: candidate for candidate in result['candidates']}
        assert step['uci'] in choices, (index, step['uci'])
        move = chess.Move.from_uci(step['uci'])
        assert move in board.legal_moves
        trace.append({'white_move_number': index, 'fen_before': board.fen(),
                      'rule': result['rule'], 'uci': step['uci'], 'state': copy.deepcopy(state)})
        state = copy.deepcopy(choices[step['uci']]['state'])
        board.push(move)
        if step.get('black_uci'):
            reply = chess.Move.from_uci(step['black_uci'])
            assert reply in board.legal_moves and not board.is_capture(reply)
            board.push(reply)
        assert not board.is_repetition(3)
    assert board.is_checkmate() == expected_mate
    return board, state, trace


def controls(harness):
    harness.log = lambda *_args: None  # Synthetic analysis must not alter received logs.
    with contextlib.redirect_stdout(io.StringIO()):
        harness.self_test()
    graph = harness.Graph()
    places = [7, 8, 7, 9, 7]
    nodes = [graph.node(pid, harness.dummy_state(i))[0] for i, pid in enumerate(places)]
    graph.roots = [nodes[0]]
    for i in range(4):
        graph.set_edges(nodes[i], [(1, 0, 1, harness.T_GOTO, nodes[i + 1], 100 + i)])
    graph.set_edges(nodes[4], [(1, 0, 1, harness.T_MATE, -1, -1)])
    graph.analyze()
    assert graph.reasons[nodes[0]] & harness.R_REPEAT
    # Three equal placements in distinct branches are not three occurrences
    # along one line; test that the analyzer preserves path correlation.
    split = harness.Graph()
    root = split.node(1, harness.dummy_state(10))[0]
    leaves = [split.node(7, harness.dummy_state(i))[0] for i in range(11, 14)]
    split.roots = [root]
    split.set_edges(root, [(1, 0, i, harness.T_GOTO, child, 200 + i)
                           for i, child in enumerate(leaves)])
    for leaf in leaves:
        split.set_edges(leaf, [(1, 0, 1, harness.T_MATE, -1, -1)])
    split.analyze()
    assert split.reasons[root] == 0 and split.max_len[root] == 2
    return {'received_harness_self_tests_passed': True,
            'additional_a_b_a_c_a_threefold_detected': True,
            'additional_disjoint_branches_not_misclassified': True,
            'received_logs_not_written': True,
            'scope': 'Synthetic controls, not exhaustive chess coverage.'}


def check(snapshot):
    old_path = snapshot.parent / 'grok-stage2/krk_quarter.py'
    revised_path = snapshot / 'krk_quarter_r3r2.py'
    old = load(old_path, 'frozen_grok_quarter_original', ORIGINAL)
    revised = load(revised_path, 'krk_quarter_r3r2', REVISED)
    changed = unchanged_other_code(old_path, revised_path)
    report = json.loads(pinned(snapshot / 'measure_r3r2_result.json', RESULT))
    assert report['harness_sha256'].lower() == HARNESS
    harness = load(snapshot / 'measure_krk_r3r2.py', 'frozen_grok_restoration_harness', HARNESS)
    analyzer_controls = controls(harness)
    example = report['example']
    board, state, longest = replay(revised, example['fen'], example['steps'], True)
    assert len(longest) == 36 and board.halfmove_clock == 71

    witness_fen = '8/8/8/8/3K4/2R5/8/k7 w - - 0 1'
    first = [{'rule': 'R5', 'uci': 'd4c4', 'black_uci': 'a1b1'},
             {'rule': 'R3', 'uci': 'c4b3', 'black_uci': 'b1a1'}]
    old_board, old_state, _ = replay(old, witness_fen, first, False)
    new_board, new_state, _ = replay(revised, witness_fen, first, False)
    assert old_state['had_cage'] is False and new_state['had_cage'] is True
    assert old.resolve(old_board, old_state)['rule'] == 'R3'
    result = revised.resolve(new_board, new_state)
    assert result['rule'] == 'R2' and [c['uci'] for c in result['candidates']] == ['c3c2']
    completion = first + [
        {'rule': 'R2', 'uci': 'c3c2', 'black_uci': 'a1b1'},
        {'rule': 'MR2', 'uci': 'c2c3', 'black_uci': 'b1a1'},
        {'rule': 'MR1', 'uci': 'c3c1'},
    ]
    _, _, witness = replay(revised, witness_fen, completion, True)

    arrival = json.loads(pinned(snapshot / 'fr_arrival_result.json', ARRIVAL))
    board, state, arrival_trace = replay(old, arrival['start_fen'], arrival['steps'], False)
    assert board.board_fen() == chess.Board(arrival['witness_fen']).board_fen()
    assert state == arrival['witness_state']
    result = old.resolve(board, state)
    assert result['rule'] == 'FR4'
    assert sorted(c['uci'] for c in result['candidates']) == ['g3f3', 'g3g2']
    # The revised selector already diverges at move two: the old arrival
    # witness is therefore not a line of the revised restoration selector.
    board, state, _ = replay(revised, arrival['start_fen'], arrival['steps'][:1], False)
    result = revised.resolve(board, state)
    assert result['rule'] == 'R2' and [c['uci'] for c in result['candidates']] == ['d2e2']
    indicators = report['indicators']
    assert indicators['all_starts_succeed']
    assert indicators['legal_starting_positions_examined'] == indicators['starts_that_mate_under_every_choice_and_reply'] == 175168
    assert indicators['cohort']['sum_L'] == 4371608 and indicators['maximum_L'] == 36
    assert all(value == 0 for value in indicators['failure_counts'].values())
    assert report['complete'] and report['exhaustive']
    assert report['repetition_checked'] and report['fifty_move_checked']
    assert report['clock_audit']['consistent'] and report['clock_audit']['finite_max_arrival'] == 35
    return {'original_selector_sha256_raw': ORIGINAL, 'revised_selector_sha256_raw': REVISED,
            'harness_sha256_raw': HARNESS, 'run_result_sha256_raw': RESULT,
            'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
            'changed_executable_functions_only': changed,
            'harness_controls': analyzer_controls,
            'longest_line': {'white_moves': 36, 'checkmate': True, 'final_halfmove_clock': 71, 'trace': longest},
            'restoration_witness': {'only_new_restoring_candidate': 'c3c2', 'old_had_cage': False,
                                    'revised_had_cage': True, 'completes_in_mate': True, 'trace': witness},
            'original_target_arrival_witness': {'legally_replayed_white_moves': 21,
                                               'last_fen': arrival['witness_fen'], 'selects_fr4': True,
                                               'trace': arrival_trace},
            'revised_selector_rejects_that_line_at_white_move': 2,
            'revised_replacement_move': 'd2e2',
            'reported_aggregate_counts_independently_rerun': False,
            'production_method_modified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.snapshot)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps({key: {k: v for k, v in value.items() if k != 'trace'}
                     if isinstance(value, dict) else value for key, value in result.items()}, indent=2))


if __name__ == '__main__':
    main()
