"""2026-10-12 proposal: unchanged C1; preparation K1 knight, K2 adjacency, K3 final.

K2 is tried only if K1 has no move and neither wall is adjacent to Black.
It keeps a valid cage and does not cross Black's rank or file. After Black's
reply continue directly at K1, without rechecking phase entry. No area minimum.
Every permitted White choice and every legal Black reply is retained.
"""
from historical_scope import require_checkout_source, require_source
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import chess
import chess.pgn

from kqk_f4_check import instruction_model, solve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest


def adjacent_wall(queen, black):
    return abs(queen % 8 - black % 8) == 1 or abs(queen // 8 - black // 8) == 1


def main():
    require_checkout_source('296768064c0f1e99', 'kqk knight adjacent finish', commit='ce03656', checker_commit='b7c7c66')
    m = instruction_model()
    expected, board_at, cage, band = (m[n] for n in ('expected', 'board_at', 'cage', 'band'))
    source = source_digest()
    require_source(source, '296768064c0f1e99', 'kqk knight adjacent finish', commit='ce03656', checker_commit='b7c7c66')
    positions, baseline = [], []
    graph = ROOT / 'target/kqk-adjacent-cage/baseline.tsv'
    with graph.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'source':
                assert f[1] == source
            elif f[0] == 'node' and f[2] == '1':
                board = chess.Board(f[5])
                positions.append((board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)))
                baseline.append(int(f[4]))
    assert len(positions) == len(set(positions)) == 144508

    def initial(k, q, b):
        phase = m['initial'](k, q, b)
        return 'PrepareEntry' if phase == 'ReachKnightDistance' else phase

    def moves_at(k, q, b, phase):
        # Retain the current controller's entry behaviour after cage preparation.
        if phase == 'BuildCage':
            ordinary = m['ordinary_phase'](k, q, b)
            if ordinary != 'BuildCage':
                phase = 'PrepareEntry' if ordinary == 'ReachKnightDistance' else ordinary
        if phase in ('PrepareEntry', 'PrepareRepeat') and not band(k, q, b):
            if phase == 'PrepareEntry' and m['knight'](q, b):
                return expected(k, q, b, 'ReachFinalCage')
            legal = [v for v in board_at(k, q, b).legal_moves
                     if v.from_square == q and cage(k, v.to_square, b) is not None]
            same = [v for v in legal if m['same_side'](q, v.to_square, b)]

            def options(moves, following):
                result = {}
                for v in moves:
                    target = band(k, v.to_square, b)
                    result[v.uci()] = ('Mate' if k in target else 'ReachBand') if target else following
                return result

            knight = [v for v in same if m['knight'](v.to_square, b)]
            if knight:
                return 'K1', options(knight, 'ReachFinalCage')
            if not adjacent_wall(q, b):
                return 'K2', options([v for v in same if adjacent_wall(v.to_square, b)], 'PrepareRepeat')
            return 'K3', options([v for v in legal if band(k, v.to_square, b)], 'ReachBand')
        label, choices = expected(k, q, b, phase)
        if label == 'C1':
            choices = {v: 'PrepareEntry' if next_phase == 'ReachKnightDistance' else next_phase
                       for v, next_phase in choices.items()}
        return label, choices

    nodes, index, edges, failed, labels, parents = [], {}, [], [], [], []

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
    reasons, examples = Counter(), {}
    k2_knight_choices, k2_size_changes, k2_completion_choices = 0, Counter(), Counter()
    k3_geometry, k3_choice_counts = Counter(), Counter()
    cursor = 0
    while cursor < len(nodes):
        k, q, b, phase = nodes[cursor]
        try:
            label, options = moves_at(k, q, b, phase)
        except AssertionError as error:
            label, options = 'Phase-three assertion', {}
            reason = str(error.args[0][0]) if error.args and isinstance(error.args[0], tuple) else str(error)
            reasons[reason] += 1
            examples.setdefault(reason, cursor)
        labels[cursor] = label
        if not options:
            failed[cursor] = True
            if label != 'Phase-three assertion':
                reason = 'No ' + label + ' move'
                reasons[reason] += 1
                examples.setdefault(reason, cursor)
        if label == 'K3':
            k3_geometry['corner' if m['corner'](b) else 'adjacent to corner' if any(
                m['taxidist'](b, c) == 1 for c in (chess.A1, chess.H1, chess.A8, chess.H8)) else 'other'] += 1
            k3_choice_counts[len(options)] += 1
        legal = {v.uci() for v in board_at(k, q, b).legal_moves}
        for white, following in options.items():
            assert white in legal
            v = chess.Move.from_uci(white)
            nk, nq = (v.to_square, q) if v.from_square == k else (k, v.to_square)
            if label == 'K2':
                k2_knight_choices += m['knight'](nq, b)
                old_size, new_size = cage(k, q, b), cage(nk, nq, b)
                k2_size_changes['smaller' if new_size < old_size else 'larger' if new_size > old_size else 'same'] += 1
                k2_completion_choices['final cage' if band(nk, nq, b) else 'adjacency only'] += 1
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
        cursor += 1
        if cursor % 40000 == 0:
            print(f'K1 knight / K2 adjacency / K3 final: {cursor}/{len(nodes)} states', flush=True)

    def prefix(i):
        path, start = [], i
        while parents[start] is not None:
            parent, white, reply = parents[start]
            path.append((parent, white, reply))
            start = parent
        board = board_at(*nodes[start][:3])
        moves = []
        for parent, white, reply in reversed(path):
            v = chess.Move.from_uci(white)
            white_san = board.san(v)
            board.push(v)
            v = chess.Move.from_uci(reply)
            black_san = board.san(v)
            board.push(v)
            moves.append({'rule': labels[parent], 'white': white_san, 'black': black_san})
        return {'start_fen': board_at(*nodes[start][:3]).fen(), 'moves': moves,
                'at_fen': board.fen(), 'phase': nodes[i][3]}

    values = solve(edges, failed)
    good = [i for i in roots if values[i] is not None]
    active = [label in ('K1', 'K2', 'K3') for label in labels]
    prep = solve(edges, failed, active=active)
    final_active = [label in ('F1', 'F2', 'F3', 'F4', 'Phase-three assertion') for label in labels]
    final = solve(edges, failed, active=final_active)
    k2_next = Counter(labels[child] for i, label in enumerate(labels) if label == 'K2'
                      for _, _, child in edges[i] if child is not None)
    repeated_k2 = next(((i, child) for i, label in enumerate(labels) if label == 'K2'
                        for _, _, child in edges[i] if child is not None and labels[child] == 'K2'), None)
    data = {'identity': {'source': source, 'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
            'legal_starts': len(roots), 'mating_starts': len(good), 'failing_starts': len(roots)-len(good),
            'states': len(nodes), 'white_choices': sum(len({w for w, _, _ in row}) for row in edges),
            'reply_edges': sum(map(len, edges)), 'failure_reasons': dict(reasons),
            'failure_examples': {reason: prefix(i) for reason, i in examples.items()},
            'rule_states': dict(Counter(labels)), 'k2_choices_reaching_knight_distance_before_reply': k2_knight_choices,
            'k2_size_changes_choices': dict(k2_size_changes), 'k2_completion_choices': dict(k2_completion_choices),
            'k2_next_rules_reply_edges': dict(k2_next), 'k3_black_geometry_states': dict(k3_geometry),
            'k3_choice_count_distribution': dict(k3_choice_counts),
            'phase_two_maximum_among_resolved_states': max((v for v in prep if v is not None), default=None),
            'phase_two_unresolved_states': sum(active[i] and prep[i] is None for i in range(len(nodes))),
            'phase_three_maximum_among_resolved_states': max((v for v in final if v is not None), default=None),
            'phase_three_unresolved_states': sum(final_active[i] and final[i] is None for i in range(len(nodes))),
            'longest_among_successful_starts': max((values[i] for i in good), default=None)}
    if repeated_k2:
        data['repeated_k2_witness'] = prefix(repeated_k2[1])
    if len(good) == len(roots):
        assert not any(failed) and all(v is not None for v in values)
        deltas = Counter(values[i]-old for i, old in zip(roots, baseline))
        data.update(mean_longest=sum(values[i] for i in roots)/len(roots),
                    baseline_mean_longest=sum(baseline)/len(baseline),
                    mean_cost=sum(values[i]-old for i, old in zip(roots, baseline))/len(roots),
                    delta_counts=dict(sorted(deltas.items())))

        def witness(start, name):
            board = board_at(*nodes[start][:3])
            game = chess.pgn.Game()
            game.setup(board)
            game.headers['Event'] = 'Development K1 knight / K2 adjacency / K3 final'
            game.headers['Date'] = '2026.10.12'
            game.comment = f'Phase {nodes[start][3]}; {values[start]} White moves.'
            i, node, count = start, game, 0
            while True:
                white, reply, child = max(edges[i], key=lambda e: values[e[2]] if e[2] is not None else 0)
                v = chess.Move.from_uci(white)
                assert v in board.legal_moves
                node = node.add_variation(v)
                node.comment = labels[i]
                board.push(v)
                count += 1
                if reply != '-':
                    v = chess.Move.from_uci(reply)
                    assert v in board.legal_moves and not board.is_capture(v)
                    node = node.add_variation(v)
                    board.push(v)
                if child is None:
                    assert board.is_checkmate()
                    game.headers['Result'] = '1-0'
                    break
                assert values[child] == values[i]-1
                i = child
            assert count == values[start]
            path = ROOT / f'decisions/evidence/kqk-knight-adjacent-finish-{name}.pgn'
            path.write_text(str(game)+'\n', encoding='utf-8')
            return {'fen': board_at(*nodes[start][:3]).fen(), 'moves': count, 'file': path.name}

        data['longest_witness'] = witness(max(roots, key=lambda i: values[i]), 'longest')
        slot = max(range(len(roots)), key=lambda n: values[roots[n]]-baseline[n])
        data['largest_cost_witness'] = witness(roots[slot], 'largest-cost')
        data['largest_cost_witness'].update(baseline_moves=baseline[slot], increase=max(deltas))
    output = ROOT / 'decisions/evidence/kqk-knight-adjacent-finish-results.json'
    output.write_text(json.dumps(data, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(data, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
