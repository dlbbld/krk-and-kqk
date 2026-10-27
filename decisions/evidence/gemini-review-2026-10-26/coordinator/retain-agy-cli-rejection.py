from pathlib import Path
import hashlib
import json

base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
source=base/'coordinator/kqk-half/measurement-execution-v2'
target=repo/'decisions/evidence/gemini-review-2026-10-26/kqk-half/coordinator-execution-cli-rejected'
assert not target.exists();target.mkdir()
rows={}
for path in sorted(source.iterdir()):
    assert path.is_file()
    data=path.read_bytes();(target/path.name).write_bytes(data)
    rows[path.name]={'bytes':len(data),'sha256_raw':hashlib.sha256(data).hexdigest()}
(target/'manifest.json').write_text(json.dumps({'files':rows,
    'source_commit':'1113a92c9f10e01b97341f210afe9e868e9e8795','author_code_exposed':False,
    'full_traversal_started':False,'result':'8 controls passed; count-starts completed; full CLI rejected unsupported --save-per-start before traversal. No full-domain method result.'},indent=2)+'\n')
print('Original rejected CLI attempt retained',len(rows),'files')
