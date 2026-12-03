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

    def test_a_manoeuvre_example_prints_the_whole_manoeuvre(self):
        games = {game['id']: game for game in examples.generate()}
        self.assertEqual(games['z1-file']['move_description'], 'White plays **1.Rc6 Kb1 2.Rc7 Ka1 3.Rc1#**.')
        self.assertEqual(games['z1-rank']['move_description'], 'White plays **1.Rf3 Ka2 2.Rg3 Ka1 3.Ra3#**.')
        for key, cage in (('fr7-check', 'rank'), ('ff7-check', 'file')):
            self.assertRegex(games[key]['move_description'],
                             rf'^White plays \*\*1\.R\w+\+\*\*; after \*\*1\.\.\.K\w+\*\* Black has left the {cage} cage '
                             r'and the trap mate follows: \*\*2\.R\w+ K\w+ 3\.R\w+#\*\*\.$')
        # Every other example still gives first moves only.
        for key, game in games.items():
            if key not in examples.MANOEUVRES:
                self.assertNotIn('1.', game['move_description'], key)


class ExplanationGames(unittest.TestCase):
    def test_the_method_document_prints_the_three_games_as_their_files_have_them(self):
        import krk_half_explanation_games as games
        self.assertEqual(games.check(), 3)

    def test_each_of_the_two_rule_games_uses_every_rule_and_no_trap_mate(self):
        import krk_half_explanation_games as games
        for name, required in games.REQUIRED.items():
            _, lines = games.rows(games.EXAMPLES / name)
            self.assertEqual({rule for _, _, rule, _ in lines}, set(required), name)
            self.assertEqual(lines[0][2], '1.2', name)      # the game starts without a half cage
            checks = [number for number, _, rule, _ in lines if rule in ('2.R4', '2.F4')]
            self.assertEqual(len(checks), 2, name)          # once the half cage shrinks, once it is mate
            self.assertEqual(checks[-1], len(lines), name)

    def test_a_changed_table_is_refused(self):
        import krk_half_explanation_games as games
        text = games.DOCUMENT.read_text(encoding='utf-8')
        for old, new in (('| 3 | Ra8 | 1.4 Go to another corner | Kc5 |', '| 3 | Ra8 | 1.3 Go to a corner | Kc5 |'),
                         ('| 2 | Rc7 | 0.1(2) Rook waiting move | Ka1 |', '| 2 | Rc7 | 0.1(3) Rook waiting move | Ka1 |'),
                         ('6.Re8+ Kd1 7.Re7 Kc1 8.Re1#', '6.Re8+ Kd1 7.Re7 Kc1 8.Rh7#')):
            self.assertEqual(text.count(old), 1)
            with self.assertRaises(SystemExit):
                games.check(text.replace(old, new))

    def test_book_and_formal_teaching_games_share_the_complete_trap_branches(self):
        import krk_half_explanation_games as games
        from method_game_tables import read_game

        def leaves(node):
            if node.is_end():
                yield tuple(node.board().move_stack)
            for child in node.variations:
                yield from leaves(child)

        for axis, book_name, tag, reply, line in (
                ('rank', 'krk-half-method-book-game.pgn', '2.R5', '6...Kb6', '6.Rh5+ Ka4 7.Rg5 Ka3 8.Ra5#'),
                ('file', 'krk-half-method-book-file-game.pgn', '2.F5', '6...Kf2', '6.Re8+ Kd1 7.Re7 Kc1 8.Re1#')):
            name = f'krk-half-explanation-{axis}.pgn'
            self.assertEqual(games.trap_variations(name, tag), [(reply, line)])
            book = read_game(games.EXAMPLES / book_name)
            formal = read_game(games.EXAMPLES / name)
            self.assertEqual(book.board(), formal.board())
            self.assertEqual(list(leaves(formal)), list(leaves(book)))


if __name__ == '__main__':
    unittest.main()
