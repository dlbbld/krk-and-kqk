"""Verify the adopted one-square H1 against its preceding complete graph."""

import argparse
import ast
from collections import Counter
from functools import lru_cache
from itertools import zip_longest
import json
from pathlib import Path
import sys

import chess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old_graph', type=Path)
    parser.add_argument('new_graph', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / 'tools'))
    from method_tools import artifact_identity
    identity = artifact_identity('queen')
    tree = ast.parse((root / 'review/review08_check.py').read_text())
    definitions = ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef)],
                             type_ignores=[])
    independent = {'chess': chess, 'lru_cache': lru_cache}
    exec(compile(definitions, 'review08_independent_geometry', 'exec'), independent)
    nodes, h1, counts, last_choice = {}, {}, Counter(), None
    with args.old_graph.open() as old, args.new_graph.open() as new:
        assert old.readline().rstrip() == 'source\t3862b13d949db253'
        assert new.readline().rstrip() == 'source\t' + identity[0]
        for before, after in zip_longest(old, new):
            assert before == after, 'Graph changed beyond its source identity'
            f = after.rstrip('\n').split('\t')
            if f[0] == 'node':
                counts['nodes'] += 1
                nodes[int(f[1])] = f[5]
            elif f[0] == 'edge':
                counts['edges'] += 1
                choice = (f[1], f[2])
                if choice != last_choice:
                    counts['white_choices'] += 1
                    last_choice = choice
                if f[6].split()[0] == 'H1':
                    h1.setdefault(int(f[1]), set()).add(f[3])
    edge_distance = lambda s: min(s % 8, 7 - s % 8, s // 8, 7 - s // 8)
    corner_boards = set()
    for index, moves in h1.items():
        board = chess.Board(nodes[index])
        king, queen, black = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
        assert independent['corner'](black) and len(moves) == 1
        assert sorted((abs(queen % 8 - black % 8), abs(queen // 8 - black // 8))) == [2, 3]
        move = chess.Move.from_uci(next(iter(moves)))
        assert move.from_square == queen and move in board.legal_moves
        assert independent['manhattan'](queen, move.to_square) == 1
        assert edge_distance(queen) == 2 and edge_distance(move.to_square) == 1
        assert independent['final_cage'](king, move.to_square, black)
        corner_boards.add(board.board_fen())
    assert len(corner_boards) == len(h1) == 416

    # A final cage necessarily puts Black at a corner or its orthogonal neighbour.
    corners = (chess.A1, chess.A8, chess.H1, chess.H8)
    possible_black = {b for b in chess.SQUARES
                      if any(independent['manhattan'](b, c) <= 1 for c in corners)}
    shapes = Counter()
    for black in possible_black:
        for queen in chess.SQUARES:
            for king in chess.SQUARES:
                if len({king, queen, black}) != 3:
                    continue
                board = independent['position'](king, queen, black)
                if not board.is_valid():
                    continue
                pair = independent['final_cage'](king, queen, black)
                if pair is None:
                    continue
                corner, other = pair
                offset = (abs(queen % 8 - corner % 8), abs(queen // 8 - corner // 8))
                if corner // 8 == other // 8:
                    offset = offset[::-1]
                shapes[str(offset)] += 1
    assert shapes == {'(1, 3)': 896}, shapes
    print(json.dumps({'old_source': '3862b13d949db253', 'new_source': identity[0],
                      'every_graph_record_identical_except_source_header': True,
                      **counts, 'H1_states_and_distinct_positions': len(h1),
                      'every_H1_is_one_legal_orthogonal_step_towards_unique_nearest_edge': True,
                      'every_H1_establishes_the_final_cage': True,
                      'all_legal_final_cage_shapes': dict(shapes)}, indent=2))


if __name__ == '__main__':
    main()
