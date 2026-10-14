"""Research: open C1, final-cage K1, adjacent-wall K2, knight-distance K3.

K2 and K3 do not cross Black's rank or file. Completion implements Daniel's
2026-10-11 continuation: record knight distance after K2's White move,
then advance to phase three after Black replies; otherwise restart K1.
Literal and entry retain the two preceding diagnostic interpretations.
The adopted method is unchanged. Requires the cached baseline graph from
tools/checks/kqk_adjacent_cage_check.py at target/kqk-adjacent-cage/baseline.tsv.
Run: python tools/checks/kqk_three_rule_preparation_check.py --flow literal|entry|completion
"""

import argparse
from historical_scope import require_checkout_source, require_source
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import chess

from kqk_f4_check import instruction_model, solve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest


def adjacent_wall(queen, black):
    return abs(queen % 8 - black % 8) == 1 or abs(queen // 8 - black // 8) == 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--flow', choices=('literal', 'entry', 'completion'), required=True)
    args = parser.parse_args()
    require_checkout_source('296768064c0f1e99', 'kqk three rule preparation', commit='ce03656', checker_commit='b7c7c66')
    model = instruction_model()
    expected, board_at, cage, band = (model[name] for name in ('expected', 'board_at', 'cage', 'band'))
    source = source_digest()
    require_source(source, '296768064c0f1e99', 'kqk three rule preparation', commit='ce03656', checker_commit='b7c7c66')
    positions, baseline = [], []
    with (ROOT / 'target/kqk-adjacent-cage/baseline.tsv').open(encoding='utf-8') as stream:
        for row in stream:
            fields = row.rstrip('\n').split('\t')
            if fields[0] == 'source':
                assert fields[1] == source
            elif fields[0] == 'node' and fields[2] == '1':
                board = chess.Board(fields[5])
                positions.append((board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)))
                baseline.append(int(fields[4]))
    assert len(positions) == len(set(positions)) == 144508

    def initial(k, q, b):
        phase = model['initial'](k, q, b)
        return 'PrepareEntry' if phase == 'ReachKnightDistance' else phase

    def moves_at(k, q, b, phase):
        if phase in ('PrepareEntry', 'PrepareRepeat') and not band(k, q, b):
            if model['knight'](q, b) and (phase == 'PrepareEntry' or args.flow == 'entry'):
                return expected(k, q, b, 'ReachFinalCage')
            legal = [move for move in board_at(k, q, b).legal_moves
                     if move.from_square == q and cage(k, move.to_square, b) is not None]
            finishes = {}
            for move in legal:
                target = band(k, move.to_square, b)
                if target:
                    finishes[move.uci()] = 'Mate' if k in target else 'ReachBand'
            if finishes:
                return 'K1', finishes
            same = [move for move in legal if model['same_side'](q, move.to_square, b)]
            if not adjacent_wall(q, b):
                return 'K2', {move.uci(): 'ReachFinalCage'
                              if args.flow == 'completion' and model['knight'](move.to_square, b)
                              else 'PrepareRepeat' for move in same
                              if adjacent_wall(move.to_square, b)}
            return 'K3', {move.uci(): 'ReachFinalCage' for move in same
                          if model['knight'](move.to_square, b)}
        label, options = expected(k, q, b, phase)
        if label == 'C1':
            options = {move: 'PrepareEntry' if following == 'ReachKnightDistance' else following
                       for move, following in options.items()}
        return label, options

    # A literal K2-to-K1 restart can require K3 despite knight distance already
    # holding. Verify its legal C1 prefix and every competing rule explicitly.
    board = chess.Board('8/8/8/8/5k2/8/8/K6Q w - - 0 1')
    phase = initial(chess.A1, chess.H1, chess.F4)
    witness = []
    for san in ('Qb1', 'Ke3', 'Qd1', 'Kf2'):
        move = board.parse_san(san)
        if board.turn:
            k, q, b = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
            label, options = moves_at(k, q, b, phase)
            assert move.uci() in options, (san, label, options)
            witness.append({'move': san, 'rule': label})
            phase = options[move.uci()]
        board.push(move)
        assert board.is_valid()
    k, q, b = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
    label, options = moves_at(k, q, b, phase)
    assert model['knight'](q, b)
    if args.flow == 'literal':
        assert label == 'K3' and not options
    else:
        assert label == 'F2' and set(options) == {'d1d3'}
    witness_result = {'start_fen': '8/8/8/8/5k2/8/8/K6Q w - - 0 1',
                      'line': '1. Qb1 Ke3 2. Qd1 Kf2', 'white_rules': witness,
                      'at_fen': board.fen(), 'next_rule': label, 'choices': options}

    # This repetition survives the crossing restriction AND completion timing.
    cycle_board = chess.Board('6k1/8/2Q5/8/8/8/8/K7 w - - 0 1')
    cycle_phase = 'PrepareRepeat'
    cycle_start = (chess.A1, chess.C6, chess.G8, cycle_phase)
    cycle_choices = []
    for white_san, black_san in (('Qf3', 'Kh7'), ('Qc6', 'Kg8')):
        k, q, b = cycle_board.king(True), next(iter(cycle_board.pieces(chess.QUEEN, True))), cycle_board.king(False)
        label, options = moves_at(k, q, b, cycle_phase)
        move = cycle_board.parse_san(white_san)
        assert label == 'K2' and move.uci() in options
        assert model['same_side'](q, move.to_square, b)
        assert adjacent_wall(move.to_square, b)
        assert cage(k, move.to_square, b) is not None
        assert not model['knight'](move.to_square, b)
        cycle_choices.append({'white': white_san, 'black': black_san,
                              'rule': label, 'cage_size': cage(k, move.to_square, b)})
        cycle_phase = options[move.uci()]
        cycle_board.push(move)
        cycle_board.push_san(black_san)
        assert cycle_board.is_valid()
    assert (cycle_board.king(True), next(iter(cycle_board.pieces(chess.QUEEN, True))),
            cycle_board.king(False), cycle_phase) == cycle_start

    nodes, index, edges, failed, labels = [], {}, [], [], []
    def intern(state):
        if state not in index:
            index[state] = len(nodes)
            nodes.append(state)
            edges.append([])
            failed.append(False)
            labels.append(None)
        return index[state]
    roots = [intern((*position, initial(*position))) for position in positions]
    reasons, missing_examples = Counter(), {}
    for i, state in enumerate(nodes):
        if i % 50000 == 0:
            print(f'{args.flow}: checked {i:,} / discovered {len(nodes):,} states', flush=True)
        k, q, b, phase = state
        try:
            label, options = moves_at(k, q, b, phase)
        except AssertionError as error:
            label, options = 'Phase-three assertion', {}
            reasons[str(error.args[0])] += 1
        labels[i] = label
        if not options:
            failed[i] = True
            reasons['No ' + label + ' move'] += 1
            missing_examples.setdefault(label, {'fen': board_at(k, q, b).fen(), 'phase': phase})
        legal = {move.uci() for move in board_at(k, q, b).legal_moves}
        for white, following in options.items():
            assert white in legal
            move = chess.Move.from_uci(white)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            replies, check = model['black_options'](nk, nq, b)
            if not replies:
                if not check:
                    failed[i] = True
                    reasons['Stalemate choices'] += 1
                edges[i].append((white, '-', None))
            for nb, capture in replies:
                reply = chess.square_name(b) + chess.square_name(nb)
                if capture:
                    failed[i] = True
                    reasons['Queen capture replies'] += 1
                    edges[i].append((white, reply, None))
                else:
                    child = intern((nk, nq, nb, following))
                    edges[i].append((white, reply, child))
    values = solve(edges, failed)
    good = [i for i in roots if values[i] is not None]
    active = [label in ('K1', 'K2', 'K3') for label in labels]
    preparation = solve(edges, failed, active=active)
    three = solve(edges, failed, active=[label in ('F1', 'F2', 'F3', 'F4') for label in labels])
    deltas = Counter(values[i] - old for i, old in zip(roots, baseline) if values[i] is not None)
    # Retain a concrete failed path or repetition, including exact rule labels.
    unresolved_witness = None
    unresolved_roots = [i for i in roots if values[i] is None]
    if unresolved_roots:
        cursor = unresolved_roots[0]
        start = board_at(*nodes[cursor][:3])
        seen, path = {}, []
        while cursor not in seen and not failed[cursor]:
            seen[cursor] = len(path)
            white, black, child = next(edge for edge in edges[cursor]
                                      if edge[2] is not None and values[edge[2]] is None)
            path.append((cursor, white, black, child))
            cursor = child
        board = start.copy()
        played = []
        for parent, white, black, child in path:
            white_move, black_move = chess.Move.from_uci(white), chess.Move.from_uci(black)
            assert white_move in board.legal_moves
            white_san = board.san(white_move)
            board.push(white_move)
            assert black_move in board.legal_moves
            black_san = board.san(black_move)
            board.push(black_move)
            assert board.is_valid()
            assert (board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                    board.king(False)) == nodes[child][:3]
            played.append({'rule': labels[parent], 'white': white_san, 'black': black_san})
        unresolved_witness = {'start_fen': start.fen(), 'moves': played,
                              'end_fen': board.fen(), 'end_phase': nodes[cursor][3],
                              'cycle_start_pair': seen.get(cursor),
                              'end_rule': labels[cursor]}
    data = {'baseline_source': source, 'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'flow': args.flow, 'legal_starts': len(roots), 'mating_starts': len(good),
            'failing_starts': len(roots) - len(good), 'states': len(nodes),
            'white_choices': sum(len({white for white, _, _ in row}) for row in edges),
            'reply_edges': sum(map(len, edges)), 'failure_reasons': dict(reasons),
            'missing_examples': missing_examples, 'rules_states': dict(Counter(labels)),
            'unresolved_preparation_states': sum(preparation[i] is None for i in range(len(nodes)) if active[i]),
            'phase_two_maximum_among_resolved_states': max(value for value in preparation if value is not None),
            'phase_three_maximum_among_resolved_states': max(value for value in three if value is not None),
            'maximum_among_successful_starts': max((values[i] for i in good), default=None),
            'mean_among_successful_starts': sum(values[i] for i in good) / len(good) if good else None,
            'longest_line_delta_counts_among_successful_starts': dict(sorted(deltas.items())),
            'witness': witness_result, 'unresolved_witness': unresolved_witness,
            'verified_k2_repetition': {'start_fen': '6k1/8/2Q5/8/8/8/8/K7 w - - 0 1',
                                       'moves': cycle_choices}}
    output = ROOT / f'decisions/evidence/kqk-three-rule-preparation-{args.flow}-results.json'
    output.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(data, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
