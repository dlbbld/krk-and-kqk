"""Reproduce the frozen Grok quarter measurement, without author code.

Raw sources are pinned. Small controls also exercise the actual DAG analyzer,
not only the separate history evaluator used by the reviewer's controls.
Use --full for a fresh graph, all-start analysis and full mechanics comparison.
"""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import sys

import chess

SOURCE = 'ce97ad5b379cf8304b9d819f7480d4a0fcae35be77f9ce3d0ef244b3c632ca50'
HARNESS = 'd7eee7b0d93ac5603cecdac9faef88b860099cb12908d4d64a91696c484df475'


def load(name, path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def analyzer_controls(h):
    """Compare the production DAG routine with a path-local toy oracle."""
    original = h.replay_line
    h.replay_line = lambda start, moves, idx, keys: {
        'white_moves': len(moves), 'final_checkmate': True}
    count = 0

    def case(boards, branches):
        nonlocal count
        keys = [(h.pack(0, 1, 10 + b), h.FRESH if i == 0 else
                 (None, ('rule', str(i)))) for i, b in enumerate(boards)]
        graph = {}
        for i, choices in enumerate(branches):
            edges = []
            for branch in choices:
                tag = branch[0]
                if tag == 'M':
                    edges.append(('M', 'toy', 'a1a2', 0))
                elif tag == 'B':
                    edges.append(('B', 'toy', 'a1a2', h.pack(0, 1, 30 + branch[1]),
                                  tuple((0, -1, None) if child is None else
                                        (0, keys[child][0], keys[child][1])
                                        for child in branch[2])))
                else:
                    edges.append((tag, 'toy', 'a1a2', 0))
            graph[keys[i]] = ('OK', tuple(edges)) if edges else ('E',)

        def walk(i, wc, bc, depth):
            wc = wc.copy(); wc[boards[i]] += 1
            if wc[boards[i]] >= 3 or depth >= 50 or not branches[i]:
                return False, None
            lengths = []
            for branch in branches[i]:
                if branch[0] == 'M':
                    lengths.append(depth + 1)
                elif branch[0] == 'B':
                    nb = bc.copy(); nb[branch[1]] += 1
                    if nb[branch[1]] >= 3 or not branch[2]:
                        return False, None
                    for child in branch[2]:
                        if child is None:
                            return False, None
                        ok, length = walk(child, wc, nb, depth + 1)
                        if not ok:
                            return False, None
                        lengths.append(length)
                else:
                    return False, None
            return True, max(lengths)

        expected = walk(0, Counter(), Counter(), 0)
        reachable = {0}
        pending = [0]
        while pending:
            for branch in branches[pending.pop()]:
                if branch[0] == 'B':
                    for child in branch[2]:
                        if child is not None and child not in reachable:
                            reachable.add(child); pending.append(child)
        graph = {keys[i]: graph[keys[i]] for i in sorted(reachable)}
        got = h.analyse([keys[0][0]], graph, lambda _: None)
        assert got['all_succeed'] == expected[0], (boards, branches, expected, got)
        if expected[0]:
            assert got['max_L'] == expected[1]
        count += 1

    try:
        case([0, 0], [[('B', 0, [1])], [('M',)]])
        case([0, 0, 0], [[('B', 0, [1])], [('B', 1, [2])], [('M',)]])
        case([0, 1, 2, 3], [[('B', 0, [1])], [('B', 0, [2])],
                            [('B', 0, [3])], [('M',)]])
        case([0, 1, 1, 1, 1], [[('B', 0, [1, 3])], [('B', 1, [2])],
                              [('M',)], [('B', 2, [4])], [('M',)]])
        for tag in ['S', 'I']:
            case([0], [[('M',), (tag,)]])
        case([0], [[('M',), ('B', 0, [None])]])
        case([0], [[]])
        for n in [50, 51]:
            case(list(range(n)), [[('B', i, [i + 1])] for i in range(n - 1)] + [[('M',)]])
        rng = random.Random(20261021)
        for _ in range(250):
            n = rng.randrange(2, 10)
            boards = [rng.randrange(4) for _ in range(n)]
            branches = []
            for i in range(n):
                choices = []
                for _ in range(rng.randrange(1, 4)):
                    if i == n - 1 or rng.random() < .25:
                        choices.append(('M',))
                    else:
                        children = rng.sample(range(i + 1, n), min(n-i-1, rng.randrange(1, 3)))
                        choices.append(('B', rng.randrange(4), children))
                branches.append(choices)
            case(boards, branches)
    finally:
        h.replay_line = original
    return count


def replay(k, line):
    board = chess.Board(line['fen'])
    pos, side = k.parse_fen(line['fen'])
    state = None
    for row in line['plies']:
        assert board.turn == chess.WHITE and board.is_valid()
        decision = k.select(pos, state)
        matches = [c for c in decision.candidates
                   if c.uci == row['white_uci'] and c.rule == row['rule']]
        assert len(matches) == 1
        c = matches[0]
        move = chess.Move.from_uci(c.uci)
        assert move in board.legal_moves and board.san(move) == row['white_san']
        pos = k.apply_move(pos, c.move); state = c.state
        board.push(move)
        if row['black_uci']:
            move = chess.Move.from_uci(row['black_uci'])
            assert move in board.legal_moves and board.san(move) == row['black_san']
            dest = (chess.square_file(move.to_square), chess.square_rank(move.to_square))
            assert dest in k.black_destinations(pos)
            pos = k.apply_black(pos, dest); assert pos is not None
            board.push(move)
        assert not board.is_repetition(3) and not board.can_claim_fifty_moves()
    assert board.is_checkmate() and k.is_checkmate(pos)
    assert board.fen() == line['final_fen'] and len(line['plies']) == 37
    return {'white_moves': 37, 'plies': len(board.move_stack), 'final_fen': board.fen(),
            'all_moves_rules_and_replies_match': True, 'no_draw_claim': True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--full', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    root = repo / 'decisions/evidence/kqk-quarter-independent-2026-10-21/grok-stage2'
    # Windows spawn workers must be able to import the module by its real name.
    sys.path.insert(0, str(root))
    k = load('kqk', root / 'kqk.py', SOURCE)
    h = load('measure_harness', root / 'measure_harness.py', HARNESS)
    received = json.loads((root / 'measure-summary.json').read_text())
    messages = []
    h.run_controls(messages.append)
    controls = analyzer_controls(h)
    hist = {int(n): v for n, v in received['histogram'].items()}
    assert sum(hist.values()) == 144508
    assert sum(n*v for n, v in hist.items()) == 2244404
    assert max(hist) == 37 and hist[37] == 144
    result = {'checker_commit': subprocess.check_output(
        ['git', 'log', '-1', '--format=%H', '--', str(Path(__file__).relative_to(repo))],
        cwd=repo, text=True).strip(),
        'checker_sha256_raw': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'source_sha256_raw': SOURCE, 'harness_sha256_raw': HARNESS,
        'python': sys.version, 'python_chess': chess.__version__,
        'received_controls_reproduced': messages, 'actual_analyzer_oracle_cases': controls,
        'histogram_consistent': True, 'mean_exact': str(Fraction(2244404, 144508)),
        'longest_replay': replay(k, received['line']), 'full_rerun': False}
    if args.full:
        def log(message):
            print(message, flush=True)
            messages.append(message)
        starts = h.method_legal_starts()
        graph = h.build_graph(starts, log)
        measured = h.analyse(starts, graph, log)
        mechanics = h.compare_mechanics(starts, graph, log)
        for name in ['nodes', 'acyclic', 'all_succeed', 'failed_starts', 'max_L', 'sum_L',
                     'histogram', 'draw_checks_complete', 'repetition_possible',
                     'fifty_move_possible', 'queen_loss_edges', 'direct_failures', 'mate_edges']:
            assert measured[name] == received[name], name
        assert measured['line'] == received['line']
        assert mechanics == received['mechanics']
        result['full_rerun'] = True
        result['reproduced'] = {name: measured[name] for name in measured
                                if name not in ['lengths', 'line']}
        result['mechanics'] = mechanics
        result['legal_starts'] = len(starts)
        result['scope_note'] = ('The >=3 repetition groups suffice to exclude threefold; '
                                'chain_worst=1 does not establish that no board is visited twice.')
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('Receiver checks passed; saved', args.output)


if __name__ == '__main__':
    main()
