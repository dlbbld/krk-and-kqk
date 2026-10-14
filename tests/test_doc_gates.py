"""The exchange-dependency gate must bite on every path spelling this project uses.

Negative controls for tools/doc_gates.py. Added after a review found that the
gate detected a single string literal but missed segments joined by the `/`
operator and Windows separators, while AGENTS.md claimed it failed on any path
naming a file in the exchange folder.
"""
import importlib.util
import tempfile
import unittest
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


if __name__ == '__main__':
    unittest.main()
