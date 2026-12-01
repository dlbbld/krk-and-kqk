import sys,os,json,subprocess,datetime
from pathlib import Path
c=Path(__file__).resolve().parent
z=Path('/var/tmp/gemini-three-3323d740')
method,label,model,*session=sys.argv[1:]
assert model in ('gemini-4-carbon-high','gemini-4-neon-high','gemini-4-hydrogen-high')
p=c/'evidence'/method/'prompts'/(label+'.txt'); out=c/'private'/method; out.mkdir(exist_ok=True)
prefix=out/label; assert not prefix.with_suffix('.stream').exists()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
kind='review' if method=='krk-half' else method
cmd=['runuser','-u','kqkreview','--',str(z/'isolate'),kind,'/agy',*(['--conversation',session[0]] if session else ['--new-project']),'--add-dir','/work','--sandbox','--mode','accept-edits','--settings','/settings.json','--disable-slash-commands','--model',model,'--effort','high','--output-format','stream-json','--print-timeout','0','--print',p.read_text()]
status={'stage':label,'method':method,'model':model,'effort':'high','started':now(),'state':'running'}
statuspath=out/(label+'.status.json')
with open(str(prefix)+'.stream','x') as o,open(str(prefix)+'.err','x') as e:
 proc=subprocess.Popen(cmd,stdout=o,stderr=e,stdin=subprocess.DEVNULL,cwd='/tmp')
 status['pid']=proc.pid;statuspath.write_text(json.dumps(status))
 code=proc.wait()
status.update(state='ended',exit=code,ended=now());statuspath.write_text(json.dumps(status))
print(status,flush=True)
