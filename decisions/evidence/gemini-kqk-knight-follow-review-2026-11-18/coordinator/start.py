from pathlib import Path
import json,subprocess,datetime,sys,os
root=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
coordinator=root/'coordinator'
prompt='Read /work/prompt.md and /work/instructions.md. This is a fresh instruction-only independent KQK Knight Follow review. Only those two files, standard tools and ordinary python-chess mechanics are supplied. No author source, tests, explanations, examples, prior reviews, measurements, repository or previous context is mounted. Do not browse, retrieve project material, delegate or switch models. No clarification is available; record uncertainty as a finding. Keep every initial input unchanged.\n\nFor THIS FIRST TURN ONLY, save reading.md with your initial literal rule account, terms, inferences, findings and main wording uncertainties, and access.md recording inputs, libraries, tools and observable model/provider/effort. Terminal execution is disabled for this prose-reading checkpoint. Use file reading/writing only; save incrementally and then stop. Do not yet write code, enumerate positions or search games. Independent implementation, games and usability assessment follow in this same first stage after the account is frozen. This narrows the immediate turn, not the eventual deliverables in prompt.md. No additional method information will be supplied. Never silently repair a gap or add a safeguard. Report actual instruction/continuation mismatches separately from chess success. Do not claim human usability has been tested.'
(coordinator/'launch-prompt.txt').write_text(prompt+'\n')
cmd=json.loads((coordinator/'base-command.json').read_text())+['/agy','--new-project','--add-dir','/work','--sandbox','--mode','accept-edits','--disable-slash-commands','--model','gemini-4-argon-high','--effort','high','--output-format','stream-json','--print-timeout','0','--print',prompt]
(coordinator/'launch-command.json').write_text(json.dumps(cmd,indent=2)+'\n')
runner='''from pathlib import Path
import subprocess,json,datetime,os
root=Path(__file__).resolve().parents[1]
c=root/'coordinator'
cmd=json.loads((c/'launch-command.json').read_text())
status={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'runner_pid':os.getpid(),'requested_model':'gemini-4-argon-high','effort':'high','stage':'initial independent reading and implementation','status':'running'}
with (root/'private/stream.jsonl').open('w') as out,(root/'private/stderr.log').open('w') as err:
    p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
    status['reviewer_pid']=p.pid
    (c/'status.json').write_text(json.dumps(status,indent=2)+'\\n')
    code=p.wait()
status.update(status='execution ended; inspect outputs',exit_code=code,ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(c/'status.json').write_text(json.dumps(status,indent=2)+'\\n')
'''
(coordinator/'run.py').write_text(runner)
with (root/'private/runner.log').open('w') as log:
    p=subprocess.Popen([sys.executable,str(coordinator/'run.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,cwd=root)
print('Started detached coordinator PID',p.pid)
