"""Check Grok's frozen cage-knight v4 measurement and preserved v3 result.

Run the measured analyzer's controls, compare small acyclic graphs against
complete-history enumeration, replay supplied lines with the frozen selector,
and compare the received histograms. This does not rerun the full chess domain.
"""
import argparse
import ast
from collections import Counter
import contextlib
import copy
from fractions import Fraction
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import random
import sys

import chess

SELECTOR = '9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6'
HARNESS = '4e27dc145bb577690f63d2926c1a113503ff0348556ebc8039b35326efe7c3ac'
V3_HARNESS = '4968aec13a4761aa3f8de6e577b056497bb147f271fde53019e1626c260db030'
SUMMARY = '5e79f4db4c64abe2b15ea12146f5cb6e1f458d8a2f8b8d88f30f5ca69b16dc72'
V3_SUMMARY = 'ea7f67426453d0ad72056828ff73ae6bfa7e6c49a3e9989cf5bae54c6eac7800'
GEMINI_SUMMARY = '5afcb52377f4ea65e1ae1f2093d59490eee1896944c35dce0d32ab6640a120c7'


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


def analysis_code_unchanged(snapshot):
    def functions(name, digest):
        tree = ast.parse(pinned(snapshot / name, digest).decode('utf-8-sig'))
        return {n.name: ast.dump(n) for n in tree.body if isinstance(n, ast.FunctionDef)}
    old = functions('measure-v3.py', V3_HARNESS)
    new = functions('measure-v4.py', HARNESS)
    for name in ('build_graph', '_expand_white', '_expand_black', 'evaluate_graph', 'main'):
        assert old[name] == new[name], name
    return {'graph_builder_expanders_analyzer_and_aggregate_main_match_v3_ast': True,
            'changed_existing_functions': sorted(name for name in old.keys() & new.keys() if old[name] != new[name])}


def oracle_controls(harness):
    """Independent, path-by-path oracle for small analyzer inputs."""
    rng = random.Random(20261020)

    def oracle(keys, edges, node=0, counts=None):
        counts = Counter() if counts is None else counts.copy()
        counts[keys[node]] += 1
        if counts[keys[node]] >= 3 or not edges[node]:
            return False, None
        lengths = []
        for edge in edges[node]:
            if edge[0] == harness.FAIL:
                return False, None
            if edge[0] == harness.MATE:
                lengths.append(1)
            else:
                ok, length = oracle(keys, edges, edge[1], counts)
                if not ok:
                    return False, None
                lengths.append(1 + length)
        return True, max(lengths)

    passed = 0
    for _ in range(128):
        n = rng.randrange(3, 9)
        keys = [('W', rng.randrange(3)) for _ in range(n)]
        edges = []
        for i in range(n):
            targets = [j for j in range(i + 1, n) if rng.random() < 0.4]
            choices = [(harness.GO, j, (j,), 0) for j in targets]
            if not choices or rng.random() < 0.25:
                choices.append((harness.MATE, None, (i,), 0))
            if rng.random() < 0.1:
                choices.append((harness.FAIL, 'stalemate', (i,), 0))
            edges.append(choices)
        expected_ok, expected_length = oracle(keys, edges)
        with contextlib.redirect_stdout(io.StringIO()):
            actual = harness.evaluate_graph(keys, edges, [0], [1] * n)
        root = actual['roots'][0]
        assert root['ok'] == expected_ok, (keys, edges, root)
        assert root['length'] == expected_length, (expected_length, root)
        assert actual['repetition_complete']
        passed += 1
    return {'small_dag_complete_history_oracle_cases_passed': passed,
            'scope': 'Synthetic graphs with all choices, branch joins, failures and distinct-state repeated boards.'}


def replay(method, example, expected_length):
    board = chess.Board(example['fen'])
    assert board.is_valid()
    state = method.initial_state()
    seen = Counter()
    occurrences = {'white': 0, 'black': 0}
    trace = []

    def count():
        key = tuple(board.fen().split()[:4])
        seen[key] += 1
        side = 'white' if board.turn == chess.WHITE else 'black'
        occurrences[side] = max(occurrences[side], seen[key])
        assert not board.is_repetition(3)
    count()
    for step in example['moves']:
        decision = method.decide(board, state)
        assert decision.status == 'candidates' and decision.rule == step['rule']
        candidates = {c.move.uci(): c for c in decision.candidates}
        assert step['white'] in candidates
        move = chess.Move.from_uci(step['white'])
        assert move in board.legal_moves
        trace.append({'fen': board.fen(), 'rule': decision.rule,
                      'uci': move.uci(), 'candidate_count': len(candidates), 'state': copy.deepcopy(state)})
        state = copy.deepcopy(decision.next_state)
        board.push(move)
        count()
        if step['black'] is not None:
            reply = chess.Move.from_uci(step['black'])
            assert reply in board.legal_moves and not board.is_capture(reply)
            board.push(reply)
            count()
    assert len(trace) == expected_length and board.is_checkmate()
    return {'white_moves': len(trace), 'all_moves_legal_and_selected_under_stated_rule': True,
            'checkmate': True, 'maximum_board_occurrences_by_turn': occurrences,
            'final_halfmove_clock': board.halfmove_clock, 'trace': trace}


def check(snapshot):
    selector = load(snapshot / 'cage_knight.py', 'cage_knight', SELECTOR)
    harness = load(snapshot / 'measure-v4.py', 'frozen_grok_cage_knight_v4', HARNESS)
    summary = json.loads(pinned(snapshot / 'measurement-summary.json', SUMMARY))
    assert summary['hashes']['harness'] == HARNESS
    prior = json.loads(pinned(snapshot / 'measurement-summary-v3.json', V3_SUMMARY))
    gemini = json.loads(pinned(snapshot.parent / 'gemini-stage2/measurement_summary.json', GEMINI_SUMMARY))
    histogram = summary['histogram']
    assert histogram == prior['histogram'] == gemini['measurement']['L_distribution']
    assert sum(histogram.values()) == summary['successes'] == summary['geometric'] == summary['library'] == 144508
    total = sum(int(length) * count for length, count in histogram.items())
    assert total == summary['cohort_total'] == 2242308
    assert Fraction(total, 144508) == Fraction(560577, 36127)
    assert max(map(int, histogram)) == summary['cohort_max'] == 33 and histogram['33'] == 64
    assert summary['complete'] and summary['repetition_checked'] and summary['fifty_checked']
    assert summary['exit_status'] == summary['back_edges'] == summary['failures'] == 0
    with contextlib.redirect_stdout(io.StringIO()) as output:
        harness.run_controls()
    assert 'controls ok' in output.getvalue()
    return {'selector_sha256_raw': SELECTOR, 'harness_v4_sha256_raw': HARNESS,
            'summary_sha256_raw': SUMMARY,
            'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
            'received_harness_controls_reproduced': True,
            'additional_oracle_controls': oracle_controls(harness),
            'v3_v4_analysis_comparison': analysis_code_unchanged(snapshot),
            'v4_longest_line': replay(selector, summary['line']['line'], 33),
            'v3_old_published_line': replay(selector, prior['line']['line'], 20),
            'v3_v4_and_gemini_reported_histograms_equal': True,
            'distribution_arithmetic_passed': True,
            'full_domain_graph_not_received_and_not_rerun': True,
            'production_method_changed': False}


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
