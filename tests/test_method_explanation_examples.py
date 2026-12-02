"""Rule examples and complete games in the explanations of the quarter-board and Knight Follow documents."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import method_explanation_examples as examples  # noqa: E402


class ExplanationExamples(unittest.TestCase):
    def test_both_documents_print_the_examples_and_games_as_specified(self):
        self.assertEqual(examples.check('krk-quarter'), (27, 2))
        self.assertEqual(examples.check('kqk-knight-follow'), (16, 2))

    def test_every_rule_of_the_playing_instructions_has_an_example(self):
        for method, path in examples.DOCUMENT.items():
            text = (ROOT / path).read_text(encoding='utf-8')
            instructions = text[text.index('## Playing instructions'):text.index('## Explanations')]
            rules = set(re.findall(r'^- \*\*(\d\.[RF]?\d) ', instructions, re.MULTILINE))
            shown = {entry['rule'] for entry in examples.SPEC[method]['examples']}
            self.assertEqual(shown, rules, method)

    def test_every_manoeuvre_example_shows_all_its_steps(self):
        steps = {'1.1': 3, '2.1': 3, '3.2': 2, '5.R2': 2, '5.F2': 2}
        for rule, count in steps.items():
            entries = [e for e in examples.SPEC['krk-quarter']['examples'] if e['rule'] == rule and 'file' in e]
            self.assertTrue(entries, rule)
            for entry in entries:
                self.assertEqual(entry['show'], count, rule)
                _, rows = examples.game_rows(entry['file'])
                self.assertEqual([tag for _, _, tag, _ in rows[:count]], [f'{rule}({n})' for n in range(1, count + 1)], rule)
        # The rare corner start is shown ending on a rank and on a file.
        for rule in ('1.1', '2.1'):
            endings = {e['file'].rsplit('-', 1)[1] for e in examples.SPEC['krk-quarter']['examples'] if e['rule'] == rule and 'file' in e}
            self.assertEqual(endings, {'rank.pgn', 'file.pgn'}, rule)

    def test_an_example_of_another_rule_is_refused(self):
        entry = dict(next(e for e in examples.SPEC['krk-quarter']['examples'] if e['rule'] == '3.1'), rule='3.4')
        with self.assertRaises(AssertionError):
            examples.example('krk-quarter', entry)

    def test_a_changed_document_is_refused(self):
        for method, path in examples.DOCUMENT.items():
            text = (ROOT / path).read_text(encoding='utf-8')
            row = next(line for line in text.splitlines() if line.startswith('| 3 | '))
            with self.assertRaises(SystemExit):
                examples.check(method, text.replace(row, row.replace('| 3 |', '| 3 | x'), 1))


if __name__ == '__main__':
    unittest.main()
