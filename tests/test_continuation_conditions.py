"""A free axis choice must not double-count one failed continuation edge."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/checks'))
from explicit_continuations_check import Branch, QUARTER, gaps, maneuver_problems


class ContinuationConditions(unittest.TestCase):
    def test_maneuver_king_step_cannot_restart_its_first_step(self):
        fens = {'0': '8/8/8/8/2K5/2R5/8/1k6 w - - 2 2'}
        edges = [('0', 'c4b3', 'b1a1', '1', 'R2')]
        self.assertEqual(gaps(QUARTER, fens, {'1': {'R2.2'}}, edges)[0], {})
        self.assertEqual(gaps(QUARTER, fens, {'1': {'R2'}}, edges)[0], {'R2 -> R2': 1})

    def test_maneuver_rook_label_cannot_hide_another_king_move(self):
        fens = {'0': '8/8/8/8/2K5/2R5/8/1k6 w - - 2 2'}
        edges = [('0', 'c4b3', 'b1a1', '1', 'R2.2')]
        errors, _ = maneuver_problems('KRK quarter-board', fens, edges)
        self.assertIn('R2.2 must move the rook', errors)

    def test_inverting_one_branch_flags_one_edge_with_two_wrong_rule_labels(self):
        table = {'B1': Branch(lambda k, q, b: False, 'black', {'Z2'}, {'FR5', 'FF5'})}
        fens = {'0': 'k7/8/8/8/8/8/8/K1Q5 w - - 0 1'}
        labels = {'1': {'FR5', 'FF5'}}
        edges = [('0', 'c1c6', 'a8b8', '1', 'B1')]
        self.assertEqual(gaps(table, fens, labels, edges)[0], {})
        wrong, _, checked, branches, bad_edges = gaps(table, fens, labels, edges, invert=True)
        self.assertEqual(wrong, {'B1 -> FF5': 1, 'B1 -> FR5': 1})
        self.assertEqual(checked, {'B1': 1})
        self.assertEqual(branches, {'B1 exit': 1})
        self.assertEqual(bad_edges, 1)
