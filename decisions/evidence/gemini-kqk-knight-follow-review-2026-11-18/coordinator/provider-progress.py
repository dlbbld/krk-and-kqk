from pathlib import Path
import datetime,sqlite3,json
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow/profile')
for p in (p for p in r.rglob('*.db*') if p.name != 'conversation_summaries.db'):
 print(p.name,p.stat().st_size,datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat())
for p in r.rglob('cli-*.log'):
 if p.stat().st_mtime < datetime.datetime.now().timestamp()-600:continue
 text=p.read_text(errors='replace')
 # Print only counts, never log lines or request/response content.
 print(p.name,'bytes',p.stat().st_size,'mentions',json.dumps({term:text.lower().count(term) for term in ['429','quota','stream','retry','error','token','timeout']}))

root=r.parent
sample={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':json.loads((root/'coordinator/status.json').read_text()),'provider_database_activity':[{'name':p.name,'bytes':p.stat().st_size,'modified_utc':datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat()} for p in (p for p in r.rglob('*.db*') if p.name != 'conversation_summaries.db')],'work_files':[{'name':p.name,'bytes':p.stat().st_size,'modified_utc':datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat()} for p in (root/'work').iterdir() if p.is_file()]}
with (root/'coordinator/supervision.jsonl').open('a') as f:f.write(json.dumps(sample)+'\n')
