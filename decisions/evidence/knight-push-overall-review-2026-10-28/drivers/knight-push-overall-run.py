import json
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'tools'))
output = root / 'target/knight-push-overall-review-2026-10-28'
output.mkdir(exist_ok=True)
child = root / 'target/knight-push-overall-child.py'
results = {}
jobs = [('python-unittests', [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py']),
        ('document-gates', [sys.executable, 'tools/doc_gates.py'])]
for name, flags in [('krk-half', ['krk', '--half']), ('krk-half-optimized', ['krk', '--half-optimized']), ('krk-quarter', ['krk', '--quarter']), ('kqk-knight-approach', ['kqk']), ('kqk-half', ['kqk', '--half']), ('kqk-quarter', ['kqk', '--quarter']), ('kqk-knight-push', ['kqk_knight_push'])]:
    jobs.append((name, [sys.executable, str(child), f'tools/{flags[0]}_validate.py', *flags[1:], '--graph', '--n', '400']))
for name, command in jobs:
    started = time.monotonic()
    with (output / f'{name}.log').open('w') as stream:
        code = subprocess.run(command, cwd=root, stdout=stream, stderr=subprocess.STDOUT).returncode
    results[name] = {'passed': code == 0, 'exit_code': code, 'seconds': round(time.monotonic() - started, 2), 'command': command}
    (output / 'validation-summary.json').write_text(json.dumps(results, indent=2) + '\n')
    print(name, results[name], flush=True)
import live_checks
live_checks.BIN = root / 'target/wsl-tests/release'
live_checks.OUT = output / 'live'
live_checks.GRAPHS = live_checks.OUT / 'graphs'
original_commands = live_checks.checker_commands
live_checks.checker_commands = lambda: [(name, [command[0], str(child), *command[1:]]) for name, command in original_commands()]
sys.argv = ['live_checks.py']
code = live_checks.main()
sys.exit(code or int(any(not result['passed'] for result in results.values())))
