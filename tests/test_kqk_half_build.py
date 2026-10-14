"""Controls for the phase-one investigation's selection and universal solver."""
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/checks"))
from kqk_half_build_check import build_moves, solve


class BuildControls(unittest.TestCase):
    def test_stalemate_is_removed_before_minimum_depth_selection(self):
        rule, moves = build_moves(chess.A1, chess.C1, chess.A8)
        self.assertEqual(rule, "B1")
        self.assertEqual({m.uci() for m in moves}, {"c1c6", "c1h6"})

    def test_daniel_example_requires_corner_rule_after_either_reply(self):
        rule, moves = build_moves(chess.C4, chess.G4, chess.A4)
        self.assertEqual(rule, "B2")
        self.assertIn(chess.Move.from_uci("g4h4"), moves)
        for black in (chess.A3, chess.A5):
            rule, moves = build_moves(chess.C4, chess.H4, black)
            self.assertEqual(rule, "B3")
            self.assertEqual({m.uci() for m in moves}, {"h4h1", "h4h8"})

    def test_repeated_edge_moves_permit_the_recorded_loop(self):
        for position, movement in (((chess.A1, chess.H3, chess.C2), "h3c8"),
                                   ((chess.A1, chess.C8, chess.B3), "c8h3")):
            rule, moves = build_moves(*position, mode="repeat_edge")
            self.assertEqual(rule, "B2")
            self.assertIn(chess.Move.from_uci(movement), moves)

    def test_mating_alternative_does_not_hide_cycle_failure_or_bad_reply(self):
        a, b, c, d, e = [(i, 0, 0) for i in range(5)]
        graph = {
            a: ("B1", [("m", "-", None)]),
            b: ("B2", [("m", "r1", a), ("m", "r2", None)]),
            c: ("B2", [("m1", "-", None), ("m2", "r", c)]),
            d: ("B2", [("m1", "-", None), ("m2", "-", "stalemate")]),
            e: ("B2", [("m", "r1", b), ("m", "r2", c)]),
        }
        self.assertEqual(solve(graph), {a: 1, b: 2})


if __name__ == "__main__":
    unittest.main()
