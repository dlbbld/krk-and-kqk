"""Daniel's Rh1 lines and their rotated and reflected positions."""
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/checks"))
import krk_king_pursuit_rh1_experiment as trial


class CornerPursuit(unittest.TestCase):
    def follow(self, text):
        board = trial.base.position(*trial.START[:3])
        mode = None
        for token in text.split():
            move = board.parse_san(token)
            if board.turn == chess.WHITE:
                a, r, b, _ = trial.base.state_of(board, mode)
                label, options = trial.rule_moves(a, r, b, mode)
                after = (move.to_square, r) if move.from_square == a else (a, move.to_square)
                matches = [q for x, y, q in options if (x, y) == after]
                self.assertEqual(len(matches), 1, (board.fen(), label, token))
                mode = matches[0]
            board.push(move)
        return board, mode

    def test_both_sides(self):
        common = "Rh1 Kc3 Rh4 Kb3 Kb1 Kc3 Kc1 "
        game, _ = self.follow(common + "Kd3 Kb2 Kd2 Rh3 Ke2 Kc1 Ke1 Rh2 Kf1 Kd1 Kg1 "
                                      "Ra2 Kf1 Rb2 Kg1 Ke1 Kh1 Kf2 Kh2 Rb3 Kh1 Rh3#")
        self.assertTrue(game.is_checkmate())
        self.follow(common + "Kb3 Kd2 Kb2 Rh3")
        self.follow(common + "Kd3 Kb2 Kd2 Rh3 Kd1 Rh2")

    def test_all_orientations(self):
        # Generate replies directly with python-chess, separately from the
        # checker. For each orientation compare the four reply bounds.
        lengths = {}

        def longest(board, mode):
            if board.is_checkmate():
                self.assertFalse(board.turn)
                return 0
            self.assertTrue(board.rooks)
            key = board.kings, board.rooks, board.occupied_co[chess.WHITE], board.turn, mode
            if key in lengths:
                return lengths[key]
            self.assertFalse(board.is_stalemate() or board.is_repetition())
            if board.turn == chess.BLACK:
                moves = [(move, mode) for move in board.legal_moves]
            else:
                a, r, b, _ = trial.base.state_of(board, mode)
                _, options = trial.rule_moves(a, r, b, mode)
                moves = [(chess.Move(a, x) if a != x else chess.Move(r, y), q)
                         for x, y, q in options]
            self.assertTrue(moves)
            remaining = []
            for move, after in moves:
                self.assertIn(move, board.legal_moves)
                board.push(move)
                remaining.append(longest(board, after))
                board.pop()
            lengths[key] = int(board.turn) + max(remaining)
            return lengths[key]

        for direction in trial.base.PUSHES:
            def transform(sq):
                return trial.base.square_at(chess.square_file(sq), chess.square_rank(sq), direction)

            a, r, b = map(transform, trial.START[:3])
            board = trial.base.position(a, r, b)
            _, choices = trial.rule_moves(a, r, b)
            self.assertEqual(choices, [(a, transform(chess.H1), None)])
            board.push(chess.Move(r, transform(chess.H1)))
            counts = {}
            for reply in list(board.legal_moves):
                board.push(reply)
                counts[reply.to_square] = 1 + longest(board, None)
                board.pop()
            self.assertEqual(counts, {transform(chess.B3): 18, transform(chess.C3): 20,
                                      transform(chess.D2): 19, transform(chess.D3): 20})
