"""Check extracted runtime helpers, historical guards and source-list agreement."""
import importlib
import importlib.util
from pathlib import Path, PureWindowsPath
import re
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch, sentinel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tools/checks'))
import method_tools
import runtime_tools


class RuntimeHelpers(unittest.TestCase):
    def test_windows_path_maps_to_wsl_mount(self):
        path = Mock()
        path.resolve.return_value = PureWindowsPath('C:/repo/target/krk_daniel')
        with patch.object(runtime_tools, 'os', SimpleNamespace(name='nt')):
            self.assertEqual(runtime_tools.linux_path(path),
                             '/mnt/c/repo/target/krk_daniel')

    def test_linux_path_stays_native(self):
        path = ROOT / 'target/krk_daniel'
        with patch.object(runtime_tools, 'os', SimpleNamespace(name='posix')):
            self.assertEqual(runtime_tools.linux_path(path), str(path.resolve()))

    def test_windows_launch_uses_approved_wsl_fallback(self):
        path = ROOT / 'target/krk_daniel'
        with patch.object(runtime_tools, 'os', SimpleNamespace(name='nt')), \
             patch.object(runtime_tools, 'linux_path', return_value='/mnt/c/repo/krk_daniel'), \
             patch.object(runtime_tools.subprocess, 'run', return_value=sentinel.result) as run:
            self.assertIs(runtime_tools.run_binary(path, 'audit', text=True), sentinel.result)
            run.assert_called_once_with(
                ['wsl', '-d', 'Ubuntu', '--', '/mnt/c/repo/krk_daniel', '--quarter', 'audit'],
                check=True, text=True)

    def test_linux_launch_keeps_native_binary(self):
        path = ROOT / 'target/krk_daniel'
        with patch.object(runtime_tools, 'os', SimpleNamespace(name='posix')), \
             patch.object(runtime_tools.subprocess, 'run', return_value=sentinel.result) as run:
            self.assertIs(runtime_tools.run_binary(path, 'graph'), sentinel.result)
            run.assert_called_once_with([str(path), '--quarter', 'graph'], check=True)


class HistoricalGuards(unittest.TestCase):
    def test_all_new_historical_drivers_refuse_before_reading_or_writing(self):
        cases = [
            ('kqk-k2-phase-entry-check.py', []),
            ('kqk_near_corner_trigger.py', ['missing-graph.tsv']),
            ('kqk_fastest_examples.py', ['missing-graph.tsv']),
            ('kqk_explain_fastest_games.py', []),
            ('kqk_select_longest_examples.py', ['missing-graph.tsv']),
            ('kqk_diagonal_follow_stats.py', []),
            ('krk_half_target_check.py', []),
            ('krk_quarter_noncrossing_runtime_check.py', []),
            ('krk_quarter_noncrossing_shrink_check.py', []),
            ('krk_quarter_smallest_shrink_check.py', []),
            ('krk_quarter_phase_zero_connection_check.py', []),
            ('kqk_adjacent_cage_check.py', []),
            ('kqk_adjacent_corner_prep_check.py', []),
            ('kqk_adjacent_corner_task_check.py', []),
            ('kqk_adjacent_k1_check.py', []),
            ('kqk_knight_adjacent_finish_check.py', []),
            ('kqk_one_shrink_check.py', []),
            ('kqk_three_rule_preparation_check.py', ['--flow', 'completion']),
        ]
        for filename, arguments in cases:
            with self.subTest(checker=filename):
                spec = importlib.util.spec_from_file_location(
                    'guard_probe_' + filename.replace('-', '_')[:-3], ROOT / 'tools/checks' / filename)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                with patch.object(method_tools, 'source_digest', return_value='wrong-build'), \
                     patch.object(sys, 'argv', [filename, *arguments]):
                    with self.assertRaises(SystemExit) as failure:
                        module.main()
                    message = str(failure.exception)
                    self.assertIn('Historical', message)
                    self.assertIn('wrong-build', message)
                    self.assertNotIn('FileNotFoundError', message)

    def test_scope_message_distinguishes_commit_from_missing_snapshot(self):
        from historical_scope import require_source
        with self.assertRaises(SystemExit) as missing:
            require_source('today', 'past', 'example', missing_snapshot=True)
        self.assertIn('not retained in Git history', str(missing.exception))
        with self.assertRaises(SystemExit) as retained:
            require_source('today', 'past', 'example', commit='3660e4f')
        self.assertIn('commit 3660e4f', str(retained.exception))
        require_source('past', 'past', 'example', commit='3660e4f')
        with self.assertRaises(SystemExit) as separate:
            require_source('today', 'past', 'example', commit='ce03656',
                           checker_commit='b7c7c66')
        self.assertIn('separate snapshots', str(separate.exception))
        self.assertIn('b7c7c66', str(separate.exception))

    def test_wrong_build_is_rejected_before_graph_export(self):
        cases = [
            ('krk_quarter_open_cage_task_check', '79daf9b7af4e5813'),
            ('krk_quarter_five_reduction_rules_check', 'ed05c9b06ff01c97'),
        ]
        for name, identity in cases:
            with self.subTest(checker=name):
                module = importlib.import_module(name)
                with patch.object(module, 'artifact_identity', return_value=('wrong-build', 'hash')), \
                     patch.object(module.subprocess, 'run') as export:
                    with self.assertRaises(SystemExit) as failure:
                        module.main()
                    message = str(failure.exception)
                    self.assertIn('wrong-build', message)
                    self.assertIn(identity, message)
                    self.assertIn('Historical', message)
                    export.assert_not_called()


class SourceIdentity(unittest.TestCase):
    def test_shallow_clone_is_rejected_before_scan_or_output(self):
        import source_history
        with patch.object(source_history.subprocess, 'check_output', return_value=b'true\n') as git, \
             patch.object(sys, 'argv', ['source_history.py']), \
             patch.object(Path, 'mkdir') as mkdir, \
             patch.object(Path, 'write_text') as write:
            with self.assertRaises(SystemExit) as failure:
                source_history.main()
            self.assertIn('git fetch --unshallow', str(failure.exception))
            git.assert_called_once_with(
                ['git', 'rev-parse', '--is-shallow-repository'], cwd=source_history.ROOT)
            mkdir.assert_not_called()
            write.assert_not_called()

    def test_python_rust_lists_and_included_sources_agree(self):
        text = (ROOT / 'src/lib.rs').read_text(encoding='utf-8')
        declaration = text.split('pub const SOURCE_FILES:', 1)[1].split('];', 1)[0]
        rust_paths = re.findall(r'"([^"]+)"', declaration)
        included_paths = ['src/' + name for name in re.findall(r'include_str!\("([^"]+)"\)', text)]
        self.assertEqual(list(method_tools.SOURCE_FILES), rust_paths)
        self.assertEqual(rust_paths, included_paths)
        self.assertEqual(len(rust_paths), len(set(rust_paths)))
        self.assertTrue(all((ROOT / path).is_file() for path in rust_paths))


if __name__ == '__main__':
    unittest.main()
