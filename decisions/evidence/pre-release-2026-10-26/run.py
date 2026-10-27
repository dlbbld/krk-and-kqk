import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path('/home/danie/codex-verification/pre-release-36b4601')
OUT = ROOT / 'target/pre-release-results'
OUT.mkdir(parents=True, exist_ok=True)
commands = [
    ('cargo-check', ['cargo', 'check', '--all-targets']),
    ('release-build', ['cargo', 'build', '--release', '--bins']),
    ('rust-tests', ['cargo', 'test', '--all-targets']),
    ('python-tests', [sys.executable, '-X', 'utf8', '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py']),
    ('rust-format', ['cargo', 'fmt', '--all', '--', '--check']),
    ('rust-clippy', ['cargo', 'clippy', '--all-targets', '--', '-D', 'warnings']),
    ('document-gates', [sys.executable, 'tools/doc_gates.py']),
    ('evidence-harness', [sys.executable, '-u', 'tests/evidence_harness.py']),
]
variants = [
    ('krk-half', 'krk_daniel', '--half'),
    ('krk-half-optimized', 'krk_daniel', '--half-optimized'),
    ('krk-quarter', 'krk_daniel', '--quarter'),
    ('kqk-knight', 'kqk_daniel', '--knight-approach'),
    ('kqk-half', 'kqk_daniel', '--half'),
    ('kqk-quarter', 'kqk_daniel', '--quarter'),
]
for name, binary, flag in variants:
    commands.append(('audit-' + name, [str(ROOT / 'target/release' / binary), flag, 'audit']))
for name, script in [
    ('continuations', 'tools/checks/explicit_continuations_check.py'),
    ('move-choice-counts', 'tools/checks/move_choice_counts.py'),
    ('final-cage-tables', 'tools/checks/kqk_final_cage_table_check.py'),
    ('knight-rule-alignment', 'tools/checks/kqk_current_rule_check.py'),
    ('krk-quarter-pairing', 'tools/checks/krk_quarter_continuation_check.py'),
    ('kqk-quarter-pairing', 'tools/checks/kqk_quarter_document_model.py'),
    ('cage-naming', 'tools/checks/cage_naming_check.py'),
]:
    commands.append((name, [sys.executable, '-u', script, '--output', str(OUT / (name + '.json'))]))

def timestamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

manifest = {'started_utc': timestamp(), 'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(), 'platform': 'Ubuntu/WSL isolated checkout', 'commands': []}
tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
manifest['tracked_sha256_lf'] = {}
for name in filter(None, tracked):
    data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
    retained = subprocess.check_output(['git', 'show', 'HEAD:' + name], cwd=ROOT).replace(b'\r\n', b'\n')
    assert data == retained, name
    manifest['tracked_sha256_lf'][name] = hashlib.sha256(data).hexdigest()
for name, args in commands:
    item = {'name': name, 'args': args, 'started_utc': timestamp()}
    manifest['commands'].append(item)
    (OUT / 'status.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('START ' + name, flush=True)
    start = time.monotonic()
    with (OUT / (name + '.log')).open('w') as log:
        log.write(json.dumps(item) + '\n'); log.flush()
        result = subprocess.run(args, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    item.update(exit_code=result.returncode, seconds=round(time.monotonic() - start, 3), finished_utc=timestamp())
    (OUT / 'status.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('END ' + name + ' exit=' + str(result.returncode) + ' seconds=' + str(item['seconds']), flush=True)
manifest['finished_utc'] = timestamp()
manifest['passed'] = all(item.get('exit_code') == 0 for item in manifest['commands'])
(OUT / 'status.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('ALL FINISHED passed=' + str(manifest['passed']), flush=True)
