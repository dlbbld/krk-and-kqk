#!/usr/bin/env python3
"""Close the review in the reviewer account: archive, verify the archives, then remove only what this run created.

usage: after_review.py SETTINGS --complete             all four stages are frozen, intact and past their access gates
       after_review.py SETTINGS --partial "<reason>"   close an unfinished run on the coordinator's explicit decision

SETTINGS is the review's settings file, see config.py.

Nothing is removed before both archives are written and read back with the expected file counts.
Removed: the run's workspace and run folder, the CLI's session store, memory trace and log of this run
(the account check before stage one recorded that none existed), and the reviewer-owned entries in the shared
temp folders that are newer than the stage-one inputs and are in the archive. Any failure stops the script.
"""
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import account
import gates
import run_review
from account import ENV, reviewer


def stop(text):
    print('STOPPED:', text)
    sys.exit(1)


def archive(command, target):
    with open(target, 'wb') as out:
        done = reviewer(['/bin/zsh', '-c', command], stdout=out, stderr=subprocess.PIPE)
    listed = subprocess.run(['/usr/bin/tar', '-tzf', str(target)], capture_output=True, text=True)
    if done.returncode or listed.returncode:
        stop(f'archive {target} failed: {done.stderr.decode()[:200]} {listed.stderr[:200]}')
    return [line for line in listed.stdout.splitlines() if not line.endswith('/')]


def main(cfg, arguments):
    run = run_review.Run(cfg)
    if arguments == ['--complete']:
        for stage in gates.STAGES:
            if not run.is_frozen(stage) or gates.verify_sums(run.frozen(stage)):
                stop(f'{stage} is not frozen and intact; close an unfinished run with --partial "<reason>"')
            run_review.access_gate(run, stage)
        reason = 'complete: four stages frozen'
    elif len(arguments) == 2 and arguments[0] == '--partial' and arguments[1].strip():
        reason = 'partial, by the coordinator\'s decision: ' + arguments[1]
    else:
        stop(__doc__)
    check = run.out / 'account-check.txt'
    if not check.is_file() or 'FAIL' in check.read_text():
        stop('no clean account check before stage one is recorded, so the CLI state cannot be taken as this run\'s')
    target = run.root / 'grok-after-review-archive'
    if target.exists():
        stop(f'{target} exists')
    target.mkdir()
    marker = cfg.workspace + '/prompt.md'
    state = [name for name in ('.grok/sessions', '.grok/memtrace', '.grok/logs') if account.exists('/Users/reviewer/' + name)]
    expected = int(account.text(['/bin/zsh', '-c', f'cd /Users/reviewer && /usr/bin/find {" ".join(state)} -type f | /usr/bin/wc -l']))
    listed = archive(f'cd /Users/reviewer && /usr/bin/tar -czf - {" ".join(state)}', target / 'grok-state.tgz')
    if len(listed) != expected:
        stop(f'grok-state.tgz lists {len(listed)} files, the account holds {expected}')
    temp = account.text(['/usr/bin/find', '/private/tmp', '/private/var/tmp', '-mindepth', '1', '-maxdepth', '1', '-user', 'reviewer', '-newer', marker])
    temp = [line for line in temp.splitlines() if line.startswith('/private/')]
    temp_listed = []
    if temp:
        count = int(account.text(['/bin/zsh', '-c', '/usr/bin/find ' + ' '.join(f'"{path}"' for path in temp) + ' -type f | /usr/bin/wc -l']))
        temp_listed = archive('/usr/bin/tar -czf - ' + ' '.join(f'"{path}"' for path in temp), target / 'reviewer-tmp.tgz')
        if len(temp_listed) != count:
            stop(f'reviewer-tmp.tgz lists {len(temp_listed)} files, the temp entries hold {count}')
    record = {'closed': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'reason': reason, 'cli state archived': state,
              'cli state files': expected, 'temp entries archived and removed': temp, 'temp files': len(temp_listed),
              'removed': [cfg.workspace, cfg.run_folder, '/Users/reviewer/.grok/sessions', '/Users/reviewer/.grok/memtrace']}
    (target / 'close.json').write_text(json.dumps(record, indent=2) + '\n')
    own = (cfg.workspace, cfg.run_folder, '/Users/reviewer/.grok/sessions', '/Users/reviewer/.grok/memtrace', *temp)
    for path in (cfg.workspace, cfg.run_folder):
        if account.exists(path):
            reviewer(['/bin/chmod', '-R', 'u+w', path], check=True)
            account.remove_run_path(path, own)
    for path in ('/Users/reviewer/.grok/sessions', '/Users/reviewer/.grok/memtrace'):
        account.remove_run_path(path, own)
    for path in temp:
        if not path.startswith(('/private/tmp/', '/private/var/tmp/')) or path.count('/') != 3 + path.startswith('/private/var/'):
            stop(f'refusing to remove {path}')
        reviewer(['/bin/rm', '-rf', path], check=True)
    reviewer(['/usr/bin/tee', '/Users/reviewer/.grok/logs/unified.jsonl'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
    reviewer([*ENV, cfg.cli, 'memory', 'clear', '--all'], capture_output=True)
    for folder in (os.path.dirname(cfg.workspace), os.path.dirname(cfg.run_folder), os.path.dirname(os.path.dirname(cfg.workspace))):
        reviewer(['/bin/rmdir', folder], capture_output=True)    # only if empty
    pid_file = run.out / 'proxy.pid'
    if pid_file.is_file():
        pid = int(pid_file.read_text())
        owner = subprocess.run(['/bin/ps', '-o', 'command=', '-p', str(pid)], capture_output=True, text=True).stdout
        if 'allow_proxy.py' in owner and str(run.out / 'proxy.jsonl') in owner:
            os.kill(pid, signal.SIGTERM)
            record['proxy stopped'] = pid
    (target / 'close.json').write_text(json.dumps(record, indent=2) + '\n')
    print(f'closed ({reason}); archives in {target}')


if __name__ == '__main__':
    import config
    if len(sys.argv) < 2 or not Path(sys.argv[1]).is_file():
        stop(__doc__)
    main(config.load(sys.argv[1])[0], sys.argv[2:])
