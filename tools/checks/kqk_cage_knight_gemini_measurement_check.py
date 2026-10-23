"""Check Gemini's frozen cage-knight measurement, controls and example.

No full-domain rerun is launched. Replay the reported line, inspect the actual
graph analyzer with synthetic controls, and check the ancillary legal-start
claim independently with python-chess. Never change received artifacts.
"""
import argparse
import ast
from collections import Counter, defaultdict
import contextlib
from fractions import Fraction
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys

import chess

SELECTOR = 'e53e96aa0b32bab63f642703ed0e8c91b435434ebef00577a1c0ec9eaff7f97a'
HARNESS = 'a066916f600b1e01a4c84df1017db078485643ad30589d51cfe0cb5844cdd191'
SUMMARY = '5afcb52377f4ea65e1ae1f2093d59490eee1896944c35dce0d32ab6640a120c7'


def pinned(path, digest):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest, path
    return raw


def load(path, name, digest):
    pinned(path, digest)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def primary_analyzer(path):
    """Extract the unchanged production graph-analysis block, not its control evaluator."""
    tree = ast.parse(pinned(path, HARNESS).decode('utf-8-sig'))
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'measure_full_domain')
    first = next(i for i, n in enumerate(function.body)
                 if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
                 and any(isinstance(a, ast.Constant) and isinstance(a.value, str)
                         and a.value.startswith('[2/4]') for a in n.value.args))
    last = next(i for i, n in enumerate(function.body)
                if isinstance(n, ast.Assert) and ast.unparse(n.test) == 'max_l_start is not None')
    wrapper = ast.parse('def analyze(white_transitions, black_transitions, start_nodes, node_failures):\n    pass\n').body[0]
    prefix = ast.parse('seen_white = set(white_transitions)\nfailure_starts_by_type = defaultdict(set)').body
    result = ast.parse('''return {
        'successful_roots': successful_starts,
        'maximum_successful_length': max_l,
        'failures': {name: len(roots) for name, roots in failure_starts_by_type.items()},
        'white_second_occurrences': white_2nd_occurrences,
        'black_second_occurrences': black_2nd_occurrences,
    }''').body
    wrapper.body = prefix + function.body[first:last] + result
    module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0), wrapper], type_ignores=[])
    namespace = {'Counter': Counter, 'defaultdict': defaultdict}
    exec(compile(ast.fix_missing_locations(module), str(path) + ':primary-analysis', 'exec'), namespace)
    return namespace['analyze']


def primary_controls(path):
    analyze = primary_analyzer(path)

    def path_graph(white_places, black_places):
        nodes = [(pid, 1, 2, str(i)) for i, pid in enumerate(white_places)]
        whites, blacks = {}, {}
        for i, (u, v) in enumerate(zip(nodes, nodes[1:])):
            black = (black_places[i], 1, 2, str(i))
            whites[u] = ('Toy', [(*black, 0)])
            blacks[black] = [v]
        whites[nodes[-1]] = ('Toy', [(0, 1, 2, 'TERMINAL', 0)])
        with contextlib.redirect_stdout(io.StringIO()):
            return analyze(whites, blacks, [nodes[0]], {})

    baseline = path_graph([1], [])
    assert baseline['successful_roots'] == 1 and baseline['maximum_successful_length'] == 1
    white_triple = path_graph([3, 4, 3, 5, 3], [10, 11, 12, 13])
    black_triple = path_graph([1, 2, 3, 4], [20, 20, 20])
    assert white_triple['white_second_occurrences'] > 0
    assert black_triple['black_second_occurrences'] > 0
    # The primary analyzer records a second occurrence but does not turn that
    # into a third-occurrence failure. Its result's threefold fields are literal
    # zero. This limitation is not triggered if the measured graph has no second
    # occurrence at all, as this run reports.
    assert white_triple['successful_roots'] == black_triple['successful_roots'] == 1
    assert white_triple['failures'] == black_triple['failures'] == {}
    root = (1, 2, 3, 'start')
    with contextlib.redirect_stdout(io.StringIO()):
        loss = analyze({root: ('Toy', [(0, 1, 2, 'TERMINAL', 0)])}, {}, [root], {root: {'queen_captured'}})
    assert loss['successful_roots'] == 0 and loss['failures'] == {'queen_captured': 1}
    return {'baseline': baseline, 'white_triple_path': white_triple,
            'black_triple_path': black_triple, 'failed_choice_control': loss,
            'scope': 'Actual graph analyzer on abstract synthetic graphs, not legal method positions.',
            'limitation': 'Detected second occurrences are not classified into third-occurrence failures; reported zero second occurrences is necessary for this run\'s exclusion argument.'}


def replay(method, example):
    board = chess.Board(example['fen'])
    assert board.is_valid()
    state = method.MethodState('START')
    seen = Counter()
    trace = []

    def count():
        key = tuple(board.fen().split()[:4])
        seen[key] += 1
        assert seen[key] == 1, ('Repeated board in supplied line', board.fen())
    count()
    for step in example['steps']:
        selected = method.select_candidates(board, state)
        assert selected.rule == step['rule']
        candidates = [board.san(move) for move in selected.candidates]
        assert candidates == step['white_candidates_san']
        move = chess.Move.from_uci(step['white_move_uci'])
        assert move in selected.candidates and move in board.legal_moves
        trace.append({'fen': board.fen(), 'rule': selected.rule, 'mode': state.mode,
                      'uci': move.uci(), 'candidate_count': len(candidates)})
        board.push(move)
        state = method.next_state_after_white_move(board, selected.post_white_mode)
        count()
        if step['black_move_uci'] is not None:
            reply = chess.Move.from_uci(step['black_move_uci'])
            assert reply in board.legal_moves and not board.is_capture(reply)
            board.push(reply)
            count()
    assert len(trace) == 33 and board.is_checkmate()
    return {'white_moves': 33, 'all_rule_labels_candidates_and_moves_match': True,
            'checkmate': True, 'final_halfmove_clock': board.halfmove_clock,
            'second_board_occurrences_on_either_turn': 0, 'trace': trace}


def ancillary_claim(method):
    examined = valid = opposite_check = 0
    for (corner, queen), (_, _, pair) in method.FINAL_CAGE_TABLE.items():
        for black in chess.SQUARES:
            if black in pair or black == queen:
                continue
            for white in chess.SQUARES:
                if white in (queen, black) or method.king_distance(white, black) <= 1:
                    continue
                cage = method.get_cage(white, queen, black)
                if cage is None or cage[0] != corner or cage[1] <= 6:
                    continue
                board = chess.Board(None)
                board.set_piece_at(white, chess.Piece(chess.KING, chess.WHITE))
                board.set_piece_at(queen, chess.Piece(chess.QUEEN, chess.WHITE))
                board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
                board.turn = chess.WHITE
                examined += 1
                valid += board.is_valid()
                opposite_check += bool(board.status() & chess.STATUS_OPPOSITE_CHECK)
    assert examined > 0 and valid == 0 and examined == opposite_check
    return {'geometric_table_only_extra_placements_examined': examined,
            'admissible_white_to_move_starts': valid,
            'already_checking_black': opposite_check,
            'report_claim_of_40_legal_extra_starts_supported': False,
            'scope': 'Validity of the alleged table-only counterexample class, not a run of an alternative selector.'}


def finishing_terminals(method):
    """Check actual mate detection across every legal recognized final-cage placement.

    The full graph uses TERMINAL both for detected mate and for the selector's
    terminal mode. Verify M2's terminal claim independently in this method's
    complete finishing geometry rather than trusting that label alone.
    """
    positions = m2_positions = terminal_moves = 0
    for (_corner, queen), (_, _, pair) in method.FINAL_CAGE_TABLE.items():
        for black in pair:
            for white in chess.SQUARES:
                if white in (queen, black):
                    continue
                board = chess.Board(None)
                board.set_piece_at(white, chess.Piece(chess.KING, chess.WHITE))
                board.set_piece_at(queen, chess.Piece(chess.QUEEN, chess.WHITE))
                board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
                board.turn = chess.WHITE
                if not board.is_valid() or not method.has_final_cage(white, queen, black):
                    continue
                positions += 1
                result = method.select_candidates(board, method.MethodState('CONT_M1'))
                assert result.rule in ('M1', 'M2') and result.candidates
                if result.post_white_mode == 'TERMINAL':
                    assert result.rule == 'M2'
                    m2_positions += 1
                    for move in result.candidates:
                        trial = board.copy(stack=False)
                        trial.push(move)
                        assert trial.is_checkmate(), board.fen()
                        terminal_moves += 1
    assert m2_positions == terminal_moves == 16
    return {'legal_recognized_final_cage_placements_checked': positions,
            'm2_positions_and_terminal_moves_checked': terminal_moves,
            'nonmating_terminal_moves': 0,
            'scope': 'All recognized final-cage White placements with CONT_M1; no full-domain rerun.'}


def check(snapshot):
    method = load(snapshot / 'kqk_cage_knight.py', 'kqk_cage_knight', SELECTOR)
    harness = load(snapshot / 'measure_kqk.py', 'frozen_cage_knight_gemini_harness', HARNESS)
    summary = json.loads(pinned(snapshot / 'measurement_summary.json', SUMMARY))
    assert summary['harness_sha256'].lower() == HARNESS
    with contextlib.redirect_stdout(io.StringIO()):
        controls = harness.run_harness_controls()
    assert controls == summary['controls'] and len(controls) == 9
    primary = primary_controls(snapshot / 'measure_kqk.py')
    report = summary['measurement']
    distribution = {int(length): count for length, count in report['L_distribution'].items()}
    assert sum(distribution.values()) == report['legal_starts_examined'] == 144508
    assert sum(length * count for length, count in distribution.items()) == report['sum_L'] == 2242308
    assert sum(report['initial_rule_distribution'].values()) == 144508
    assert str(Fraction(report['sum_L'], 144508)) == report['mean_L_exact_fraction'] == '560577/36127'
    assert max(distribution) == report['max_L'] == 33
    assert report['white_second_board_occurrences'] == report['black_second_board_occurrences'] == 0
    return {'selector_sha256_raw': SELECTOR, 'harness_sha256_raw': HARNESS,
            'summary_sha256_raw': SUMMARY,
            'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
            'received_nine_history_controls_reproduced': True,
            'primary_analyzer_controls': primary,
            'distribution_arithmetic_passed': True,
            'longest_line': replay(method, report['longest_line_example']),
            'finishing_terminal_claims': finishing_terminals(method),
            'ancillary_alternative_claim': ancillary_claim(method),
            'reported_full_domain_result_independently_rerun': False,
            'production_instructions_or_controller_changed': False}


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
