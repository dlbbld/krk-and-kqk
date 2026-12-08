"""Independent AI review: the comparison by board finds every kind of difference,
and the written material of the optional fourth stage holds the method document
and the companion without program or project records. Neither needs a build or
an AI run.
"""
import io
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import review_board_compare as compare  # noqa: E402
import review_written_material as prepare  # noqa: E402

# Two starts. From the first, White has two permitted moves: one mates at
# once, the other leads to the second start, which mates in one.
GRAPH = '\n'.join([
    'source\tx', 'method\tsmall',
    'node\t0\t1\t0\t2\t8/8/8/8/8/1K6/8/k1R5 w - - 0 1\tA',
    'node\t1\t1\t0\t1\t8/8/8/8/8/1K6/8/1k1R4 w - - 0 1\tA',
    'node\t2\t0\t0\t1\t8/8/8/8/8/1K6/8/1k1R4 w - - 0 1\tB',
    'edge\t0\t0\tc1c2\t-\t-\t1.1 Mate',
    'edge\t0\t1\tc1d1\ta1b1\t2\t1.2(1) Step',
    'edge\t1\t0\td1d2\t-\t-\t1.1 Mate',
    'edge\t2\t0\td1e1\t-\t-\t1.2(2) Step mate',
]) + '\n'
FIRST, SECOND = '8/8/8/8/8/1K6/8/k1R5', '8/8/8/8/8/1K6/8/1k1R4'
PER_START = f'{FIRST} w - - 0 1\t2\tc1c2 c1d1\n{SECOND} w - - 0 1\t1\td1d2\n'
REACHED = f'{FIRST} w - - 0 1\tc1c2:1.1 c1d1:1.2\n{SECOND} w - - 0 1\td1d2:1.1 d1e1:1.2\n'


def result(per_start=PER_START, reached=REACHED):
    return compare.compare(*compare.author_tables(io.StringIO(GRAPH)),
                           compare.read_per_start(io.StringIO(per_start)),
                           compare.read_reached(io.StringIO(reached)))


class Comparison(unittest.TestCase):
    def kinds(self, outcome):
        return [difference['kind'] for difference in outcome['differences']]

    def test_equal_tables_pass_and_merge_remembered_states(self):
        outcome = result()
        self.assertTrue(outcome['passed'] and outcome['rule_numbers_agree'])
        self.assertEqual(outcome['author'], {'starts': 2, 'mating_starts': 2, 'maximum': 2, 'mean': '1.500000000'})
        self.assertEqual(outcome['board_move_pairs'], {'author': 4, 'review': 4})
        self.assertEqual(outcome['move_rule_pairs_by_rule']['1.2'], {'author': 2, 'review': 2})

    def test_a_different_longest_line_fails(self):
        outcome = result(per_start=PER_START.replace('\t2\t', '\t3\t'))
        self.assertFalse(outcome['passed'])
        self.assertEqual(self.kinds(outcome), ['longest line differs'])
        self.assertEqual(outcome['differences'][0]['examples'], [[FIRST, 2, 3]])

    def test_a_failing_start_fails_and_leaves_no_maximum(self):
        outcome = result(per_start=PER_START.replace('\t2\t', '\t-\t'))
        self.assertEqual(self.kinds(outcome), ['longest line differs'])
        self.assertEqual(outcome['review']['maximum'], None)

    def test_a_missing_or_extra_start_fails(self):
        self.assertEqual(self.kinds(result(per_start=PER_START.splitlines(keepends=True)[0])),
                         ['start missing from the review'])
        extra = PER_START + '8/8/8/8/8/1K6/8/2kR4 w - - 0 1\t1\td1d2\n'
        self.assertEqual(self.kinds(result(per_start=extra)), ['start only in the review'])

    def test_a_move_that_does_not_change_the_longest_line_is_still_found(self):
        self.assertEqual(self.kinds(result(per_start=PER_START.replace('c1c2 c1d1', 'c1d1'))),
                         ['moves at the start differ'])
        self.assertEqual(self.kinds(result(reached=REACHED.replace('d1d2:1.1 ', ''))),
                         ['permitted moves differ'])
        self.assertEqual(self.kinds(result(reached=REACHED.replace('d1e1:1.2', 'd1e1:1.2 d1f1:1.2'))),
                         ['permitted moves differ'])

    def test_a_missing_board_fails(self):
        self.assertEqual(self.kinds(result(reached=REACHED.splitlines(keepends=True)[0])),
                         ['board missing from the review'])

    def test_another_rule_number_is_reported_separately(self):
        outcome = result(reached=REACHED.replace('c1d1:1.2', 'c1d1:1.3'))
        self.assertTrue(outcome['passed'])
        self.assertFalse(outcome['rule_numbers_agree'])
        self.assertEqual(outcome['rule_number_differences']['examples'],
                         [[FIRST, [['c1d1', '1.2']], [['c1d1', '1.3']]]])

    def test_one_move_under_two_labels_is_one_permitted_move(self):
        # The author's graph has d1d2 under 1.1 and, in another remembered
        # state, under 1.3; the review lists it once. Only the label differs.
        graph = GRAPH + 'edge\t2\t0\td1d2\t-\t-\t1.3 Other\n'
        outcome = compare.compare(*compare.author_tables(io.StringIO(graph)),
                                  compare.read_per_start(io.StringIO(PER_START)),
                                  compare.read_reached(io.StringIO(REACHED)))
        self.assertTrue(outcome['passed'])
        self.assertFalse(outcome['rule_numbers_agree'])
        self.assertEqual(outcome['rule_number_differences']['examples'],
                         [[SECOND, [['d1d2', '1.3']], []]])

    def test_a_step_number_after_the_rule_number_is_ignored(self):
        self.assertTrue(result(reached=REACHED.replace('d1e1:1.2', 'd1e1:1.2(2)'))['rule_numbers_agree'])

    def test_malformed_result_files_are_rejected(self):
        for per_start in (PER_START.replace('\t2\t', ' 2 '), PER_START + PER_START,
                          PER_START.replace(' w ', ' b ')):
            with self.assertRaises(ValueError):
                compare.read_per_start(io.StringIO(per_start))
        with self.assertRaises(ValueError):
            compare.read_reached(io.StringIO(REACHED.replace('c1c2:1.1', 'c1c2')))


class KrkHalfMaterial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = prepare.PACKETS[0]
        cls.method = (ROOT / 'docs/methods/krk-half-board-method.md').read_text(encoding='utf-8')
        cls.companion = (ROOT / 'docs/methods/book/krk-half-board-method-book.html').read_text(encoding='utf-8')
        cls.games = {path.name: path.read_bytes()
                     for path in (ROOT / 'docs/methods/examples').glob('krk-half-*.pgn')
                     if path.name.startswith(cls.packet.games) or f'examples/{path.name}' in cls.method}

    def build(self, method=None, companion=None):
        return prepare.packet_files(self.packet, method or self.method, companion or self.companion,
                                    self.games)

    def test_the_material_is_the_written_material_and_nothing_else(self):
        files = self.build()
        self.assertEqual(set(files), {'method.md', prepare.BOOK_MEMBER}
                         | {'companion/games/' + name for name in self.games})
        self.assertIn(f']({prepare.BOOK_MEMBER}#chapter-rank-game)'.encode(), files['method.md'])
        self.assertIn(b'](companion/games/krk-half-explanation-rank.pgn)', files['method.md'])
        self.assertIn(b'href="../method.md#playing-instructions"', files[prepare.BOOK_MEMBER])
        self.assertIn(b'figure[data-pos]', files[prepare.BOOK_MEMBER])

    def test_the_instructions_are_unchanged(self):
        def instructions(text):
            return text[text.index('## Definitions'):text.index('## Explanations')]
        self.assertEqual(instructions(self.build()['method.md'].decode()), instructions(self.method))

    def test_measurements_and_program_are_removed(self):
        text = self.build()['method.md'].decode()
        for removed in ('### Measurements and source status', '### Implementation and verification',
                        'cargo', 'decisions/'):
            self.assertNotIn(removed, text)
        self.assertIn('### The rules in detail, with examples', text)
        self.assertIn('The direction for phase two is chosen', text)

    def test_a_changed_document_structure_is_refused(self):
        with self.assertRaises(ValueError):
            self.build(method=self.method.replace('### Measurements and source status', '### Measurements'))
        with self.assertRaises(ValueError):
            self.build(method=self.method + '\n### Measurements and source status\n')

    def test_every_link_stays_inside_the_material(self):
        files = self.build()
        self.assertNotIn('](../../', files['method.md'].decode())
        with self.assertRaises(ValueError):
            self.build(companion=self.companion + '\n<img src="../other/board.svg">\n')
        with self.assertRaises(ValueError):
            self.build(companion=self.companion + '\n<a href="#no-such-board">Missing</a>\n')
        with self.assertRaises(ValueError):
            self.build(method=self.method.replace('](#trap-mate-in-rank-play-2r5)', '](#missing)', 1))
        with self.assertRaises(ValueError):
            self.build(method=self.method.replace('method-book.html#chapter-rank-game', 'method-book.html#absent'))


class StageFourMaterial(unittest.TestCase):
    """What the reviewer receives for the optional fourth stage, for each of the three methods."""
    STARTS = {'krk-half': '175,168', 'kqk-knight-follow': '144,508', 'krk-quarter': '175,168'}

    def sources(self, key):
        packet = next(p for p in prepare.PACKETS if p.key == key)
        method = next(m for m in prepare.METHODS if m.key == key)
        method_source = (ROOT / 'docs/methods' / method.source).read_text(encoding='utf-8')
        book = (ROOT / f'docs/methods/book/{packet.companion}-method-book.html').read_text(encoding='utf-8')
        games = {p.name: p.read_bytes() for p in (ROOT / 'docs/methods/examples').glob('*.pgn')
                 if p.name.startswith(packet.games) or f'examples/{p.name}' in method_source + book}
        return dict(packet=packet, method_source=method_source, companion_source=book, games=games)

    def test_the_material_builds_with_the_longest_defence_and_without_request(self):
        for key in self.STARTS:
            source = self.sources(key)
            files = prepare.packet_files(**source)
            self.assertNotIn('prompt.md', files, key)
            self.assertIn(f"companion/games/{source['packet'].games}longest.pgn", files, key)
            self.assertIn(b'The playing instructions', files[prepare.BOOK_MEMBER], key)
            self.assertNotIn(b'href="https://', files[prepare.BOOK_MEMBER], key)
            self.assertNotIn(b'href="mailto:', files[prepare.BOOK_MEMBER], key)

    def test_no_figure_is_hidden_but_program_and_outside_links_are_refused(self):
        # The reviewer of stage four has its own measurement: a figure is not refused,
        # but the program and the project records stay out, and links stay inside.
        for key, starts in self.STARTS.items():
            source = self.sources(key)
            shown = {**source, 'companion_source': source['companion_source'] + f'\nAll {starts} starts mate.\n'}
            self.assertIn(starts.encode(), prepare.packet_files(**shown)[prepare.BOOK_MEMBER], key)
            for addition in ('\nRun `krk_daniel --half`.\n', '\n<img src="images/elsewhere/a.svg">\n'):
                with self.subTest(key=key, addition=addition), self.assertRaises(ValueError):
                    prepare.packet_files(**{**shown, 'companion_source': source['companion_source'] + addition})

    def test_knight_follow_keeps_the_linked_games_offline(self):
        source = self.sources('kqk-knight-follow')
        files = prepare.packet_files(**source)
        name = 'kqk-knight-follow-method-book.pgn'
        self.assertIn(('href="games/' + name + '"').encode(), files[prepare.BOOK_MEMBER])
        self.assertEqual(files['companion/games/' + name], source['games'][name])
        # The book prints the longest defence itself and links the maximum to that chapter.
        # The annotated game stays in the packet for the method text's link.
        longest = 'kqk-knight-follow-illustrated-longest.pgn'
        self.assertNotIn(longest.encode(), files[prepare.BOOK_MEMBER])
        self.assertEqual(files['companion/games/' + longest], source['games'][longest])
        del source['games']['kqk-knight-follow-method-book.pgn']
        with self.assertRaisesRegex(ValueError, 'game outside the packet'):
            prepare.packet_files(**source)

    def test_the_stage_four_request_names_no_measuring_work_and_keeps_the_review_frozen(self):
        request = (ROOT / 'docs/litmus/04-explanations-and-companion.md').read_text(encoding='utf-8')
        self.assertEqual(set(re.findall(r'\{\{(\w+)\}\}', request)), {'METHOD_NAME'})
        for required in ('are frozen', 'add no rule', 'Do not enumerate all starting\npositions again',
                         'explanations-review.md', 'companion-review.md', '04-written-material.zip'):
            self.assertIn(required, request)
        for figure in ('175,168', '144,508'):
            self.assertNotIn(figure, request)


if __name__ == '__main__':
    unittest.main()
