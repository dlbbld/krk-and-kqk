"""Start an instruction-only Claude cloud review; never upload the project repo."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

base = Path('/home/danie/independent-reviews/claude-2026-10-26-2d007c8/cloud-knight-trial')
windows = Path('/mnt/c/Users/danie/Documents/Codex/independent-reviews/claude-2026-10-26-2d007c8')
assert not base.exists(), 'Preserve prior trial'
packet = base/'packet'
config = base/'private-config'
logs = base/'coordinator'
for directory in (packet, config, logs): directory.mkdir(parents=True)
for name in ('prompt.md', 'instructions.md'):
    shutil.copyfile(windows/'reviewer/kqk-knight-approach'/name, packet/name)
def git(*args):
    return subprocess.check_output(['git', '-c', 'core.autocrlf=false', *args], cwd=packet, text=True).strip()
git('init', '-q', '-b', 'instruction-only')
git('add', 'prompt.md', 'instructions.md')
git('-c', 'user.name=Review coordinator', '-c', 'user.email=review-coordinator@example.invalid',
    'commit', '-q', '-m', 'Freeze instruction-only first-reading inputs')
assert git('remote') == ''
assert git('ls-files').splitlines() == ['instructions.md', 'prompt.md']
home = Path('/mnt/c/Users/danie')
oauth = json.loads((home/'.claude/.credentials.json').read_text())['claudeAiOauth']
assert oauth.get('accessToken') and oauth['subscriptionType'] == 'pro'
(config/'.credentials.json').write_text(json.dumps({'claudeAiOauth': oauth}))
(config/'.credentials.json').chmod(0o600)
account = json.loads((home/'.claude.json').read_text()).get('oauthAccount')
if account: (config/'.claude.json').write_text(json.dumps({'oauthAccount': account}))
env = {k:v for k,v in os.environ.items() if not k.startswith(('ANTHROPIC_', 'CLAUDE_'))}
env['CLAUDE_CONFIG_DIR'] = str(config)
env['CLAUDE_CODE_DISABLE_AUTO_MEMORY'] = '1'
env['CCR_FORCE_BUNDLE'] = '1'
prompt = ('Fresh independent first-reading review of KQK knight approach. '
          'Read prompt.md and instructions.md and perform exactly that first stage. '
          'The uploaded repository has only those two inputs and its one input-freeze commit. '
          'No author implementation, tests, results, history or previous reviews are supplied. '
          'Use Claude Opus 5.5 (claude-opus-5-5), effort high; if unavailable stop and report it. '
          'Do not fetch project material or connect other repositories. Ordinary chess libraries '
          'are allowed only for mechanics; disclose their identity. Save reading.md, independent '
          'selector/source, games.md, usability.md and access.md, including any automatically '
          'loaded environment context. Do not run exhaustive measurement or see author code yet. '
          'Preserve findings and do not change the supplied inputs. Save and commit the resulting '
          'artifacts in this isolated repository, then stop and await the next review stage. '
          'No production changes, pull request, publication or additional project access is requested.')
cli = '/home/danie/codex-verification/claude-cli/2.1.310/claude'
command = [cli, '--safe-mode', '--model', 'claude-opus-5-5', '--effort', 'high', '--cloud', prompt]
meta = {'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'method':'kqk-knight-approach', 'stage':'cloud-first-reading-trial',
        'input_commit':git('rev-parse','HEAD'), 'git_remotes':[],
        'inputs_sha256_raw':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in packet.glob('*.md')},
        'cli_version':'2.1.310', 'cli_sha256':hashlib.sha256(Path(cli).read_bytes()).hexdigest(),
        'command':command, 'authentication':'Claude Pro OAuth; no API key in child',
        'bundle':'Forced upload of a separate two-file repository, no project history',
        'cloud_model_effort':'Requested Opus5.5/high; actual cloud selection must be verified'}
(logs/'launch.json').write_text(json.dumps(meta,indent=2)+'\n')
print('Starting a cloud session from the separate two-file packet.', flush=True)
with (logs/'launch-stdout.log').open('w') as out, (logs/'launch-stderr.log').open('w') as err:
    result = subprocess.run(command, cwd=packet, env=env, stdout=out, stderr=err, stdin=subprocess.DEVNULL)
meta.update(exit_code=result.returncode, finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
for path in (logs/'launch-stdout.log', logs/'launch-stderr.log'):
    data=path.read_bytes()
    for secret in (oauth.get('accessToken'),oauth.get('refreshToken')):
        assert not secret or secret.encode() not in data, 'Secret in output; do not display'
(logs/'launch.json').write_text(json.dumps(meta,indent=2)+'\n')
print('Cloud launch command exited:',result.returncode,flush=True)
for name in ('launch-stdout.log','launch-stderr.log'):
    print(name+':\n'+(logs/name).read_text()[-14000:],flush=True)
raise SystemExit(result.returncode)
