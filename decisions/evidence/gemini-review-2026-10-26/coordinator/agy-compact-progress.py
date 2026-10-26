"""Display only public activity, never reasoning or command arguments."""
import json
from pathlib import Path
import sys
method,label=sys.argv[1:]
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
coord=base/'coordinator'/method
meta=json.loads((coord/(label+'-access.json')).read_text())
initial=[json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation=next(row['conversation_id'] for row in initial if 'conversation_id' in row)
transcript=base/'profile'/method/'reading/.gemini/antigravity-cli/brain'/conversation/'.system_generated/logs/transcript_full.jsonl'
rows=[json.loads(line) for line in transcript.read_text().splitlines()]
tools=[]
for row in rows:
    for call in row.get('tool_calls',[]):
        tools.append((row.get('created_at'),call.get('name'),call.get('args',{}).get('toolSummary','')))
print(method,label,'exit',meta.get('exit_code','running'))
for item in tools[-3:]:print(item)
work=base/'work'/method/'reading'
for name in ('measurement/harness.py','measurement/controls.py','measurement-ready.json','measurement.md','incomplete-run.md'):
    p=work/name
    if p.exists():print(name,p.stat().st_size)
