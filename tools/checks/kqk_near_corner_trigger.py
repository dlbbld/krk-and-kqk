"""Check whether a corner or its edge neighbour guarantees a phase-three finish."""

# Historical driver for runtime source c8f7fee9c367a45f; it refuses other checkouts.

from historical_scope import require_checkout_source

import argparse
import ast
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import re
import sys

import chess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graph', type=Path)
    args = parser.parse_args()
    require_checkout_source('c8f7fee9c367a45f', 'near-corner experiment', commit='0c86e9f')
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root / 'tools'))
    from method_tools import artifact_identity
    identity = artifact_identity('queen')
    tree = ast.parse((root / 'tools/checks/review07_check.py').read_text())
    definitions = ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef)],
                             type_ignores=[])
    independent = {'chess': chess, 're': re, 'lru_cache': lru_cache}
    exec(compile(definitions, 'independent_kqk_instructions', 'exec'), independent)
    corners = (chess.A1, chess.A8, chess.H1, chess.H8)
    nodes, labels = {}, {}
    source_checked = False
    with args.graph.open() as stream:
        for row in stream:
            fields = row.rstrip('\n').split('\t')
            if fields[0] == 'source':
                assert fields[1] == identity[0]
                source_checked = True
            elif fields[0] == 'node':
                assert fields[3] == '0' and fields[4] != '-'
                nodes[int(fields[1])] = fields[5]
            elif fields[0] == 'edge':
                parent, label = int(fields[1]), fields[6].split()[0]
                assert parent not in labels or labels[parent] == label
                labels[parent] = label
    assert source_checked
    distinct = {}
    for index, label in labels.items():
        if label not in {'F1', 'F2', 'F3', 'F4'}:
            continue
        board = chess.Board(nodes[index])
        black = board.king(False)
        near = min(independent['taxidist'](black, corner) for corner in corners) <= 1
        assert label != 'F1' or near
        if near:
            key = board.board_fen()
            assert key not in distinct or distinct[key][1] == label
            distinct[key] = board, label
    counts = Counter()
    for board, label in distinct.values():
        king = board.king(True)
        queen = next(iter(board.pieces(chess.QUEEN, True)))
        black = board.king(False)
        actual, choices = independent['expected'](king, queen, black, 'ReachFinalCage')
        assert actual == label and choices
        finals = [move for move in board.legal_moves if move.from_square == queen
                  and independent['band'](king, move.to_square, black)]
        assert bool(finals) == (label == 'F1')
        counts['corner' if black in corners else 'edge_neighbour', label] += 1

    # A counterexample that satisfies the phase-three entry condition immediately.
    board = independent['board_at'](chess.A1, chess.F1, chess.H2)
    assert board.is_valid() and board.board_fen() in distinct
    assert independent['initial'](chess.A1, chess.F1, chess.H2) == 'ReachFinalCage'
    assert independent['expected'](chess.A1, chess.F1, chess.H2, 'ReachFinalCage') == (
        'F2', {'f1f3': 'ReachFinalCage'})
    final_posts = [chess.square_name(square) for square in range(64)
                   if square not in (chess.A1, chess.H2)
                   and independent['band'](chess.A1, square, chess.H2)]
    assert final_posts == ['g4']
    assert chess.Move.from_uci('f1g4') not in board.legal_moves

    # The failure also occurs off the edge after an allowed phase-two move.
    second = independent['board_at'](chess.E5, chess.D4, chess.B2)
    assert independent['initial'](chess.E5, chess.D4, chess.B2) == 'ReachKnightDistance'
    rule, choices = independent['expected'](chess.E5, chess.D4, chess.B2, 'ReachKnightDistance')
    assert rule == 'K1' and 'd4d3' in choices
    for token in ('Qd3', 'Ka2'):
        second.push_san(token)
    assert second.board_fen() in distinct
    assert independent['expected'](chess.E5, chess.D3, chess.A2, 'ReachFinalCage') == (
        'F3', {'d3c3': 'ReachFinalCage'})
    print(json.dumps({'source': identity[0], 'distinct_near_corner_positions': len(distinct),
                      'counts': {f'{location}_{rule}': count
                                 for (location, rule), count in sorted(counts.items())},
                      'immediate_finish': sum(count for (location, rule), count in counts.items()
                                              if rule == 'F1'),
                      'no_immediate_finish': sum(count for (location, rule), count in counts.items()
                                                 if rule != 'F1'),
                      'entry_counterexample': {'fen': board.fen(), 'rule': 'F2',
                                               'move': 'Qf3', 'only_final_queen_post': 'g4'},
                      'off_edge_counterexample': {'start': 'White Ke5 Qd4, Black Kb2',
                                                  'line': '1. Qd3 Ka2',
                                                  'result': second.fen(),
                                                  'rule': 'F3', 'move': 'Qc3'}}, indent=2))


if __name__ == '__main__':
    main()
