"""Check whether every reachable H1 final-cage move is already an H3 Follow move."""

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
    parser.add_argument('graph', type=Path, help='Current complete KQK graph export')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / 'tools'))
    from method_tools import artifact_identity
    identity = artifact_identity('queen')
    tree = ast.parse((root / 'review/review07_check.py').read_text())
    definitions = ast.Module(body=[node for node in tree.body if isinstance(node, ast.FunctionDef)],
                             type_ignores=[])
    independent = {'chess': chess, 'lru_cache': lru_cache, 're': re}
    exec(compile(definitions, 'independent_kqk_instructions', 'exec'), independent)
    knight, cage, band = independent['knight'], independent['cage'], independent['band']
    same_side = independent['same_side']
    nodes, moves = {}, {}
    with args.graph.open() as stream:
        for row in stream:
            fields = row.rstrip('\n').split('\t')
            if fields[0] == 'source':
                assert fields[1] == identity[0]
            elif fields[0] == 'node':
                assert fields[3] == '0' and fields[4] != '-'
                nodes[int(fields[1])] = (fields[5], re.search(r'phase: (\w+)', fields[6]).group(1))
            elif fields[0] == 'edge' and fields[6].split()[0] == 'H1':
                moves.setdefault(int(fields[1]), set()).add(fields[3])
    counts, examples, unique = Counter(), {}, {}
    for index, original in moves.items():
        fen, phase = nodes[index]
        board = chess.Board(fen)
        king, queen, black = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                              board.king(False))
        label, choices = independent['expected'](king, queen, black, phase)
        assert label == 'H1' and set(choices) == original
        key = (king, queen, black)
        if key in unique:
            assert unique[key] == original
            continue
        unique[key] = original
        assert cage(king, queen, black) is not None and band(king, queen, black) is None
        assert not (independent['edge'](queen) and knight(queen, black)), 'H2 also applies'
        follow = {move.uci() for move in board.legal_moves
                  if move.from_square == queen and knight(move.to_square, black)
                  and same_side(queen, move.to_square, black)
                  and cage(king, move.to_square, black) is not None}
        for uci in original:
            destination = chess.Move.from_uci(uci).to_square
            assert same_side(queen, destination, black)
            assert band(king, destination, black)
        if original == follow:
            category = 'same_unique_final_move'
            assert len(original) == 1
        elif not follow:
            category = 'final_move_not_at_knight_distance_no_follow'
            assert independent['corner'](black)
            assert all(not knight(chess.Move.from_uci(uci).to_square, black) for uci in original)
        else:
            category = 'follow_also_allows_nonfinal_move'
            assert len(original) == 1 and len(follow) == 2 and original < follow
            assert all(not band(king, chess.Move.from_uci(uci).to_square, black)
                       for uci in follow - original)
        counts[category] += 1
        examples.setdefault(category, {'fen': fen,
                                      'H1_moves': [board.san(chess.Move.from_uci(uci)) for uci in sorted(original)],
                                      'H3_candidates': [board.san(chess.Move.from_uci(uci)) for uci in sorted(follow)]})

    # A counterexample that begins with all phase-three entry conditions satisfied.
    board = independent['board_at'](chess.E5, chess.D3, chess.B2)
    phase = independent['initial'](chess.E5, chess.D3, chess.B2)
    assert phase == 'ReachFinalCage' and knight(chess.D3, chess.B2)
    for token in ('Qc4', 'Ka1'):
        move = board.parse_san(token)
        if board.turn:
            label, choices = independent['expected'](chess.E5, chess.D3, chess.B2, phase)
            assert label == 'H3' and move.uci() in choices
            phase = choices[move.uci()]
        board.push(move)
    label, choices = independent['expected'](chess.E5, chess.C4, chess.A1, phase)
    assert label == 'H1' and set(choices) == {'c4b4'}
    assert not knight(chess.B4, chess.A1) and band(chess.E5, chess.B4, chess.A1)
    stalemates = []
    for token in ('Qb3', 'Qc2'):
        move = board.parse_san(token)
        after = board.copy(stack=False)
        after.push(move)
        assert knight(move.to_square, chess.A1) and after.is_stalemate()
        assert cage(chess.E5, move.to_square, chess.A1) is None
        stalemates.append(token)
    assert sum(counts.values()) == len(unique)
    result = {'source': identity[0], 'H1_graph_states': len(moves),
              'distinct_H1_positions': len(unique), 'counts': dict(counts), 'examples': examples,
              'counterexample': {'start': 'White Ke5 Qd3, Black Kb2, White to move',
                                'line': '1. Qc4 Ka1 2. Qb4',
                                'H3_alternatives_are_stalemate': stalemates}}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
