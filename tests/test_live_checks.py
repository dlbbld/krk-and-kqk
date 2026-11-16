"""The live-check runner's selection and per-run output directories."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import live_checks


class Selection(unittest.TestCase):
    def setUp(self):
        self.names = live_checks.check_names()

    def test_binary_directory_is_forwarded_to_explicit_binary_checkers(self):
        commands = dict(live_checks.checker_commands(Path('target/test-run')))
        for name in ('knight-document-model', 'knight-push-document-model',
                     'kqk-quarter-document-model', 'continuations', 'example-games'):
            command = commands[name]
            self.assertEqual(command[command.index('--binary-dir') + 1], str(live_checks.BIN))

    def test_names_are_unique(self):
        self.assertEqual(len(self.names), len(set(self.names)))

    def test_no_only_selects_everything(self):
        self.assertEqual(live_checks.selected_names(None, self.names), (self.names, None))

    def test_only_keeps_running_order(self):
        chosen, problem = live_checks.selected_names([self.names[3], self.names[0]], self.names)
        self.assertIsNone(problem)
        self.assertEqual(chosen, [self.names[0], self.names[3]])

    def test_unknown_name_is_rejected(self):
        chosen, problem = live_checks.selected_names([self.names[0], "no-such-check"], self.names)
        self.assertIsNone(chosen)
        self.assertIn("no-such-check", problem)

    def test_empty_selection_is_rejected(self):
        chosen, problem = live_checks.selected_names([], self.names)
        self.assertIsNone(chosen)
        self.assertTrue(problem)

    def test_rejection_happens_before_any_output(self):
        for arguments in (["--only", "no-such-check"], ["--only"]):
            with tempfile.TemporaryDirectory() as folder:
                code = ("import sys, pathlib; sys.path.insert(0, 'tools'); import live_checks; "
                        f"live_checks.OUT = pathlib.Path({folder!r}) / 'live'; "
                        "live_checks.GRAPHS = live_checks.OUT / 'graphs'; "
                        f"sys.argv = ['live_checks.py', *{arguments!r}]; sys.exit(live_checks.main())")
                run = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(run.returncode, 2, run.stderr)
                self.assertEqual(list(Path(folder).iterdir()), [])


class RunDirectories(unittest.TestCase):
    def test_each_run_gets_a_new_directory(self):
        original = live_checks.OUT
        with tempfile.TemporaryDirectory() as folder:
            live_checks.OUT = Path(folder)
            try:
                first = live_checks.new_run_dir()
                self.assertTrue(first.is_dir())
                with self.assertRaises(FileExistsError):
                    first.mkdir(exist_ok=False)
                self.assertEqual(first.parent, Path(folder) / "runs")
            finally:
                live_checks.OUT = original


if __name__ == "__main__":
    unittest.main()
