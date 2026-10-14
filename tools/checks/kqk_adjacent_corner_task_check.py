"""Research: adjacent-wall C1, then a one/two-move corner task K1 or knight K2.

UNVERIFIED DRAFT: full run stopped at Daniel's request on 2026-10-10.
No complete result from this checker has been produced.

Retain the original F1 and every permitted choice and Black reply. Phase two
is skipped if the queen is already at knight distance or a final cage exists.
Requires the pre-adoption baseline graph at target/kqk-adjacent-cage/baseline.tsv.
"""
from historical_scope import require_checkout_source, require_source
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import artifact_identity
from kqk_f4_check import instruction_model, solve
from kqk_adjacent_cage_check import adjacent_wall


def main():
    require_checkout_source('296768064c0f1e99', 'kqk adjacent corner task', commit='ce03656')
    identity, _ = artifact_identity('queen')
    require_source(identity, '296768064c0f1e99', 'kqk adjacent corner task', commit='ce03656')
    m = instruction_model()
    expected, board_at, cage, band = (m[n] for n in ('expected', 'board_at', 'cage', 'band'))
    positions, baseline = [], []
    for row in (ROOT / 'target/kqk-adjacent-cage/baseline.tsv').open(encoding='utf-8'):
        f = row.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == identity
        elif f[0] == 'node' and f[2] == '1':
            b = chess.Board(f[5])
            positions.append((b.king(True), next(iter(b.pieces(chess.QUEEN, True))), b.king(False)))
            baseline.append(int(f[4]))
    assert len(positions) == 144508

    def prepared(k, q, b):
        return cage(k, q, b) is not None and adjacent_wall(q, b)

    def ordinary(k, q, b):
        target = band(k, q, b)
        if target:
            return 'Mate' if k in target else 'ReachBand'
        if not prepared(k, q, b):
            return 'BuildCage'
        return 'ReachFinalCage' if m['knight'](q, b) else 'ReachKnightDistance'

    def initial(k, q, b):
        return 'Quick' if m['opposition'](k, b) else ordinary(k, q, b)

    def moves_at(k, q, b, phase):
        if phase == 'Quick' or band(k, q, b):
            return expected(k, q, b, phase)
        if phase == 'FinishCornerCage':
            options = {}
            for move in board_at(k, q, b).legal_moves:
                if move.from_square == q:
                    target = band(k, move.to_square, b)
                    if target:
                        options[move.uci()] = 'Mate' if k in target else 'ReachBand'
            return 'K1', options
        if phase == 'BuildCage':
            legal = list(board_at(k, q, b).legal_moves)

            def result(label, moves, following):
                options = {}
                for move in moves:
                    target = band(k, move.to_square, b)
                    options[move.uci()] = ('Mate' if k in target else 'ReachBand') if target else following
                return label, options

            builds = [v for v in legal if v.from_square == q and prepared(k, v.to_square, b)]
            if builds:
                return result('C1', builds, 'ReachKnightDistance')

            def empty(s):
                return any((s % 8 == e and k % 8 != e and b % 8 != e)
                           or (s // 8 == e and k // 8 != e and b // 8 != e) for e in (0, 7))

            corner = m['corner'](q) or empty(q)
            moves = [v for v in legal if v.from_square == q and m['kingdist'](v.to_square, b) != 1
                     and (m['corner'](v.to_square) if corner else empty(v.to_square))]
            return result('C3' if corner else 'C2', moves, 'BuildCage')
        if phase == 'ReachKnightDistance' and not m['knight'](q, b):
            if m['corner'](b):
                options = {}
                for move in board_at(k, q, b).legal_moves:
                    if move.from_square == q:
                        target = band(k, move.to_square, b)
                        if target:
                            options[move.uci()] = 'Mate' if k in target else 'ReachBand'
                if not options:
                    options = {move.uci(): 'FinishCornerCage' for move in board_at(k, q, b).legal_moves
                               if move.from_square == q and prepared(k, move.to_square, b)}
                return 'K1', options
            options = {}
            for move in board_at(k, q, b).legal_moves:
                d = move.to_square
                if (move.from_square == q and m['same_side'](q, d, b)
                        and m['knight'](d, b) and cage(k, d, b) is not None):
                    target = band(k, d, b)
                    options[move.uci()] = ('Mate' if k in target else 'ReachBand') if target else 'ReachFinalCage'
            return 'K2', options
        return expected(k, q, b, phase)

    def geometric_knight_destinations(q, b):
        """Candidates with queen movement/cage geometry, ignoring White's king."""
        options = []
        for d in range(64):
            if d == q or not m['knight'](d, b) or not m['same_side'](q, d, b):
                continue
            dx, dy = abs(d % 8 - q % 8), abs(d // 8 - q // 8)
            if dx and dy and dx != dy:
                continue
            rect = m['rectangle'](d, b)
            if rect and (rect[0][1] - rect[0][0]) * (rect[1][1] - rect[1][0]) > 2:
                options.append(d)
        return options

    nodes, index, edges, failed, labels, parents = [], {}, [], [], [], []
    reasons, examples, origins = Counter(), {}, Counter()

    def intern(state, parent=None):
        if state not in index:
            index[state] = len(nodes)
            nodes.append(state)
            edges.append([])
            failed.append(False)
            labels.append(None)
            parents.append(parent)
        return index[state]

    roots = [intern((*p, initial(*p))) for p in positions]
    cursor = 0
    while cursor < len(nodes):
        k, q, b, phase = nodes[cursor]
        try:
            label, options = moves_at(k, q, b, phase)
        except AssertionError as error:
            label, options = 'Invalid-F1', {}
            reason = str(error.args[0][0]) if error.args and isinstance(error.args[0], tuple) else str(error)
            reasons[reason] += 1
            examples.setdefault(reason, cursor)
        labels[cursor] = label
        if not options:
            failed[cursor] = True
            if label in ('K1', 'K2'):
                reason = ('K1 cannot create final cage in one move' if label == 'K1'
                          else 'K2 blocked by White king' if geometric_knight_destinations(q, b)
                          else 'K2 unavailable by queen/cage geometry')
                reasons[reason] += 1
                examples.setdefault(reason, cursor)
            elif label != 'Invalid-F1':
                reason = 'No instructed ' + label + ' move'
                reasons[reason] += 1
                examples.setdefault(reason, cursor)
        legal = {v.uci() for v in board_at(k, q, b).legal_moves}
        for white, following in options.items():
            assert white in legal
            move = chess.Move.from_uci(white)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            replies, check = m['black_options'](nk, nq, b)
            if not replies:
                if not check:
                    failed[cursor] = True
                    reasons['Stalemate'] += 1
                edges[cursor].append((white, '-', None))
            for nb, capture in replies:
                reply = chess.square_name(b) + chess.square_name(nb)
                if capture:
                    failed[cursor] = True
                    reasons['Queen capture'] += 1
                    edges[cursor].append((white, reply, None))
                else:
                    child = intern((nk, nq, nb, following), (cursor, white, reply))
                    edges[cursor].append((white, reply, child))
                    if label == 'C1' and following == 'ReachKnightDistance':
                        if band(nk, nq, nb):
                            status = 'final cage'
                        elif m['knight'](nq, nb):
                            status = 'already at knight distance'
                        else:
                            _, next_options = moves_at(nk, nq, nb, following)
                            status = ('K1 available: corner finish' if m['corner'](nb) else 'K2 available: knight distance') if next_options else (
                                      'K1 unavailable: corner finish' if m['corner'](nb)
                                      else 'K2 unavailable: king obstruction' if geometric_knight_destinations(nq, nb)
                                      else 'K2 unavailable: geometry')
                            if not next_options:
                                examples.setdefault(status, child)
                        origins[status] += 1
        cursor += 1
        if cursor % 30000 == 0:
            print(f'Adjacent C1 + one/two-move corner K1 / knight K2: {cursor}/{len(nodes)} states', flush=True)

    def prefix(i):
        path, start = [], i
        while parents[start] is not None:
            parent, white, reply = parents[start]
            path.append((white, reply))
            start = parent
        board = board_at(*nodes[start][:3])
        tokens = []
        for white, reply in reversed(path):
            for uci in (white, reply):
                move = chess.Move.from_uci(uci)
                assert move in board.legal_moves
                tokens.append(board.san(move))
                board.push(move)
        return {'start_fen': board_at(*nodes[start][:3]).fen(), 'moves': tokens,
                'at_fen': board.fen(), 'phase': nodes[i][3]}

    values = solve(edges, failed)
    good = [i for i in roots if values[i] is not None]
    assert not any(failed) and all(v is not None for v in values), 'Two-move corner task did not cover all continuations.'
    preparation_active = [labels[i] in ('K1', 'K2') for i in range(len(nodes))]
    preparation_values = solve(edges, failed, active=preparation_active)
    final_active = [label in ('F1', 'F2', 'F3', 'F4', 'Invalid-F1') for label in labels]
    final_values = solve(edges, failed, active=final_active)
    available_corner = [i for i, label in enumerate(labels) if label == 'K1' and nodes[i][3] == 'ReachKnightDistance']
    corner_move_counts = Counter(len({w for w, _, _ in edges[i]}) for i in available_corner)
    two_move_counts = Counter()
    two_move_examples = {}
    # Investigate a concrete two-move alternative for the failed corner rule:
    # first move to any valid cage with a wall adjacent to the corner, then
    # build a final cage. This is counted separately, not used to repair K1.
    for i, label in enumerate(labels):
        if label != 'K1' or edges[i]:
            continue
        k, q, b, _ = nodes[i]
        first = [v for v in board_at(k, q, b).legal_moves
                 if v.from_square == q and prepared(k, v.to_square, b)]
        good_first = []
        for v in first:
            replies, check = m['black_options'](k, v.to_square, b)
            assert replies and not any(capture for _, capture in replies)
            valid_plan = True
            for nb, _ in replies:
                if band(k, v.to_square, nb):
                    continue
                second = [w for w in board_at(k, v.to_square, nb).legal_moves
                          if w.from_square == v.to_square and band(k, w.to_square, nb)]
                if not second:
                    valid_plan = False
            if valid_plan:
                good_first.append(v)
        two_move_counts['failed_corner_positions'] += 1
        two_move_counts['with_adjacent_wall_preparation'] += bool(first)
        two_move_counts['all_adjacent_preparations_work'] += bool(first) and len(good_first) == len(first)
        two_move_counts['with_successful_two_move_plan'] += bool(good_first)
        if not good_first:
            two_move_examples.setdefault('no_two_move_plan', prefix(i))
        elif not two_move_examples:
            board = board_at(k, q, b)
            v = good_first[0]
            san = board.san(v)
            board.push(v)
            reply = next(iter(board.legal_moves))
            reply_san = board.san(reply)
            board.push(reply)
            second = next(w for w in board.legal_moves if w.from_square == v.to_square and band(k, w.to_square, board.king(False)))
            two_move_examples['plan'] = {'fen': board_at(k, q, b).fen(), 'moves': [san, reply_san, board.san(second)]}
    data = {'identity': {'runtime_source': identity,
                        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
            'legal_starts': len(roots), 'mating_starts': len(good), 'failing_starts': len(roots) - len(good),
            'states': len(nodes), 'white_choices': sum(len({w for w, _, _ in row}) for row in edges),
            'reply_edges': sum(map(len, edges)), 'failure_reasons_states': dict(reasons),
            'failure_examples': {reason: prefix(i) for reason, i in examples.items()},
            'after_c1_reply_edges': dict(origins),
            'phase_two_longest_among_resolved_states': max((v for v in preparation_values if v is not None), default=None),
            'phase_three_longest_among_resolved_states': max((v for v in final_values if v is not None), default=None),
            'longest_among_successful_starts': max((values[i] for i in good), default=None),
            'mean_longest_among_successful_starts': sum(values[i] for i in good) / len(good) if good else None,
            'corner_task_entry_states': len(available_corner),
            'corner_task_first_white_choice_count_distribution': dict(corner_move_counts),
            'corner_finish_second_step_states': sum(s[3] == 'FinishCornerCage' for s in nodes),
            'two_move_corner_alternative': dict(two_move_counts),
            'two_move_corner_examples': two_move_examples}
    # Preserve the user's simplest witness explicitly; a failed child may
    # also be a root, so its graph parent need not show the C1 route.
    demonstration = board_at(chess.A1, chess.B1, chess.A7)
    assert initial(chess.A1, chess.B1, chess.A7) == 'BuildCage'
    _, options = moves_at(chess.A1, chess.B1, chess.A7, 'BuildCage')
    assert 'b1g6' in options
    demonstration.push_san('Qg6')
    demonstration.push_san('Ka8')
    label, options = moves_at(chess.A1, chess.G6, chess.A8, 'ReachKnightDistance')
    assert label == 'K1' and options and set(options.values()) == {'FinishCornerCage'}
    data['explicit_c1_two_step_corner'] = {'start_fen': board_at(chess.A1, chess.B1, chess.A7).fen(),
        'moves': ['Qg6', 'Ka8'], 'at_fen': demonstration.fen(),
        'preparations': [demonstration.san(chess.Move.from_uci(v)) for v in options]}

    def longest_game(start, name):
        board = board_at(*nodes[start][:3])
        game = chess.pgn.Game()
        game.setup(board)
        game.headers['Event'] = 'Development adjacent C1 and corner task experiment'
        game.headers['Date'] = '2026.10.10'
        game.comment = f'Remembered phase: {nodes[start][3]}; bound: {values[start]} White moves.'
        cursor, node, moves = start, game, 0
        while True:
            white, reply, child = max(edges[cursor], key=lambda e: values[e[2]] if e[2] is not None else 0)
            v = chess.Move.from_uci(white)
            assert v in board.legal_moves
            node = node.add_variation(v)
            node.comment = labels[cursor]
            board.push(v)
            moves += 1
            if reply != '-':
                v = chess.Move.from_uci(reply)
                assert v in board.legal_moves and not board.is_capture(v)
                node = node.add_variation(v)
                board.push(v)
            if child is None:
                assert board.is_checkmate()
                game.headers['Result'] = '1-0'
                break
            assert values[child] == values[cursor] - 1
            cursor = child
        assert moves == values[start]
        path = ROOT / 'decisions/evidence' / f'kqk-adjacent-corner-task-{name}.pgn'
        path.write_text(str(game) + '\n', encoding='utf-8')
        return {'fen': board_at(*nodes[start][:3]).fen(), 'moves': moves, 'file': path.name}

    deltas = Counter(values[i] - old for i, old in zip(roots, baseline))
    data['baseline_mean_longest'] = sum(baseline) / len(baseline)
    data['mean_cost'] = sum(values[i] - old for i, old in zip(roots, baseline)) / len(roots)
    data['shorter_starts'] = sum(n for d, n in deltas.items() if d < 0)
    data['same_starts'] = deltas[0]
    data['longer_starts'] = sum(n for d, n in deltas.items() if d > 0)
    data['delta_counts'] = dict(sorted(deltas.items()))
    data['longest_witness'] = longest_game(max(roots, key=lambda i: values[i]), 'longest')
    cost_slot = max(range(len(roots)), key=lambda s: values[roots[s]] - baseline[s])
    data['largest_cost_witness'] = longest_game(roots[cost_slot], 'largest-cost')
    data['largest_cost_witness'].update(baseline_moves=baseline[cost_slot], increase=max(deltas))
    data['two_step_corner_witness'] = prefix(next(i for i, s in enumerate(nodes) if s[3] == 'ReachKnightDistance' and preparation_values[i] == 2))
    (ROOT / 'decisions/evidence/kqk-adjacent-corner-task-results.json').write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(data, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
