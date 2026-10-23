"""Candidate-selection controls for the global stalemate-exclusion experiment."""
from pathlib import Path
import sys
import unittest

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/checks"))
from kqk_half_no_stalemate_check import filtered_policy, nonstalemating
from kqk_half_no_quick_check import edges_for


class NonstalemateControls(unittest.TestCase):
    def test_bad_tightening_is_excluded_before_depth_selection(self):
        state = chess.A1, chess.C5, chess.A8, "rank"
        rule, moves = filtered_policy(state)
        self.assertEqual(rule, "FR1")
        self.assertEqual({m.uci() for m in moves}, {"c5e7"})

    def test_filtered_king_approach_continues_to_existing_wait_rule(self):
        state = chess.A1, chess.C7, chess.A8, "rank"
        self.assertFalse(nonstalemating(*state[:3], chess.Move.from_uci("a1b2")))
        rule, moves = filtered_policy(state)
        self.assertEqual(rule, "FR6")
        self.assertEqual([m.uci() for m in moves], ["c7h7"])
        self.assertTrue(all(nonstalemating(*state[:3], m) for m in moves))

    def test_mate_is_retained_in_both_axes(self):
        for state, expected in (
            ((chess.A3, chess.C2, chess.A1, "rank"), "c2c1"),
            ((chess.C1, chess.B3, chess.A1, "file"), "b3a3"),
        ):
            rule, moves = filtered_policy(state)
            self.assertEqual([m.uci() for m in moves], [expected])
            self.assertEqual(edges_for(state, rule, moves), [(expected, "-", None)])

    def test_phase_one_keeps_its_filter_before_minimization(self):
        rule, moves = filtered_policy((chess.A1, chess.C1, chess.A8, None))
        self.assertEqual(rule, "B1")
        self.assertEqual({m.uci() for m in moves}, {"c1c6", "c1h6"})

    def test_disabling_filter_retains_known_bad_baseline_choices(self):
        state = chess.A1, chess.C7, chess.A8, "rank"
        rule, moves = filtered_policy(state, exclude_stalemate=False)
        self.assertEqual(rule, "FR5")
        self.assertEqual([m.uci() for m in moves], ["a1b2"])


if __name__ == "__main__":
    unittest.main()
