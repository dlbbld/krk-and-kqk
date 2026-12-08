#!/usr/bin/env python3
"""Wait for one stage of a running review.

usage: watch_stage.py SETTINGS STAGE      STAGE is stage1, stage2, stage3 or stage4

Ends with exit 0 when the stage is frozen, 1 when the driver has ended without freezing it, and 2 when the
reviewer's output and workspace have stayed unchanged for 45 minutes. It reads <root>/run_review.log and
<root>/driver.pid, which the launch command in README.md writes, and changes nothing.
"""
import os
import shlex
import sys
import time
from pathlib import Path

import account
import config

IDLE_MINUTES = 45


def tail(path, lines):
    return '\n'.join(path.read_text(errors='replace').splitlines()[-lines:]) if path.is_file() else ''


def main(cfg, stage):
    root = Path(cfg.root)
    log, out = root / 'run_review.log', root / cfg.method / cfg.reviewer

    def frozen():
        return log.is_file() and f'{cfg.method} {stage} frozen' in log.read_text(errors='replace')

    def driver_alive():
        try:
            os.kill(int((root / 'driver.pid').read_text()), 0)
            return True
        except (OSError, ValueError):
            return False

    last, idle = None, 0
    while True:
        if frozen():
            print(f'FROZEN {stage}\n{tail(log, 3)}')
            return 0
        if not driver_alive():
            time.sleep(5)
            if frozen():
                continue
            print(f'DRIVER ENDED\n{tail(log, 5)}')
            return 1
        streams = sum(path.stat().st_size for path in out.glob('*-stream.jsonl'))
        listing = account.text(['/bin/zsh', '-c', f'/bin/ls -lR {shlex.quote(cfg.workspace)} 2>/dev/null | /usr/bin/grep -v target | /usr/bin/cksum'])
        signature = (streams, listing)
        idle = idle + 1 if signature == last else 0
        last = signature
        if idle >= IDLE_MINUTES:
            print(f'NO CHANGE for {IDLE_MINUTES} minutes')
            for path in sorted(out.glob('*-summary.log')):
                print('\n'.join(line[:200] for line in tail(path, 3).splitlines()))
            return 2
        time.sleep(60)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[2] not in ('stage1', 'stage2', 'stage3', 'stage4'):
        sys.exit(__doc__)
    settings = config.load(sys.argv[1])[0]
    if int(sys.argv[2][-1]) > settings.stages:
        sys.exit(f'this review has {settings.stages} stages')
    sys.exit(main(settings, sys.argv[2]))
