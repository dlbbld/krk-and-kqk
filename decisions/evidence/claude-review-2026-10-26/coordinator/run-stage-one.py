"""Launch one fresh Claude first reading in a filesystem-isolated WSL process."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import chess

METHOD = sys.argv[1]
assert METHOD in ('krk-half', 'krk-quarter', 'kqk-knight-approach', 'kqk-half', 'kqk-quarter')
BASE = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8')
WINDOWS = Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
WORK = BASE / 'reviewer' / METHOD
COORD = BASE / 'coordinator' / METHOD
CONFIG = BASE / 'config' / METHOD
assert not WORK.exists(), 'A first reading must start in a fresh workspace'
WORK.mkdir(parents=True)
COORD.mkdir(parents=True, exist_ok=True)
CONFIG.mkdir(parents=True)
for name in ('prompt.md', 'instructions.md'):
    shutil.copyfile(WINDOWS / 'reviewer' / METHOD / name, WORK / name)
assert set(p.name for p in WORK.iterdir()) == {'prompt.md', 'instructions.md'}
assert os.environ.get('ANTHROPIC_API_KEY'), 'Anthropic authentication was not forwarded'
cli = Path('/home/danie/codex-verification/claude-cli/2.1.310/claude')
mechanics = Path(chess.__file__).parent
assert hashlib.sha256(cli.read_bytes()).hexdigest() == 'b73676430af12f97316a798b8371f81d640f90a58bdcb8f3ce56a835bb47df56'
prompt = ('Read prompt.md and instructions.md, then carry out only the first-reading '
          'and implementation stage in prompt.md. Save every requested artifact in /work. '
          'Python 3 and python-chess are available for ordinary chess mechanics. '
          'Do not enumerate all starts yet. No author clarification is available; '
          'record uncertainty as a finding. Do not access the Internet for project '
          'material. This session is fresh and has no supplied prior project context.')
args = ['bwrap', '--unshare-user', '--unshare-pid', '--die-with-parent', '--new-session',
        '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin',
        '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
        '--dir', '/etc', '--ro-bind', '/etc/ssl', '/etc/ssl',
        '--ro-bind', '/etc/resolv.conf', '/etc/resolv.conf',
        '--ro-bind', '/etc/hosts', '/etc/hosts',
        '--ro-bind', '/etc/nsswitch.conf', '/etc/nsswitch.conf',
        '--ro-bind', '/etc/passwd', '/etc/passwd',
        '--ro-bind', '/etc/group', '/etc/group',
        '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
        '--proc', '/proc', '--dev', '/dev',
        '--tmpfs', '/tmp', '--dir', '/home/danie',
        '--bind', str(WORK), '/work', '--bind', str(CONFIG), '/config',
        '--ro-bind', str(mechanics), '/mechanics/chess',
        '--ro-bind', str(cli), '/claude', '--chdir', '/work',
        '--setenv', 'CLAUDE_CONFIG_DIR', '/config',
        '--setenv', 'PATH', '/usr/local/bin:/usr/bin:/bin',
        '--setenv', 'PYTHONPATH', '/mechanics',
        '/claude', '--bare', '--restricted', '--disable-slash-commands', '--no-chrome',
        '--no-session-persistence', '--setting-sources', '',
        '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
        '--tools', 'Read,Write,Edit,Bash', '--allowedTools', 'Read,Write,Edit,Bash',
        '--disallowedTools', 'WebFetch,WebSearch,Agent,mcp__*,Bash(curl *),Bash(wget *),Bash(git *)',
        '--permission-mode', 'acceptEdits', '--model', 'claude-opus-5-5', '--effort', 'high',
        '--max-budget-usd', '15', '--print', '--output-format', 'stream-json', '--verbose']
meta = {'method': METHOD, 'stage': 1, 'source_commit': '2d007c8',
        'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'cli_version': '2.1.310', 'cli_sha256': hashlib.sha256(cli.read_bytes()).hexdigest(),
        'command': args, 'launcher_prompt': prompt,
        'initial_inputs_sha256_raw': {name: hashlib.sha256((WORK/name).read_bytes()).hexdigest()
                                      for name in ('prompt.md', 'instructions.md')},
        'generic_mechanics_library': {'name': 'python-chess', 'version': chess.__version__,
            'mount': '/mechanics/chess', 'read_only': True,
            'sha256_raw': {p.relative_to(mechanics).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in mechanics.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}},
        'context': 'Fresh session; bare/restricted mode, empty config and home; no repository mount.',
        'network_scope': 'Shared network for Anthropic API; web tools and curl/wget/git tool calls denied; prompt forbids retrieving project material.',
        'credentials': 'Existing ANTHROPIC_API_KEY forwarded in process environment; value not recorded.'}
(COORD / 'stage-one-access.json').write_text(json.dumps(meta, indent=2)+'\n')
print('Launching isolated Claude first reading: ' + METHOD, flush=True)
started = time.monotonic()
with (COORD / 'stage-one-stream.jsonl').open('w') as output, (COORD / 'stage-one-stderr.log').open('w') as error:
    result = subprocess.run(args, input=prompt, text=True, stdout=output, stderr=error)
meta.update(exit_code=result.returncode, seconds=round(time.monotonic()-started, 3),
            finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(COORD / 'stage-one-access.json').write_text(json.dumps(meta, indent=2)+'\n')
print('Claude first-reading process ended: ' + str(result.returncode), flush=True)
raise SystemExit(result.returncode)
