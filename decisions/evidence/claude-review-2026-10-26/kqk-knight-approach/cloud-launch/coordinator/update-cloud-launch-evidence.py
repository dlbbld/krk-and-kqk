"""Append acknowledged follow-up and refresh focused, non-sidebar browser proof."""
import hashlib
import json
from pathlib import Path
base=Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8/cloud-knight-trial')
windows=Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
target=repo/'decisions/evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-launch'
oauth=json.loads((base/'private-config/.credentials.json').read_text())['claudeAiOauth']
def copy(source,dest):
    data=source.read_bytes()
    for key in ('accessToken','refreshToken'):
        assert not oauth.get(key) or oauth[key].encode() not in data
    dest.write_bytes(data)
copy(base/'coordinator/continue-now.json',target/'trace/continue-now.json')
copy(windows/'coordinator/cloud-knight-followup.py',target/'coordinator/cloud-knight-followup.py')
copy(windows/'coordinator/update-cloud-launch-evidence.py',target/'coordinator/update-cloud-launch-evidence.py')
for source in (windows/'cloud-trial-proof').iterdir():copy(source,target/'browser'/source.name)
state=(target/'browser/cloud-session-state.txt').read_text()
assert 'Stockfish tablebase' not in state and 'Publishing work to XIRIF' not in state, 'Do not publish unrelated sidebar history'
manifest=json.loads((target/'manifest.json').read_text())
manifest.update(status='Cloud review executing despite usage banner: two files read, commands run, independent derivation and environment audit started',
                followup_delivery='Both follow-ups acknowledged; direct task visible in browser followed by new tool execution',
                reset_local='Banner says 2026-10-26 11:10 Europe/Zurich; it has not prevented cloud task execution',
                not_retained='Private authentication config excluded. Completed first-reading artifacts still pending.')
manifest['sha256_raw']={p.relative_to(target).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in target.rglob('*') if p.is_file() and p.name!='manifest.json'}
(target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Updated cloud execution evidence, unrelated sidebar excluded.')
