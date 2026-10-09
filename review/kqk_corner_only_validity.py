"""Check whether the corner/knight picture alone defines valid KQK cages."""

import ast
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

import chess


def main():
    root = Path(__file__).resolve().parents[1]
    tree = ast.parse((root / 'review/review08_check.py').read_text())
    definitions = ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef)],
                             type_ignores=[])
    independent = {'chess': chess, 'lru_cache': lru_cache}
    exec(compile(definitions, 'review08_independent_geometry', 'exec'), independent)
    shapes, discrepancies = Counter(), Counter()
    count, geometric_count = 0, 0
    for king in chess.SQUARES:
        for queen in chess.SQUARES:
            for black in chess.SQUARES:
                if len({king, queen, black}) != 3 or independent['adjacent'](king, black):
                    continue
                rect = independent['rectangle'](queen, black)
                if rect is None or independent['inside'](king, rect):
                    continue
                # Count squares after Black leaves its present square, as in
                # the method's definition; Black must not shield later squares.
                white = chess.Board(None)
                white.set_piece_at(king, chess.Piece(chess.KING, True))
                white.set_piece_at(queen, chess.Piece(chess.QUEEN, True))
                attacked = set(white.attacks(king)) | set(white.attacks(queen))
                available = [s for s in chess.SQUARES if s != queen
                             and independent['inside'](s, rect) and s not in attacked]
                width = rect[0][1] - rect[0][0] + 1
                height = rect[1][1] - rect[1][0] + 1
                assert len(available) == (width - 1) * (height - 1) - min(width - 1, height - 1)
                valid = len(available) >= 2
                forbidden_shape = tuple(sorted((width, height))) in ((2, 2), (2, 3))
                assert valid == (not forbidden_shape)
                corner_picture = any(
                    independent['inside'](corner, rect)
                    and sorted((abs(queen % 8 - corner % 8), abs(queen // 8 - corner // 8)))
                    in ([1, 1], [1, 2])
                    for corner in (chess.A1, chess.A8, chess.H1, chess.H8))
                assert valid == (not corner_picture)
                geometric_count += 1
                # Counts below concern the method's safe queen placements.
                if independent['adjacent'](queen, black) and not independent['adjacent'](queen, king):
                    continue
                proposed = not (independent['corner'](black) and independent['knight'](queen, black))
                if not valid:
                    shapes[str((width, height))] += 1
                if proposed != valid:
                    board = independent['position'](king, queen, black, False)
                    assert proposed and board.is_check()
                    discrepancies['checkmate' if board.is_checkmate() else 'check_with_one_free_square'] += 1
                count += 1

    board = chess.Board('8/8/8/8/8/7Q/k1K5/8 w - - 0 1')
    assert board.is_valid()
    board.push_san('Qb3+')
    king, queen, black = chess.C2, chess.B3, chess.A2
    assert independent['rectangle'](queen, black) is not None
    assert not independent['inside'](king, independent['rectangle'](queen, black))
    assert independent['unattacked'](king, queen, black) == [chess.A1]
    assert not independent['corner'](black)
    assert [board.san(m) for m in board.legal_moves] == ['Ka1']
    board.push_san('Ka1')
    assert independent['corner'](board.king(False)) and independent['knight'](queen, board.king(False))
    fixed_white = board.copy(stack=False)
    fixed_white.turn = False
    assert fixed_white.is_stalemate()

    checking_finish = chess.Board('8/8/8/8/7Q/k1K5/8/8 w - - 0 1')
    assert checking_finish.is_valid()
    checking_finish.push_san('Qb4+')
    assert len(independent['unattacked'](chess.C3, chess.B4, chess.A3)) == 2
    assert [checking_finish.san(m) for m in checking_finish.legal_moves] == ['Ka2']
    checking_finish.push_san('Ka2')
    assert independent['final_cage'](chess.C3, chess.B4, chess.A2) == (chess.A1, chess.A2)
    print(json.dumps({'geometric_cage_placements_checked': geometric_count,
                      'safe_queen_cage_placements': count,
                      'invalid_rectangle_sizes_including_queen_walls': dict(sorted(shapes.items())),
                      'corner_only_definition_extra_placements': dict(discrepancies),
                      'rectangle_size_test_equivalent_to_current_definition': True,
                      'queen_next_to_or_at_knight_distance_from_enclosed_corner_test_equivalent': True,
                      'all_disagreements_with_corner_only_definition_are_checks': True,
                      'counterexample': {'start': 'White Kc2 Qh3; Black Ka2; White to move',
                                         'line': '1. Qb3+ Ka1',
                                         'only_unattacked_cage_square': 'a1',
                                         'black_has_no_move_if_white_pieces_stay_fixed': True},
                      'valid_checking_finish': {'start': 'White Kc3 Qh4; Black Ka3; White to move',
                                                'line': '1. Qb4+ Ka2',
                                                'unattacked_cage_squares': ['a1', 'a2']}}, indent=2))


if __name__ == '__main__':
    main()
