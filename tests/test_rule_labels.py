"""Numbering must preserve method identity, chess coordinates and model inputs."""
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tools/checks')]
from rule_labels import MAPS, legacy, legacy_document, number, translate, TASK_STEPS
from explicit_continuations_check import read_graph, run, rule_bullets


class RuleNumbers(unittest.TestCase):
    def test_every_mapping_is_injective_and_round_trips(self):
        for method, mapping in MAPS.items():
            self.assertEqual(len(mapping), len(set(mapping.values())))
            for old, new in mapping.items():
                self.assertEqual(number(method, old), new)
                # A step of the quarter-board corner mating task reads back as
                # the identifier older checkers know: C1, B1 or Quick.
                self.assertEqual(legacy(method, new), TASK_STEPS.get(method, {}).get(old, old))
                self.assertEqual(translate(new, method), new)

    def test_the_same_old_identifier_is_decoded_by_method(self):
        self.assertEqual(number('krk-half', 'B1'), '1.1')
        self.assertEqual(number('krk-quarter', 'B1'), '2.1')
        self.assertEqual(legacy('krk-quarter', '2.1'), 'B1')
        self.assertEqual(legacy('kqk-knight-follow', '2.1'), 'A1')

    def test_chess_coordinates_are_preserved_in_prose(self):
        text = 'White king C1, White rook B3, Black king A1. Continue with B1.'
        self.assertEqual(translate(text, 'krk-half', protect_squares=True),
                         'White king C1, White rook B3, Black king A1. Continue with 1.1.')

    def test_current_documents_feed_the_unchanged_continuation_model(self):
        for method in MAPS:
            stem = method.replace('-half', '-half-board').replace('-quarter', '-quarter-board')
            text = (ROOT / 'docs/methods' / (stem + '-method.md')).read_text(encoding='utf-8')
            normalized = legacy_document(text)
            self.assertEqual(rule_bullets(text), rule_bullets(normalized))
            self.assertTrue(rule_bullets(text))

    def test_books_use_the_formal_rule_names_in_playing_order(self):
        methods = ROOT / 'docs/methods'
        for stem, guide in (('krk-half-board', 'chapter-instructions'),
                            ('krk-quarter-board', 'chapter-guide'), ('kqk-knight-follow', 'guide')):
            document = (methods / f'{stem}-method.md').read_text(encoding='utf-8')
            instructions = document.split('## Playing instructions\n', 1)[1].split('## Explanations\n', 1)[0]
            rules = dict(re.findall(r'^- \*\*(\d+\.[RF]?\d+) (.+?)\.\*\*', instructions, re.M))
            book = (methods / 'book' / f'{stem}-method-book.html').read_text(encoding='utf-8')
            prose = re.sub(r'<(script|style)\b[^>]*>.*?</\1>', ' ', book, flags=re.S)
            prose = re.sub(r'<[^>]+>', ' ', prose)
            for key in rules:
                # Q2.1, A2.1 and version 1.0.0 are legitimate reader-facing numbers.
                self.assertNotRegex(prose, r'(?<![\w.])' + re.escape(key) + r'(?!\w|\.\d)', stem)
            chapters = {guide: list(rules)}
            if stem == 'krk-half-board':
                # The combined guide names both ways to tighten; steps 2–7 share names.
                rank = [key for key in rules if key.startswith('2.R')]
                file = [key for key in rules if key.startswith('2.F')]
                chapters = {
                    guide: [key for key in rules if not key.startswith('2.')] + rank[:1] + file[:1] + rank[1:],
                    'rank-reference': rank,
                    'file-reference': file,
                }
            for chapter, keys in chapters.items():
                with self.subTest(book=stem, chapter=chapter):
                    self.assertTrue(keys)
                    article = re.search(r'<article\b[^>]*aria-labelledby="' + chapter
                                        + r'"[^>]*>(.*?)</article>', book, re.S)
                    self.assertIsNotNone(article)
                    labels = re.findall(r'<li\b[^>]*>\s*<strong>(.*?)</strong>', article[1], re.S)
                    titles = (name for label in labels
                              for name in re.sub(r'<[^>]+>', '', label).strip().rstrip('.').split(' / '))
                    for key in keys:
                        self.assertIn(rules[key], titles, f'Expected {key} {rules[key]} in playing order')

    def test_graph_boundary_decodes_labels_and_keeps_other_columns(self):
        text = 'source\tidentity\nnode\t0\t1\t0\t1\tfen\tmemory\nedge\t0\t0\ta1a2\t-\t-\t2.R2 Reach knight distance\n'
        with patch('explicit_continuations_check.subprocess.run',
                   return_value=SimpleNamespace(stdout=text)):
            output = run(Path('krk_daniel'), '--half', 'graph')
        source, fens, labels, edges = read_graph(output)
        self.assertEqual(source, 'identity')
        self.assertEqual(fens, {'0': 'fen'})
        self.assertEqual(labels['0'], {'FR2'})
        self.assertEqual(edges, [('0', 'a1a2', '-', '-', 'FR2')])


if __name__ == '__main__':
    unittest.main()
