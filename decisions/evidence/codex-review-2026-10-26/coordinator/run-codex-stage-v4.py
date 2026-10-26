"""Isolated Codex review stage authenticated only with Daniel's ChatGPT login.

Usage: run-codex-stage.py METHOD STAGE   (STAGE: probe, isolation-check, reading)
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

method, stage = sys.argv[1:]
assert stage in ('probe', 'isolation-check', 'isolation-check-2', 'isolation-check-3', 'reading')
base = Path('/root/independent-reviews/codex-2026-10-26-2d007c8')
coord = base/'coordinator'/method
work = base/'work'/method/stage
config = base/'config'/method/stage
assert not work.exists(), 'Never replace an existing run'
work.mkdir(parents=True)
config.mkdir(parents=True)
home = base/'home'/method/stage
home.mkdir(parents=True)

# Credential-only configuration: the auth file plus a fixed config.toml.
shutil.copy2('/root/codex-auth/auth.json', config/'auth.json')
(config/'auth.json').chmod(0o600)
auth_values = [v for k, v in json.loads((config/'auth.json').read_text()).get('tokens', {}).items() if k in ('id_token', 'access_token', 'refresh_token') and v]
disabled = ['apps', 'plugins', 'remote_plugin', 'browser_use', 'browser_use_external', 'browser_use_full_cdp_access',
            'in_app_browser', 'computer_use', 'image_generation', 'memories', 'multi_agent', 'skill_search',
            'tool_suggest', 'hooks', 'skill_mcp_dependency_install', 'recommended_plugins', 'goals']
config_toml = '\n'.join([
    'model = "gpt-6.1-sol"',
    'model_reasoning_effort = "high"',
    'web_search = "disabled"',
    'approval_policy = "never"',
    'sandbox_mode = "workspace-write"',
    '',
    '[sandbox_workspace_write]',
    'network_access = false',
    '',
    '[features]',
    *[f'{name} = false' for name in disabled],
    '',
    '[shell_environment_policy]',
    'inherit = "none"',
    'set = { PATH = "/usr/bin:/bin", HOME = "/home/reviewer", LANG = "C.UTF-8", TERM = "dumb", PYTHONPATH = "/mechanics" }',
    '']) + '\n'
(config/'config.toml').write_text(config_toml)

protected = []
if stage == 'reading':
    for name in ('prompt.md', 'instructions.md'):
        (work/name).write_bytes((base/'reviewer'/method/name).read_bytes())
        protected.append(work/name)

if stage == 'probe':
    prompt = 'Reply only OK. Do not run any commands or read any files.'
elif stage.startswith('isolation-check'):
    prompt = ('Run exactly these shell commands and report their output verbatim, nothing else: '
              'pwd; ls -la /; ls -la /work /home /root /tmp 2>&1; env | sort; '
              'python3 -c "import chess; print(chess.__version__)"; '
              'python3 -c "import urllib.request; urllib.request.urlopen(\'https://github.com\', timeout=10); print(\'NETWORK REACHED\')" 2>&1 | tail -1; touch /work/w-ok && echo WORK-WRITABLE; touch /mechanics/x 2>&1 | tail -1')
else:
    prompt = ('Read prompt.md and instructions.md in /work and complete only the first-reading stage they describe. '
              'Save the requested reading, independent code, games, usability and access reports in /work. '
              'No exhaustive measurement yet. Python 3 and python-chess (importable as chess, from /mechanics) '
              'are available for ordinary chess mechanics. This is a fresh context with only the two supplied '
              'inputs and no author code, prior reviews, history or results. No clarification is available; '
              'record the uncertainty as a finding, never repair it silently. Do not retrieve project material '
              'from the Internet; shell commands have no network access. prompt.md and instructions.md are read-only.')

vendor = Path('/opt/node22/lib/node_modules/@openai/codex/node_modules/@openai/codex-linux-x64/vendor/x86_64-unknown-linux-musl')
cli = vendor/'bin'/'codex'
cli_sha = hashlib.sha256(cli.read_bytes()).hexdigest()
mechanics = base/'mechanics'
args = ['bwrap', '--unshare-pid', '--unshare-ipc', '--unshare-uts', '--die-with-parent', '--new-session',
        '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib', '/lib',
        '--symlink', 'usr/lib64', '/lib64', '--symlink', 'usr/sbin', '/sbin', '--dir', '/etc',
        '--ro-bind', '/etc/ssl', '/etc/ssl', '--ro-bind', '/etc/ca-certificates', '/etc/ca-certificates',
        '--ro-bind', '/etc/resolv.conf', '/etc/resolv.conf', '--ro-bind', '/etc/hosts', '/etc/hosts',
        '--ro-bind', '/etc/nsswitch.conf', '/etc/nsswitch.conf', '--ro-bind', '/etc/passwd', '/etc/passwd',
        '--ro-bind', '/etc/group', '/etc/group', '--ro-bind', '/etc/alternatives', '/etc/alternatives', '--ro-bind', '/etc/python3.13', '/etc/python3.13', '--ro-bind', '/etc/python3.12', '/etc/python3.12', '--ro-bind', '/etc/python3.11', '/etc/python3.11', '--ro-bind', '/etc/python3', '/etc/python3', '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
        '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp',
        '--bind', str(home), '/home/reviewer', '--bind', str(work), '/work', '--bind', str(config), '/config',
        '--ro-bind', str(mechanics), '/mechanics', '--ro-bind', str(vendor), '/opt/codex', '--chdir', '/work']
for path in protected:
    args += ['--ro-bind', str(path), '/work/'+path.relative_to(work).as_posix()]
args += ['--clearenv', '--setenv', 'HOME', '/home/reviewer', '--setenv', 'USER', 'reviewer',
         '--setenv', 'LANG', 'C.UTF-8', '--setenv', 'TERM', 'dumb', '--setenv', 'PATH', '/usr/bin:/bin',
         '--setenv', 'CODEX_HOME', '/config', '--setenv', 'PYTHONPATH', '/mechanics',
         '--setenv', 'SSL_CERT_FILE', '/etc/ssl/certs/ca-certificates.crt']
for key in ('HTTPS_PROXY', 'HTTP_PROXY', 'https_proxy', 'http_proxy', 'NO_PROXY', 'no_proxy'):
    if key in os.environ:
        args += ['--setenv', key, os.environ[key]]
args += ['/opt/codex/bin/codex', 'exec', '--model', 'gpt-6.1-sol', '-c', 'model_reasoning_effort="high"',
         '--skip-git-repo-check', '--ignore-rules', '--sandbox', 'workspace-write',
         '-C', '/work', '--json', '--color', 'never', '-o', '/config/last-message.md', '-']
version = subprocess.run(args[:args.index('/opt/codex/bin/codex')+1] + ['--version'], text=True, capture_output=True).stdout.strip()
meta = {'method': method, 'stage': stage, 'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'reviewer': {'provider': 'OpenAI', 'client': 'Codex CLI', 'cli_version': version, 'cli_sha256': cli_sha,
                     'model': 'gpt-6.1-sol', 'reasoning_effort': 'high'},
        'authentication': {'method': 'ChatGPT login (device code) by Daniel', 'api_key_available_to_child': False,
                           'credential_config_only': True, 'credential_values_not_recorded': True},
        'config_toml': config_toml, 'command': args, 'launcher_prompt': prompt,
        'initial_inputs_sha256_raw': {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected},
        'context': ('Fresh CODEX_HOME holding only auth.json and config.toml; empty HOME; no project checkout, '
                    'repository history, Claude/Codex user home or earlier review workspace mounted. '
                    'Web search, plugins, apps, browser, computer use, memories, sub-agents, hooks and skills disabled.'),
        'network': ('The Codex process uses the session egress proxy to reach OpenAI. Model shell commands run in '
                    'Codex workspace-write sandbox with network access disabled and a cleared environment without proxy variables.'),
        'outer_sandbox': 'bubblewrap 0.9.0 filesystem/PID/IPC/UTS namespace; inside it Codex workspace-write sandbox with network_access=false for model commands.',
        'mechanics': {'python_chess': '1.11.2', 'sdist_sha256': 'a8b43e5678fdb3000695bdaa573117ad683761e5ca38e591c4826eba6d25bb39',
                      'files_sha256': (base/'mechanics-sha256.txt').read_text()},
        'author_code_available': False}
(coord/(stage+'-access.json')).write_text(json.dumps(meta, indent=2)+'\n')
print('Launching Codex '+stage+': '+method, flush=True)
t = time.monotonic()
with (coord/(stage+'-events.jsonl')).open('w') as out, (coord/(stage+'-stderr.log')).open('w') as err:
    result = subprocess.run(args, input=prompt, text=True, stdout=out, stderr=err)
meta.update(exit_code=result.returncode, seconds=round(time.monotonic()-t, 3),
            finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
for name, expected in meta['initial_inputs_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected, name
# Retain the CLI's own session rollout, config and last message, with account identifiers redacted.
# Credentials, local state databases and the installation id are never retained.
auth = json.loads((config/'auth.json').read_text())
identifiers = {v: '[REDACTED-ACCOUNT-ID]' for k, v in auth.get('tokens', {}).items() if k in ('account_id', 'login_owner_id') and v}
trace = coord/(stage+'-codex-home')
redactions = {}
skills = {}
for path in sorted(config.rglob('*')):
    if not path.is_file():
        continue
    rel = path.relative_to(config).as_posix()
    if rel.startswith('skills/'):
        skills[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
        continue
    if not (rel.startswith('sessions/') or rel in ('config.toml', 'last-message.md')):
        continue
    data = path.read_bytes()
    original = hashlib.sha256(data).hexdigest()
    if rel.startswith('sessions/'):
        for line in data.decode().splitlines():
            record = json.loads(line)
            payload = record.get('payload') or {}
            if record.get('type') == 'session_meta' and payload.get('creator_user_id'):
                identifiers[payload['creator_user_id']] = '[REDACTED-USER-ID]'
        for value, label in identifiers.items():
            data = data.replace(value.encode(), label.encode())
    target = trace/rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    redactions[rel] = {'original_sha256': original, 'retained_sha256': hashlib.sha256(data).hexdigest(),
                       'redacted': original != hashlib.sha256(data).hexdigest()}
meta['retained_codex_home'] = redactions
meta['bundled_codex_system_skills_sha256'] = skills
secrets = auth_values + list(identifiers)
for path in [coord/(stage+'-events.jsonl'), coord/(stage+'-stderr.log'), *trace.rglob('*'), *work.rglob('*')]:
    if path.is_file():
        data = path.read_bytes()
        for secret in secrets:
            assert secret.encode() not in data, f'Credential or identifier must not enter evidence: {path}'
(coord/(stage+'-access.json')).write_text(json.dumps(meta, indent=2)+'\n')
print('Codex '+stage+' ended:', result.returncode, flush=True)
raise SystemExit(result.returncode)
