from pathlib import Path
import json,datetime
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
p=r/'private/stream.jsonl'
print('UTC now',datetime.datetime.now(datetime.timezone.utc).isoformat(),'stream modified',datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat())
events=[]
for line in p.read_text().splitlines():
 try:row=json.loads(line)
 except ValueError:continue
 st=row.get('step_update',{})
 if st.get('step_type')=='tool' and st.get('state')=='DONE':
  safe={k:v for k,v in st.items() if k in ('step_index','tool_name','duration_seconds')}
  if isinstance(st.get('tool_info'),dict):
   safe['tool_info']={k:v for k,v in st['tool_info'].items() if k in ('name','parameters')}
  events.append(safe)
print(json.dumps(events[-6:],indent=2))
