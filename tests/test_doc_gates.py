"""The exchange-dependency gate must bite on every path spelling this project uses.

Negative controls for tools/doc_gates.py. Added after a review found that the
gate detected a single string literal but missed segments joined by the `/`
operator and Windows separators, while AGENTS.md claimed it failed on any path
naming a file in the exchange folder.
"""
import importlib.util
import tempfile
import unittest
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_gate():
    spec = importlib.util.spec_from_file_location('doc_gates', ROOT / 'tools/doc_gates.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExchangeDependencyGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gate = load_gate()

    def probe(self, body):
        """Write body into a scanned tree and return the gate's findings."""
        directory = ROOT / 'tools' / '_gate_probe'
        directory.mkdir(exist_ok=True)
        try:
            path = directory / 'probe.py'
            path.write_text(body, encoding='utf-8')
            return self.gate.check_exchange_dependencies([path])
        finally:
            for leftover in directory.iterdir():
                leftover.unlink()
            directory.rmdir()

    def test_single_literal_is_a_dependency(self):
        self.assertTrue(self.probe('x = ROOT / "review-process/review/probe.md"\n'))

    def test_segments_joined_by_the_path_operator_are_a_dependency(self):
        self.assertTrue(self.probe('x = ROOT / "review-process" / "review" / "probe.md"\n'))

    def test_literal_joins_wrapped_across_lines_are_a_dependency(self):
        self.assertTrue(self.probe(
            'x = (ROOT / "review-process"\n'
            '     / "review"\n'
            '     / "probe.md")\n'))

    def test_a_multiline_join_is_reported_at_its_own_line(self):
        findings = self.probe(
            '\n\n\n'
            'x = (ROOT / "review-process"\n'
            '     / "feedback"\n'
            '     / "reply.md")\n')
        self.assertTrue(findings)
        self.assertIn(':4:', findings[0])

    def test_windows_separators_are_a_dependency(self):
        self.assertTrue(self.probe(r'x = Path(r"review-process\review\probe.md")' + '\n'))

    def test_single_quoted_joins_are_a_dependency(self):
        self.assertTrue(self.probe("x = ROOT / 'review-process' / 'feedback' / 'reply.md'\n"))

    def test_naming_the_folder_itself_is_not_a_dependency(self):
        """AGENTS.md has to describe the exchange, so prose naming it must pass."""
        self.assertFalse(self.probe('# the reviewer writes into review-process/review/\n'))
        self.assertFalse(self.probe('# replies go in review-process/feedback\n'))

    def test_unrelated_paths_are_not_a_dependency(self):
        self.assertFalse(self.probe('x = ROOT / "decisions" / "evidence" / "x.json"\n'))

    def test_coverage_includes_source_and_build_configuration(self):
        searched = {p.resolve() for p in self.gate.searched_files()}
        self.assertTrue(any(str(p).startswith(str(ROOT / 'src')) for p in searched),
                        'src/ must be searched: a dependency there would evade the gate')
        self.assertIn((ROOT / 'Cargo.toml').resolve(), searched)

    def test_evidence_is_not_scanned_for_dependencies(self):
        """Transcripts legitimately name paths that no longer exist."""
        searched = {p.resolve() for p in self.gate.searched_files()}
        evidence = (ROOT / 'decisions/evidence').resolve()
        self.assertFalse([p for p in searched if evidence in p.parents],
                         'evidence must stay out of the dependency scan')

    def test_the_repository_itself_passes(self):
        self.assertEqual(self.gate.check_exchange_dependencies(self.gate.searched_files()), [])


class ManifestPathNormalisation(unittest.TestCase):
    """The manifest classifier must compare paths in Git's spelling on any platform."""

    def test_dependency_candidates_use_forward_slashes(self):
        spec = importlib.util.spec_from_file_location(
            'restructure_manifest', ROOT / 'tools/restructure_manifest.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.as_git_path('review\\kqk-f4-results.json'),
                         'review/kqk-f4-results.json')
        self.assertEqual(module.as_git_path('review/kqk-f4-results.json'),
                         'review/kqk-f4-results.json')


class GlossaryGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / 'tools'))
        import glossary_gate
        cls.gate = glossary_gate
        cls.master = (ROOT / 'docs/glossary.md').read_text(encoding='utf-8')
        cls.inventory = json.loads((ROOT / 'tools/glossary_inventory.json').read_text(encoding='utf-8'))
        cls.documents = {m.key: (ROOT / 'docs/methods' / m.source).read_text(encoding='utf-8')
                         for m in glossary_gate.METHODS}

    def check(self, documents=None, **kwargs):
        return self.gate.check_glossary(self.master, documents or self.documents, **kwargs)

    def test_repository_and_all_exported_definitions_pass(self):
        self.assertEqual(self.check(), [])

    def test_changed_definition_is_rejected(self):
        docs = dict(self.documents)
        self.assertIn('if they are equal, use that value.', docs['krk-quarter'])
        docs['krk-quarter'] = docs['krk-quarter'].replace('if they are equal, use that value.',
                                                         'if they are equal, use zero.', 1)
        self.assertTrue(any('definition differs for king_distance' in p for p in self.check(docs)))

    def test_active_definition_variant_does_not_relax_frozen_definitions(self):
        changes = {
            'kqk-knight-follow': ("would attack Black's king.", "would not attack Black's king."),
            'kqk-knight-push': ('two squares along a rank', 'three squares along a rank'),
        }
        for method, (before, after) in changes.items():
            docs = dict(self.documents)
            self.assertIn(before, docs[method])
            docs[method] = docs[method].replace(before, after, 1)
            self.assertTrue(any(method + ': definition differs for knight_distance' in problem
                                for problem in self.check(docs)))

    def test_case_and_plural_do_not_allow_a_second_meaning(self):
        inventory = copy.deepcopy(self.inventory)
        extra = copy.deepcopy(inventory[0])
        extra.update(id='second_distance', name='KING DISTANCE (CHEBYSHEV DISTANCE)', methods=[])
        master = self.master + '\n## KING DISTANCE (CHEBYSHEV DISTANCE)\n\n**KING DISTANCE (CHEBYSHEV DISTANCE).** Another meaning.\n'
        inventory.append(extra)
        problems = self.gate.check_glossary(master, self.documents, inventory=inventory)
        self.assertTrue(any('duplicate term name' in p for p in problems))

    def test_bare_cage_in_prose_is_rejected(self):
        docs = dict(self.documents)
        docs['krk-half'] += '\nKeep the cage.\n'
        self.assertTrue(any('bare cage/cages' in p for p in self.check(docs)))

    def test_registered_but_undefined_term_is_rejected(self):
        docs = dict(self.documents)
        docs['krk-half'] += '\nBuild the target cage.\n'
        self.assertTrue(any('uses undefined glossary term Target cage' in p for p in self.check(docs)))

    def test_unregistered_definition_is_rejected(self):
        docs = dict(self.documents)
        docs['krk-half'] = docs['krk-half'].replace('## How to follow the instructions',
            '**Mystery target.** The other corner.\n\n## How to follow the instructions', 1)
        self.assertTrue(any('unregistered definition Mystery target' in p for p in self.check(docs)))

    def test_method_membership_is_exact(self):
        inventory = copy.deepcopy(self.inventory)
        entry = next(e for e in inventory if e['id'] == 'king_distance')
        entry['methods'].remove('krk-quarter')
        self.assertTrue(any('method list differs' in p for p in self.check(inventory=inventory)))

    def test_changed_support_coordinate_is_rejected(self):
        docs = dict(self.documents)
        docs['kqk-quarter'] = docs['kqk-quarter'].replace('| h1 | e2 | g3 | g2 |', '| h1 | e2 | f3 | g2 |')
        self.assertTrue(any('finishing table differs' in p for p in self.check(docs)))

    def test_knight_follow_keeps_its_own_finishing_table(self):
        docs = dict(self.documents)
        self.assertIn('| h1 | e2 | f3 | g2 |', docs['kqk-knight-follow'])
        docs['kqk-knight-follow'] = docs['kqk-knight-follow'].replace(
            '| h1 | e2 | f3 | g2 |', '| h1 | e2 | g3 | g2 |')
        self.assertIn('kqk-knight-follow: finishing table differs from master glossary', self.check(docs))

    def test_changing_all_copies_still_fails_the_master_table(self):
        docs = {k: v.replace('| h1 | e2 | g3 | g2 |', '| h1 | e2 | f3 | g2 |')
                for k, v in self.documents.items()}
        self.assertTrue(any('finishing table differs from master' in p for p in self.check(docs)))

    def test_export_cannot_drop_a_definition_dependency(self):
        def incomplete(source, method):
            output = self.gate.instruction_excerpt(source, method)
            return output.replace(b'Each corner has two, listed in the table.', b'')
        self.assertTrue(any('exported input lacks definition locks' in p
                            for p in self.check(excerpt_builder=incomplete)))

    def test_export_cannot_drop_finishing_table_data(self):
        def incomplete(source, method):
            output = self.gate.instruction_excerpt(source, method)
            return output.replace(b'| h1 | e2 | g3 | g2 |', b'')
        self.assertTrue(any('finishing table missing from definitions/export' in p
                            for p in self.check(excerpt_builder=incomplete)))


if __name__ == '__main__':
    unittest.main()
