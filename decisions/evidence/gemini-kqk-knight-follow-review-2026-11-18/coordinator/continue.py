from pathlib import Path
import json,subprocess,sys,shutil
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow');c=r/'coordinator'
label,promptfile=sys.argv[1:3]
previous=json.loads((c/'status.json').read_text())
assert previous.get('exit_code')==0 or ('--recover' in sys.argv[3:] and 'exit_code' in previous)
assert not (c/(label+'-prompt.txt')).exists()
prompt=Path(promptfile).read_text()
for name in ('status.json','launch-command.json','run.py'):
 shutil.copyfile(c/name,c/(label+'-previous-'+name))
(c/'stage.txt').write_text(label)
runner=(c/'run.py').read_text()
runner=runner.replace("'stage':'initial independent reading and implementation'", "'stage':(c/'stage.txt').read_text().strip()")
(c/'run.py').write_text(runner)
for name in ('stream.jsonl','stderr.log','runner.log'):
 shutil.copyfile(r/'private'/name,r/'private'/(label+'-previous-'+name))
settings=r/'profile/.gemini/antigravity-cli/settings.json'
s=json.loads(settings.read_text());s['permissions']['deny']=['read_url(*)','mcp(*)','search_web(*)','invoke_subagent(*)','swarm(*)','run_workflow(*)']+(['run_command(*)'] if '--reading' in sys.argv[3:] else []);settings.write_text(json.dumps(s,indent=2))
base=json.loads((c/'base-command.json').read_text())
idx=base.index('--clearenv')
frozen=[]
for p in sorted((r/'work').rglob('*')):
 rel=p.relative_to(r/'work')
 if not p.is_file() or 'chess' in rel.parts or '__pycache__' in rel.parts or str(rel) in ('prompt.md','instructions.md'):continue
 frozen+=['--ro-bind',str(p),'/work/'+rel.as_posix()]
base[idx:idx]=frozen
cmd=base+['/agy','--conversation',(c/'conversation-id.txt').read_text().strip(),'--add-dir','/work','--sandbox','--mode','accept-edits','--disable-slash-commands','--model',previous['requested_model'],'--effort','high','--output-format','stream-json','--print-timeout','0','--print',prompt]
(c/(label+'-prompt.txt')).write_text(prompt)
(c/'launch-command.json').write_text(json.dumps(cmd,indent=2))
with (r/'private/runner.log').open('w') as log:
 p=subprocess.Popen([sys.executable,str(c/'run.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,cwd=r)
print('Continued',label,'PID',p.pid)
