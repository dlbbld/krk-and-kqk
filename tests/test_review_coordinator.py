"""The reviewer-run scripts: their controls pass and every committed settings file loads.

The controls use local stand-ins for the reviewer account, the CLI and the two
computations. They need a POSIX file system and no network.
"""
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'tools/review_coordinator'


class ReviewCoordinator(unittest.TestCase):
    @unittest.skipUnless(os.name == 'posix', 'the controls use POSIX file permissions')
    def test_the_controls_pass(self):
        done = subprocess.run([sys.executable, 'controls.py'], cwd=FOLDER, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout[-2000:] + done.stderr[-2000:])
        self.assertRegex(done.stdout, r'\d+ controls passed, 0 failed')

    # The comparison by board was tools/high_level_review_compare.py until 2026-12-02;
    # the settings of the reviews run before that day name it so.
    BOARD_COMPARE = ('review_board_compare.py', 'high_level_review_compare.py')

    def test_every_settings_file_loads_and_pins_three_programs(self):
        sys.path.insert(0, str(FOLDER))
        try:
            import config
        finally:
            sys.path.remove(str(FOLDER))
        files = sorted((FOLDER / 'settings').glob('*.json'))
        self.assertTrue(files)
        for path in files:
            settings, digest = config.load(path)
            self.assertEqual(len(digest), 64, path.name)
            programs = set(settings.program_sha256)
            self.assertEqual(len(programs), 3, path.name)
            self.assertLessEqual({'review_checker.py', 'review_paired_compare.py'}, programs, path.name)
            self.assertEqual(len(programs & set(self.BOARD_COMPARE)), 1, path.name)
            self.assertIn(settings.piece, ('R', 'Q'), path.name)
            self.assertTrue(settings.workspace.startswith('/Users/reviewer/'), path.name)

    def test_an_unknown_or_missing_entry_is_refused(self):
        sys.path.insert(0, str(FOLDER))
        try:
            import config
        finally:
            sys.path.remove(str(FOLDER))
        import json
        import tempfile
        source = json.loads(sorted((FOLDER / 'settings').glob('*.json'))[0].read_text())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, 'settings.json')
            for entries in ({**source, 'graph_override': 'x'}, {k: v for k, v in source.items() if k != 'graph_sha256'}):
                path.write_text(json.dumps(entries))
                with self.assertRaises(SystemExit):
                    config.load(path)


if __name__ == '__main__':
    unittest.main()
