"""Retain one Codex review stage in the repository; credentials and account identifiers are excluded."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

method, stage = sys.argv[1:]
base = Path('/root/independent-reviews/codex-2026-10-26-2d007c8')
repo = Path('/home/user/krk-and-kqk')
coord = base/'coordinator'/method
work = base/'work'/method/stage
config = base/'config'/method/stage
meta = json.loads((coord/(stage+'-access.json')).read_text())
assert 'exit_code' in meta, 'Stage has not finished'
for name, expected in meta['initial_inputs_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected, name
auth = json.loads((config/'auth.json').read_text())
secrets = [v.encode() for k, v in auth.get('tokens', {}).items()
           if k in ('id_token', 'access_token', 'refresh_token', 'account_id', 'login_owner_id') and v]
events = [json.loads(line) for line in (coord/(stage+'-events.jsonl')).read_text().splitlines() if line.strip()]
final = next((e for e in reversed(events) if e.get('type') in ('turn.completed', 'turn.failed', 'error')), None)
frozen = repo/'decisions'/'evidence'/'codex-review-2026-10-26'/method/stage
assert not frozen.exists(), 'Never replace a frozen stage'
(frozen/'work').mkdir(parents=True)
(frozen/'trace').mkdir()


def store(data, name, root):
    assert all(secret not in data for secret in secrets), 'Credential or identifier must not enter evidence: '+name
    row = {'sha256_raw': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    if len(data) > 1024*1024 and not name.endswith('.gz'):
        stored = gzip.compress(data, mtime=0)
        row.update(storage='gzip', stored_path=name+'.gz', sha256_stored=hashlib.sha256(stored).hexdigest())
    else:
        stored = data
        row.update(storage='raw', stored_path=name)
    assert len(stored) < 90*1024*1024, 'Document separate large-artifact retention: '+name
    target = root/row['stored_path']
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(stored)
    return row


files = {}
for path in sorted(work.rglob('*')):
    relative = path.relative_to(work)
    if '__pycache__' in relative.parts or path.suffix == '.pyc':
        continue
    assert not path.is_symlink(), str(relative)
    if path.is_file():
        files[relative.as_posix()] = store(path.read_bytes(), relative.as_posix(), frozen/'work')
trace = {}
for path in sorted(coord.iterdir()):
    if path.is_file() and path.name.startswith(stage+'-'):
        trace[path.name] = store(path.read_bytes(), path.name, frozen/'trace')
home = coord/(stage+'-codex-home')
for path in sorted(home.rglob('*')):
    if path.is_file():
        name = 'codex-home/'+path.relative_to(home).as_posix()
        trace[name] = store(path.read_bytes(), name, frozen/'trace')
manifest = {'method': method, 'stage': stage, 'files': files, 'trace': trace,
            'reviewer': meta['reviewer'], 'authentication': meta['authentication'],
            'cli_exit_code': meta['exit_code'], 'cli_final_event': final,
            'input_instruction_commit': '2d007c8e884efe8bca06291231c2d8e6636bd5e8',
            'runtime_source_identity_of_input_commit': '228c59ff10688b16',
            'author_code_available': meta['author_code_available'],
            'excluded': ['auth.json and all credential values', 'ChatGPT account and user identifiers (redacted in the rollout copy)',
                         'Codex local state databases, models cache and installation id', 'Python bytecode caches']}
if stage == 'reading':
    manifest['required_reports_present'] = {n: (work/n).exists() for n in ('reading.md', 'games.md', 'usability.md', 'access.md')}
(frozen/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('Frozen Codex stage:', method, stage, 'work files:', len(files), 'trace files:', len(trace), 'exit:', meta['exit_code'])
