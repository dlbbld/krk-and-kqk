from pathlib import Path
import hashlib,json,shutil,subprocess,datetime
root=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
root.mkdir(exist_ok=False)
repo=Path.cwd()
source=repo/'target/independent-kqk-knight-follow-gemini-2026-11-18/packet'
shutil.copytree(source,root/'coordinator/packet-build')
import zipfile
with zipfile.ZipFile(source/'01-initial.zip') as z: z.extractall(root/'work')
profile=root/'profile'
config=profile/'.gemini/antigravity-cli'
config.mkdir(parents=True)
auth=Path('/home/danie/independent-reviews/gemini-2026-11-01-6255fe1-krk-half-restricted/profile/krk-half/reading/.gemini/antigravity-cli/antigravity-oauth-token')
shutil.copyfile(auth,config/'antigravity-oauth-token')
(config/'antigravity-oauth-token').chmod(0o600)
settings={'artifactReviewPolicy':'always-proceed','disableSlashCommands':True,'enableTerminalSandbox':True,'model':'Gemini 4 Argon (High)','permissions':{'deny':['read_url(*)','mcp(*)','search_web(*)','invoke_subagent(*)','swarm(*)','run_workflow(*)','run_command(*)']},'toolPermission':'proceed-in-sandbox'}
(config/'settings.json').write_text(json.dumps(settings,indent=2)+'\n')
mechanics=Path('/home/danie/.local/lib/python3.14/site-packages/chess')
shutil.copytree(mechanics,root/'work/chess',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
(root/'private').mkdir(mode=0o700)
binary=Path('/home/danie/codex-verification/agy-cli/1.4.7/agy')
cmd=['bwrap','--unshare-user','--unshare-pid','--die-with-parent','--new-session','--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--dir','/etc']
for name in ['ssl','resolv.conf','hosts','nsswitch.conf','passwd','group','ld.so.cache']:
    cmd+=['--ro-bind','/etc/'+name,'/etc/'+name]
cmd+=['--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/var/tmp','--bind',str(profile),'/home/reviewer','--bind',str(root/'work'),'/work','--ro-bind',str(binary),'/agy','--chdir','/work']
for name in ['prompt.md','instructions.md','chess']:
    cmd+=['--ro-bind',str(root/'work'/name),'/work/'+name]
cmd+=['--clearenv','--setenv','HOME','/home/reviewer','--setenv','USER','reviewer','--setenv','PATH','/usr/local/bin:/usr/bin:/bin','--setenv','LANG','C.UTF-8','--setenv','TERM','dumb','--setenv','PYTHONPATH','/work']
(root/'coordinator/base-command.json').write_text(json.dumps(cmd,indent=2)+'\n')
probe="import pathlib,chess,json; assert not pathlib.Path('/mnt/c').exists(); assert not pathlib.Path('/home/danie').exists(); assert not pathlib.Path('/work/.git').exists(); print(json.dumps({'windows_mount_visible':False,'host_home_visible':False,'repository_visible':False,'chess_version':chess.__version__,'workspace':sorted(p.name for p in pathlib.Path('/work').iterdir())}))"
r=subprocess.run(cmd+['python3','-c',probe],text=True,capture_output=True)
(root/'coordinator/isolation-probe.json').write_text(json.dumps({'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2)+'\n')
assert r.returncode==0,r.stderr
print(r.stdout)
r=subprocess.run(cmd+['/agy','models'],text=True,capture_output=True,timeout=60)
(root/'coordinator/model-inventory.txt').write_text(r.stdout)
print('Model inventory exit:',r.returncode)
print(r.stdout)
if r.returncode: print(r.stderr[-1000:])
(root/'coordinator/environment.json').write_text(json.dumps({'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'runtime_path':str(binary),'runtime_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'profile':'Fresh; only OAuth sign-in token copied. No old history, configuration, memories or project data.','isolation':'Filesystem and PID namespaces; provider networking retained; URL and MCP tools denied; browsing prohibited.','mechanics_sha256':{p.relative_to(root/'work').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'work/chess').rglob('*.py'))}},indent=2)+'\n')
