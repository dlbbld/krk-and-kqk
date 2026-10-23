"""Audit Gemini's completed, frozen KRK quarter-board measurement artifacts.

This checks the revised analyzer with synthetic graphs and replays the supplied
chess examples against the unchanged independent selector. It does not rerun
the exhaustive measurement or certify all aggregate counts.
"""
import argparse
import ast
from collections import Counter
import contextlib
from dataclasses import asdict, dataclass
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import random
import re
import sys
import time

import chess
import chess.pgn

HARNESS_SHA256 = '6b39a70772dcfaeeea7a930c0477a36cebe408bc9d1deeba4e7ba36cb4599f5d'
SELECTOR_SHA256 = '89b377d636fc9ef515226b190c2bf42723752394fd56da00c2f497daef0fcbd4'
REPORT_SHA256 = 'ace425be0086ae804eeec4cf002b530512c1a80240dc13c761ce9e59d8eeeaa2'


def pinned(path, expected):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected, ('Different frozen artifact', path)
    return raw


def analyzer(path):
    tree = ast.parse(pinned(path, HARNESS_SHA256).decode('utf-8-sig'))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')

    def assignment(node, name):
        return isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets)

    first = next(i for i, n in enumerate(main.body) if assignment(n, 'VISITING'))
    last = next(i for i, n in enumerate(main.body) if assignment(n, 'mean_L'))
    body = main.body[first:last + 1]
    result = ast.parse('''return {
        'missing_roots': start_missing,
        'rook_lost_roots': start_rook_lost,
        'cycle_roots': start_cycle,
        'twofold_white': start_2fold_w,
        'twofold_black': start_2fold_b,
        'threefold_white': start_3fold_w,
        'threefold_black': start_3fold_b,
        'all_start_maximum': max_L,
        'all_start_mean': mean_L,
    }''').body[0]
    wrapper = ast.parse('def analyze(graph, initial_nodes):\n    pass\n').body[0]
    wrapper.body = body + [result]
    module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0), wrapper], type_ignores=[])
    namespace = {'time': time}
    exec(compile(ast.fix_missing_locations(module), str(path) + ':extracted-analysis', 'exec'), namespace)
    return namespace['analyze']


@dataclass(frozen=True)
class ToyState:
    mode: str
    index: int


def transition(target):
    return (target[0], target[1], 'toy-white', target[3], [(target[2], 0, 'toy-black')])


def terminal(node, code=1):
    return (7, node[1], 'toy-terminal', node[3], [(node[2], code, '')])


def brute_repetitions(graph, root):
    """Enumerate complete toy histories; keep White and Black turn keys apart."""
    found = {'twofold_white': False, 'twofold_black': False,
             'threefold_white': False, 'threefold_black': False}

    def visit(u, whites, blacks):
        whites = whites.copy()
        whites[u[:3]] += 1
        found['twofold_white'] |= whites[u[:3]] >= 2
        found['threefold_white'] |= whites[u[:3]] >= 3
        for K2, R2, _, state, replies in graph[u][2]:
            next_blacks = blacks.copy()
            key = (K2, R2, u[2])
            next_blacks[key] += 1
            found['twofold_black'] |= next_blacks[key] >= 2
            found['threefold_black'] |= next_blacks[key] >= 3
            for k2, code, _ in replies:
                if code == 0:
                    visit((K2, R2, k2, state), whites, next_blacks)
    visit(root, Counter(), Counter())
    return {key: int(value) for key, value in found.items()}


def synthetic_controls(path):
    analyze = analyzer(path)

    def run(graph, root):
        with contextlib.redirect_stdout(io.StringIO()):
            return analyze(graph, [root])

    root = (0, 1, 2, ToyState('START', 0))
    baseline = run({root: ('Toy', 0, [terminal(root)])}, root)
    assert baseline['all_start_maximum'] == 1
    nodes = [root, (3, 1, 4, ToyState('RULE', 1)),
             (0, 1, 2, ToyState('RULE', 2)), (5, 1, 6, ToyState('RULE', 3)),
             (0, 1, 2, ToyState('RULE', 4))]
    graph = {u: ('Toy', 0, [transition(v)]) for u, v in zip(nodes, nodes[1:])}
    graph[nodes[-1]] = ('Toy', 0, [terminal(nodes[-1])])
    triple = run(graph, root)
    assert triple['threefold_white'] == 1, 'The old MH1 example must now be detected.'

    # Exhaustive history enumeration provides an independent oracle for small
    # acyclic graphs, including branch joins and repeated Black-turn boards.
    rng = random.Random(20261020)
    checked = 0
    for _ in range(256):
        nodes = [root] + [(rng.randrange(3), 1, rng.randrange(3), ToyState('RULE', i))
                         for i in range(1, rng.randrange(3, 10))]
        graph = {}
        for i, u in enumerate(nodes):
            targets = [v for v in nodes[i + 1:] if rng.random() < 0.4]
            graph[u] = ('Toy', 0, [transition(v) for v in targets] or [terminal(u)])
        observed = run(graph, root)
        expected = brute_repetitions(graph, root)
        assert all(observed[key] == value for key, value in expected.items()), (expected, observed)
        checked += 1

    failed = run({root: ('Toy', 0, [terminal(root), terminal(root, 3)])}, root)
    assert failed['rook_lost_roots'] == 1
    assert failed['all_start_maximum'] == failed['all_start_mean'] == 1
    try:
        run({root: ('Toy', 0, [transition(root)])}, root)
    except KeyError:
        cycle_error = 'KeyError'
    else:
        raise AssertionError('Expected the still-unfixed cycle reporting defect.')
    return {'baseline': baseline, 'old_mh1_triple_path': triple,
            'small_dag_repetition_oracle_cases_passed': checked,
            'mh2_failure_statistics_still_numeric': failed,
            'mh3_cycle_reporting_still_raises': cycle_error,
            'scope': 'Analyzer controls only. No actual chess failure inferred.'}


def load_selector(path):
    pinned(path, SELECTOR_SHA256)
    spec = importlib.util.spec_from_file_location('frozen_gemini_quarter', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def replay(module, text):
    game = chess.pgn.read_game(io.StringIO(text))
    assert game is not None and not game.errors
    board = game.board()
    assert board.is_valid()
    state = module.MethodState(mode='START')
    repetitions = {'white': 0, 'black': 0}
    seen = Counter()
    trace = []

    def count():
        key = tuple(board.fen().split()[:4])
        seen[key] += 1
        turn = 'white' if board.turn == chess.WHITE else 'black'
        repetitions[turn] = max(repetitions[turn], seen[key])
        assert not board.is_repetition(3)

    count()
    for node in game.mainline():
        move = node.move
        assert move in board.legal_moves
        if board.turn == chess.WHITE:
            selected = module.select_candidates(board, state)
            assert selected.rule == node.comment.strip(), (board.fen(), selected.rule, node.comment)
            assert move in selected.candidates, (board.fen(), move.uci(), selected.rule)
            if selected.rule == 'R2':
                assert state.cage_lost_in_phase3
            trace.append({'fen': board.fen(), 'rule': selected.rule, 'uci': move.uci(),
                          'candidate_count': len(selected.candidates), 'state': asdict(state)})
            state = selected.next_state_by_move[move]
        else:
            assert not board.is_capture(move)
        board.push(move)
        count()
    assert board.is_checkmate()
    return {'white_moves': len(trace), 'checkmate': True,
            'all_moves_legal_and_selected': True, 'maximum_board_occurrences_by_turn': repetitions,
            'threefold_observed': False, 'trace': trace}


def check(snapshot):
    report = pinned(snapshot / 'measurement.md', REPORT_SHA256).decode('utf-8-sig')
    controls = synthetic_controls(snapshot / 'measure_krk.py')
    selector = load_selector(snapshot / 'krk_quarter.py')
    longest_pgn = re.search(r'```pgn\s+(.*?)```', report, re.S).group(1)
    longest = replay(selector, longest_pgn)
    assert longest['white_moves'] == 36
    restoration = replay(selector, '''[SetUp "1"]
[FEN "8/8/8/8/1K6/2R5/8/1k6 w - - 0 1"]

1. Kb3 {R3} Ka1 2. Rc2 {R2} Kb1 3. Rc3 {MR2} Ka1 4. Rc1# {MR1} 1-0
''')
    assert restoration['maximum_board_occurrences_by_turn'] == {'white': 2, 'black': 2}
    task = replay(selector, '''[SetUp "1"]
[FEN "8/8/8/8/8/2R5/8/k1K5 w - - 0 1"]

1. Rc8 {Q1} Ka2 2. Rc3 {Q1} Ka1 3. Ra3# {Q1} 1-0
''')
    assert task['maximum_board_occurrences_by_turn']['white'] == 2
    rows = re.search(r'### Distribution of.*?\n(.*?)\n---', report, re.S).group(1)
    distribution = {}
    for row in rows.splitlines():
        if not re.match(r'\| \d', row):
            continue
        fields = [value.strip() for value in row.strip('|').split('|')]
        for a, b in zip(fields[::2], fields[1::2]):
            if a.isdigit():
                distribution[int(a)] = int(b.replace(',', ''))
    assert len(distribution) == 35 and sum(distribution.values()) == 175168
    total = sum(length * count for length, count in distribution.items())
    assert total == 4371608 and max(distribution) == 36
    return {'harness_sha256_raw': HARNESS_SHA256,
            'selector_sha256_raw': SELECTOR_SHA256, 'report_sha256_raw': REPORT_SHA256,
            'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
            'analyzer_controls': controls, 'longest_reported_line': longest,
            'restoration_twofold_example': restoration, 'mating_task_twofold_example': task,
            'distribution_arithmetic': {'starts': sum(distribution.values()), 'length_sum': total,
                                        'maximum': max(distribution), 'passed': True},
            'reported_aggregate_counts_independently_rerun': False,
            'receiving_assistant_supplied_author_code_or_new_instructions': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.snapshot)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps({key: value if not isinstance(value, dict) else
                      {k: v for k, v in value.items() if k != 'trace'}
                      for key, value in result.items()}, indent=2))


if __name__ == '__main__':
    main()
