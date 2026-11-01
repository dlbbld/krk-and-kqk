import runpy
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'tools'))
sys.path.insert(0, str(root / 'tools/checks'))
import method_tools
original = method_tools.executable
method_tools.executable = lambda method: root / 'target/wsl-tests/release' / original(method).name
script, *arguments = sys.argv[1:]
if Path(script).name in {'kqk_knight_document_model.py', 'kqk_knight_push_document_model.py', 'kqk_quarter_document_model.py', 'explicit_continuations_check.py', 'example_games_check.py'}:
    arguments += ['--binary-dir', str(root / 'target/wsl-tests/release')]
sys.argv = [script, *arguments]
runpy.run_path(str(root / script), run_name='__main__')
