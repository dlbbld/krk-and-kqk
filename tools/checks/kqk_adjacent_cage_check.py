"""Development experiment: adjacent-wall C1 and no knight-preparation phase.

All legal starts, all permitted White choices, all legal Black replies.
Playing instructions and adopted Rust implementation are not changed.
Run: python tools/checks/kqk_adjacent_cage_check.py
"""
from historical_scope import require_checkout_source, require_source
from collections import Counter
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
from kqk_one_shrink_check import without_corner_rule


def adjacent_wall(q, b):
    return abs(q % 8 - b % 8) == 1 or abs(q // 8 - b // 8) == 1


def main():
    require_checkout_source('296768064c0f1e99', 'kqk adjacent cage', commit='ce03656')
    identity, _ = artifact_identity('queen')
    require_source(identity, '296768064c0f1e99', 'kqk adjacent cage', commit='ce03656')
    scratch = ROOT / 'target/kqk-adjacent-cage'
    scratch.mkdir(parents=True, exist_ok=True)
    graph = scratch / 'baseline.tsv'
    with graph.open('w', encoding='utf-8') as stream:
        subprocess.run([executable('queen'), 'graph'], stdout=stream, check=True)
    model = instruction_model()
    expected, board_at, cage, band = (model[n] for n in ('expected', 'board_at', 'cage', 'band'))
    no_corner = without_corner_rule()
    nodes, edges, labels, values, root_ids = [], [], [], [], []
    with graph.open(encoding='utf-8') as stream:
        for row in stream:
            f = row.rstrip('\n').split('\t')
            if f[0] == 'source':
                assert f[1] == identity
            elif f[0] == 'node':
                assert int(f[1]) == len(nodes) and f[3] == '0' and f[4] != '-'
                board = chess.Board(f[5])
                state = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False),
                         re.search(r'phase: (.+?) \}', f[6]).group(1))
                nodes.append(state)
                edges.append([])
                labels.append(None)
                values.append(int(f[4]))
                if f[2] == '1':
                    assert state[3] == model['initial'](*state[:3])
                    root_ids.append(len(nodes) - 1)
            elif f[0] == 'edge':
                i = int(f[1])
                label = f[6].split()[0]
                assert labels[i] in (None, label)
                labels[i] = label
                edges[i].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(root_ids) == 144508
    index = {state: i for i, state in enumerate(nodes)}
    choice_count = 0
    for i, (k, q, b, phase) in enumerate(nodes):
        label, choices = expected(k, q, b, phase)
        assert label == labels[i]
        groups = {}
        for white, reply, child in edges[i]:
            groups.setdefault(white, []).append((reply, child))
        assert groups.keys() == choices.keys()
        for white, following in choices.items():
            move = chess.Move.from_uci(white)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            replies, check = model['black_options'](nk, nq, b)
            if not replies:
                assert check and groups[white] == [('-', None)]
            else:
                assert not any(capture for _, capture in replies)
                wanted = {(chess.square_name(b) + chess.square_name(nb), index[(nk, nq, nb, following)])
                          for nb, _ in replies}
                assert set(groups[white]) == wanted and len(groups[white]) == len(wanted)
            choice_count += 1
        if i % 40000 == 0:
            print(f'Baseline checked: {i}/{len(nodes)} states', flush=True)
    assert solve(edges, [False] * len(nodes)) == values
    active = [label in ('F1', 'F2', 'F3', 'F4') for label in labels]
    phase_values = solve(edges, [False] * len(nodes), active=active)
    root_phase_values = solve(edges, [False] * len(nodes), weights=active)
    build_active = [label in ('C1', 'C2', 'C3') for label in labels]
    build_values = solve(edges, [False] * len(nodes), active=build_active)
    positions = [nodes[i][:3] for i in root_ids]
    baseline = [values[i] for i in root_ids]
    results = {'identity': {
        'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        'runtime_source': identity,
        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'instruction_model_sha256': hashlib.sha256((ROOT / 'tools/checks/review07_check.py').read_bytes()).hexdigest(),
        'corner_bypass_helper_sha256': hashlib.sha256((ROOT / 'tools/checks/kqk_one_shrink_check.py').read_bytes()).hexdigest(),
    }, 'baseline': {
        'legal_starts': len(root_ids), 'mating_starts': len(root_ids),
        'longest': max(baseline), 'mean_longest': sum(baseline) / len(baseline),
        'phase_three_longest': max(phase_values),
        'mean_maximum_phase_three_moves_from_starts': sum(root_phase_values[i] for i in root_ids) / len(root_ids),
        'phase_one_longest': max(build_values), 'states': len(nodes), 'white_choices': choice_count,
    }}
    del nodes, edges, labels, values, index, active, phase_values, root_phase_values, build_values

    def prepared(k, q, b):
        return cage(k, q, b) is not None and adjacent_wall(q, b)

    def ordinary(k, q, b):
        target = band(k, q, b)
        if target:
            return 'Mate' if k in target else 'ReachBand'
        return 'ReachFinalCage' if prepared(k, q, b) else 'BuildCage'

    def initial(k, q, b):
        return 'Quick' if model['opposition'](k, b) else ordinary(k, q, b)

    for policy in ('adjacent-c1', 'adjacent-c1-guarded-corner'):
        guarded = policy.endswith('guarded-corner')

        def moves_at(k, q, b, phase):
            if phase == 'Quick' or band(k, q, b):
                return expected(k, q, b, phase)
            if phase == 'BuildCage':
                # Initial entry is checked by initial(). C2/C3 explicitly
                # continue at C1; do not silently recheck the phase entry.
                if phase == 'BuildCage':
                    legal = list(board_at(k, q, b).legal_moves)

                    def result(label, moves, following):
                        options = {}
                        for move in moves:
                            target = band(k, move.to_square, b)
                            options[move.uci()] = ('Mate' if k in target else 'ReachBand') if target else following
                        return label, options

                    builds = [m for m in legal if m.from_square == q and prepared(k, m.to_square, b)]
                    if builds:
                        return result('C1', builds, 'ReachFinalCage')

                    def empty_edge(s):
                        return any((s % 8 == e and k % 8 != e and b % 8 != e)
                                   or (s // 8 == e and k // 8 != e and b // 8 != e) for e in (0, 7))

                    use_corner = model['corner'](q) or empty_edge(q)
                    moves = [m for m in legal if m.from_square == q and model['kingdist'](m.to_square, b) != 1
                             and (model['corner'](m.to_square) if use_corner else empty_edge(m.to_square))]
                    return result('C3' if use_corner else 'C2', moves, 'BuildCage')
            assert phase == 'ReachFinalCage', phase
            if guarded and model['corner'](b):
                if sorted((abs(q % 8 - b % 8), abs(q // 8 - b // 8))) != [2, 3]:
                    return no_corner(k, q, b, phase)
            return expected(k, q, b, phase)

        nodes, indices, edges, failed, labels, parents = [], {}, [], [], [], []
        reasons, examples = Counter(), {}
        prepared_retry_states = 0

        def intern(state, parent=None):
            if state not in indices:
                indices[state] = len(nodes)
                nodes.append(state)
                edges.append([])
                failed.append(False)
                labels.append(None)
                parents.append(parent)
            return indices[state]

        root_ids = [intern((*position, initial(*position))) for position in positions]
        cursor = 0
        while cursor < len(nodes):
            k, q, b, phase = nodes[cursor]
            if phase == 'BuildCage' and prepared(k, q, b):
                prepared_retry_states += 1
            try:
                label, options = moves_at(k, q, b, phase)
            except AssertionError as error:
                label, options = 'Invalid-phase-three-guarantee', {}
                reason = str(error.args[0][0]) if error.args and isinstance(error.args[0], tuple) else str(error)
                reasons[reason] += 1
                examples.setdefault(reason, cursor)
            labels[cursor] = label
            if not options:
                failed[cursor] = True
                if label != 'Invalid-phase-three-guarantee':
                    reason = 'No instructed ' + label + ' move'
                    reasons[reason] += 1
                    examples.setdefault(reason, cursor)
            legal = {m.uci() for m in board_at(k, q, b).legal_moves}
            for white, following in options.items():
                assert white in legal
                move = chess.Move.from_uci(white)
                nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
                replies, check = model['black_options'](nk, nq, b)
                if not replies:
                    if not check:
                        failed[cursor] = True
                        reasons['Stalemate'] += 1
                        examples.setdefault('Stalemate', cursor)
                    edges[cursor].append((white, '-', None))
                for nb, capture in replies:
                    reply = chess.square_name(b) + chess.square_name(nb)
                    if capture:
                        failed[cursor] = True
                        reasons['Queen capture'] += 1
                        examples.setdefault('Queen capture', cursor)
                        edges[cursor].append((white, reply, None))
                    else:
                        child = intern((nk, nq, nb, following), (cursor, white, reply))
                        edges[cursor].append((white, reply, child))
            cursor += 1
            if cursor % 30000 == 0:
                print(f'{policy}: built {cursor}/{len(nodes)} states', flush=True)
        values = solve(edges, failed)
        active = [label in ('F1', 'F2', 'F3', 'F4', 'Invalid-phase-three-guarantee') for label in labels]
        phase_values = solve(edges, failed, active=active)
        phase_from_roots = solve(edges, failed, weights=active)
        build_active = [label in ('C1', 'C2', 'C3') for label in labels]
        build_values = solve(edges, failed, active=build_active)
        good = [i for i in root_ids if values[i] is not None]
        deltas = Counter(values[i] - old for i, old in zip(root_ids, baseline) if values[i] is not None)

        def prefix(i):
            path, start = [], i
            while parents[start] is not None:
                parent, white, reply = parents[start]
                path.append((white, reply))
                start = parent
            board = board_at(*nodes[start][:3])
            tokens = []
            for white, reply in reversed(path):
                tokens.append(board.san(chess.Move.from_uci(white)))
                board.push_uci(white)
                tokens.append(board.san(chess.Move.from_uci(reply)))
                board.push_uci(reply)
            return {'start_fen': board_at(*nodes[start][:3]).fen(), 'moves': tokens,
                    'at_fen': board.fen(), 'phase': nodes[i][3]}

        def longest_game(start, name, phase_only=False):
            metric = phase_values if phase_only else values
            board = board_at(*nodes[start][:3])
            game = chess.pgn.Game()
            game.setup(board)
            game.headers['Event'] = 'Development adjacent-wall C1 experiment'
            game.headers['Date'] = '2026.10.10'
            game.headers['White'] = policy
            game.headers['Black'] = 'Longest permitted continuation'
            game.comment = f'Remembered phase: {nodes[start][3]}; bound: {metric[start]} White moves.'
            i, node, turns = start, game, 0
            while not phase_only or active[i]:
                white, reply, child = max(edges[i], key=lambda e: metric[e[2]] if e[2] is not None else 0)
                move = chess.Move.from_uci(white)
                assert move in board.legal_moves
                node = node.add_variation(move)
                node.comment = labels[i]
                board.push(move)
                turns += 1
                if reply != '-':
                    move = chess.Move.from_uci(reply)
                    assert move in board.legal_moves and not board.is_capture(move)
                    node = node.add_variation(move)
                    board.push(move)
                if child is None:
                    assert board.is_checkmate()
                    game.headers['Result'] = '1-0'
                    break
                assert metric[child] < metric[i]
                i = child
            assert turns == metric[start]
            if phase_only:
                assert band(*nodes[i][:3])
                node.comment = 'Final cage reached; phase three complete.'
            path = ROOT / 'decisions/evidence' / f'kqk-{policy}-{name}.pgn'
            path.write_text(str(game) + '\n', encoding='utf-8')
            return {'fen': board_at(*nodes[start][:3]).fen(), 'moves': turns, 'file': path.name}

        f4_next = Counter(labels[child] for i, label in enumerate(labels) if label == 'F4'
                          for _, _, child in edges[i] if child is not None)
        data = {
            'legal_starts': len(root_ids), 'mating_starts': len(good), 'failing_starts': len(root_ids) - len(good),
            'states': len(nodes), 'white_choices': sum(len({w for w, _, _ in group}) for group in edges),
            'reply_edges': sum(map(len, edges)), 'failure_reasons': dict(reasons),
            'failure_examples': {reason: prefix(i) for reason, i in examples.items()},
            'longest_among_successful_starts': max((values[i] for i in good), default=None),
            'mean_longest_among_successful_starts': sum(values[i] for i in good) / len(good) if good else None,
            'phase_three_longest_among_resolved_states': max((v for i, v in enumerate(phase_values)
                                                            if active[i] and v is not None), default=None),
            'phase_three_unresolved_states': sum(active[i] and v is None for i, v in enumerate(phase_values)),
            'phase_one_longest_among_resolved_states': max((v for v in build_values if v is not None), default=None),
            'phase_one_unresolved_states': sum(build_active[i] and v is None for i, v in enumerate(build_values)),
            'f4_next_rules_reply_edges': dict(f4_next),
            'already_prepared_c2_c3_retry_states': prepared_retry_states,
            'start_longest_delta_counts_successful_starts': dict(sorted(deltas.items())),
        }
        example = chess.Board('8/2k5/8/8/8/8/7K/5Q2 w - - 6 3')
        example_state = (chess.H2, chess.F1, chess.C7, initial(chess.H2, chess.F1, chess.C7))
        label, moves = moves_at(*example_state)
        assert label == 'C1' and {'f1f6', 'f1d3', 'f1d1'} <= moves.keys()
        data['daniel_example'] = {'fen': example.fen(), 'rule': label,
            'moves': {example.san(chess.Move.from_uci(move)): {
                'cage_size': cage(chess.H2, chess.Move.from_uci(move).to_square, chess.C7),
                'longest_after_choice_including_white_move': max(1 + (values[child] if child is not None else 0)
                    for white, _, child in edges[indices[example_state]] if white == move)
                if values[indices[example_state]] is not None else None,
            } for move in moves}}
        if not data['failing_starts']:
            assert not any(failed) and all(v is not None for v in values)
            data['mean_maximum_phase_three_moves_from_starts'] = sum(phase_from_roots[i] for i in root_ids) / len(root_ids)
            data['shorter_starts'] = sum(n for d, n in deltas.items() if d < 0)
            data['unchanged_starts'] = deltas[0]
            data['longer_starts'] = sum(n for d, n in deltas.items() if d > 0)
            longest = max(root_ids, key=lambda i: values[i])
            cost_slot = max(range(len(root_ids)), key=lambda s: values[root_ids[s]] - baseline[s])
            phase_start = max((i for i in range(len(nodes)) if active[i]), key=lambda i: phase_values[i])
            data['longest_witness'] = longest_game(longest, 'longest')
            data['largest_cost_witness'] = longest_game(root_ids[cost_slot], 'largest-cost')
            data['largest_cost_witness'].update(baseline_moves=baseline[cost_slot], increase=max(deltas))
            data['phase_three_longest_witness'] = longest_game(phase_start, 'phase-three-longest', True)
        results[policy] = data
        print(policy, json.dumps(data, sort_keys=True), flush=True)
    (ROOT / 'decisions/evidence/kqk-adjacent-cage-results.json').write_text(
        json.dumps(results, indent=2, sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
