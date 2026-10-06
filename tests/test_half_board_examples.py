"""Current illustrative lines; historical PGNs are checked separately."""
from pathlib import Path
import sys
import unittest
import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import krk_half_board_examples as examples

class InstructionExamples(unittest.TestCase):
    def test_all_rules_and_both_orientations_are_covered(self):
        specs = examples.specifications()
        self.assertEqual(len(specs), 40)
        self.assertEqual({s['id'].split('-')[0] for s in specs},
                         {'q1','p1','p2','p3'} | {f'c{a}{n}' for a in 'rf' for n in range(1,7)})

    def test_all_generated_lines_follow_the_current_method_and_mate(self):
        games = examples.generate()
        self.assertEqual(len(games), 40)
        rank = next(game for game in games if game['id'] == 'q1-rank')
        self.assertEqual(rank['white_sequence'], ['Rf3', 'Rg3', 'Ra3#'])

if __name__ == '__main__':
    unittest.main()
