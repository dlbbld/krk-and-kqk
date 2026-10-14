"""Development comparison of diagonal-first F3 with current F4 retained.

    cargo build --release --bin kqk_daniel
    python tools/checks/kqk_diagonal_follow_check.py

Checks every baseline instructed choice, reply and phase with python-chess,
counts the movement geometry, then measures restrictions of F3 alone.
All non-F3 moves, including K1, F2 and F4, remain unchanged.
"""
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import chess
import chess.pgn

from kqk_f4_check import instruction_model, solve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import executable, source_digest


def movement_type(uci):
    move = chess.Move.from_uci(uci)
    return 'straight' if (move.from_square % 8 == move.to_square % 8
                          or move.from_square // 8 == move.to_square // 8) else 'diagonal'


def main():
    scratch = ROOT / 'target/kqk-diagonal-follow'
    scratch.mkdir(parents=True, exist_ok=True)
    graph = scratch / 'baseline.tsv'
    source = source_digest()
    if source != 'c9bda8d47ee924c4':
        raise SystemExit('Historical F3 comparison: check out research commit 1931ae7 to reproduce it.')
    assert subprocess.check_output([executable('queen'), 'build-id'], text=True).strip() == source
    with graph.open('w', encoding='utf-8') as output:
        subprocess.run([executable('queen'), 'graph'], stdout=output, check=True)
    model = instruction_model()
    nodes, edges, roots, reported, rules = [], [], [], [], []
    with graph.open(encoding='utf-8') as stream:
        for row in stream:
            f = row.rstrip('\n').split('\t')
            if f[0] == 'source':
                assert f[1] == source
            elif f[0] == 'node':
                assert int(f[1]) == len(nodes) and f[3] == '0' and f[4] != '-'
                board = chess.Board(f[5])
                assert board.is_valid()
                state = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False),
                         re.search(r'phase: (.+?) \}', f[6]).group(1))
                nodes.append(state)
                edges.append([])
                rules.append(None)
                reported.append(int(f[4]))
                if f[2] == '1':
                    assert state[3] == model['initial'](*state[:3])
                    roots.append(len(nodes)-1)
            elif f[0] == 'edge':
                i = int(f[1])
                rule = f[6].split()[0]
                assert rules[i] in (None, rule)
                rules[i] = rule
                edges[i].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(roots) == 144508 and len(set(nodes)) == len(nodes)
    index = {s: i for i, s in enumerate(nodes)}
    print(f'Baseline {source}: {len(nodes)} states, {len(roots)} starts.', flush=True)
    choices = []
    choice_count = 0
    geometry_boards = {'K1': {}, 'F3': {}}
    for i, state in enumerate(nodes):
        k, q, b, phase = state
        rule, options = model['expected'](*state)
        assert rule == rules[i]
        groups = {}
        for white, reply, child in edges[i]:
            groups.setdefault(white, []).append((reply, child))
        assert groups.keys() == options.keys()
        choices.append(set(options))
        for uci, next_phase in options.items():
            move = chess.Move.from_uci(uci)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            replies, check = model['black_options'](nk, nq, b)
            if not replies:
                assert check and groups[uci] == [('-', None)]
            else:
                assert not any(capture for _, capture in replies)
                wanted = {(chess.square_name(b)+chess.square_name(nb), index[(nk, nq, nb, next_phase)])
                          for nb, _ in replies}
                assert len(groups[uci]) == len(wanted) and set(groups[uci]) == wanted
            choice_count += 1
        if rule in geometry_boards:
            signature = tuple(sorted(movement_type(uci) for uci in options))
            assert len(options) in (1, 2)
            if len(options) == 2:
                assert signature == ('diagonal', 'straight'), (state, options, signature)
            old = geometry_boards[rule].setdefault(state[:3], (signature, set(options)))
            assert old == (signature, set(options))
        if i % 40000 == 0:
            print(f'Instruction, complete-reply and phase alignment: {i}/{len(nodes)}.', flush=True)
    bad = [False] * len(nodes)
    baseline = solve(edges, bad)
    assert baseline == reported
    active = [rule in ('F1', 'F2', 'F3', 'F4') for rule in rules]
    base_phase = solve(edges, bad, active)
    print(f'All {choice_count} baseline White choices and {sum(map(len, edges))} reply edges verified.', flush=True)
    geometry = {rule: {'distinct_boards': len(boards),
                      'shape_counts': dict(Counter('+'.join(sig) for sig, _ in boards.values()))}
                for rule, boards in geometry_boards.items()}
    geometry['F3']['paired_move_lengths'] = dict(Counter(
        f'{movement_type(uci)}:{chess.square_distance(chess.Move.from_uci(uci).from_square, chess.Move.from_uci(uci).to_square)}'
        for signature, options in geometry_boards['F3'].values() if len(options)==2 for uci in options))
    print('Knight-choice geometry:', json.dumps(geometry, sort_keys=True), flush=True)

    # Restrict only the move-selection tie in F3, preserving its continuations.
    results = {'geometry': geometry}
    measurements = {}
    for policy in ('current', 'f3-diagonal', 'f3-straight'):
        changed = edges.copy()
        selection = choices.copy()
        if policy != 'current':
            preferred_type = policy.split('-')[1]
            for i, rule in enumerate(rules):
                if rule != 'F3':
                    continue
                preferred = {uci for uci in choices[i] if movement_type(uci) == preferred_type}
                permitted = preferred or choices[i]
                selection[i] = permitted
                changed[i] = [edge for edge in edges[i] if edge[0] in permitted]
                assert changed[i]
        reached = set(roots)
        queue = deque(roots)
        while queue:
            for _, _, child in changed[queue.popleft()]:
                if child is not None and child not in reached:
                    reached.add(child)
                    queue.append(child)
        values = solve(changed, bad)
        phase_values = solve(changed, bad, active)
        root_phase = solve(changed, bad, weights=active)
        assert all(values[i] is not None and values[i] <= baseline[i] for i in reached)
        assert all(phase_values[i] is not None for i in reached if active[i])
        data = {'failing_starts': sum(values[i] is None for i in roots),
                'reachable_states': len(reached),
                'overall_longest': max(values[i] for i in roots),
                'mean_longest': sum(values[i] for i in roots)/len(roots),
                'phase_three_longest': max(phase_values[i] for i in reached if active[i]),
                'mean_longest_phase_three_from_starts': sum(root_phase[i] for i in roots)/len(roots),
                'root_delta_counts': dict(sorted(Counter(values[i]-baseline[i] for i in roots).items())),
                'phase_three_delta_counts_on_reachable_states': dict(sorted(Counter(phase_values[i]-base_phase[i]
                                                                   for i in reached if active[i]).items())),
                'f3_choice_counts_on_reachable_states': dict(Counter(len(selection[i]) for i in reached if rules[i]=='F3'))}
        results[policy] = data
        measurements[policy] = (changed, values, phase_values)
        print(policy, json.dumps(data, sort_keys=True), flush=True)

    # Compare the two first moves at paired F3 states against the same later policy.
    diagonal_edges, diagonal_values, _ = measurements['f3-diagonal']
    paired_comparison = Counter()
    worse_example = None
    for state, (signature, moves) in geometry_boards['F3'].items():
        if len(moves) != 2:
            continue
        i = next(index[(*state, phase)] for phase in ('ReachFinalCage', 'ReachKnightDistance')
                 if (*state, phase) in index and rules[index[(*state, phase)]]=='F3')
        costs = {uci: 1 + max(diagonal_values[child] if child is not None else 0
                              for white, _, child in edges[i] if white==uci) for uci in moves}
        dc = next(cost for uci, cost in costs.items() if movement_type(uci)=='diagonal')
        sc = next(cost for uci, cost in costs.items() if movement_type(uci)=='straight')
        relation = 'diagonal_shorter' if dc<sc else 'equal' if dc==sc else 'diagonal_longer'
        paired_comparison[relation] += 1
        if dc>sc and worse_example is None:
            worse_example = {'fen': model['board_at'](*state).fen(), 'costs': costs,
                             'subsequent_policy': 'f3-diagonal'}
    results['paired_f3_first_move_comparison'] = dict(paired_comparison)
    results['diagonal_longer_example'] = worse_example
    print('Paired F3 first-move comparison with diagonal preference thereafter:', dict(paired_comparison), worse_example, flush=True)

    # Replay the user's move-nine position and value both possible first moves.
    game = chess.pgn.read_game((ROOT/'decisions/evidence/kqk-f4-current-largest-cost.pgn').open(encoding='utf-8'))
    board = game.board()
    for move in list(game.mainline_moves())[:16]:
        board.push(move)
    state = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False), 'ReachFinalCage')
    i = index[state]
    assert rules[i]=='F3' and choices[i]=={'g6e6', 'g6f7'}
    local = {'fen': board.fen(), 'choices': {}}
    for uci in sorted(choices[i]):
        local['choices'][board.san(chess.Move.from_uci(uci))] = {
            policy: 1 + max(values[child] if child is not None else 0
                            for white, _, child in edges[i] if white==uci)
            for policy, (_, values, _) in measurements.items()}
    results['move_nine'] = local
    start_board = game.board()
    start_squares = (start_board.king(True), next(iter(start_board.pieces(chess.QUEEN, True))), start_board.king(False))
    start = index[(*start_squares, model['initial'](*start_squares))]
    results['example_start_lengths'] = {policy: values[start] for policy, (_, values, _) in measurements.items()}
    print('Move nine:', json.dumps(local, sort_keys=True), flush=True)
    print('Example whole-game lengths:', results['example_start_lengths'], flush=True)

    # A complete longest line under the proposed rule, independently replayed.
    longest = max(roots, key=diagonal_values.__getitem__)
    s = nodes[longest]
    board = model['board_at'](*s[:3])
    game = chess.pgn.Game()
    game.setup(board)
    game.headers.update(Event='Development F3 diagonal preference; current F4', Date='2026.10.10',
                        White='Every permitted White choice', Black='Longest legal reply', Result='1-0')
    game.comment=f'Initial method memory: {s[3]}; longest line {diagonal_values[longest]} White moves.'
    node = game
    cursor, count = longest, 0
    while True:
        white, reply, child = max(diagonal_edges[cursor], key=lambda e: diagonal_values[e[2]] if e[2] is not None else 0)
        for uci in (white, reply):
            if uci=='-':
                continue
            move=chess.Move.from_uci(uci)
            assert move in board.legal_moves
            board.push(move)
            node=node.add_variation(move)
            if uci==white:
                node.comment=rules[cursor]
        count+=1
        if child is None:
            assert board.is_checkmate()
            break
        cursor=child
    assert count==diagonal_values[longest]
    (ROOT/'decisions/evidence/kqk-diagonal-follow-longest.pgn').write_text(str(game)+'\n', encoding='utf-8')
    results['longest_start']=model['board_at'](*s[:3]).fen()
    results['identity'] = {'commit': subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                           'runtime_source': source,
                           'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                           'shared_checker_sha256': hashlib.sha256((ROOT/'tools/checks/kqk_f4_check.py').read_bytes()).hexdigest(),
                           'instruction_model_sha256': hashlib.sha256((ROOT/'tools/checks/review07_check.py').read_bytes()).hexdigest()}
    (ROOT/'decisions/evidence/kqk-diagonal-follow-results.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('Longest proposed-rule game replayed to mate:', count, 'White moves.', flush=True)


if __name__=='__main__':
    main()
