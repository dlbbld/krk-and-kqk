"""Negative controls for code/result leakage and frozen-input reproducibility."""
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('instruction_litmus', ROOT / 'tools/make_instruction_litmus.py')
litmus = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = litmus
spec.loader.exec_module(litmus)


class InstructionLitmus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {m.key: (ROOT / 'docs/methods' / m.source).read_text(encoding='utf-8')
                       for m in litmus.METHODS}
        cls.prompts = [(ROOT / 'docs/litmus' / p).read_text(encoding='utf-8')
                       for p in ('01-implement.md', '02-measure.md')]
        cls.interface = (ROOT / 'docs/litmus/selector-interface.md').read_text(encoding='utf-8')

    def test_all_initial_packets_have_only_the_three_permitted_inputs(self):
        files = litmus.package_files(self.sources, *self.prompts, 'coordinator-only-commit', self.interface)
        manifest = json.loads(files['manifest.json'])
        self.assertEqual(len(manifest['methods']), 3)
        for entry in manifest['methods']:
            key = entry['method']
            packet = files[f'{key}/01-initial.zip']
            self.assertEqual(litmus.sha256(packet), entry['initial_zip_sha256'])
            with zipfile.ZipFile(io.BytesIO(packet)) as archive:
                self.assertEqual(set(archive.namelist()), {'instructions.md', 'prompt.md', 'selector-interface.md'})
                for name in archive.namelist():
                    data = archive.read(name)
                    self.assertEqual(litmus.sha256(data), entry['initial_inputs_sha256'][name])
                    self.assertNotIn(b'coordinator-only-commit', data)
                    self.assertNotIn(b'docs/methods/', data)
                    self.assertNotIn(b'144,508', data)
                    self.assertNotIn(b'175,168', data)
                instructions = archive.read('instructions.md').decode('utf-8')
                method = next(m for m in litmus.METHODS if m.key == key)
                source_instructions = self.sources[key].split(method.start, 1)[1].split(method.end, 1)[0]
                phases = re.findall(r'^#{1,6} (Phase[^\n]+)$', source_instructions, re.MULTILINE)
                self.assertTrue(phases)
                self.assertEqual(re.findall(r'^#{1,6} (Phase[^\n]+)$', instructions, re.MULTILINE), phases)
                self.assertNotIn('## Explanation', instructions)
                self.assertNotIn('## Understanding', instructions)
                self.assertNotIn('Optional Optimization', instructions)
            self.assertNotIn(b'{{', files[f'{key}/02-measure.md'])

    def test_the_selector_interface_names_nothing_of_any_method(self):
        text = self.interface.lower()
        for word in ('phase', 'cage', 'rook', 'queen', 'opposition', 'corner', 'knight', 'lock square',
                     'krk', 'kqk', 'half-board', 'quarter-board', 'rank play', 'file play'):
            self.assertNotIn(word, text)
        self.assertNotRegex(text, r'\b\d+\.[rf]?\d+\b')
        self.assertNotRegex(text, r'\b1\d\d,\d{3}\b')

    def test_material_outside_instruction_boundaries_cannot_leak(self):
        for method in litmus.METHODS:
            original = self.sources[method.key]
            contaminated = ('SECRET PRIOR RESULT\n' + original).replace(
                method.end + '\n', method.end + '\nSECRET IMPLEMENTATION\n', 1)
            result = litmus.instruction_excerpt(contaminated, method)
            self.assertNotIn(b'SECRET', result)
            self.assertEqual(result, litmus.instruction_excerpt(original, method))

    def test_changed_or_duplicate_boundaries_fail_closed(self):
        method = litmus.METHODS[0]
        original = self.sources[method.key]
        for changed in (original.replace(method.end, '### Renamed boundary', 1),
                        original + '\n' + method.end + '\n'):
            with self.assertRaises(ValueError):
                litmus.instruction_excerpt(changed, method)

    def test_links_must_resolve_inside_the_exported_instructions(self):
        method = litmus.METHODS[0]
        original = self.sources[method.key]
        for target in ('../../src/krk/half.rs', '#explanations', '#missing'):
            changed = original.replace(method.start, method.start + f'\n[lookup]({target})', 1)
            with self.subTest(target=target), self.assertRaises(ValueError):
                litmus.instruction_excerpt(changed, method)

    def test_definition_table_remains_in_the_queen_method(self):
        methods = {m.key: m for m in litmus.METHODS}
        cage = litmus.instruction_excerpt(self.sources['kqk-knight-follow'], methods['kqk-knight-follow'])
        self.assertIn(b'| a8 | d7 | c6 | b7 |', cage)

    def test_packets_are_reproducible_and_existing_outputs_are_preserved(self):
        first = litmus.package_files(self.sources, *self.prompts, 'frozen-commit', self.interface)
        second = litmus.package_files(self.sources, *self.prompts, 'frozen-commit', self.interface)
        self.assertEqual(first, second)
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            marker = destination / 'keep.txt'
            marker.write_text('existing run', encoding='utf-8')
            with self.assertRaises(ValueError):
                litmus.export(destination)
            self.assertEqual(marker.read_text(encoding='utf-8'), 'existing run')


if __name__ == '__main__':
    unittest.main()
