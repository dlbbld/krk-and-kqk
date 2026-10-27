"""Retain the separate coordinator sample checks without changing reviewer snapshots."""
import hashlib
import json
from pathlib import Path
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
for method in ('kqk-half','kqk-quarter'):
    source=base/'coordinator'/method/'coordinator-games-replay.json'
    data=source.read_bytes()
    target=repo/'decisions/evidence/gemini-review-2026-10-26'/method/'coordinator-validation'
    assert not target.exists();target.mkdir()
    (target/source.name).write_bytes(data)
    (target/'manifest.json').write_text(json.dumps({'result_sha256_raw':hashlib.sha256(data).hexdigest(),
         'result_bytes':len(data),'checker_sha256_raw':json.loads(data)['checker_sha256_raw'],
         'claim':'Sample chess-mechanics replay only, not method completeness or exhaustive measurement',
         'prior_helper_failures':'v1/v2 source retained; original failed command output was returned by the tool but not saved as standalone stdout/stderr; do not claim a reconstructed original log'},indent=2)+'\n')
print('Retained both separate coordinator game checks')
