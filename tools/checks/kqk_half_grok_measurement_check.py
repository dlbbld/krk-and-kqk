"""Scoped checks of Grok's frozen half-board measurement; no all-start rerun.

Pin received inputs, reproduce controls, compare finite graph analysis with a
complete-path oracle, force repetition chunk boundaries, enumerate and replay.
"""
import argparse
import ast
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import random
import sys

import chess
import chess.pgn

SELECTOR = 'c77129a7e317573827ecea71d06b94ce9dbb817feacaf57030b06cfaf668bc1b'
HARNESS = '39bb6af6ba61621f6e576defd72d4b851a98b5dbbedcc4fa8d1758294902dab3'
V1 = '80c9ad29a2c02de64b025b9e405db7310455b0b90bdcff3f45a8764cf7bd3508'
SUMMARY = '94e843109a876d2c02761ac81a5ee64c697a68a6f848c78d95caf590b565f9e3'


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


def replay(selector, example):
    game = chess.pgn.read_game(io.StringIO(example['pgn']))
    assert not game.errors and game.headers['FEN'] == example['fen']
    board = game.board()
    memory = selector.Memory()
    counts = Counter({(board.board_fen(), board.turn): 1})
    white_moves = plies = 0
    for node in game.mainline():
        assert node.move in board.legal_moves
        if board.turn:
            label, *state_fields = node.comment.split()
            expected = [f'next={memory.next_rule}', f'dir={memory.direction}',
                        f'corner={memory.corner}']
            assert state_fields == expected, (node.comment, expected)
            matches = [c for c in selector.select_moves(board, memory)
                       if c.uci == node.move.uci() and c.rule == label]
            assert len(matches) == 1, node.comment
            memory = matches[0].state
            white_moves += 1
        board.push(node.move)
        plies += 1
        counts[(board.board_fen(), board.turn)] += 1
        assert not board.is_repetition(3) and not board.can_claim_fifty_moves()
    assert board.is_checkmate() and white_moves == example['white_moves'] == 47
    assert plies == board.halfmove_clock == 93 and max(counts.values()) == 1
    return {'white_moves': white_moves, 'plies': plies, 'checkmate': True,
            'all_candidates_rules_incoming_memory_and_black_replies_match': True,
            'maximum_board_occurrences': max(counts.values()),
            'halfmove_clock': board.halfmove_clock}


def oracle(harness, placements, steps, node, counts=None, done=0):
    """Enumerate complete finite paths, carrying both turns' actual visits."""
    counts = Counter() if counts is None else counts.copy()
    key = (True, placements[node])
    counts[key] += 1
    if counts[key] >= 3 or done >= 50 or not steps[node]:
        return False, None
    maximum = 0
    for kind, _rule, _white, _black, child, black_key in steps[node]:
        if kind == harness.MATE:
            maximum = max(maximum, 1)
            continue
        if kind != harness.PLAY:
            return False, None
        visited = counts.copy()
        visited[(False, black_key)] += 1
        if visited[(False, black_key)] >= 3:
            return False, None
        ok, length = oracle(harness, placements, steps, child, visited, done + 1)
        if not ok:
            return False, None
        maximum = max(maximum, length + 1)
    return True, maximum


def graph_controls(harness):
    rng = random.Random(20261021)
    cases = []
    # Two genuine Black-turn occurrences, then mate; the supplied control
    # named "black second occurrence" has just one live Black-turn visit.
    cases.append(([1, 2, 3], [[harness._play(1, 90)],
                             [harness._play(2, 90)], [harness._mate()]]))
    # Same board integers on opposite turns must remain distinct.
    cases.append(([7, 7], [[harness._play(1, 7)], [harness._mate()]]))
    for _ in range(128):
        size = 8
        placements = [rng.randrange(4) for _ in range(size)]
        steps = []
        for node in range(size):
            choices = []
            for _ in range(rng.randrange(1, 4)):
                if node == size - 1 or rng.random() < .2:
                    choices.append(harness._mate())
                elif rng.random() < .1:
                    choices.append(harness._end(harness.STALEMATE))
                else:
                    choices.append(harness._play(rng.randrange(node + 1, size),
                                                 rng.randrange(4)))
            steps.append(choices)
        cases.append((placements, steps))
    original_width = harness.CHUNK_WIDTH
    comparisons = 0
    try:
        for width in (original_width, 2):
            harness.CHUNK_WIDTH = width
            for placements, steps in cases:
                with redirect_stdout(io.StringIO()):
                    result = harness.analyze(placements, steps)
                for node in range(len(placements)):
                    expected = oracle(harness, placements, steps, node)
                    actual = (node not in result['fail'], result['length'].get(node))
                    assert actual == expected, (width, node, placements, steps, actual, expected)
                    comparisons += 1
    finally:
        harness.CHUNK_WIDTH = original_width
    return {'finite_dag_cases': len(cases), 'root_comparisons': comparisons,
            'chunk_widths': [original_width, 2],
            'both_turns_and_branch_joins_checked': True,
            'genuine_second_black_visit_allowed': True}


def source_comparison(folder):
    before = ast.parse(pinned(folder / 'measure_kqk_v1.py', V1))
    after = ast.parse(pinned(folder / 'measure_kqk.py', HARNESS))
    def functions(tree):
        return {n.name: ast.dump(n, include_attributes=False) for n in tree.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    old, new = functions(before), functions(after)
    unchanged = [name for name in sorted(old.keys() & new.keys()) if old[name] == new[name]]
    assert all(name in unchanged for name in ('count_starts', 'build_domain', 'analyze'))
    return {'v1_to_v2_unchanged_functions': unchanged,
            'v1_to_v2_changed_functions': [n for n in sorted(old.keys() & new.keys())
                                         if old[n] != new[n]],
            'v2_added_functions': sorted(new.keys() - old.keys())}


def check(folder):
    selector = load(folder / 'kqk_half_board.py', 'kqk_half_board', SELECTOR)
    harness = load(folder / 'measure_kqk.py', 'frozen_grok_half_measurement', HARNESS)
    summary = json.loads(pinned(folder / 'measure-summary.json', SUMMARY))
    assert summary['all_starts_succeed'] and summary['failed_starts'] == 0
    assert summary['successful_starts'] == summary['legal_starts'] == 144508
    assert summary['maximum_L'] == 47 and not summary['failure_counts']
    assert summary['mean_L_numerator'] == 2782956
    assert Fraction(summary['mean_L_numerator'], summary['mean_L_denominator']) == Fraction(695739, 36127)
    assert summary['cyclic_nodes'] == summary['white_triple_nodes'] == summary['black_triple_nodes'] == 0
    controls = io.StringIO()
    with redirect_stdout(controls):
        harness.run_controls()
    passed = [line for line in controls.getvalue().splitlines() if line.startswith('control PASS ')]
    assert len(passed) == 12
    total, geometric, library, starts = harness.count_starts()
    assert (total, geometric, library, len(starts)) == (249984, 144508, 144508, 144508)
    return {'selector_sha256_raw': SELECTOR, 'harness_sha256_raw': HARNESS,
            'summary_sha256_raw': SUMMARY, 'full_domain_rerun': False,
            'reported_aggregate_arithmetic_consistent': True,
            'histogram_or_per_start_rows_supplied': False,
            'original_controls_reproduced': passed,
            'source_comparison': source_comparison(folder),
            'graph_controls': graph_controls(harness),
            'enumeration': {'distinct_placements': total, 'geometric_legal': geometric,
                            'library_legal': library, 'disagreements': 0},
            'replay': replay(selector, summary['featured_success'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.input)
    result['checker_sha256_lf'] = hashlib.sha256(
        Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
