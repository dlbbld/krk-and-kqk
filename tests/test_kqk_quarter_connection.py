"""Queen connection: stalemate priority, repeated preparation and universal choice."""
import importlib.util
from pathlib import Path
import unittest

import chess

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    'quarter_connection', ROOT / 'tools/checks/kqk_quarter_connection_check.py')
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


def position(*squares):
    return tuple(map(chess.parse_square, squares))


class QueenQuarterConnection(unittest.TestCase):
    def test_all_three_rules_have_safe_legal_examples(self):
        for names, expected in [(('c1', 'e3', 'a2'), 'C3'),
                                (('c1', 'e2', 'a1'), 'C2'),
                                (('a1', 'c6', 'd4'), 'C4')]:
            p = position(*names)
            board = MODEL.board_at(*p)
            self.assertTrue(board.is_valid())
            rule, moves, _, _ = MODEL.policy(*p)
            self.assertEqual(rule, expected)
            self.assertTrue(moves)
            for move in moves:
                self.assertIn(move, board.legal_moves)
                self.assertIn(MODEL.outcome(p[0], move.to_square, p[2])[0],
                              ('continue', 'mate'))

    def test_only_direct_connection_stalemates_so_literal_c4_has_a_gap(self):
        p = position('c1', 'c4', 'a1')
        rule, moves, raw, filtered = MODEL.policy(*p)
        self.assertEqual((rule, raw, filtered), ('C4', 1, 0))
        self.assertTrue(moves)
        board = MODEL.board_at(*p)
        board.push_uci('c4c2')
        self.assertTrue(board.is_stalemate())
        rule, moves, _, _ = MODEL.policy(*p, literal_c4_condition=True)
        self.assertEqual((rule, moves), ('C4', []))

    def test_three_move_line_repeats_c4_then_connects(self):
        board = MODEL.board_at(*position('c1', 'h4', 'a2'))
        for expected, white, black in [('C4', 'h4c4', 'a2a1'),
                                        ('C4', 'c4d4', 'a1a2'),
                                        ('C3', 'd4d2', 'a2b3')]:
            p = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                 board.king(False))
            rule, moves, _, _ = MODEL.policy(*p)
            self.assertEqual(rule, expected)
            self.assertIn(chess.Move.from_uci(white), moves)
            for uci in (white, black):
                move = chess.Move.from_uci(uci)
                self.assertIn(move, board.legal_moves)
                board.push(move)
        self.assertTrue(MODEL.connected(board.king(True),
                                       next(iter(board.pieces(chess.QUEEN, True)))))

    def test_universal_solver_rejects_cycle_despite_an_available_success(self):
        p = position('a1', 'e3', 'h8')
        graph = {p: ('C4', [('finish', '-', None), ('repeat', '-', p)])}
        self.assertNotIn(p, MODEL.solve(graph))

    def test_universal_solver_rejects_gap_despite_an_available_success(self):
        p = position('a1', 'e3', 'h8')
        graph = {p: ('C4', [('finish', '-', None), ('missing', '-', 'gap')])}
        self.assertNotIn(p, MODEL.solve(graph))


if __name__ == '__main__':
    unittest.main()
