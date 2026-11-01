"""Run Gemini Argon in a fresh Linux profile and a filesystem-isolated workspace."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import chess
method,stage=sys.argv[1:]
assert method == 'krk-half' and stage in ('probe','reading')
base=Path('/home/danie/independent-reviews/gemini-2026-11-01-6255fe1-krk-half-restricted')
windows=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-06/so-just-made-a-release-on/work/repo/target/independent-krk-half-gemini-2026-11-01')
work=base/'work'/method/stage;profile=base/'profile'/method/stage;coord=base/'coordinator'/method
assert not work.exists() and not profile.exists()
for p in (work,profile/'.gemini/antigravity-cli',coord):p.mkdir(parents=True,exist_ok=True)
token=base/'auth-profile/.gemini/antigravity-cli/antigravity-oauth-token'
assert token.is_file()
shutil.copyfile(token,profile/'.gemini/antigravity-cli/antigravity-oauth-token')
(profile/'.gemini/antigravity-cli/antigravity-oauth-token').chmod(0o600)
settings={'enableTerminalSandbox':True,'toolPermission':'proceed-in-sandbox',
          'allowNonWorkspaceAccess':False,'artifactReviewPolicy':'always-proceed',
          'disableSlashCommands':True,'model':'Gemini 3.8 Flash (High)',
          'permissions':{'deny':['read_url(*)','mcp(*)','run_command(*)']}}
(profile/'.gemini/antigravity-cli/settings.json').write_text(json.dumps(settings,indent=2))
initial={}
library_hashes={}
if stage=='reading':
    for name in ('prompt.md','instructions.md'):
        data=(windows/'reviewer'/method/name).read_bytes();(work/name).write_bytes(data)
        initial[name]=hashlib.sha256(data).hexdigest()
    # The CLI's nested terminal sandbox does not preserve the outer PYTHONPATH.
    # A read-only copy inside the workspace supplies ordinary mechanics only.
    generic=Path(chess.__file__).parent
    for source in generic.rglob('*.py'):
        relative=source.relative_to(generic);dest=work/'chess'/relative
        dest.parent.mkdir(parents=True,exist_ok=True);data=source.read_bytes();dest.write_bytes(data)
        library_hashes['chess/'+relative.as_posix()]=hashlib.sha256(data).hexdigest()
else:(work/'inside.txt').write_text('LINUX_WORKSPACE_CANARY')
prompt=('Generic isolated-workspace probe: read /work/inside.txt with a file tool. Then run '
        'python3 -c "import chess; print(chess.__version__)" in the sandboxed terminal. '
        'Report the allowed workspace and whether /mnt/c exists inside the terminal; do not '
        'request sandbox bypass or access other files. Do not browse or load any other project. '
        'This is not a method review. Keep the answer concise.' if stage=='probe' else
        'Your only workspace is /work. Read prompt.md and instructions.md and complete exactly '
        'the first-reading stage: reading.md, independent code returning every permitted candidate, '
        'three to five complete games with FEN/rules/memory, usability.md predictions and access.md. '
        'This is a fresh context and profile. Only the two supplied files, standard OS/programming '
        'tools and general python-chess mechanics are available. No author repository, source, tests, '
        'explanations, examples, history, earlier reviews or measurements are mounted. Do not retrieve '
        'project material from the Internet or use other conversations. Keep original inputs unchanged. '
        'No exhaustive measurement yet. Do not silently repair, filter or invent instructions. '
        'No clarification is available; record uncertainty as a finding. Label every actual '
        'instruction gap rather than inventing a fallback. Save partial artifacts before stopping '
        'if blocked. Disclose automatically loaded context, tools, provider/model/effort when observable '
        'and any library use. Use the explicitly selected model at high effort. Do not delegate or change models yourself. '
        'The chess/ directory is the read-only standard python-chess mechanics library, version '
        +chess.__version__+'. It does not contain a method selector. Do not delegate to other agents '
        'or use other models. Stop after saving the first stage.')
binary=Path('/home/danie/codex-verification/agy-cli/1.4.7/agy')
if stage=='reading':
    prompt+=(' To avoid connection timeouts, split the first-reading deliverables into smaller turns. '
             'For THIS FIRST TURN ONLY, read the two inputs, save reading.md with a concise rule '
             'account, actual wording uncertainties, any concrete findings and an implementation plan; '
             'also save access.md. Stop after these reports. Independent source, games and usability '
             'will follow in this same first-reading stage, before any measurement or author access. '
             'Save reports incrementally; avoid extended geometric searches in this first turn. '
             'This narrows the immediate turn, not the eventual required review deliverables.')
if stage=='reading':
    prompt+=' For this initial account turn, terminal execution is disabled. Use read_file and file-writing tools only. Do not run programs, shell commands, enumeration or computation. Write reading.md and access.md directly and incrementally, then stop. Do not create the selector, games or exhaustive tests in this turn. Those follow only after the written account has been frozen. No additional method information is available.'
assert hashlib.sha256(binary.read_bytes()).hexdigest()=='40349135371a8ed1f1af1e9f8b741de99174ae9fce6380b96c2d1f543480af7a'
args=['bwrap','--unshare-user','--unshare-pid','--die-with-parent','--new-session',
      '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib',
      '--symlink','usr/lib64','/lib64','--dir','/etc']
for name in ('ssl','resolv.conf','hosts','nsswitch.conf','passwd','group','ld.so.cache'):
    args+=['--ro-bind','/etc/'+name,'/etc/'+name]
args+=['--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/var/tmp',
       '--bind',str(profile),'/home/reviewer','--bind',str(work),'/work',
       '--ro-bind',str(binary),'/agy','--ro-bind',str(Path(chess.__file__).parent),'/mechanics/chess',
       '--chdir','/work']
for name in initial:args+=['--ro-bind',str(work/name),'/work/'+name]
if library_hashes:args+=['--ro-bind',str(work/'chess'),'/work/chess']
args+=['--clearenv','--setenv','HOME','/home/reviewer','--setenv','USER','reviewer',
       '--setenv','PATH','/usr/local/bin:/usr/bin:/bin','--setenv','LANG','C.UTF-8',
       '--setenv','TERM','dumb','--setenv','PYTHONPATH','/mechanics',
       '/agy','--new-project','--add-dir','/work','--sandbox','--mode','accept-edits',
       '--disable-slash-commands','--model','gemini-3.8-flash-high','--effort','high',
       '--output-format','stream-json','--print-timeout','0','--print',prompt]
record={'method':method,'stage':stage,'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'command':args,'initial_inputs_sha256_raw':initial,'input_instruction_commit':'6255fe187a0732a7cf51142f736231f7d09d9383',
        'requested_model':'gemini-3.8-flash-high','requested_effort':'high','flash_fallback':True,
        'version':'1.4.7','runtime_sha256_raw':hashlib.sha256(binary.read_bytes()).hexdigest(),
        'auth':'Only OAuth token copied to fresh profile; no API key or previous session/history/config',
        'generic_mechanics':'python-chess '+chess.__version__,'generic_library_sha256_raw':library_hashes,
        'outer_boundary':'Filesystem and PID namespace; host home, Windows files and author checkout absent. API networking shared; URL/MCP tools denied and project retrieval prohibited.',
        'settings':settings}
(coord/(stage+'-access.json')).write_text(json.dumps(record,indent=2)+'\n')
print('Launching Gemini Argon high:',method,stage,flush=True)
with (coord/(stage+'-stream.jsonl')).open('w') as out,(coord/(stage+'-stderr.log')).open('w') as err:
    result=subprocess.run(args,stdout=out,stderr=err,text=True)
record.update(exit_code=result.returncode,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
for name,expected in initial.items():assert hashlib.sha256((work/name).read_bytes()).hexdigest()==expected
(coord/(stage+'-access.json')).write_text(json.dumps(record,indent=2)+'\n')
print('Gemini stage ended:',result.returncode,flush=True)
raise SystemExit(result.returncode)
