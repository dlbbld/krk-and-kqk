"""Rule-priority and failure controls for the queen half-board startup study."""
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/checks"))
from kqk_half_no_quick_check import (
    edges_for, frame, initial_states, ordinary_moves, policy, unframe, universal_values,
)


class NoQuickControls(unittest.TestCase):
    def test_frames_roundtrip_in_both_axes_and_directions(self):
        for axis in ("rank", "file"):
            for positive in (False, True):
                for square in chess.SQUARES:
                    self.assertEqual(unframe(*frame(square, axis, positive), axis, positive), square)

    def test_opposition_check_precedes_king_approach_and_mates(self):
        for state, expected_rule, expected_move in (
            ((chess.A3, chess.C2, chess.A1, "rank"), "FR4", "c2c1"),
            ((chess.C1, chess.B3, chess.A1, "file"), "FF4", "b3a3"),
        ):
            rule, moves = policy(state)
            self.assertEqual(rule, expected_rule)
            self.assertEqual([m.uci() for m in moves], [expected_move])
            self.assertEqual(edges_for(state, rule, moves), [(expected_move, "-", None)])

    def test_only_b1_excludes_stalemate_in_the_literal_proposal(self):
        state = chess.A1, chess.C5, chess.A8, "rank"
        rule, moves = policy(state)
        self.assertEqual(rule, "FR1")
        self.assertIn(chess.Move.from_uci("c5c7"), moves)
        self.assertIn(("c5c7", "-", "stalemate"), edges_for(state, rule, moves))

    def test_both_initial_axes_remain_available(self):
        self.assertEqual(set(initial_states((chess.A1, chess.C3, chess.E4))),
                         {(chess.A1, chess.C3, chess.E4, "rank"),
                          (chess.A1, chess.C3, chess.E4, "file")})

    def test_universal_solver_keeps_a_bad_white_choice_or_black_reply(self):
        a, b, c, d = [(i, 0, 0, "rank") for i in range(4)]
        graph = {
            a: ("FR4", [("mate", "-", None)]),
            b: ("FR1", [("move", "reply", a), ("bad", "-", "stalemate")]),
            c: ("FR5", [("move", "reply1", a), ("move", "reply2", c)]),
            d: ("FR6", [("move", "reply", a)]),
        }
        self.assertEqual(universal_values(graph), {a: 1, d: 2})


if __name__ == "__main__":
    unittest.main()
