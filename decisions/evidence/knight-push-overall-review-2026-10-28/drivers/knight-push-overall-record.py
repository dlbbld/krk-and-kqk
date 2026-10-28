import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'tools'))
import method_tools as mt

work = root / 'target/knight-push-overall-review-2026-10-28'
destination = root / 'decisions/evidence/knight-push-overall-review-2026-10-28'
candidate = '852249f4d8c554235ba9792696364fbcff8d6587'
commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
assert not destination.exists()
validation = json.loads((work / 'validation-summary.json').read_text())
live = json.loads((work / 'live/summary.json').read_text())
geometry = json.loads((work / 'geometry-symmetry-finish.json').read_text())
model = json.loads((work / 'live/knight-push-document-model.json').read_text())
assert len(validation) == 9 and all(v['passed'] for k, v in validation.items() if k != 'python-unittests')
assert live['passed'] and len(live['results']) == 32
assert 'Ran 75 tests' in (work / 'python-unittests-wsl-routed.log').read_text()
assert (work / 'python-unittests-wsl-routed.log').read_text().rstrip().endswith('OK')
assert geometry['passed'] and geometry['finish_definitions']['differences'] == 0
assert model['passed'] and geometry['graph_sha256'] == model['graph_sha256']
assert mt.source_digest() == geometry['runtime_source_identity'] == model['source'] == '1785c5ee1ee72bd7'
assert geometry['source_commit'] == commit
for name in mt.SOURCE_FILES:
    retained = subprocess.check_output(['git', 'show', candidate + ':' + name], cwd=root)
    assert retained.replace(b'\r\n', b'\n') == (root / name).read_bytes().replace(b'\r\n', b'\n')
for name, expected in geometry['dependency_sha256_lf'].items():
    data = (root / name).read_bytes().replace(b'\r\n', b'\n')
    retained = subprocess.check_output(['git', 'show', commit + ':' + name], cwd=root)
    assert data == retained.replace(b'\r\n', b'\n')
    assert hashlib.sha256(data).hexdigest() == expected
destination.mkdir(parents=True)
for path in work.iterdir():
    if path.is_file() and path.suffix in ('.json', '.log'):
        shutil.copyfile(path, destination / path.name)
for path in (work / 'live').iterdir():
    if path.is_file() and path.suffix in ('.json', '.log'):
        (destination / 'live').mkdir(exist_ok=True)
        shutil.copyfile(path, destination / 'live' / path.name)
shutil.copyfile(root / 'target/explicit-continuations.json', destination / 'live/continuations.json')
for name in ('knight-push-overall-child.py', 'knight-push-overall-run.py', 'knight-push-overall-unittests.py', 'knight-push-overall-record.py'):
    (destination / 'drivers').mkdir(exist_ok=True)
    shutil.copyfile(root / 'target' / name, destination / 'drivers' / name)
shutil.copytree(root / 'target/knight-push-grok-preparation-2026-10-28', destination / 'review-packet')
sources = subprocess.check_output(['git', 'ls-files', 'src', 'tools', 'tests', 'docs/methods', 'docs/glossary.md'], cwd=root, text=True).splitlines()
archive = subprocess.check_output(['git', 'archive', '--format=zip', commit, 'src', 'tools', 'tests', 'docs/methods', 'docs/glossary.md'], cwd=root)
with zipfile.ZipFile(io.BytesIO(archive)) as retained:
    for name in sources:
        assert retained.read(name).replace(b'\r\n', b'\n') == (root / name).read_bytes().replace(b'\r\n', b'\n'), name
result = {
    'date': '2026-10-28', 'candidate_commit': candidate, 'checker_commit': commit,
    'runtime_source_identity': mt.source_digest(),
    'platform': 'Ubuntu through WSL; separate target/wsl-tests build, native Windows execution not claimed',
    'versions': {'python': '3.14.4', 'python_chess_module': '1.11.2', 'rustc': '1.96.0 (ac68faa20 2026-05-25)', 'cargo': '1.96.0 (30a34c682 2026-05-25)'},
    'rust_checks': {'all_targets': '130 tests passed', 'release_all_bins': 'passed', 'clippy_all_targets_warnings_denied': 'passed', 'format': 'passed', 'provenance': 'Completed command output in this development chat; no separate Rust log captured.'},
    'python_tests': {'passed': 75, 'initial_run': 'Two missing target/release/krk_multi path errors; original log retained', 'resolution': 'All 75 pass with examples.BIN routed to target/wsl-tests/release/krk_multi; production rules unchanged'},
    'all_seven_graph_replays_and_400_games_each': True, 'live_checks_passed': 32,
    'wrapper_exit_note': 'The original overall wrapper returns 1 because it retains the initial Python path failure; the separately recorded routed full-suite rerun passes. No graph or live check failed.',
    'geometry_symmetry_finish_receipt': 'geometry-symmetry-finish.json',
    'source_sha256_lf': {name: hashlib.sha256((root / name).read_bytes().replace(b'\r\n', b'\n')).hexdigest() for name in sources},
    'retained_file_sha256_raw': {p.relative_to(destination).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(destination.rglob('*')) if p.is_file()},
    'scope': 'Code-aware implementation review; no independent AI review or human trial performed',
}
(destination / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('source_sha256_lf', 'retained_file_sha256_raw')}, indent=2))
