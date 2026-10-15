"""Concrete counterexamples and handover boundaries for quarter-board research."""
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools/checks'))
import kqk_quarter_stalemate_model as model


class QueenQuarterStalemate(unittest.TestCase):
    def test_cage_check_forces_the_same_corner_trap(self):
        k, q, b = chess.D7, chess.C7, chess.B8
        self.assertEqual(model.cage_picture(k, q, b), 'check_forces_corner_trap')
        board = model.board_at(k, q, b, chess.BLACK)
        self.assertTrue(board.is_check())
        self.assertEqual([m.uci() for m in board.legal_moves], ['b8a8'])
        board.push_uci('b8a8')
        board.push_uci('d7c6')
        self.assertTrue(board.is_stalemate())

    def test_a_one_square_cage_can_be_immediate_mate(self):
        board = model.board_at(chess.C6, chess.B7, chess.A8, chess.BLACK)
        self.assertTrue(board.is_checkmate())
        self.assertIsNone(model.cage_picture(chess.C6, chess.B7, chess.A8))

    def test_shrink_target_condition_needs_edge_and_knight_distance(self):
        self.assertTrue(model.forbidden_target(chess.E6, chess.F8, chess.F6))
        self.assertFalse(model.forbidden_target(chess.C4, chess.B7, chess.B4))
        board = model.board_at(chess.C3, chess.C4, chess.B7)
        board.push_uci('c3b4')
        self.assertFalse(board.is_stalemate())

    def test_wall_entry_requires_one_step_before_reusing_the_finish(self):
        state = chess.D8, chess.D7, chess.B8, 'FinishEntry', chess.A8, True
        self.assertIsNone(model.band(*state[:3]))
        rule, choices = model.corner_choices(state)
        self.assertEqual((rule, [(m.uci(), p) for m, p in choices]),
                         ('LeaveWall', [('d8e8', 'FinishEntry')]))
        self.assertIsNotNone(model.band(chess.E8, chess.D7, chess.A8))

    def test_r5_must_also_exclude_the_stalemating_shrink_target(self):
        state = chess.E7, chess.F8, chess.H7, False
        board = model.board_at(*state[:3])
        board.push_uci('e7f7')
        self.assertTrue(board.is_stalemate())
        rule, moves = model.two_line_policy(state)
        self.assertEqual((rule, [m.uci() for m in moves]), ('R5', ['e7e8']))
