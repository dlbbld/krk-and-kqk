"""Run an already committed independent harness, without AGY or author access.

This coordinator transports and executes the reviewer's program; it supplies
no chess choices, expected method results, or implementation repairs.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys


def sha(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def file_sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--snapshot', required=True, type=Path)
parser.add_argument('--entry', required=True)
parser.add_argument('--label', required=True)
parser.add_argument('--memory-mib', type=int, default=5632)
parser.add_argument('--executable', action='append', default=[], help='Frozen file to make executable in the Linux copy')
parser.add_argument('arguments', nargs=argparse.REMAINDER)
args = parser.parse_args()
assert Path(args.entry).name == args.entry and args.entry.endswith('.py')
assert args.label.replace('-', '').isalnum()
assert 512 <= args.memory_mib <= 6144
repo = Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip())
snapshot = args.snapshot.resolve()
relative = snapshot.relative_to(repo).as_posix()
commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
manifest_bytes = (snapshot / 'manifest.json').read_bytes()
assert subprocess.check_output(['git', 'show', f'{commit}:{relative}/manifest.json']) == manifest_bytes
manifest = json.loads(manifest_bytes)
source_hashes = {}
for name, identity in manifest['files'].items():
    retained = identity.get('retained_file', name)
    data = (snapshot / 'work' / retained).read_bytes()
    assert sha(data) == identity['sha256_raw'], name
    assert subprocess.check_output(['git', 'show', f'{commit}:{relative}/work/{retained}']) == data, name
    source_hashes[name] = sha(data)
assert args.entry in source_hashes

base = Path('/home/danie/independent-reviews/gemini-2026-11-01-6255fe1-krk-half-restricted')
execution = base / 'executions' / args.label
execution.mkdir(parents=True, exist_ok=False)
work = execution / 'work'
shutil.copytree(snapshot / 'work', work)
for name, identity in manifest['files'].items():
    retained = identity.get('retained_file', name)
    if retained != name:
        logical = work / name
        logical.resolve().relative_to(work.resolve())
        (work / retained).resolve().relative_to(work.resolve())
        logical.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(work / retained, logical)
        if retained not in manifest['files']:
            (work / retained).unlink()
for name in args.executable:
    assert Path(name).name == name and name in source_hashes, name
    (work / name).chmod(0o755)
command = [
    'bwrap', '--unshare-user', '--unshare-pid', '--unshare-net',
    '--die-with-parent', '--new-session', '--ro-bind', '/usr', '/usr',
    '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib', '/lib',
    '--symlink', 'usr/lib64', '/lib64', '--dir', '/etc',
    '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
    '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp',
    '--dir', '/home/reviewer', '--bind', str(work), '/work',
    '--chdir', '/work',
]
for name in source_hashes:
    command.extend(['--ro-bind', str(work / name), '/work/' + name])
forward = args.arguments[1:] if args.arguments[:1] == ['--'] else args.arguments
command.extend([
    '--clearenv', '--setenv', 'HOME', '/home/reviewer',
    '--setenv', 'PATH', '/usr/bin:/bin', '--setenv', 'LANG', 'C.UTF-8',
    '--setenv', 'PYTHONPATH', '/work', '--setenv', 'PYTHONDONTWRITEBYTECODE', '1',
    'python3', '-u', '/work/' + args.entry, *forward,
])
record = {
    'started_utc': now(), 'source_commit': commit,
    'snapshot': relative, 'manifest_sha256_raw': sha(manifest_bytes),
    'source_sha256_raw': source_hashes, 'command': command,
    'coordinator_execution_not_model_invocation': True,
    'author_code_exposed': any(name.startswith('author-source/') for name in source_hashes),
    'network_isolated': True,
    'profile_or_credentials_mounted': False, 'memory_limit_mib': args.memory_mib,
    'executable_linux_copies': args.executable,
    'coordinator_sha256_raw_lf': sha(Path(__file__).read_bytes()),
    'python': subprocess.check_output(['python3', '--version'], text=True).strip(),
}
record_file = execution / 'execution.json'
record_file.write_text(json.dumps(record, indent=2) + '\n')


def limits():
    bound = args.memory_mib * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (bound, bound))


print('Executing committed reviewer harness:', args.label, commit, flush=True)
try:
    with (execution / 'stdout.log').open('wb') as out, (execution / 'stderr.log').open('wb') as err:
        result = subprocess.run(command, stdout=out, stderr=err, preexec_fn=limits)
    record['exit_code'] = result.returncode
except BaseException as error:
    record['coordinator_exception'] = repr(error)
    raise
finally:
    record['finished_utc'] = now()
    record['source_bytes_unchanged'] = all(sha((work / n).read_bytes()) == h for n, h in source_hashes.items())
    record['outputs'] = {}
    for f in execution.rglob('*'):
        if not f.is_file() or f == record_file:
            continue
        name = f.relative_to(execution).as_posix()
        if name.startswith('work/') and name[5:] in source_hashes:
            continue
        record['outputs'][name] = {'bytes': f.stat().st_size, 'sha256_raw': file_sha(f)}
    record_file.write_text(json.dumps(record, indent=2) + '\n')
print('Reviewer harness exited:', record['exit_code'], flush=True)
sys.exit(record['exit_code'])
