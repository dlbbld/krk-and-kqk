from pathlib import Path
import json,os,signal,datetime,sys
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow');c=r/'coordinator'
label,reason=sys.argv[1:3]
s=json.loads((c/'status.json').read_text());assert 'exit_code' not in s
pid=s['reviewer_pid'];cmd=Path(f'/proc/{pid}/cmdline').read_bytes()
assert b'bwrap' in cmd and str(r).encode() in cmd
p=c/(label+'-interruption.json');assert not p.exists()
p.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':pid,'reason':reason,'previous_status':s},indent=2))
os.kill(pid,signal.SIGTERM)
print('Interrupted reviewer transport',pid,'preserving private logs and workspace.')
