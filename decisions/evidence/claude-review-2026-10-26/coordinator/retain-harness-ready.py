"""Retain a live reviewer's ready harness, or deliver a source-only commit signal."""
import hashlib
import json
from pathlib import Path
import sys

method, action = sys.argv[1:3]
base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')/'pro'
work = base/'work'/method/'measurement'
coord = base/'coordinator'/method
ready = json.loads((work/'measurement-ready.json').read_text())
assert isinstance(ready['freeze_files'], list) and ready['freeze_files']
assert isinstance(ready['source_sha256_raw'], dict) and ready['source_sha256_raw']

def file(name):
    relative = Path(name)
    assert not relative.is_absolute() and '..' not in relative.parts
    path = work/relative
    assert path.is_file() and not path.is_symlink()
    assert path.resolve().is_relative_to(work.resolve())
    return path

for name, expected in ready['source_sha256_raw'].items():
    assert hashlib.sha256(file(name).read_bytes()).hexdigest() == expected, name
snapshot = coord/'harness-before-measurement'
if action == 'snapshot':
    assert not snapshot.exists()
    snapshot.mkdir()
    secrets = []
    for path in (base/'config'/method/'measurement'/'.credentials.json', Path('/mnt/c/Users/danie/.claude/.credentials.json')):
        oauth = json.loads(path.read_text())['claudeAiOauth']
        secrets += [oauth[k].encode() for k in ('accessToken','refreshToken') if oauth.get(k)]
    hashes = {}
    baseline = json.loads((coord/'measurement-access.json').read_text())['initial_inputs_sha256_raw']
    for name, expected in baseline.items():
        assert hashlib.sha256(file(name).read_bytes()).hexdigest() == expected, name
    for name in sorted(set(ready['freeze_files']) | set(ready['source_sha256_raw']) | set(baseline) | {'measurement-ready.json'}):
        data = file(name).read_bytes()
        assert all(secret not in data for secret in secrets)
        target = snapshot/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        hashes[name] = hashlib.sha256(data).hexdigest()
    (snapshot/'manifest.json').write_text(json.dumps({'stage': 'Own harness frozen before exhaustive execution',
        'method': method, 'files_sha256_raw': hashes, 'sources_sha256_raw': ready['source_sha256_raw'],
        'full_command': ready['full_command'], 'author_code_available': False}, indent=2)+'\n')
    print('Retained',method,'ready harness files:',len(hashes))
elif action == 'signal':
    retained = json.loads((snapshot/'manifest.json').read_text())
    assert retained['sources_sha256_raw'] == ready['source_sha256_raw']
    commit = sys.argv[3]
    assert len(commit) == 40 and all(c in '0123456789abcdef' for c in commit)
    target = work/'harness-committed.json'
    assert not target.exists()
    target.write_text(json.dumps({'git_commit': commit, 'source_sha256_raw': ready['source_sha256_raw'],
        'message': 'Only your own frozen sources and control evidence are committed; no author method input.'}, indent=2)+'\n')
    print('Delivered source-only commit signal for',method)
else:
    raise ValueError(action)
