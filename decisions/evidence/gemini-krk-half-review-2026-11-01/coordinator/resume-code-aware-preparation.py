"""Expose pinned author code only after independent results are committed.

Fresh filesystem mounts are added to the same isolated Gemini conversation.
This transports code and ordinary build tools, not method resolutions.
"""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


method, previous, label, prompt_path, model = sys.argv[1:]
assert method == 'krk-half' and '/' not in label and '\\' not in label
base = Path('/home/danie/independent-reviews/gemini-2026-11-01-6255fe1-krk-half-restricted')
coord = base / 'coordinator' / method
work = base / 'work' / method / 'reading'
preflight = json.loads((coord / 'comparison-preflight.json').read_text())
assert preflight['independent_results_frozen'] is True
assert preflight['instruction_candidate'] == '6255fe187a0732a7cf51142f736231f7d09d9383'
frozen_commit = preflight['independent_results_commit']


def committed_bytes(path):
    data = Path(path).read_bytes()
    assert subprocess.check_output(['git', 'show', frozen_commit + ':' + path]) == data, path
    return data


collection_data = committed_bytes(preflight['collection_path'])
assert digest(collection_data) == preflight['collection_sha256_raw']
collection = json.loads(collection_data)
collection_dir = Path(preflight['collection_path']).parent
for identity in collection['outputs'].values():
    path = collection_dir / identity['retained_file']
    assert digest(committed_bytes(path.as_posix())) == identity['retained_sha256_raw']
integrity_data = committed_bytes(preflight['integrity_path'])
assert digest(integrity_data) == preflight['integrity_sha256_raw']
integrity = json.loads(integrity_data)
assert integrity['passed'] is True and integrity['completed'] is True
assert integrity['unique_legal_starts'] == 175168
assert (work / 'independent-results').is_dir()

archive = work / '03-author-source.zip'
assert digest(archive.read_bytes()) == preflight['author_archive_sha256_raw']
author = work / 'author-source'
author_hashes = {}
with zipfile.ZipFile(archive) as zipped:
    for name in zipped.namelist():
        if name.endswith('/'):
            continue
        target = author / name
        target.resolve().relative_to(author.resolve())
        data = zipped.read(name)
        assert target.read_bytes() == data, name
        author_hashes[name] = digest(data)

initial = json.loads((coord / 'reading-access.json').read_text())
prev = json.loads((coord / (previous + '-access.json')).read_text())
assert 'exit_code' in prev
assert not (coord / (label + '-access.json')).exists()
events = [json.loads(line) for line in (coord / 'reading-stream.jsonl').read_text().splitlines()]
conversation = next(row['conversation_id'] for row in events if 'conversation_id' in row)
command = initial['command'][:]
i = command.index('--new-project')
command[i:i + 1] = ['--conversation', conversation]
command[-1] = Path(prompt_path).read_text()
command[command.index('--model') + 1] = model
command[command.index('PATH') + 1] = '/work/toolchain/bin:/toolchain/bin:/usr/local/bin:/usr/bin:/bin'

toolchain = Path(preflight['rust_toolchain'])
assert (toolchain / 'bin/rustc').is_file() and (toolchain / 'bin/cargo').is_file()
frozen_snapshot = coord / (label + '-before')
frozen_snapshot.mkdir()
hashes = {}
for path in sorted(work.rglob('*')):
    relative = path.relative_to(work)
    if relative.parts[0] in ('comparison-build','toolchain'):
        continue
    if not path.is_file() or '__pycache__' in relative.parts or 'chess' in relative.parts:
        continue
    data = path.read_bytes()
    target = frozen_snapshot / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    hashes[relative.as_posix()] = digest(data)
    # Preserve previous partial preparation bytes in the before snapshot, but
    # allow preparation artifacts to be finished after an interrupted turn.
    if relative.name.startswith('comparison') and relative.parts[0] != 'author-source':
        continue
    i = command.index('--clearenv')
    command[i:i] = ['--ro-bind', str(path), '/work/' + relative.as_posix()]
i = command.index('--clearenv')
command[i:i] = ['--ro-bind', str(toolchain), '/toolchain']
i = command.index('/agy', command.index('--clearenv'))
command[i:i] = [
    '--setenv', 'CARGO_HOME', '/tmp/cargo-review',
    '--setenv', 'CARGO_TARGET_DIR', '/work/comparison-build',
]
record = {
    'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'command': command, 'previous_turn': previous,
    'same_isolated_profile_workspace_context': True,
    'requested_model': model, 'requested_effort': 'high',
    'author_code_exposed': True, 'code_aware_stage': True,
    'preflight': preflight, 'before_sha256_raw': hashes,
    'author_source_sha256_raw': author_hashes,
    'coordinator_sha256_raw': digest(Path(__file__).read_bytes()),
}
(coord / (label + '-access.json')).write_text(json.dumps(record, indent=2) + '\n')
print('Starting isolated code-aware comparison after committed independent results.', flush=True)
with (coord / (label + '-stream.jsonl')).open('w') as out, (coord / (label + '-stderr.log')).open('w') as err:
    result = subprocess.run(command, stdout=out, stderr=err, text=True)
record.update(exit_code=result.returncode, finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
record['supplied_files_unchanged'] = all(digest((work / n).read_bytes()) == h for n, h in hashes.items())
record['author_source_bytes_unchanged'] = all(digest((author / n).read_bytes()) == h for n, h in author_hashes.items())
(coord / (label + '-access.json')).write_text(json.dumps(record, indent=2) + '\n')
print('Code-aware comparison turn ended:', result.returncode, flush=True)
