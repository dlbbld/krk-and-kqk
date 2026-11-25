from pathlib import Path
import json,os,signal,datetime
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-half');c=r/'coordinator'
s=json.loads((c/'status.json').read_text());assert 'exit_code' not in s
pid=s['reviewer_pid'];cmd=Path(f'/proc/{pid}/cmdline').read_bytes()
assert b'bwrap' in cmd and str(r).encode() in cmd
(c/'harness-v2-interruption.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':pid,'reason':'Repeated exploratory probes without saved revised source; redirect same context to deliver harness and bounded controls.','previous_status':s},indent=2))
os.kill(pid,signal.SIGTERM)
print('Interrupted reviewer transport',pid,'preserving private logs and workspace.')
