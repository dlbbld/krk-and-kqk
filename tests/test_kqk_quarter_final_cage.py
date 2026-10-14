"""Concrete final targets must stop shrinking before the old stalemate cage."""
from collections import Counter
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/checks'))
import kqk_quarter_final_cage_check as model
sys.path.pop(0)


def position(*names):
    return tuple(map(chess.parse_square, names))


class QueenQuarterFinalCage(unittest.TestCase):
    def test_example_builds_the_new_final_then_reaches_band_and_mates(self):
        board = model.board_at(*position('d6', 'e7', 'a8'))
        for san in ('Qd7', 'Kb8', 'Kc6', 'Ka8', 'Qb7#'):
            board.push_san(san)
        self.assertTrue(board.is_checkmate())

    def test_new_queen_target_stops_a_stalemating_overshrink(self):
        p = position('d6', 'e7', 'a8')
        board = model.board_at(*p)
        self.assertTrue(board.is_valid())
        rule, moves = model.one_line_moves(p, list(board.legal_moves))
        self.assertEqual(rule, 'FR1')
        self.assertEqual([m.uci() for m in moves], ['e7d7'])
        board.push_uci('e7c7')
        self.assertTrue(board.is_stalemate())

    def test_king_repositions_to_guard_the_new_queen_target(self):
        p = position('f6', 'e7', 'a8')
        board = model.board_at(*p)
        rule, moves = model.one_line_moves(p, list(board.legal_moves))
        self.assertEqual((rule, [m.uci() for m in moves]), ('FR2', ['f6e6']))
        board.push_uci('f6e6')
        board.push_uci('a8b8')
        p = position('e6', 'e7', 'b8')
        rule, moves = model.one_line_moves(p, list(board.legal_moves))
        self.assertEqual((rule, [m.uci() for m in moves]), ('FR1', ['e7d7']))

    def test_blocked_shrink_target_is_handled_by_priority_or_the_same_r5_move(self):
        p = position('d7', 'c6', 'b8')
        board = model.board_at(*p)
        self.assertTrue(board.is_valid())
        self.assertNotIn(chess.Move.from_uci('d7c7'), board.legal_moves)
        counts = Counter()
        model.phase_three(p, list(board.legal_moves), counts)
        self.assertEqual(counts['original_R4_condition'], 0)
        self.assertEqual(counts['filtered_size_floor_R4_condition'], 1)
        self.assertEqual(counts['filtered_size_floor_R4_R5_move_set_differences'], 0)


if __name__ == '__main__':
    unittest.main()
