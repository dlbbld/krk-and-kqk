from pathlib import Path
import json
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
for line in (r/'private/stream.jsonl').read_text().splitlines():
 try:row=json.loads(line)
 except ValueError:continue
 if row.get('event')=='error':print(json.dumps(row))
 st=row.get('step_update',{})
 if st.get('step_type')=='error_message':print(json.dumps(st))
print((r/'private/stderr.log').read_text()[-2000:])
