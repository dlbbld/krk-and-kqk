from pathlib import Path
import json,subprocess,sys,shutil
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow');c=r/'coordinator'
assert json.loads((c/'status.json').read_text())['exit_code']==3
for name in ('status.json','launch-command.json','run.py'):
 shutil.copyfile(c/name,c/('argon-'+name))
for name in ('stream.jsonl','stderr.log','runner.log'):
 shutil.copyfile(r/'private'/name,r/'private'/('argon-'+name))
cmd=json.loads((c/'launch-command.json').read_text())
cmd[cmd.index('--model')+1]='gemini-3.8-flash-high'
(c/'launch-command.json').write_text(json.dumps(cmd,indent=2)+'\n')
settings=r/'profile/.gemini/antigravity-cli/settings.json'
s=json.loads(settings.read_text());s['model']='Gemini 3.8 Flash (High)';settings.write_text(json.dumps(s,indent=2))
(c/'run.py').write_text((c/'run.py').read_text().replace('gemini-4-argon-high','gemini-3.8-flash-high'))
with (r/'private/runner.log').open('w') as log:
 p=subprocess.Popen([sys.executable,str(c/'run.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,cwd=r)
print('Flash High fallback launched:',p.pid)
