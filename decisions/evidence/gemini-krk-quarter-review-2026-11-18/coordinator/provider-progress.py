from pathlib import Path
import datetime,sqlite3,json
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-quarter/profile')
for p in r.rglob('*.db-wal'):
 print(p.name,p.stat().st_size,datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat())
for p in r.rglob('cli-*.log'):
 if p.stat().st_mtime < datetime.datetime.now().timestamp()-600:continue
 text=p.read_text(errors='replace')
 # Print only counts, never log lines or request/response content.
 print(p.name,'bytes',p.stat().st_size,'mentions',json.dumps({term:text.lower().count(term) for term in ['429','quota','stream','retry','error','token','timeout']}))
