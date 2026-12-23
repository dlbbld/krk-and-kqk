"""Regression checks for method dependencies, separate from playing-rule tests."""
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class MethodIndependence(unittest.TestCase):
    def test_lean_imports_stay_with_their_method(self):
        # Check every local import, including edges from shared modules.
        proof = ROOT / 'proof'
        shared = {'Chess', 'Shared', 'KqkChess'}

        def owner(name):
            if name in shared:
                return 'shared'
            if name.startswith('Quarter'):
                return 'quarter'
            if name.startswith('KnightFollow'):
                return 'knight'
            return 'half'

        modules = {p.with_suffix('').relative_to(proof).as_posix().replace('/', '.'): p
                   for p in proof.rglob('*.lean') if '.lake' not in p.parts}
        for name, path in modules.items():
            for line in path.read_text(encoding='utf-8').splitlines():
                match = re.match(r'^\s*(?:(?:public|meta)\s+)*import\s+(?:all\s+)?([\w.]+)', line)
                if match and match[1] in modules:
                    dep = match[1]
                    self.assertIn(owner(dep), {'shared', owner(name)}, f'{name} imports {dep}')

    def test_rust_controllers_compile_without_the_other_methods(self):
        src = ROOT / 'src'

        def module(name):
            return f'#[path = r"{src / (name + ".rs")}"] pub mod {Path(name).name};\n'

        with tempfile.TemporaryDirectory() as tmp:
            for method in ('krk/half', 'krk/quarter', 'kqk/knight_follow'):
                with self.subTest(method=method):
                    family, _ = method.split('/')
                    parts = [module('board')]
                    if family == 'krk':
                        parts.append(module('core'))
                    parts.append('pub mod ' + family + ' {\n')
                    if family == 'kqk':
                        parts.extend([module('kqk/position'), module('kqk/geometry')])
                    parts.extend([module(method), '}\n'])
                    subprocess.run(['rustc', '--edition=2024', '--crate-type=lib', '--emit=metadata',
                                    '--out-dir', tmp, '-'], input=''.join(parts), text=True, check=True)

    def test_shared_board_has_no_half_board_or_retired_helpers(self):
        board = (ROOT / 'src/board.rs').read_text(encoding='utf-8')
        self.assertNotRegex(board, r'\b(?:enum Axis|fn (?:half_board_cage|corner_opposition|empty_edge_line))\b')

    def test_graph_readers_work_without_the_half_board_experiment(self):
        blocked = {'krk_half_edge_push_experiment': None, 'checks.krk_half_edge_push_experiment': None}
        with patch.object(sys, 'path', [str(ROOT / 'tools'), *sys.path]), patch.dict(sys.modules, blocked):
            from method_graph import graph_data
            for script in ('tools/checks/knight_follow_inversion_paths.py',
                           'tools/checks/follow_and_rook_preparation.py', 'uci/checks/uci_training.py'):
                with self.subTest(script=script):
                    self.assertIs(runpy.run_path(str(ROOT / script))['graph_data'], graph_data)


if __name__ == '__main__':
    unittest.main()
