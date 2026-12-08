"""Measure the proposed Follow preference and inspect quarter-board preparation."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from method_tools import checked_graph_source, source_digest
from krk_half_edge_push_experiment import graph_data


def read_graph(path, method):
    with path.open() as stream:
        checked_graph_source(stream.readline() + stream.readline(), method)
    return graph_data(path)


def follow(path):
    roots, original, _, _, edges, _ = read_graph(path, 'queen')
    assert len(roots) == 144508
    preferred = original.copy()
    comparisons = Counter()
    for state in sorted(range(len(edges)), key=original.__getitem__):
        ordinary_moves, preferred_moves = {}, {}
        for white, _, child, label in edges[state]:
            assert child is None or original[child] < original[state]
            for values, moves in ((original, ordinary_moves), (preferred, preferred_moves)):
                cost = 1 if child is None else 1 + values[child]
                moves[white] = max(cost, moves.get(white, 0))
        assert max(ordinary_moves.values()) == original[state]
        preferred[state] = max(preferred_moves.values())
        if len(ordinary_moves) > 1 and label.startswith('3.4 '):
            assert all(edge[3].startswith('3.4 ') for edge in edges[state])
            assert len(ordinary_moves) == 2
            diagonal, = [m for m in ordinary_moves if m[0] != m[2] and m[1] != m[3]]
            straight, = ordinary_moves.keys() - {diagonal}
            difference = ordinary_moves[diagonal] - ordinary_moves[straight]
            outcome = 'equal' if difference == 0 else ('shorter' if difference < 0 else 'longer')
            comparisons[outcome] += 1
            preferred[state] = preferred_moves[diagonal]
    assert all(preferred[i] <= original[i] for i in roots.values())
    result = dict(legal_starts=len(roots), diagonal_at_choice=dict(comparisons),
                  starts_shortened=sum(preferred[i] < original[i] for i in roots.values()))
    for name, values in (('ordinary', original), ('diagonal', preferred)):
        lengths = [values[i] for i in roots.values()]
        result[name] = dict(maximum=max(lengths), total=sum(lengths), mean=sum(lengths)/len(lengths))
    return result


def quarter(path):
    roots, _, fens, _, edges, _ = read_graph(path, 'quarter')
    assert len(roots) == 175168
    outcomes, adjacent_only = Counter(), Counter()
    for state, options in enumerate(edges):
        rule = options[0][3].split()[0]
        if rule == '2.3':
            outcomes['positions'] += 1
            outcomes['rook_steps'] += len({w for w, _, _, _ in options})
            for _, _, child, _ in options:
                successor = edges[child][0][3].split()[0]
                if successor.startswith('2.1'):
                    outcomes['corner_task'] += 1
                elif successor == '2.2':
                    outcomes['build_now'] += 1
                else:
                    assert successor.startswith(('3.', '4.', '5.'))
                    outcomes['already_valid'] += 1
        if rule == '1.4':
            king = chess.Board(fens[state]).king(chess.WHITE)
            def offsets(move):
                dest = chess.parse_square(move[2:])
                return abs(dest % 8 - king % 8), abs(dest // 8 - king // 8)
            retained = [edge for edge in options if 1 in offsets(edge[0])]
            adjacent_only['positions'] += 1
            if not retained:
                adjacent_only['no_preparation'] += 1
            for _, _, child, _ in retained:
                if edges[child][0][3].startswith('1.3 '):
                    assert any(offsets(edge[0]) == (1, 1) for edge in edges[child])
                    adjacent_only['diagonal_connection_available_at_1.3'] += 1
    return dict(legal_starts=len(roots), step_off_shared_line=dict(outcomes),
                adjacent_only_preparation=dict(adjacent_only))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('queen_graph', type=Path)
    parser.add_argument('rook_graph', type=Path)
    args = parser.parse_args()
    results = {'runtime_source': source_digest()}
    for key, graph, measure in [('knight_follow', args.queen_graph, follow),
                                ('quarter_board', args.rook_graph, quarter)]:
        results[key] = measure(graph)
        with graph.open('rb') as stream:
            results[key]['graph_sha256'] = hashlib.file_digest(stream, 'sha256').hexdigest()
    print(json.dumps(results, indent=2))
