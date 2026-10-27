"""The line-following phase uses a table row before the queen reaches its lock."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/checks'))
from skipped_condition_check import METHODS, not_on_line_support, not_on_support, sq


def symmetries(*squares):
    for flip_file in (False, True):
        for flip_rank in (False, True):
            row = [(7-f if flip_file else f, 7-r if flip_rank else r)
                   for f, r in squares]
            yield row
            yield [(r, f) for f, r in row]


class LineSupportCondition(unittest.TestCase):
    def test_support_is_defined_while_queen_is_away_from_its_lock(self):
        # Qb6 has no final-lock lookup; Qb5 is also the opposite corner's lock.
        # In this a1 file cage both positions use the b4 row and support c2.
        for queen in ('b5', 'b6', 'b4'):
            for king, piece, black in symmetries(sq('c2'), sq(queen), sq('a1')):
                self.assertIs(not_on_line_support(king, piece, black, 'L'), False)
            for king, piece, black in symmetries(sq('d2'), sq(queen), sq('a1')):
                self.assertIs(not_on_line_support(king, piece, black, 'L'), True)

    def test_opposite_corner_row_is_not_used(self):
        for king, piece, black in symmetries(sq('c7'), sq('b5'), sq('a3')):
            self.assertIs(not_on_line_support(king, piece, black, 'L'), True)
        self.assertIs(not_on_support(sq('c7'), sq('b5'), sq('a3'), 'M'), False)
        self.assertIs(dict(METHODS['kqk-quarter']['L'])['L3'], not_on_line_support)

    def test_missing_or_non_line_cage_remains_undefined(self):
        self.assertIsNone(not_on_line_support(sq('c2'), sq('c5'), sq('a3'), 'L'))
        self.assertIsNone(not_on_line_support(sq('c2'), sq('b3'), sq('a1'), 'L'))
        self.assertIsNone(not_on_line_support(sq('a2'), sq('b5'), sq('a1'), 'L'))


if __name__ == '__main__':
    unittest.main()
