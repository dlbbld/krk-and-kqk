"""Compare retained per-start rows from the original and bounded-cache runs."""
import hashlib
import json
from pathlib import Path
import sys
method,old_name,new_name,output=sys.argv[1:]
work=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8/work')/method/'reading/measurement'
old=(work/old_name).read_bytes()
with (work/new_name).open('rb') as stream:new=stream.read(len(old))
assert new==old,'Per-start results differ or new run has not reached the old prefix'
record={'scope':'Byte-identical completed-start prefix; not completion of the new full run',
    'method':method,'old_file':old_name,'new_file':new_name,'rows':len(old.splitlines()),
    'prefix_bytes':len(old),'prefix_sha256_raw':hashlib.sha256(old).hexdigest(),
    'byte_identical':True,'checker_sha256_raw':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
Path(output).write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
