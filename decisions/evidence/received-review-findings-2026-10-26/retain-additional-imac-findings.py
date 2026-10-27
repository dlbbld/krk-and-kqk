"""Retain the newly received coordinator findings, without running a review."""
import hashlib
import json
from pathlib import Path
import subprocess
repo=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo')
target=repo/'decisions/evidence/received-review-findings-2026-10-26'
data=subprocess.check_output(['git','show','812f8fb:review-process/review/round-three-instruction-findings.md'],cwd=repo)
dest=target/'imac-instruction-findings.md';assert not dest.exists();dest.write_bytes(data)
(target/'imac-findings-manifest.json').write_text(json.dumps({'source_commit':'812f8fb',
    'sha256_raw_lf':hashlib.sha256(data).hexdigest(),'scope':'Received coordinator findings list only; raw reviewer archives not inspected here'},indent=2)+'\n')
(target/'retain-additional-imac-findings.py').write_bytes(Path(__file__).read_bytes())
print('Retained the additional iMac findings list from 812f8fb')
