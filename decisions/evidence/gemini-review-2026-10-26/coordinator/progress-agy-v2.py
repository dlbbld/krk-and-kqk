"""Show concise public Argon progress, excluding reasoning and tool payloads."""
import json
from pathlib import Path
import sys
method,label=sys.argv[1:]
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
coord=base/'coordinator'/method
meta=json.loads((coord/(label+'-access.json')).read_text())
initial=[json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation=next(row['conversation_id'] for row in initial if 'conversation_id' in row)
rows=[json.loads(line) for line in (coord/(label+'-stream.jsonl')).read_text().splitlines()]
print(method,label,'events',len(rows),'exit',meta.get('exit_code','running'))
logs=base/'profile'/method/'reading/.gemini/antigravity-cli/brain'/conversation/'.system_generated/logs/transcript_full.jsonl'
if logs.exists():
    transcript=[json.loads(line) for line in logs.read_text().splitlines()]
    summaries=[]
    for row in transcript:
        for call in row.get('tool_calls',[]):
            args=call.get('args',{})
            summaries.append((row.get('created_at'),call.get('name'),args.get('toolSummary','')))
    for summary in summaries[-3:]:print(summary)
work=base/'work'/method/'reading'
print('Files',[(path.relative_to(work).as_posix(),path.stat().st_size) for path in work.rglob('*') if path.is_file() and 'chess' not in path.relative_to(work).parts and '__pycache__' not in path.relative_to(work).parts])
for row in rows[-2:]:
    if row.get('event')=='result':print('Result',json.dumps(row.get('result',{}))[:1500])
