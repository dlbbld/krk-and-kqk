"""High-level review: the packet hides the measured figures, and the comparison
finds every kind of difference. Neither needs a build or an AI run.
"""
import dataclasses
import io
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import high_level_review_compare as compare  # noqa: E402
import prepare_high_level_review as prepare  # noqa: E402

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


class KrkHalfPacket(unittest.TestCase):
    MEASURED = {'starts': 175168, 'mating_starts': 175168, 'maximum': 37, 'mean': '18.143610705'}

    @classmethod
    def setUpClass(cls):
        cls.packet = prepare.PACKETS[0]
        cls.method = (ROOT / 'docs/methods/krk-half-board-method.md').read_text(encoding='utf-8')
        cls.companion = (ROOT / 'docs/methods/illustrated/krk-half-board.md').read_text(encoding='utf-8')
        cls.images = {path.name: path.read_bytes()
                      for path in (ROOT / 'docs/methods/illustrated/images/krk-half-board').iterdir()}
        cls.games = {path.name: path.read_bytes()
                     for path in (ROOT / 'docs/methods/examples').glob('krk-half-illustrated-*')}
        cls.prompt = (ROOT / 'docs/litmus/high-level.md').read_text(encoding='utf-8')

    def build(self, method=None, companion=None, images=None):
        return prepare.packet_files(self.packet, method or self.method, companion or self.companion,
                                    self.images if images is None else images, self.games, self.prompt,
                                    self.MEASURED)

    def test_the_packet_has_the_written_material_and_nothing_else(self):
        files = self.build()
        text = {name for name in files if not name.endswith('.svg')}
        self.assertEqual(text, {'prompt.md', 'method.md', 'companion/companion.md'}
                         | {'companion/games/' + name for name in self.games})
        self.assertEqual({name for name in files if name.endswith('.svg')},
                         {'companion/images/' + name for name in self.images
                          if f'](images/krk-half-board/{name})' in self.companion})

    def test_the_instructions_are_unchanged(self):
        def instructions(text):
            return text[text.index('## Definitions'):text.index('## Explanations')]
        self.assertEqual(instructions(self.build()['method.md'].decode()), instructions(self.method))

    def test_measurements_and_program_are_removed(self):
        text = self.build()['method.md'].decode()
        for removed in ('### Measurements and source status', '### Implementation and verification',
                        '175,168', 'cargo', '18.14', 'decisions/'):
            self.assertNotIn(removed, text)
        self.assertIn('### The rules in detail, with examples', text)
        self.assertIn('The direction for phase two is chosen', text)

    def test_a_measured_figure_anywhere_is_refused(self):
        for figure in ('175,168', '175168', '37', '18.1436', '47', '31', '16.7705'):
            with self.assertRaises(ValueError, msg=figure):
                self.build(companion=self.companion + f'\nThe method needs {figure} moves.\n')
            with self.assertRaises(ValueError, msg=figure):
                self.build(method=self.method.replace('## Plan of play', f'## Plan of play\n\n{figure} moves.', 1))
        self.build(companion=self.companion + '\nThis game takes 13 moves; see move 3.7 and 137.\n')

    def test_a_provenance_hash_in_a_game_is_not_taken_for_a_figure(self):
        name = sorted(self.games)[0]

        def build(change):
            games = dict(self.games, **{name: change(self.games[name])})
            return prepare.packet_files(self.packet, self.method, self.companion, self.images, games,
                                        self.prompt, self.MEASURED)
        # A source identity or commit may contain the digits of a figure.
        build(lambda game: game + b'\n[Source "37070183f472de43"]\n[SourceCommit "93b68adf37af47ca31"]\n')
        # The same digits in a caption or in another header are still refused.
        for text in (b'\n{ Mate follows after 37 moves. }\n', b'\n[WhiteMoveCount "37"]\n',
                     b'\n[Source "37 moves"]\n'):
            with self.assertRaises(ValueError, msg=text):
                build(lambda game: game + text)

    def test_a_changed_document_structure_is_refused(self):
        with self.assertRaises(ValueError):
            self.build(method=self.method.replace('### Measurements and source status', '### Measurements'))
        with self.assertRaises(ValueError):
            self.build(method=self.method + '\n### Measurements and source status\n')

    def test_every_link_stays_inside_the_packet(self):
        files = self.build()
        self.assertNotIn('](../../', files['method.md'].decode() + files['companion/companion.md'].decode())
        with self.assertRaises(ValueError):
            self.build(images={})
        with self.assertRaises(ValueError):
            self.build(companion=self.companion + '\n![Elsewhere](../other/board.svg)\n')
        with self.assertRaises(ValueError):
            self.build(method=self.method.replace('](#trap-mate-in-rank-play-2r5)', '](#missing)', 1))


class LongestDefenceAllowance(unittest.TestCase):
    """The companion's longest defence stays in the packet (Daniel, 2026-11-17)."""
    MEASURED = {'krk-half': {'starts': 175168, 'mating_starts': 175168, 'maximum': 37,
                             'mean': '18.143610705'},
                'kqk-knight-follow': {'starts': 144508, 'mating_starts': 144508, 'maximum': 31,
                                      'mean': '14.381792012'},
                'krk-quarter': {'starts': 175168, 'mating_starts': 175168, 'maximum': 36,
                                'mean': '24.908864633'}}

    def sources(self, key):
        packet = next(p for p in prepare.PACKETS if p.key == key)
        method = next(m for m in prepare.METHODS if m.key == key)
        return dict(
            packet=packet, method_source=(ROOT / 'docs/methods' / method.source).read_text(encoding='utf-8'),
            companion_source=(ROOT / f'docs/methods/illustrated/{packet.companion}.md').read_text(encoding='utf-8'),
            images={path.name: path.read_bytes()
                    for path in (ROOT / 'docs/methods/illustrated/images' / packet.companion).iterdir()},
            games={path.name: path.read_bytes()
                   for path in (ROOT / 'docs/methods/examples').glob(packet.games + '*')},
            prompt=(ROOT / 'docs/litmus/high-level.md').read_text(encoding='utf-8'), measured=self.MEASURED[key])

    def test_the_packets_build_with_the_longest_defence(self):
        for key in self.MEASURED:
            source = self.sources(key)
            files = prepare.packet_files(**source)
            self.assertIn('companion/games/' + source['packet'].longest, files, key)
            self.assertIn(prepare.LONGEST_HEADING, files['companion/companion.md'].decode(), key)

    def test_the_maximum_elsewhere_is_still_refused(self):
        for key, measured in self.MEASURED.items():
            source = self.sources(key)
            # The companion ends with its sources section, outside the longest defence.
            source['companion_source'] += f"\nThe method needs {measured['maximum']} moves.\n"
            with self.assertRaises(ValueError, msg=key):
                prepare.packet_files(**source)
            source = self.sources(key)
            other = sorted(name for name in source['games'] if name != source['packet'].longest)[0]
            source['games'][other] += f"\n{{ Mate follows after {measured['maximum']} moves. }}\n".encode()
            with self.assertRaises(ValueError, msg=key):
                prepare.packet_files(**source)

    def test_provenance_fields_may_contain_the_digits_of_a_hidden_figure(self):
        # A commit hash or source identity is not a move count. On 2026-11-30
        # and 2026-12-01 real values with 33 and 36 between hex letters were
        # refused in the quarter-board companion's source line.
        for key, measured in self.MEASURED.items():
            digits = str(measured['maximum'])
            commit = 'a' * 18 + digits + 'b' * 20
            identity = 'd' * 7 + digits + 'c' * 7
            line = (f'\nProduction source commit: `{commit}`. '
                    f'Runtime source identity: `{identity}`.\n')
            source = self.sources(key)
            source['companion_source'] += line
            files = prepare.packet_files(**source)
            self.assertIn(line.encode(), files['companion/companion.md'], key)
            # The same text outside the two fields is still refused.
            for prose in (f'\nSee `{commit}`.\n', f'\nSource identity: `{identity}`.\n',
                          f'\nProduction source commit: `{digits}`. It took {digits} moves.\n'):
                source = self.sources(key)
                source['companion_source'] += prose
                with self.assertRaises(ValueError, msg=(key, prose)):
                    prepare.packet_files(**source)

    def test_knight_follow_hides_the_corner_count_and_omits_retired_images(self):
        source = self.sources('kqk-knight-follow')
        source['images']['retired.svg'] = b'<svg/>'
        files = prepare.packet_files(**source)
        self.assertNotIn(b'192', files['method.md'])
        self.assertNotIn('companion/images/retired.svg', files)
        self.assertIn('companion/images/kqk-knight-follow-illustrated-corner-mate-01.svg', files)
        source['games'][source['packet'].longest] += b'\n{ The corner mate applies to 192 starts. }\n'
        with self.assertRaisesRegex(ValueError, '192'):
            prepare.packet_files(**source)

    def test_starts_and_mean_stay_hidden_in_the_longest_defence(self):
        for key, measured in self.MEASURED.items():
            for figure in (f"{measured['starts']:,}", str(measured['starts']), measured['mean'][:5]):
                source = self.sources(key)
                source['companion_source'] = source['companion_source'].replace(
                    prepare.LONGEST_HEADING, prepare.LONGEST_HEADING + ' ' + figure, 1)
                with self.assertRaises(ValueError, msg=(key, figure)):
                    prepare.packet_files(**source)
                source = self.sources(key)
                source['games'][source['packet'].longest] += f'\n{{ {figure} }}\n'.encode()
                with self.assertRaises(ValueError, msg=(key, figure)):
                    prepare.packet_files(**source)

    def test_stage_four_of_an_instruction_first_review_gets_the_same_material_without_request(self):
        """Without request and measurement: the same files, no prompt, and no figure is hidden."""
        for key in self.MEASURED:
            source = self.sources(key)
            packet = prepare.packet_files(**source)
            stage_four = prepare.packet_files(**{**source, 'prompt': None, 'measured': None})
            self.assertNotIn('prompt.md', stage_four, key)
            self.assertEqual(stage_four, {name: data for name, data in packet.items() if name != 'prompt.md'}, key)
            # The reviewer of stage four has its own measurement: a figure is no longer refused,
            # but the program and the project records stay out, and links stay inside.
            starts = f"{self.MEASURED[key]['starts']:,}"
            shown = {**source, 'prompt': None, 'measured': None,
                     'companion_source': source['companion_source'] + f'\nAll {starts} starts mate.\n'}
            self.assertIn(starts.encode(), prepare.packet_files(**shown)['companion/companion.md'], key)
            for addition in ('\nRun `krk_daniel --half`.\n', '\n![board](images/elsewhere/a.svg)\n'):
                with self.subTest(key=key, addition=addition), self.assertRaises(ValueError):
                    prepare.packet_files(**{**shown, 'companion_source': source['companion_source'] + addition})

    def test_the_stage_four_request_names_no_measuring_work_and_keeps_the_review_frozen(self):
        request = (ROOT / 'docs/litmus/04-explanations-and-companion.md').read_text(encoding='utf-8')
        self.assertEqual(set(re.findall(r'\{\{(\w+)\}\}', request)), {'METHOD_NAME'})
        for required in ('are frozen', 'add no rule', 'Do not enumerate all starting\npositions again',
                         'explanations-review.md', 'companion-review.md', '04-written-material.zip'):
            self.assertIn(required, request)
        for figure in ('175,168', '144,508'):
            self.assertNotIn(figure, request)

    def test_a_method_without_the_section_has_no_allowance(self):
        # All three companions show the longest defence since 2026-11-18.
        half = dataclasses.replace(prepare.PACKETS[0], longest='')
        self.assertEqual(prepare.split_longest(half, 'companion/companion.md',
                                               prepare.LONGEST_HEADING + '\n37\n'),
                         (prepare.LONGEST_HEADING + '\n37\n', ''))


if __name__ == '__main__':
    unittest.main()
