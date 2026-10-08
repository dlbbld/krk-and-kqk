"""Compare the all-finish-priority graph with the adopted corner-only H1 graph."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys


def read_graph(path):
    source, nodes, edges = None, {}, {}
    with path.open() as stream:
        for row in stream:
            f = row.rstrip('\n').split('\t')
            if f[0] == 'source':
                source = f[1]
            elif f[0] == 'node':
                nodes[int(f[1])] = tuple(f[2:])
            elif f[0] == 'edge':
                edges.setdefault(int(f[1]), []).append(tuple(f[2:]))
    return source, nodes, edges


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old_graph', type=Path)
    parser.add_argument('new_graph', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / 'tools'))
    from method_tools import artifact_identity
    source, _ = artifact_identity('queen')
    old_source, old_nodes, old_edges = read_graph(args.old_graph)
    new_source, new_nodes, new_edges = read_graph(args.new_graph)
    assert old_source == 'c8f7fee9c367a45f' and new_source == source
    old_by_key = {(row[3], row[4]): index for index, row in old_nodes.items()}
    new_by_key = {(row[3], row[4]): index for index, row in new_nodes.items()}
    assert len(old_by_key) == len(old_nodes) and len(new_by_key) == len(new_nodes)
    assert old_by_key.keys() == new_by_key.keys()
    changed_choices, added_choices, relabelled = 0, 0, Counter()
    value_increases = Counter()
    changed_boards, corner_boards = set(), set()
    for key, old_index in old_by_key.items():
        new_index = new_by_key[key]
        old_row, new_row = old_nodes[old_index], new_nodes[new_index]
        assert old_row[:2] == new_row[:2], 'Root/failure flag changed'
        difference = int(new_row[2]) - int(old_row[2])
        assert difference >= 0
        if old_row[0] == '1':
            assert difference == 0, 'Starting-position longest value changed'
        if difference:
            value_increases[difference] += 1
        before, after = old_edges[old_index], new_edges[new_index]
        old_moves, new_moves = {row[1] for row in before}, {row[1] for row in after}
        assert old_moves <= new_moves
        if old_moves != new_moves:
            changed_choices += 1
            added_choices += len(new_moves - old_moves)
            changed_boards.add(key[0])
        old_label, new_label = before[0][4].split()[0], after[0][4].split()[0]
        if old_label != new_label:
            assert (old_label, new_label) == ('H1', 'H3')
            relabelled['H1_to_H3'] += 1
        if new_label == 'H1':
            import chess
            board = chess.Board(key[0])
            assert board.king(False) in (chess.A1, chess.A8, chess.H1, chess.H8)
            assert len(new_moves) == 1
            corner_boards.add(key[0])
        # Every old move retains every reply and the same destination memory.
        def normalized(rows, nodes, selected):
            return {(row[1], row[2], None if row[3] == '-' else nodes[int(row[3])][3:])
                    for row in rows if row[1] in selected}
        assert normalized(before, old_nodes, old_moves) == normalized(after, new_nodes, old_moves)
    assert len(changed_boards) == 776 and len(corner_boards) == 416
    print(json.dumps({'old_source': old_source, 'new_source': new_source,
                      'states': len(new_nodes),
                      'all_root_flags_and_failure_flags_unchanged': True,
                      'all_starting_position_longest_values_unchanged': True,
                      'remembered_state_value_increases': dict(sorted(value_increases.items())),
                      'all_old_moves_replies_and_successor_memory_retained': True,
                      'distinct_boards_with_an_additional_follow_choice': len(changed_boards),
                      'states_with_an_additional_follow_choice': changed_choices,
                      'additional_white_choices': added_choices,
                      'relabelled_states': dict(relabelled),
                      'distinct_corner_finish_positions': len(corner_boards),
                      'old_white_choices': sum(len({row[1] for row in rows}) for rows in old_edges.values()),
                      'new_white_choices': sum(len({row[1] for row in rows}) for rows in new_edges.values()),
                      'old_edges': sum(map(len, old_edges.values())),
                      'new_edges': sum(map(len, new_edges.values()))}, indent=2))


if __name__ == '__main__':
    main()
