"""Retain coordinator-run results without claiming a completed AI review."""
import hashlib
import json
from pathlib import Path
import shutil

base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')
coord = base/'coordinator'/'krk-half'
work = base/'later'/'krk-half'/'coordinator-measure'
meta = json.loads((coord/'coordinator-measure-access.json').read_text())
assert 'exit_code' in meta
frozen = coord/'coordinator-measure-frozen'
assert not frozen.exists()
(frozen/'work'/'full-v4').mkdir(parents=True)
(frozen/'trace').mkdir()
hashes = {}
for path in sorted((work/'full-v4').rglob('*')):
    if not path.is_file():
        continue
    relative = path.relative_to(work)
    target = frozen/'work'/relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, target)
    hashes[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
summary = json.loads((work/'full-v4'/'summary.json').read_text())
longest = summary.get('longest_line_success_cohort', {}).get('pgn')
if longest:
    target = frozen/'work'/'full-v4'/'longest.pgn'
    target.write_text(longest+'\n')
    hashes['full-v4/longest.pgn'] = hashlib.sha256(target.read_bytes()).hexdigest()
trace = {}
for name in ('coordinator-measure-access.json', 'coordinator-measure-stdout.log', 'coordinator-measure-stderr.log'):
    data = (coord/name).read_bytes()
    (frozen/'trace'/name).write_bytes(data)
    trace[name] = hashlib.sha256(data).hexdigest()
manifest = {'stage': 'Coordinator execution of Claude frozen v4; no AI interpretation or author-code access',
            'committed_harness': 'e2c788f',
            'source_snapshot': 'krk-half/measure-prepare/work',
            'file_sha256_raw': hashes, 'trace_sha256_raw': trace,
            'derived_artifacts': {'full-v4/longest.pgn': 'Extracted verbatim PGN value from original summary.json'},
            'graph_retention': 'In-memory graph was not saved by the original harness; reproduce with recorded command',
            'cli_billing_block_remains': True}
(frozen/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('Frozen local measurement files:', len(hashes), 'exit:', meta['exit_code'])
