"""Freeze a completed later stage without replacing its original artifacts."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import sys

method, stage = sys.argv[1:]
base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')
coord = base/'coordinator'/method
work = base/'later'/method/stage
meta = json.loads((coord/(stage+'-access.json')).read_text())
assert 'exit_code' in meta, 'Stage is still running'
stream = coord/(stage+'-stream.jsonl')
items = [json.loads(line) for line in stream.read_text().splitlines()]
result = next((item for item in reversed(items) if item.get('type') == 'result'), None)
assert result is not None
for name, expected in meta['initial_inputs_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected, name
frozen = coord/(stage+'-frozen')
assert not frozen.exists(), 'Never overwrite a frozen result'
(frozen/'work').mkdir(parents=True)
(frozen/'trace').mkdir()
secret = os.environ.get('ANTHROPIC_API_KEY', '').encode()
hashes = {}
for path in sorted(work.rglob('*')):
    relative = path.relative_to(work)
    if '__pycache__' in relative.parts or path.suffix == '.pyc' or 'author-build' in relative.parts:
        continue
    assert not path.is_symlink(), str(relative)
    if not path.is_file():
        continue
    data = path.read_bytes()
    assert not secret or secret not in data, 'Credential value must never enter evidence'
    name = relative.as_posix()
    row = {'sha256_raw': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    if len(data) > 1024*1024:
        stored = gzip.compress(data, mtime=0)
        target = frozen/'work'/(name+'.gz')
        row.update(storage='gzip', stored_path=name+'.gz', sha256_stored=hashlib.sha256(stored).hexdigest())
    else:
        stored, target = data, frozen/'work'/relative
        row.update(storage='raw', stored_path=name)
    assert len(stored) < 90*1024*1024, 'Large artifact needs separately documented retention: '+name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(stored)
    hashes[name] = row
trace_hashes = {}
for name in (stage+'-access.json', stage+'-stream.jsonl', stage+'-stderr.log'):
    data = (coord/name).read_bytes()
    assert not secret or secret not in data
    (frozen/'trace'/name).write_bytes(data)
    trace_hashes[name] = hashlib.sha256(data).hexdigest()
manifest = {'method': method, 'stage': stage, 'input_instruction_commit': '2d007c8',
            'comparison_source_commit': '8778492', 'files': hashes,
            'trace_sha256_raw': trace_hashes, 'cli_result': result,
            'excluded': ['Python bytecode caches', 'Reproducible author-build output, if present']}
(frozen/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('Frozen', method, stage, 'files:', len(hashes), 'CLI error:', result.get('is_error'),
      'API cost:', result.get('total_cost_usd'))
