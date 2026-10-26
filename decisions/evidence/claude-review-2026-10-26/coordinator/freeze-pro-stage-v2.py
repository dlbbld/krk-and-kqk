"""Retain a Pro stage; v2 also omits the new reproducible oracle-target build."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

method, stage = sys.argv[1:]
base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')
coord = base/'pro'/'coordinator'/method
work = base/'pro'/'work'/method/stage
config = base/'pro'/'config'/method/stage
meta = json.loads((coord/(stage+'-access.json')).read_text())
assert 'exit_code' in meta
items = [json.loads(line) for line in (coord/(stage+'-stream.jsonl')).read_text().splitlines()]
result = next((item for item in reversed(items) if item.get('type') == 'result'), None)
assert result is not None
for name, expected in meta['initial_inputs_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected, name
secrets = []
for path in (config/'.credentials.json', Path('/mnt/c/Users/danie/.claude/.credentials.json')):
    oauth = json.loads(path.read_text()).get('claudeAiOauth', {})
    secrets.extend(s.encode() for k,s in oauth.items() if k in ('accessToken','refreshToken') and s)
frozen = coord/(stage+'-frozen')
assert not frozen.exists()
(frozen/'work').mkdir(parents=True)
(frozen/'trace').mkdir()
hashes = {}
for path in sorted(work.rglob('*')):
    relative = path.relative_to(work)
    if '__pycache__' in relative.parts or path.suffix == '.pyc' or any(part in relative.parts for part in ('author-build', 'adapter-target', 'oracle-target', '.cargo')):
        continue
    assert not path.is_symlink(), str(relative)
    if not path.is_file(): continue
    data = path.read_bytes()
    assert all(secret not in data for secret in secrets), 'Credential must not enter evidence'
    name = relative.as_posix()
    row = {'sha256_raw': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    if len(data) > 1024*1024 and path.suffix != '.gz':
        stored = gzip.compress(data, mtime=0)
        target = frozen/'work'/(name+'.gz')
        row.update(storage='gzip', stored_path=name+'.gz', sha256_stored=hashlib.sha256(stored).hexdigest())
    else:
        stored, target = data, frozen/'work'/relative
        row.update(storage='raw', stored_path=name)
    assert len(stored) < 90*1024*1024, 'Document separate large-artifact retention: '+name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(stored)
    hashes[name] = row
trace = {}
for name in (stage+'-access.json', stage+'-stream.jsonl', stage+'-stderr.log'):
    data = (coord/name).read_bytes()
    assert all(secret not in data for secret in secrets)
    (frozen/'trace'/name).write_bytes(data)
    trace[name] = hashlib.sha256(data).hexdigest()
manifest = {'method': method, 'stage': stage, 'files': hashes, 'trace_sha256_raw': trace,
            'authentication': 'Claude Pro OAuth; no API key in child environment', 'cli_result': result,
            'excluded': ['Credential-only configuration and all credential values', 'Python bytecode caches', 'Reproducible author-build/adapter-target/oracle-target/.cargo outputs'],
            'input_instruction_commit': '2d007c8', 'comparison_source_commit': '8778492'}
if stage == 'reading':
    manifest['required_reports_present'] = all((frozen/'work'/n).exists() for n in ('reading.md','games.md','usability.md','access.md'))
(frozen/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('Frozen Pro stage:', method, stage, 'files:', len(hashes), 'CLI error:', result.get('is_error'))
