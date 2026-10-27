"""Run a later isolated Claude stage using only authorized frozen inputs."""
import datetime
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
assert stage in ('measure-prepare', 'measure', 'compare')
base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')
windows = Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
coord = base/'coordinator'/method
work = base/'later'/method/stage
config = base/'config'/method/stage
assert not work.exists(), 'Fresh contexts and workspaces; never overwrite a prior run'
work.mkdir(parents=True)
config.mkdir(parents=True)
frozen = coord/'stage-one-frozen'/'work'
protected = []
for path in frozen.rglob('*'):
    if path.is_file():
        target = work/path.relative_to(frozen)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        protected.append(target)
shutil.copyfile(windows/'coordinator'/method/'02-measure.md', work/'02-measure.md')
protected.append(work/'02-measure.md')
if stage != 'measure-prepare':
    prepared = coord/'measure-prepare-frozen'/'work'
    assert prepared.exists()
    for path in prepared.rglob('*'):
        if path.is_file():
            relative = path.relative_to(prepared)
            target = work/relative
            if target.exists():
                assert target.read_bytes() == path.read_bytes(), str(relative)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
                protected.append(target)
author = None
rust = None
if stage == 'compare':
    measured = coord/'measure-frozen'
    assert measured.exists(), 'Freeze measurement before any author-code access'
    measured_manifest = json.loads((measured/'manifest.json').read_text())
    for name, row in measured_manifest['files'].items():
        import gzip
        data = (measured/'work'/row['stored_path']).read_bytes()
        if row['storage'] == 'gzip':
            data = gzip.decompress(data)
        assert hashlib.sha256(data).hexdigest() == row['sha256_raw'], name
        target = work/name
        if target.exists():
            assert target.read_bytes() == data, name
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            protected.append(target)
    packet = windows/'coordinator'/'compare-8778492'/method
    author = base/'author'/method
    assert not author.exists()
    author.mkdir(parents=True)
    with zipfile.ZipFile(packet/'03-author-source.zip') as archive:
        for info in archive.infolist():
            relative = Path(info.filename)
            assert not relative.is_absolute() and '..' not in relative.parts
        archive.extractall(author)
    for name in ('03-compare.md', 'manifest.json'):
        target = work/('comparison-packet-'+name if name == 'manifest.json' else name)
        shutil.copyfile(packet/name, target)
        protected.append(target)
    rust = Path(subprocess.check_output(['rustc', '--print', 'sysroot'], text=True).strip())
if stage == 'measure-prepare':
    prompt = ('Read your frozen stage-one files and 02-measure.md. Prepare a generic measurement '
              'harness for the full stage-two review. Keep the independent selector and reading unchanged. '
              'Run only small harness controls at this step, including failing choices, cycles and both-turn '
              'repetition across distinct method states, distinguishing twofold from claimable threefold. '
              'Save measurement-plan.md with exact exhaustive commands, harness hashes, anticipated resources, '
              'and a dated access addendum. Do not start exhaustive enumeration yet: the coordinator must '
              'retain the exact harness in Git first. No author code, results or clarification is available. '
              'Python and python-chess are available for generic mechanics. Use only the written method '
              'and your own frozen implementation. Preserve rather than repair any selector issue. '
              'All original stage-one files are mounted read-only. No web project retrieval.')
elif stage == 'measure':
    prompt = ('Read your frozen first reading, selector, measurement-plan.md and 02-measure.md. '
              'The coordinator has now retained the selector and prepared harness in Git. Run the '
              'full-domain measurement exactly as prepared, preserving raw commands/logs, hashes and results, '
              'and complete measurement.md plus a dated stage-two access addendum. The selector, original '
              'reading and prepared harness are read-only. If a harness correction is necessary, create '
              'a separately named revised harness and retain the original result; never silently replace '
              'it. Do not change the selector or consult author code/results. Keep distinct chess-success, '
              'continuation, unique-move and instruction-gap findings. Complete all draw checks requested '
              'in 02-measure.md, or state incompleteness. Save a machine-readable summary. No clarification '
              'is available. No web project retrieval.')
else:
    prompt = ('Read your frozen stage-one and measurement artifacts, then 03-compare.md. '
              'Both independent stages are now frozen. The author source is read-only at /author, '
              'from the comparison packet whose manifest is also supplied. This is now a code-aware '
              'comparison, not an independent reading. Build the author CLI with cargo build --release '
              '--bins --manifest-path /author/Cargo.toml; CARGO_TARGET_DIR already points to writable '
              '/work/author-build. Compare the frozen independent selector against the author code '
              'over every reachable paired state from every legal start, including all White '
              'candidates, Black replies and successor memory. Preserve all original reports, '
              'findings, source and measurement even when there is an error. Add separate comparison '
              'harnesses, comparison.md, comparison-states.jsonl and comparison-summary.json as '
              '03-compare.md requires. If the full state file is impractically large, retain every '
              'mismatch and the exact reproducible command for the full file, saying so explicitly. '
              'Record harness hashes before execution, all commands/logs and a dated access addendum. '
              'Never infer full equivalence from aggregate lengths alone. No author clarification '
              'is available. Do not repair either selector or any playing instruction. No web '
              'project retrieval. The exact Rust toolchain is available at /opt/rust/bin.')
cli = Path('/home/danie/codex-verification/claude-cli/2.1.310/claude')
mechanics = Path(chess.__file__).parent
assert hashlib.sha256(cli.read_bytes()).hexdigest() == 'b73676430af12f97316a798b8371f81d640f90a58bdcb8f3ce56a835bb47df56'
args = ['bwrap', '--unshare-user', '--unshare-pid', '--die-with-parent', '--new-session',
        '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin',
        '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
        '--dir', '/etc', '--ro-bind', '/etc/ssl', '/etc/ssl',
        '--ro-bind', '/etc/resolv.conf', '/etc/resolv.conf',
        '--ro-bind', '/etc/hosts', '/etc/hosts',
        '--ro-bind', '/etc/nsswitch.conf', '/etc/nsswitch.conf',
        '--ro-bind', '/etc/passwd', '/etc/passwd',
        '--ro-bind', '/etc/group', '/etc/group',
        '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
        '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--dir', '/home/danie',
        '--bind', str(work), '/work', '--bind', str(config), '/config',
        '--ro-bind', str(mechanics), '/mechanics/chess',
        '--ro-bind', str(cli), '/claude', '--chdir', '/work']
if author is not None:
    args += ['--ro-bind', str(author), '/author', '--ro-bind', str(rust), '/opt/rust',
             '--setenv', 'CARGO_TARGET_DIR', '/work/author-build',
             '--setenv', 'CARGO_HOME', '/work/.cargo',
             '--setenv', 'RUSTC', '/opt/rust/bin/rustc']
for path in protected:
    args += ['--ro-bind', str(path), '/work/'+path.relative_to(work).as_posix()]
args += ['--setenv', 'CLAUDE_CONFIG_DIR', '/config',
         '--setenv', 'PATH', '/opt/rust/bin:/usr/local/bin:/usr/bin:/bin' if author is not None else '/usr/local/bin:/usr/bin:/bin',
         '--setenv', 'PYTHONPATH', '/mechanics',
         '/claude', '--bare', '--restricted', '--disable-slash-commands', '--no-chrome',
         '--no-session-persistence', '--setting-sources', '',
         '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
         '--tools', 'Read,Write,Edit,Bash', '--allowedTools', 'Read,Write,Edit,Bash',
         '--disallowedTools', 'WebFetch,WebSearch,Agent,mcp__*,Bash(curl *),Bash(wget *),Bash(git *)',
         '--permission-mode', 'acceptEdits', '--model', 'claude-opus-5-5', '--effort', 'high',
         '--max-budget-usd', '20', '--print', '--output-format', 'stream-json', '--verbose']
assert os.environ.get('ANTHROPIC_API_KEY')
meta = {'method': method, 'stage': stage,
        'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'cli_version': '2.1.310', 'cli_sha256': hashlib.sha256(cli.read_bytes()).hexdigest(),
        'command': args, 'launcher_prompt': prompt,
        'initial_inputs_sha256_raw': {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                      for p in protected},
        'generic_mechanics_library': {'name': 'python-chess', 'version': chess.__version__,
            'mount': '/mechanics/chess', 'read_only': True},
        'context': 'Fresh later-stage context; only own frozen artifacts and staged prompt. Author mount present only in compare stage.',
        'network_scope': 'API networking shared; web/git/curl/wget tools prohibited, no project retrieval.',
        'credentials': 'Existing ANTHROPIC_API_KEY forwarded; value never recorded.'}
if author is not None:
    meta['author_source_commit'] = '8778492'
    meta['author_files_sha256_raw'] = {p.relative_to(author).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                      for p in author.rglob('*') if p.is_file()}
    meta['rust_toolchain_path'] = str(rust)
(coord/(stage+'-access.json')).write_text(json.dumps(meta, indent=2)+'\n')
print('Launching isolated Claude '+stage+': '+method, flush=True)
started = time.monotonic()
with (coord/(stage+'-stream.jsonl')).open('w') as output, (coord/(stage+'-stderr.log')).open('w') as error:
    result = subprocess.run(args, input=prompt, text=True, stdout=output, stderr=error)
meta.update(exit_code=result.returncode, seconds=round(time.monotonic()-started, 3),
            finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(coord/(stage+'-access.json')).write_text(json.dumps(meta, indent=2)+'\n')
print('Claude '+stage+' ended: '+str(result.returncode), flush=True)
raise SystemExit(result.returncode)
