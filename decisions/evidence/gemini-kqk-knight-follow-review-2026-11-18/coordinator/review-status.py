from pathlib import Path
import json
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
print((r/'coordinator/status.json').read_text())
print('Latest files:',[(p.name,p.stat().st_size) for p in sorted((p for p in (r/'work').iterdir() if p.is_file()),key=lambda p:p.stat().st_mtime,reverse=True)[:8]])
events=[]
for line in (r/'private/stream.jsonl').read_text().splitlines():
 try: e=json.loads(line)
 except ValueError: continue
 if e.get('event')=='init': print('Model:',e['init']['model'],'conversation:',e['conversation_id'])
 if e.get('event')=='step_update':
  s=e['step_update'];events.append({k:v for k,v in s.items() if k in ('step_index','state','step_type','tool_name')})
 if e.get('event')=='error':print('Provider error:',e)
print('Recent access events:',events[-4:])
