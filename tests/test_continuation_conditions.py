"""A free axis choice must not double-count one failed continuation edge."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/checks'))
from explicit_continuations_check import Branch, gaps


class ContinuationConditions(unittest.TestCase):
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
