"""Execute Claude's exact frozen v4 harness; no AI call or author-code input."""
import datetime
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import chess

base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')
coord = base/'coordinator'/'krk-half'
frozen = coord/'measure-prepare-frozen'
manifest = json.loads((frozen/'manifest.json').read_text())
work = base/'later'/'krk-half'/'coordinator-measure'
assert not work.exists()
work.mkdir(parents=True)
protected = []
for name, row in manifest['files'].items():
    data = (frozen/'work'/row['stored_path']).read_bytes()
    if row['storage'] == 'gzip':
        data = gzip.decompress(data)
    assert hashlib.sha256(data).hexdigest() == row['sha256_raw'], name
    path = work/name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    protected.append(path)
assert hashlib.sha256((work/'harness/krk_harness.py').read_bytes()).hexdigest() == '7cc28b63fb385b7400408658d0da0da15824105bb6d07e5ce9653dec021f530a'
assert hashlib.sha256((work/'krk_method.py').read_bytes()).hexdigest() == '769c0a5153fe7540fdc52497893213c3c05e8990935cf3f36c57205884139ab5'
mechanics = Path(chess.__file__).parent
args = ['bwrap', '--unshare-user', '--unshare-pid', '--unshare-net', '--die-with-parent', '--new-session',
        '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin',
        '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
        '--dir', '/etc', '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
        '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--dir', '/home/danie',
        '--bind', str(work), '/work', '--ro-bind', str(mechanics), '/mechanics/chess', '--chdir', '/work',
        '--setenv', 'PATH', '/usr/local/bin:/usr/bin:/bin', '--setenv', 'PYTHONPATH', '/mechanics',
        '--unsetenv', 'ANTHROPIC_API_KEY']
for path in protected:
    args += ['--ro-bind', str(path), '/work/'+path.relative_to(work).as_posix()]
args += ['/usr/bin/python3', 'harness/krk_harness.py', 'full', '--out', '/work/full-v4']
meta = {'stage': 'Coordinator execution of frozen independent harness; not a Claude report',
        'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'committed_inputs': 'e2c788f', 'harness_version': 4,
        'harness_sha256_raw': '7cc28b63fb385b7400408658d0da0da15824105bb6d07e5ce9653dec021f530a',
        'selector_sha256_raw': '769c0a5153fe7540fdc52497893213c3c05e8990935cf3f36c57205884139ab5',
        'input_files_sha256_raw': {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected},
        'command': args, 'network': 'Unshared; no network interface or author-code mount',
        'python_chess_version': chess.__version__, 'modifications': 'None to selector or measurement harness'}
(coord/'coordinator-measure-access.json').write_text(json.dumps(meta, indent=2)+'\n')
print('Starting local exhaustive run of frozen Claude harness v4 (no API call).', flush=True)
started = time.monotonic()
with (coord/'coordinator-measure-stdout.log').open('w') as out, (coord/'coordinator-measure-stderr.log').open('w') as err:
    result = subprocess.run(args, stdout=out, stderr=err)
meta.update(finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            seconds=round(time.monotonic()-started, 3), exit_code=result.returncode)
for name, want in meta['input_files_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest() == want, name
(coord/'coordinator-measure-access.json').write_text(json.dumps(meta, indent=2)+'\n')
print('Local frozen-harness run ended:', result.returncode, flush=True)
raise SystemExit(result.returncode)
