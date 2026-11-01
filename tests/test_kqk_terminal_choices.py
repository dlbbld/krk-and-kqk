"""Independent controls for the filter used to find every possible early mate."""
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/checks'))
from kqk_terminal_choices_check import cage_size, queen_checks, verify_half_wait_endings


class TerminalChoiceControls(unittest.TestCase):
    def test_old_wait_ending_cannot_authorize_a_mating_choice(self):
        text = (Path(__file__).resolve().parents[1]/'docs/methods/kqk-half-board-method.md').read_text(encoding='utf-8')
        self.assertTrue(verify_half_wait_endings(text))
        for restart in ('2.R1', '2.F1'):
            new = ('Then if this move produces mate, we are finished. Otherwise,\n'
                   f'  after any Black move, continue with {restart}.')
            old = f'Then after any Black move, continue with {restart}.'
            altered = text.replace(new, old, 1)
            self.assertNotEqual(altered, text)
            with self.assertRaises(AssertionError):
                verify_half_wait_endings(altered)

    def test_attack_filter_matches_python_chess_on_every_distinct_placement(self):
        checked = 0
        for king in range(64):
            for queen in range(64):
                if queen == king:
                    continue
                board = chess.Board(None)
                board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
                board.set_piece_at(queen, chess.Piece(chess.QUEEN, chess.WHITE))
                for black in range(64):
                    if black in (king, queen):
                        continue
                    board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
                    expected = black in board.attacks(queen)
                    self.assertEqual(queen_checks(king, queen, black), expected,
                                     (king, queen, black))
                    board.remove_piece_at(black)
                    checked += 1
        self.assertEqual(checked, 64 * 63 * 62)

    def test_mating_move_need_not_leave_a_geometric_cage(self):
        for black, expected in ((chess.A8, 4), (chess.B8, None)):
            board = chess.Board(None)
            board.turn = chess.BLACK
            board.set_piece_at(chess.B6, chess.Piece(chess.KING, chess.WHITE))
            board.set_piece_at(chess.B7, chess.Piece(chess.QUEEN, chess.WHITE))
            board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
            self.assertTrue(board.is_valid())
            self.assertTrue(board.is_checkmate())
            self.assertEqual(cage_size(chess.B6, chess.B7, black), expected)


if __name__ == '__main__':
    unittest.main()
