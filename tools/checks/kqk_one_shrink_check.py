"""Development experiment: one smallest valid shrink in phase two, then phase three.

Builds each alternative's complete reachable graph from all legal starts using
python-chess, retaining all White ties, Black replies and remembered phases.
The adopted Rust implementation and playing instructions are not modified.
Run: python tools/checks/kqk_one_shrink_check.py
"""
import ast
from historical_scope import require_checkout_source, require_source
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import artifact_identity, executable
from kqk_f4_check import instruction_model, solve


def without_corner_rule():
    path = ROOT / 'tools/checks/review07_check.py'
    tree = ast.parse(path.read_text(encoding='utf-8'))
    functions = [f for f in tree.body if isinstance(f, ast.FunctionDef)]
    count = 0
    for function in functions:
        if function.name == 'expected':
            for item in ast.walk(function):
                if isinstance(item, ast.If) and ast.unparse(item.test) == 'corner(b)':
                    item.test = ast.Constant(False)
                    count += 1
    assert count == 1
    scope = {'chess': chess, 'lru_cache': lru_cache}
    exec(compile(ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[])), str(path), 'exec'), scope)
    return scope['expected']


def main():
    require_checkout_source('296768064c0f1e99', 'kqk one shrink', commit='ce03656')
    source, _ = artifact_identity('queen')
    require_source(source, '296768064c0f1e99', 'kqk one shrink', commit='ce03656')
    scratch = ROOT / 'target/kqk-one-shrink'
    scratch.mkdir(parents=True, exist_ok=True)
    graph = scratch / 'baseline.tsv'
    with graph.open('w', encoding='utf-8') as out:
        subprocess.run([executable('queen'), 'graph'], stdout=out, check=True)
    model = instruction_model()
    expected, board_at = model['expected'], model['board_at']
    black_options, cage, band = model['black_options'], model['cage'], model['band']
    no_corner = without_corner_rule()
    original_nodes, original_edges, roots, original_values, original_rules = [], [], [], [], []
    for row in graph.read_text(encoding='utf-8').splitlines():
        f = row.split('\t')
        if f[0] == 'source':
            assert f[1] == source
        elif f[0] == 'node':
            assert int(f[1]) == len(original_nodes) and f[3] == '0' and f[4] != '-'
            board = chess.Board(f[5])
            state = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False),
                     re.search(r'phase: (.+?) \}', f[6]).group(1))
            original_nodes.append(state)
            original_edges.append([])
            original_values.append(int(f[4]))
            original_rules.append(None)
            if f[2] == '1':
                roots.append(len(original_nodes) - 1)
                assert state[3] == model['initial'](*state[:3])
        elif f[0] == 'edge':
            i = int(f[1])
            label = f[6].split()[0]
            assert original_rules[i] in (None, label)
            original_rules[i] = label
            original_edges[i].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(roots) == 144508
    index = {state: i for i, state in enumerate(original_nodes)}
    assert len(index) == len(original_nodes)
    original_choices = 0
    for i, state in enumerate(original_nodes):
        label, moves = expected(*state)
        assert label == original_rules[i]
        groups = {}
        for white, reply, child in original_edges[i]:
            groups.setdefault(white, []).append((reply, child))
        assert groups.keys() == moves.keys()
        k, q, b, _ = state
        for white, phase in moves.items():
            move = chess.Move.from_uci(white)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            replies, check = black_options(nk, nq, b)
            if not replies:
                assert check and groups[white] == [('-', None)]
            else:
                assert not any(capture for _, capture in replies)
                wanted = {(chess.square_name(b) + chess.square_name(nb), index[(nk, nq, nb, phase)])
                          for nb, _ in replies}
                assert set(groups[white]) == wanted and len(groups[white]) == len(wanted)
            original_choices += 1
        if i % 40000 == 0:
            print(f'Baseline checked: {i}/{len(original_nodes)} states', flush=True)
    assert solve(original_edges, [False] * len(original_nodes)) == original_values
    baseline_roots = [original_values[i] for i in roots]
    starting_states = [original_nodes[i] for i in roots]
    results = {'identity': {
        'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        'runtime_source': source,
        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'instruction_model_sha256': hashlib.sha256((ROOT / 'tools/checks/review07_check.py').read_bytes()).hexdigest(),
    }, 'baseline': {
        'states': len(original_nodes), 'white_choices': original_choices,
        'mating_starts': len(roots), 'longest': max(baseline_roots),
        'mean_longest': sum(baseline_roots) / len(roots), 'phase_three_longest': 23,
    }}
    # Release the baseline graph; every alternative is built afresh, not limited
    # to positions reachable under the adopted method.
    del original_nodes, original_edges, original_values, original_rules, index

    def knight_destinations_without_king(q, b):
        destinations = []
        for d in range(64):
            if d == q or not model['knight'](d, b) or not model['same_side'](q, d, b):
                continue
            dx, dy = abs(d % 8 - q % 8), abs(d // 8 - q // 8)
            if dx and dy and dx != dy:
                continue
            rect = model['rectangle'](d, b)
            if rect and (rect[0][1] - rect[0][0]) * (rect[1][1] - rect[1][0]) > 2:
                destinations.append(d)
        return destinations

    for policy in ('one-shrink', 'one-shrink-guarded-corner', 'one-shrink-any-distance-guarded-corner'):
        guarded = policy.endswith('guarded-corner')
        any_distance = 'any-distance' in policy

        def knight_status(k, q, b):
            if model['knight'](q, b):
                return 'already_at_knight_distance'
            abstract = knight_destinations_without_king(q, b)
            available = {m.to_square for m in board_at(k, q, b).legal_moves if m.from_square == q
                         and model['same_side'](q, m.to_square, b)
                         and model['knight'](m.to_square, b) and cage(k, m.to_square, b) is not None}
            if available:
                return 'knight_move_available'
            if abstract:
                return 'king_obstruction'
            return 'corner_geometry' if model['corner'](b) else 'other_geometry'

        def unavailable_follow_reason(k, q, b):
            abstract = knight_destinations_without_king(q, b)
            available = [m for m in board_at(k, q, b).legal_moves if m.from_square == q
                         and model['same_side'](q, m.to_square, b)
                         and model['knight'](m.to_square, b) and cage(k, m.to_square, b) is not None]
            assert not available
            return 'king_obstruction' if abstract else ('corner_geometry' if model['corner'](b) else 'other_geometry')

        def moves_at(k, q, b, phase):
            if phase == 'Quick' or band(k, q, b):
                return expected(k, q, b, phase)
            if phase == 'BuildCage':
                phase = model['ordinary_phase'](k, q, b)
                if any_distance and phase == 'ReachFinalCage':
                    phase = 'ReachKnightDistance'
            if phase == 'ReachKnightDistance' and model['knight'](q, b) and not any_distance:
                phase = 'ReachFinalCage'
            if phase == 'ReachKnightDistance':
                shrinks = [m for m in board_at(k, q, b).legal_moves
                           if m.from_square == q and model['same_side'](q, m.to_square, b)
                           and cage(k, m.to_square, b) is not None
                           and cage(k, m.to_square, b) < cage(k, q, b)]
                if not shrinks:
                    if any_distance:
                        # A forward skip if no shrink exists, not a phase restart.
                        return moves_at(k, q, b, 'ReachFinalCage')
                    # Do not silently skip an unperformable phase-two task.
                    return 'S1', {}
                smallest = min(cage(k, m.to_square, b) for m in shrinks)
                options = {}
                for move in shrinks:
                    if cage(k, move.to_square, b) != smallest:
                        continue
                    target = band(k, move.to_square, b)
                    options[move.uci()] = ('Mate' if k in target else 'ReachBand') if target else 'ReachFinalCage'
                return 'S1', options
            if phase == 'ReachFinalCage' and guarded and model['corner'](b):
                offsets = sorted((abs(q % 8 - b % 8), abs(q // 8 - b // 8)))
                if offsets != [2, 3]:
                    return no_corner(k, q, b, phase)
            return expected(k, q, b, phase)

        nodes, indices, edges, failed, rules, parents = [], {}, [], [], [], []
        failure_reasons = Counter()
        failure_witnesses = {}
        shrink_choices = 0

        def intern(state, parent=None):
            if state not in indices:
                indices[state] = len(nodes)
                nodes.append(state)
                edges.append([])
                failed.append(False)
                rules.append(None)
                parents.append(parent)
            return indices[state]

        root_ids = [intern((*state[:3], 'ReachKnightDistance')
                           if any_distance and state[3] == 'ReachFinalCage' else state)
                    for state in starting_states]
        cursor = 0
        while cursor < len(nodes):
            k, q, b, phase = nodes[cursor]
            try:
                label, options = moves_at(k, q, b, phase)
            except AssertionError as error:
                label, options = 'Invalid-phase-three-guarantee', {}
                reason = str(error.args[0][0]) if error.args and isinstance(error.args[0], tuple) else str(error)
                failure_reasons[reason] += 1
                failure_witnesses.setdefault(reason, cursor)
            rules[cursor] = label
            if not options:
                failed[cursor] = True
                if label == 'S1':
                    failure_reasons['No valid shrink'] += 1
                    failure_witnesses.setdefault('No valid shrink', cursor)
            board = board_at(k, q, b)
            legal = {m.uci() for m in board.legal_moves}
            for white, following in options.items():
                assert white in legal
                if label == 'S1':
                    shrink_choices += 1
                move = chess.Move.from_uci(white)
                nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
                replies, check = black_options(nk, nq, b)
                if not replies:
                    if not check:
                        failed[cursor] = True
                        failure_reasons['Stalemate'] += 1
                        failure_witnesses.setdefault('Stalemate', cursor)
                    edges[cursor].append((white, '-', None))
                for nb, capture in replies:
                    reply = chess.square_name(b) + chess.square_name(nb)
                    if capture:
                        failed[cursor] = True
                        failure_reasons['Queen capture'] += 1
                        failure_witnesses.setdefault('Queen capture', cursor)
                        edges[cursor].append((white, reply, None))
                    else:
                        child = intern((nk, nq, nb, following), (cursor, white, reply))
                        edges[cursor].append((white, reply, child))
            cursor += 1
            if cursor % 30000 == 0:
                print(f'{policy}: built {cursor}/{len(nodes)} reachable states', flush=True)
        values = solve(edges, failed)
        active = [rule in ('F1', 'F2', 'F3', 'F4', 'Invalid-phase-three-guarantee') for rule in rules]
        phase_values = solve(edges, failed, active=active)
        successful = [values[i] for i in root_ids if values[i] is not None]
        deltas = Counter(values[i] - old for i, old in zip(root_ids, baseline_roots) if values[i] is not None)
        shrink_replies = Counter(rules[child] for i, label in enumerate(rules) if label == 'S1'
                                 for _, _, child in edges[i] if child is not None)
        before_black = Counter()
        after_black = Counter()
        obstruction_witnesses = {}
        for i, label in enumerate(rules):
            if label != 'S1':
                continue
            k, q, b, _ = nodes[i]
            for white in {w for w, _, _ in edges[i]}:
                nq = chess.Move.from_uci(white).to_square
                category = 'final_cage' if band(k, nq, b) else knight_status(k, nq, b)
                before_black[category] += 1
            for white, reply, child in edges[i]:
                if child is not None:
                    nk, nq, nb, _ = nodes[child]
                    category = 'final_cage' if band(nk, nq, nb) else knight_status(nk, nq, nb)
                    after_black[category] += 1
                    if category in ('king_obstruction', 'corner_geometry', 'other_geometry'):
                        obstruction_witnesses.setdefault(category, child)
        f4_replies = Counter(rules[child] for i, label in enumerate(rules) if label == 'F4'
                             for _, _, child in edges[i] if child is not None)
        f4_reasons = Counter()
        f4_witnesses = {}
        for i, label in enumerate(rules):
            if label == 'F4':
                reason = unavailable_follow_reason(*nodes[i][:3])
                f4_reasons[reason] += 1
                f4_witnesses.setdefault(reason, i)

        def witness(i):
            path = []
            start = i
            while parents[start] is not None:
                parent, white, reply = parents[start]
                path.append((parent, white, reply))
                start = parent
            board = board_at(*nodes[start][:3])
            tokens = []
            for parent, white, reply in reversed(path):
                tokens.append(board.san(chess.Move.from_uci(white)))
                board.push_uci(white)
                tokens.append(board.san(chess.Move.from_uci(reply)))
                board.push_uci(reply)
            return {'start_fen': board_at(*nodes[start][:3]).fen(), 'moves': tokens,
                    'at_fen': board.fen(), 'remembered_phase': nodes[i][3]}

        def mating_witness(start, name):
            game = chess.pgn.Game()
            board = board_at(*nodes[start][:3])
            game.setup(board)
            game.headers['Event'] = 'Development one-shrink experiment'
            game.headers['Date'] = '2026.10.10'
            game.headers['White'] = policy
            game.headers['Black'] = 'Longest permitted continuation'
            game.headers['Result'] = '1-0'
            game.comment = f'Remembered phase: {nodes[start][3]}; bound: {values[start]} White moves.'
            cursor, node, turns = start, game, 0
            while True:
                white, reply, child = max(edges[cursor], key=lambda e: values[e[2]] if e[2] is not None else 0)
                move = chess.Move.from_uci(white)
                assert move in board.legal_moves
                node = node.add_variation(move)
                node.comment = rules[cursor]
                board.push(move)
                turns += 1
                if reply != '-':
                    move = chess.Move.from_uci(reply)
                    assert move in board.legal_moves and not board.is_capture(move)
                    node = node.add_variation(move)
                    board.push(move)
                if child is None:
                    assert board.is_checkmate()
                    break
                assert values[child] < values[cursor]
                cursor = child
            assert turns == values[start]
            path = ROOT / 'decisions/evidence' / f'kqk-{policy}-{name}.pgn'
            path.write_text(str(game) + '\n', encoding='utf-8')
            return {'fen': board_at(*nodes[start][:3]).fen(), 'white_moves': turns, 'file': path.name}

        data = {
            'states': len(nodes), 'white_choices': sum(len({w for w, _, _ in group}) for group in edges),
            'reply_edges': sum(map(len, edges)), 'mating_starts': len(successful),
            'failing_starts': len(root_ids) - len(successful),
            'longest_among_successful_starts': max(successful, default=None),
            'mean_longest_among_successful_starts': sum(successful) / len(successful) if successful else None,
            'phase_three_longest_among_resolved_states': max((v for i, v in enumerate(phase_values)
                                                            if active[i] and v is not None), default=None),
            'phase_three_unresolved_states': sum(active[i] and v is None for i, v in enumerate(phase_values)),
            'failure_reasons': dict(failure_reasons),
            'failure_witnesses': {reason: witness(i) for reason, i in failure_witnesses.items()},
            'shrink_states': rules.count('S1'), 'shrink_choices': shrink_choices,
            'after_shrink_reply_rules': dict(shrink_replies), 'after_f4_reply_rules': dict(f4_replies),
            'after_shrink_before_black_knight_status_white_choices': dict(before_black),
            'after_shrink_and_black_knight_status_reply_edges': dict(after_black),
            'unavailable_knight_distance_witnesses': {reason: witness(i) for reason, i in obstruction_witnesses.items()},
            'f4_unavailable_follow_reasons_states': dict(f4_reasons),
            'f4_unavailable_follow_witnesses': {reason: witness(i) for reason, i in f4_witnesses.items()},
            'start_longest_delta_counts_for_successful_starts': dict(sorted(deltas.items())),
        }
        if not data['failing_starts']:
            assert not any(failed) and all(v is not None for v in values)
            assert all(rule in ('F1', 'F2', 'F3') for rule in f4_replies)
            longest = max(root_ids, key=lambda i: values[i])
            largest_cost_slot = max(range(len(root_ids)), key=lambda slot: values[root_ids[slot]] - baseline_roots[slot])
            data['longest_witness'] = mating_witness(longest, 'longest')
            data['largest_cost_witness'] = mating_witness(root_ids[largest_cost_slot], 'largest-cost')
            data['largest_cost_witness']['baseline_white_moves'] = baseline_roots[largest_cost_slot]
            data['largest_cost_witness']['increase'] = max(deltas)
            data['shorter_starts'] = sum(n for delta, n in deltas.items() if delta < 0)
            data['unchanged_starts'] = deltas[0]
            data['longer_starts'] = sum(n for delta, n in deltas.items() if delta > 0)
        results[policy] = data
        print(policy, json.dumps(data, sort_keys=True), flush=True)
    (ROOT / 'decisions/evidence/kqk-one-shrink-results.json').write_text(
        json.dumps(results, indent=2, sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
