from pathlib import Path
import json,datetime
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-half')
p=r/'private/stream.jsonl'
print('UTC now',datetime.datetime.now(datetime.timezone.utc).isoformat(),'stream modified',datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat())
events=[]
for line in p.read_text().splitlines():
 try:row=json.loads(line)
 except ValueError:continue
 st=row.get('step_update',{})
 if st.get('step_type')=='tool' and st.get('state')=='DONE':
  events.append({k:v for k,v in st.items() if k in ('step_index','tool_name','tool_info','duration_seconds')})
print(json.dumps(events[-6:],indent=2))
