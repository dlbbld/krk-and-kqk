"""Isolated review stages authenticated only with the user's Claude Pro login."""
import datetime
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import zipfile
import chess

method, stage = sys.argv[1:]
assert stage in ('probe', 'reading', 'measure-prepare', 'measurement', 'measure-assess', 'compare')
base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')
windows = Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
coord = base/'pro'/'coordinator'/method
work = base/'pro'/'work'/method/stage
config = base/'pro'/'config'/method/stage
assert not work.exists(), 'Never replace an existing run'
work.mkdir(parents=True)
config.mkdir(parents=True)
coord.mkdir(parents=True, exist_ok=True)
windows_home = Path('/mnt/c/Users/danie')
credentials = json.loads((windows_home/'.claude'/'.credentials.json').read_text())
oauth = credentials['claudeAiOauth']
assert oauth['subscriptionType'] == 'pro'
assert oauth.get('accessToken')
(config/'.credentials.json').write_text(json.dumps({'claudeAiOauth': oauth}))
(config/'.credentials.json').chmod(0o600)
global_config = json.loads((windows_home/'.claude.json').read_text())
account = global_config.get('oauthAccount')
if account:
    (config/'.claude.json').write_text(json.dumps({'oauthAccount': account}))
protected = []

def put(relative, data):
    target = work/relative
    if target.exists():
        assert target.read_bytes() == data, str(relative)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        protected.append(target)

def load_snapshot(snapshot):
    manifest = json.loads((snapshot/'manifest.json').read_text())
    if 'files' in manifest:
        for name, row in manifest['files'].items():
            data = (snapshot/'work'/row['stored_path']).read_bytes()
            if row['storage'] == 'gzip': data = gzip.decompress(data)
            assert hashlib.sha256(data).hexdigest() == row['sha256_raw'], name
            put(name, data)
    else:
        for name, want in manifest['file_sha256_raw'].items():
            data = (snapshot/'work'/name).read_bytes()
            assert hashlib.sha256(data).hexdigest() == want, name
            put(name, data)

author = rust = None
if stage == 'probe':
    prompt = 'Reply only OK. Do not use any tools or read any files.'
elif stage == 'reading':
    for name in ('prompt.md', 'instructions.md'):
        put(name, (windows/'reviewer'/method/name).read_bytes())
    prompt = ('Read prompt.md and instructions.md and complete only the first-reading stage. '
              'Save the requested reading, independent code, games, usability and access reports in /work. '
              'No exhaustive measurement yet. Python and python-chess are available for ordinary mechanics. '
              'This is a fresh context with only the two supplied inputs and no author code, prior reviews, '
              'history or results. No clarification is available; record uncertainty, never repair it silently. '
              'Do not retrieve project material from the Internet.')
else:
    if method == 'krk-half':
        load_snapshot(base/'coordinator'/method/'stage-one-frozen')
        load_snapshot(base/'coordinator'/method/'measure-prepare-frozen')
        load_snapshot(base/'coordinator'/method/'coordinator-measure-frozen')
    else:
        load_snapshot(coord/'reading-frozen')
        if stage == 'measure-assess':
            load_snapshot(coord/'measurement-frozen')
            load_snapshot(coord/'coordinator-measure-frozen')
            original = coord/'coordinator-measure-frozen'
            put('coordinator-provenance/manifest.json', (original/'manifest.json').read_bytes())
            for path in (original/'trace').iterdir():
                if path.is_file(): put('coordinator-provenance/'+path.name, path.read_bytes())
            for name in ('measurement-access.json', 'measurement-stream.jsonl', 'measurement-stderr.log'):
                put('coordinator-provenance/'+name, (coord/'measurement-frozen'/'trace'/name).read_bytes())
    put('02-measure.md', (windows/'coordinator'/method/'02-measure.md').read_bytes())
    if stage == 'measurement':
        prompt = ('Read your own frozen stage-one reading, selector and reports, plus 02-measure.md. '
                  'Complete stage two without author code or intended results. Keep the original reading '
                  'and selector unchanged. First prepare a generic exhaustive harness and small controls '
                  'covering success, failing choices, cycles, both-turn repetition across method memories, '
                  'and twofold versus claimable threefold. Preserve all versions, original logs and hashes. '
                  'Before exhaustive execution write measurement-plan.md and measurement-ready.json. '
                  'The JSON must contain freeze_files (a list of all new harness sources/dependencies, '
                  'control sources/logs and the plan, as relative file paths), source_sha256_raw (each '
                  'workspace harness/dependency path mapped to its raw SHA-256; record ordinary library '
                  'versions/hashes separately in the plan), and full_command (the exact command '
                  'for exhaustive execution). Do not include credential/configuration files. Then wait '
                  'for the coordinator to write harness-committed.json in /work, polling in waits of '
                  'at most 45 seconds per tool call. This extra input contains only a Git commit identity '
                  'and hashes of your own files, never author method information. Verify those hashes '
                  'against your unchanged sources before starting the exhaustive command. Record the '
                  'signal as an additional input. Complete 02-measure.md in full: all permitted White '
                  'choices and Black replies, method memory, draw history on both turns, fifty-move '
                  'limit, continuation/terminal mismatches, starred-rule claims, gaps, per-start longest '
                  'lines, a longest or failure witness, exact command/logs and measurement.md with a dated '
                  'access addendum. Never silently repair a selector or harness. Preserve failed runs; '
                  'if a harness correction is needed, retain the old run and create a separately named '
                  'version plus a new ready file with its hashes, waiting for a matching commit signal '
                  'before rerunning. If this cannot be completed, report incompleteness. No author '
                  'clarification or web project retrieval is available. Original stage-one files are read-only.')
    elif stage == 'measure-prepare':
        prompt = ('Read your own frozen first-stage reports and selector, and 02-measure.md. Prepare '
                  'a generic full-domain harness, keeping the selector and reading unchanged. Run only '
                  'small harness controls now, including success, failing choices, cycles, repetitions '
                  'on both turns across distinct method memories, and twofold versus claimable threefold. '
                  'Preserve exact harness versions, logs and hashes. Write measurement-plan.md and a '
                  'dated access addendum. Do not start full enumeration until the coordinator has committed '
                  'the harness. No author clarification/code/results or web project retrieval is available.')
    elif stage == 'measure-assess':
        results_dir = 'full-v4' if method == 'krk-half' else 'full-v1'
        prompt = ('Read your own frozen first-stage reading, source and later measurement preparation, '
                  'plus 02-measure.md. Your previous preparation was interrupted by an account limit; '
                  'this fresh continuation uses the same reviewer model through the user\'s Pro login. '
                  'The coordinator committed your exact harness before executing it unchanged in a '
                  'network-isolated workspace. Original outputs are under '+results_dir+'/. The original '
                  'commands, logs and interrupted trace are in coordinator-provenance/ when supplied. No author '
                  'code, prior author results or intended resolutions were supplied. Independently assess '
                  'these retained outputs against your own code, controls, first reading and 02-measure.md. '
                  'Finish measurement.md and the dated stage-two access addendum (or write a separately named '
                  'completion addendum if an original report is already read-only), preserving any unresolved '
                  'question or incompleteness. Do not claim code equivalence yet. Original files are '
                  'read-only. If further analysis is needed, add separate scripts and retained logs; do '
                  'not change the original selector or harness, and do not silently replace results. '
                  'State that the coordinator executed the original full run; do not imply you ran it. '
                  'Keep chess outcomes, continuation mismatches, starred-rule claims and gaps separate. '
                  'No clarification is available and no web project retrieval is permitted.')
    else:
        assessment = coord/'measure-assess-frozen'
        load_snapshot(assessment if assessment.exists() else coord/'measurement-frozen')
        if method == 'krk-half':
            # These original logs were retained by the coordinator but not supplied during assessment.
            legacy = base/'coordinator'/method
            evidence = [legacy/'coordinator-measure-frozen'/'manifest.json',
                        legacy/'coordinator-measure-frozen'/'trace'/'coordinator-measure-access.json',
                        legacy/'coordinator-measure-frozen'/'trace'/'coordinator-measure-stdout.log',
                        legacy/'coordinator-measure-frozen'/'trace'/'coordinator-measure-stderr.log',
                        legacy/'measure-prepare-frozen'/'trace'/'measure-prepare-access.json',
                        legacy/'measure-prepare-frozen'/'trace'/'measure-prepare-stream.jsonl',
                        legacy/'measure-prepare-frozen'/'trace'/'measure-prepare-stderr.log']
            for path in evidence:
                put('coordinator-provenance/'+path.name, path.read_bytes())
            put('coordinator-provenance/README.md', (
                'These original coordinator files were retained before assessment but omitted from '
                'its input workspace. They are additional provenance inputs now, not recreated logs. '
                'The manifest records the coordinator extracting longest.pgn verbatim from summary.json; '
                'the original stdout/stderr and interrupted preparation trace are included. Preserve '
                'the frozen assessment and write a separate access/provenance addendum reconciling '
                'its statements about missing evidence. No playing instruction or intended reading '
                'is supplied by this note.\n').encode())
        packet = windows/'coordinator'/'compare-8778492'/method
        put('03-compare.md', (packet/'03-compare.md').read_bytes())
        put('comparison-packet-manifest.json', (packet/'manifest.json').read_bytes())
        author = base/'pro'/'author'/method
        assert not author.exists()
        author.mkdir(parents=True)
        with zipfile.ZipFile(packet/'03-author-source.zip') as archive:
            assert all(not Path(i.filename).is_absolute() and '..' not in Path(i.filename).parts for i in archive.infolist())
            archive.extractall(author)
        rust = Path(subprocess.check_output(['rustc', '--print', 'sysroot'], text=True).strip())
        prompt = ('Your independent reading and measurement are now separately frozen. Read those own '
                  'artifacts and 03-compare.md. Only now compare with the read-only author source at '
                  '/author. This is code-aware comparison, not another blind reading. Build with cargo '
                  'build --release --bins --manifest-path /author/Cargo.toml; writable CARGO_TARGET_DIR '
                  'is preconfigured. Compare every allowed White candidate, Black reply and successor '
                  'paired memory from every legal start, rather than aggregate lengths. Preserve all '
                  'original code, readings, measurement results and findings unchanged. Add comparison '
                  'harnesses, comparison.md, comparison-states.jsonl and comparison-summary.json with '
                  'the exact evidence required by 03-compare.md. For an impractically large full state '
                  'file, retain all mismatches and a reproducible full-output command, saying so. Record '
                  'source/harness hashes before execution, raw logs, commands and a dated access addendum. '
                  'If coordinator-provenance/ exists, read it and separately reconcile missing-evidence '
                  'claims without changing your frozen assessment. Distinguish first-stage uncertainty '
                  'actually encountered from alternatives listed for completeness, as the original '
                  'request requires. Do not repair either selector or method. No playing clarification '
                  'or web project retrieval is available.')

cli = Path('/home/danie/codex-verification/claude-cli/2.1.310/claude')
assert hashlib.sha256(cli.read_bytes()).hexdigest() == 'b73676430af12f97316a798b8371f81d640f90a58bdcb8f3ce56a835bb47df56'
mechanics = Path(chess.__file__).parent
args = ['bwrap', '--unshare-user', '--unshare-pid', '--die-with-parent', '--new-session',
        '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib', '/lib',
        '--symlink', 'usr/lib64', '/lib64', '--dir', '/etc', '--ro-bind', '/etc/ssl', '/etc/ssl',
        '--ro-bind', '/etc/resolv.conf', '/etc/resolv.conf', '--ro-bind', '/etc/hosts', '/etc/hosts',
        '--ro-bind', '/etc/nsswitch.conf', '/etc/nsswitch.conf', '--ro-bind', '/etc/passwd', '/etc/passwd',
        '--ro-bind', '/etc/group', '/etc/group', '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
        '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--dir', '/home/danie',
        '--bind', str(work), '/work', '--bind', str(config), '/config',
        '--ro-bind', str(mechanics), '/mechanics/chess', '--ro-bind', str(cli), '/claude', '--chdir', '/work']
for path in protected:
    args += ['--ro-bind', str(path), '/work/'+path.relative_to(work).as_posix()]
if author:
    args += ['--ro-bind', str(author), '/author', '--ro-bind', str(rust), '/opt/rust']
args += ['--clearenv', '--setenv', 'HOME', '/home/danie', '--setenv', 'USER', 'danie',
         '--setenv', 'LANG', 'C.UTF-8', '--setenv', 'TERM', 'dumb',
         '--setenv', 'PATH', '/opt/rust/bin:/usr/local/bin:/usr/bin:/bin' if author else '/usr/local/bin:/usr/bin:/bin',
         '--setenv', 'CLAUDE_CONFIG_DIR', '/config', '--setenv', 'CLAUDE_CODE_DISABLE_AUTO_MEMORY', '1',
         '--setenv', 'PYTHONPATH', '/mechanics']
if author:
    args += ['--setenv', 'CARGO_TARGET_DIR', '/work/author-build', '--setenv', 'CARGO_HOME', '/work/.cargo',
             '--setenv', 'RUSTC', '/opt/rust/bin/rustc',
             '--setenv', 'CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER', 'gcc']
auth = subprocess.run(args+['/claude', 'auth', 'status'], text=True, capture_output=True)
assert auth.returncode == 0, 'Isolated Pro authentication is unavailable'
status = json.loads(auth.stdout)
assert status.get('authMethod') == 'claude.ai' and status.get('subscriptionType') == 'pro', status.get('authMethod')
args += ['/claude', '--restricted', '--disable-slash-commands', '--no-chrome', '--no-session-persistence',
         '--setting-sources', '', '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
         '--tools', '' if stage == 'probe' else 'Read,Write,Edit,Bash',
         '--allowedTools', 'Read,Write,Edit,Bash', '--disallowedTools',
         'WebFetch,WebSearch,Agent,mcp__*,Bash(curl *),Bash(wget *),Bash(git *)',
         '--permission-mode', 'acceptEdits', '--model', 'claude-opus-5-5', '--effort', 'high',
         '--max-budget-usd', '20', '--print', '--output-format', 'stream-json', '--verbose']
meta = {'method': method, 'stage': stage, 'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'authentication': {'method': 'claude.ai', 'subscription': 'pro', 'api_key_available_to_child': False,
                           'credential_config_only': True, 'credential_values_not_recorded': True},
        'cli_version': '2.1.310', 'cli_sha256': hashlib.sha256(cli.read_bytes()).hexdigest(),
        'command': args, 'launcher_prompt': prompt,
        'initial_inputs_sha256_raw': {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected},
        'context': 'Fresh isolated context; no prior user memory/history/settings mounted. Bare omitted because it ignores subscription OAuth.',
        'network': 'Shared for subscription API; web tools/git/curl/wget prohibited and no project retrieval permitted.',
        'author_code_available': author is not None,
        'python_chess_version': chess.__version__}
if author:
    meta['author_source_commit'] = '8778492'
    meta['author_files_sha256_raw'] = {p.relative_to(author).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in author.rglob('*') if p.is_file()}
(coord/(stage+'-access.json')).write_text(json.dumps(meta, indent=2)+'\n')
print('Launching Claude Pro '+stage+': '+method, flush=True)
t = time.monotonic()
with (coord/(stage+'-stream.jsonl')).open('w') as out, (coord/(stage+'-stderr.log')).open('w') as err:
    result = subprocess.run(args, input=prompt, text=True, stdout=out, stderr=err)
meta.update(exit_code=result.returncode, seconds=round(time.monotonic()-t, 3),
            finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
for name, expected in meta['initial_inputs_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected, name
if author:
    for name, expected in meta['author_files_sha256_raw'].items():
        assert hashlib.sha256((author/name).read_bytes()).hexdigest() == expected, name
for path in (coord/(stage+'-stream.jsonl'), coord/(stage+'-stderr.log')):
    data = path.read_bytes()
    for secret in (oauth.get('accessToken'), oauth.get('refreshToken')):
        assert not secret or secret.encode() not in data, 'Credential value must not enter evidence'
(coord/(stage+'-access.json')).write_text(json.dumps(meta, indent=2)+'\n')
print('Claude Pro '+stage+' ended:', result.returncode, flush=True)
raise SystemExit(result.returncode)
