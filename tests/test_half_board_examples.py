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
        self.assertEqual(len(specs), 34)
        self.assertEqual({s['id'].split('-')[0] for s in specs},
                         {'z1','b1','b2','b3','b4'} | {f'fr{n}' for n in range(1,8)} | {f'ff{n}' for n in range(1,8)})

    def test_all_generated_lines_follow_the_current_method_and_mate(self):
        games = examples.generate()
        self.assertEqual(len(games), 34)
        rank = next(game for game in games if game['id'] == 'z1-rank')
        self.assertEqual([m['san'] for m in rank['allowed_moves']], ['Rf3'])
        file = next(game for game in games if game['id'] == 'z1-file')
        self.assertEqual([m['san'] for m in file['allowed_moves']], ['Rc6'])

    def test_published_files_and_document_headings_match_the_generated_examples(self):
        root = Path(__file__).resolve().parents[1]
        examples.check_published(examples.generate(), root / 'docs/methods/examples',
                                 root / 'docs/methods/krk-half-board-method.md')

if __name__ == '__main__':
    unittest.main()
