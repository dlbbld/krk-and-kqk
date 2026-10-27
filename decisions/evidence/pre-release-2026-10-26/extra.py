import datetime
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path('/home/danie/codex-verification/pre-release-36b4601')
OUT = ROOT / 'target/pre-release-results'
GRAPHS = ROOT / 'target/pre-release-graphs'
GRAPHS.mkdir(parents=True, exist_ok=True)
results = {'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(), 'commands': []}

def run(name, args, cwd=ROOT, stdout_path=None):
    item = {'name': name, 'args': args, 'cwd': str(cwd), 'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    results['commands'].append(item)
    (OUT / 'extra-status.json').write_text(json.dumps(results, indent=2) + '\n')
    print('START ' + name, flush=True)
    start = time.monotonic()
    with (OUT / (name + '.log')).open('w') as log:
        log.write(json.dumps(item) + '\n'); log.flush()
        if stdout_path:
            with stdout_path.open('w') as stream:
                process = subprocess.run(args, cwd=cwd, stdout=stream, stderr=log)
            item['stdout_path'] = str(stdout_path.relative_to(ROOT))
            item['stdout_sha256'] = hashlib.file_digest(stdout_path.open('rb'), 'sha256').hexdigest()
        else:
            process = subprocess.run(args, cwd=cwd, stdout=log, stderr=subprocess.STDOUT)
    item.update(exit_code=process.returncode, seconds=round(time.monotonic() - start, 3))
    (OUT / 'extra-status.json').write_text(json.dumps(results, indent=2) + '\n')
    print('END ' + name + ' exit=' + str(process.returncode) + ' seconds=' + str(item['seconds']), flush=True)
    return process.returncode == 0

for name, script in [
    ('kqk-half-corner-alignment', 'tools/checks/kqk_half_external_corner_finish_check.py'),
    ('kqk-quarter-l1-history', 'tools/checks/kqk_quarter_l1_check.py'),
    ('queen-terminal-choices', 'tools/checks/kqk_terminal_choices_check.py'),
]:
    run(name, [sys.executable, '-u', script, '--output', str(OUT / (name + '.json'))])

variants = [
    ('krk-half', 'krk_daniel', '--half', 'src/krk/half.rs'),
    ('krk-half-optimized', 'krk_daniel', '--half-optimized', 'src/krk/half.rs'),
    ('krk-quarter', 'krk_daniel', '--quarter', 'src/krk/quarter.rs'),
    ('kqk-knight-approach', 'kqk_daniel', '--knight-approach', 'src/kqk/knight_approach.rs'),
    ('kqk-half', 'kqk_daniel', '--half', 'src/kqk/half.rs'),
    ('kqk-quarter', 'kqk_daniel', '--quarter', 'src/kqk/quarter.rs'),
]
for name, binary, flag, _ in variants:
    graph = GRAPHS / (name + '.tsv')
    if not run('export-' + name, [str(ROOT / 'target/release' / binary), flag, 'graph'], stdout_path=graph):
        continue
    if name != 'krk-half-optimized':
        run('exit-state-' + name, [sys.executable, 'tools/checks/exit_state_check.py', name, str(graph), '--json', str(OUT / ('exit-state-' + name + '.json'))])
        run('skipped-condition-' + name, [sys.executable, 'review-process/review/skipped_condition_check.py', name, str(graph)])

baseline = ROOT / 'target/pre-release-baseline-039ff2b'
assert run('baseline-checkout', ['git', 'worktree', 'add', '--detach', str(baseline), '039ff2b'])
assert run('baseline-build', ['cargo', 'build', '--release', '--bins'], cwd=baseline)
mapping = json.loads((ROOT / 'decisions/evidence/cage-naming/label-map.json').read_text())
comparisons = {}
for name, binary, flag, source in variants:
    before, after = GRAPHS / ('baseline-' + name + '.tsv'), GRAPHS / (name + '.tsv')
    if not run('baseline-export-' + name, [str(baseline / 'target/release' / binary), flag, 'graph'], stdout_path=before):
        continue
    row = {'nodes': 0, 'edges': 0, 'changed_titles': {}, 'differences': 0, 'examples': []}
    with before.open() as first, after.open() as second:
        for line_number, (a, b) in enumerate(itertools.zip_longest(first, second), 1):
            if a is None or b is None:
                row['differences'] += 1
                continue
            old, new = a.rstrip('\n').split('\t'), b.rstrip('\n').split('\t')
            if old[0] == 'source':
                assert old == ['source', 'dbdbac687a2d3632']
                assert new == ['source', '228c59ff10688b16']
                continue
            if old[0] == 'node':
                row['nodes'] += 1
            if old[0] == 'edge':
                row['edges'] += 1
                old_label = old[6]
                old[6] = mapping[source].get(old_label, old_label)
                if old_label != old[6]:
                    key = old_label + ' -> ' + old[6]
                    row['changed_titles'][key] = row['changed_titles'].get(key, 0) + 1
            if old != new:
                row['differences'] += 1
                if len(row['examples']) < 3:
                    row['examples'].append({'line': line_number, 'before': old, 'after': new})
    row['passed'] = row['differences'] == 0
    comparisons[name] = row
    print('BASELINE COMPARISON ' + name + ' passed=' + str(row['passed']), flush=True)
(OUT / 'baseline-graph-comparisons.json').write_text(json.dumps(comparisons, indent=2) + '\n')
results['passed'] = all(row['exit_code'] == 0 for row in results['commands']) and len(comparisons) == 6 and all(row['passed'] for row in comparisons.values())
(OUT / 'extra-status.json').write_text(json.dumps(results, indent=2) + '\n')
print('EXTRA FINISHED passed=' + str(results['passed']), flush=True)
