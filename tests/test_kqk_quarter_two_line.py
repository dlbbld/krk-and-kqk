"""Queen-first transition: safety, priority and limits of the R3 prohibition."""
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/checks'))
import kqk_quarter_two_line_check as model
sys.path.pop(0)


class QueenQuarterTwoLine(unittest.TestCase):
    def test_daniels_example_and_stalemate(self):
        result = model.examples()
        self.assertEqual(result['daniel']['king_step_Kf6'], 'stalemate')
        self.assertEqual(result['daniel']['result'], 'new final cage')

    def test_queen_may_leave_protection_before_the_final_cage(self):
        state = chess.E5, chess.E6, chess.F8, False
        rule, moves = model.policy(state, False)
        self.assertEqual((rule, [m.uci() for m in moves]), ('OneLine', ['e6d7']))
        self.assertFalse(model.connected(chess.E5, chess.D7))
        self.assertGreater(model.interior(chess.D7, chess.F8), 3)

    def test_direct_final_cage_takes_priority(self):
        state = chess.D6, chess.C6, chess.A7, False
        rule, moves = model.policy(state, False)
        self.assertEqual(rule, 'Final')
        self.assertTrue(moves)
        self.assertTrue(all(model.interior(m.to_square, chess.A7) == 3 for m in moves))

    def test_blanket_ban_repeats_where_retaining_r3_supplies_a_safe_step(self):
        state = chess.C3, chess.C4, chess.B7, False
        self.assertEqual(model.policy(state, True)[0], 'R5')
        rule, moves = model.policy(state, False)
        self.assertEqual((rule, [m.uci() for m in moves]), ('R3', ['c3b4']))
        self.assertNotEqual(model.outcome(chess.B4, chess.C4, chess.B7)[0], 'stalemate')

    def test_a_checking_but_too_small_cage_is_not_a_usable_exit(self):
        state = chess.D7, chess.C6, chess.B8, False
        board = model.board_at(*state[:3])
        board.push_uci('c6c7')
        self.assertTrue(board.is_check())
        self.assertFalse(board.is_stalemate())
        self.assertEqual(model.interior(chess.C7, chess.B8), 2)
        self.assertNotIn(chess.Move.from_uci('c6c7'), model.policy(state, False)[1])


if __name__ == '__main__':
    unittest.main()
