from pathlib import Path
import json,sys,datetime
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow/executions')/sys.argv[1]
print('UTC',datetime.datetime.now(datetime.timezone.utc).isoformat())
p=r/'status.json'
if p.exists():
 s=json.loads(p.read_text());print({k:v for k,v in s.items() if k not in ('command','source_sha256_raw')})
for name in ['stdout.log','stderr.log']:
 p=r/name
 if p.exists(): print(name, p.read_text()[-2200:])
