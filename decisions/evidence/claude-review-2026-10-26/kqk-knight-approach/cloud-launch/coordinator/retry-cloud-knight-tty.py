"""Retry the retained cloud packet using the interactive terminal cloud requires."""
import datetime
import json
import os
from pathlib import Path
import pty
import select
import sys
import fcntl
import struct
import termios

base=Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8/cloud-knight-trial')
logs=base/'coordinator'
meta=json.loads((logs/'launch.json').read_text())
env={k:v for k,v in os.environ.items() if not k.startswith(('ANTHROPIC_','CLAUDE_'))}
env.update(CLAUDE_CONFIG_DIR=str(base/'private-config'), CLAUDE_CODE_DISABLE_AUTO_MEMORY='1',CCR_FORCE_BUNDLE='1',TERM='xterm-256color')
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'command':meta['command'],
        'reason':'Cloud creation requires an interactive terminal; the original failed before creation.'}
(logs/'launch-tty3.json').write_text(json.dumps(record,indent=2)+'\n')
pid,fd=pty.fork()
if pid==0:
    os.chdir(base/'packet')
    os.execve(meta['command'][0],meta['command'],env)
fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
with (logs/'launch-tty3.raw').open('ab',buffering=0) as log:
    while True:
        control=logs/'terminal-input'
        if control.exists():
            data=control.read_bytes();control.unlink();os.write(fd,data)
        ready,_,_=select.select([fd],[],[],1)
        if fd in ready:
            try: data=os.read(fd,65536)
            except OSError: break
            if not data: break
            log.write(data); sys.stdout.buffer.write(data);sys.stdout.buffer.flush()
        waited,status=os.waitpid(pid,os.WNOHANG)
        if waited:
            break
    else: status=0
try:
    _,status=os.waitpid(pid,0)
except ChildProcessError: pass
record.update(finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),exit_code=os.waitstatus_to_exitcode(status))
(logs/'launch-tty3.json').write_text(json.dumps(record,indent=2)+'\n')
raise SystemExit(record['exit_code'])
