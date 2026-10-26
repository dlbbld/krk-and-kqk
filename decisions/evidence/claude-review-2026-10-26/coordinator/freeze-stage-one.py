"""Retain a finished independent reading before any measurement or code access."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

method = sys.argv[1]
base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')
work, coord = base/'reviewer'/method, base/'coordinator'/method
meta = json.loads((coord/'stage-one-access.json').read_text())
assert 'exit_code' in meta, 'Claude is still running'
items = [json.loads(line) for line in (coord/'stage-one-stream.jsonl').read_text().splitlines()]
result = next((item for item in reversed(items) if item.get('type') == 'result'), None)
assert result is not None, 'No final CLI result is recorded'
for name, expected in meta['initial_inputs_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected, name
library = coord/'mechanics-library-access.json'
if library.exists():
    for name, expected in json.loads(library.read_text())['file_sha256_raw'].items():
        assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected, name
frozen = coord/'stage-one-frozen'
assert not frozen.exists(), 'Never overwrite a frozen reading'
(frozen/'work').mkdir(parents=True)
(frozen/'trace').mkdir()
hashes = {}
secret = os.environ.get('ANTHROPIC_API_KEY', '').encode()
for path in sorted(work.rglob('*')):
    relative = path.relative_to(work)
    if relative.parts[0] == 'chess' or '__pycache__' in relative.parts or path.suffix == '.pyc':
        continue
    assert not path.is_symlink(), str(relative)
    if not path.is_file():
        continue
    data = path.read_bytes()
    assert not secret or secret not in data, 'Credential value must never enter review evidence'
    target = frozen/'work'/relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    hashes[relative.as_posix()] = hashlib.sha256(data).hexdigest()
for path in coord.iterdir():
    if path.is_file() and path.name != 'stage-one-manifest.json':
        data = path.read_bytes()
        assert not secret or secret not in data, 'Credential value must never enter review evidence'
        (frozen/'trace'/path.name).write_bytes(data)
required = ('reading.md', 'games.md', 'usability.md', 'access.md')
manifest = {'method': method, 'input_instruction_commit': '2d007c8',
            'comparison_source_commit': '8778492', 'stage': 'First reading, frozen before measurement',
            'file_sha256_raw': hashes, 'cli_result': result,
            'required_reports_present': all((frozen/'work'/name).is_file() for name in required),
            'excluded': ['Unmodified generic chess library (identified by recorded hashes)', 'Python bytecode caches'],
            'trace_sha256_raw': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (frozen/'trace').iterdir()}}
(frozen/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('Frozen', method, 'files:', len(hashes), 'reports present:', manifest['required_reports_present'],
      'CLI error:', result.get('is_error'), 'API cost:', result.get('total_cost_usd'))
