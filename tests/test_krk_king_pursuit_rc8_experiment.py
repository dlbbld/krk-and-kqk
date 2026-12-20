"""Replay Daniel's Rc8 continuations against the isolated experimental rules."""
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/checks"))
import krk_king_pursuit_rc8_experiment as trial


class PursuitLines(unittest.TestCase):
    opening = "Rf1 Kb3 Kb1 Kc3 Rf8 Kb3 "
    chase = "Rc8 Kb4 Kb2 Kb5 Kb3 Kb6 Kb4 Kb7 Rc1 "

    def replay(self, text):
        board = chess.Board("8/8/8/8/8/8/2k5/K2R4 w - - 0 1")
        mode = None
        for san in text.split():
            move = board.parse_san(san)
            if board.turn == chess.WHITE:
                a, r, b, _ = trial.base.state_of(board, mode)
                label, choices = trial.rule_moves(a, r, b, mode)
                target = (move.to_square, r) if move.from_square == a else (a, move.to_square)
                modes = [q for x, y, q in choices if (x, y) == target]
                self.assertEqual(len(modes), 1, (board.fen(), label, san))
                mode = modes[0]
            board.push(move)
        return board, mode

    def test_cut_replaces_the_long_way(self):
        board, mode = self.replay(self.opening)
        state = trial.base.state_of(board, mode)
        self.assertEqual({r for _, r, _ in trial.base.rule_moves(*state)[1]},
                         {chess.A8, chess.C8})
        self.assertEqual([r for _, r, _ in trial.rule_moves(*state)[1]], [chess.C8])

    def test_walk_after_kb8(self):
        board, mode = self.replay(self.opening + self.chase + "Kb8")
        a, r, b, _ = trial.base.state_of(board, mode)
        for choices in (trial.base.rule_moves(a, r, b)[1], trial.rule_moves(a, r, b, mode)[1]):
            self.assertEqual([(x, y) for x, y, _ in choices], [(chess.B5, chess.C1)])

    def test_examples(self):
        after_walk = self.chase + "Kb8 Kb5 "
        for line in (
            after_walk + "Kb7 Rc2 Ka7 Ka5 Kb7 Rc1 Ka7 Rb1 Ka8 Kb6 Kb8 Rc1 Ka8 Rc8#",
            after_walk + "Ka7 Ka5 Kb7 Rc2 Ka7 Rb2 Ka8 Kb6 Kb8 Rc2 Ka8 Rc8#",
            after_walk + "Ka8 Ka6 Kb8 Rc2 Ka8 Rc8#",
            after_walk + "Ka8 Kb6 Kb8 Rc2 Ka8 Rc8#",
            self.chase + "Kb6 Rc2 Ka6 Ka4 Kb6 Rc1 Ka6 Rb1 Ka7 Ka5 Ka8 Kb6 Kb8 Rc1 Ka8 Rc8#",
            "Rc8 Ka3 Ka1 Kb3 Rc1 Ka3 Rb1 Ka4 Ka2 Ka5 Ka3 Ka6 Ka4 Ka7 Ka5 Ka8 Kb6 Kb8 Rc1 Ka8 Rc8#",
            "Rc8 Ka3 Ka1 Kb3 Rc1 Ka4 Ka2 Kb4 Rc2 Ka5 Rb2",
        ):
            with self.subTest(line=line):
                board, _ = self.replay(self.opening + line)
                self.assertEqual(board.is_checkmate(), line.endswith("#"))
