#!/usr/bin/env python3
"""Check local Markdown links; this does not verify methods or measurements."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CURRENT = [ROOT/'README.md', ROOT/'docs/implementation.md',
           *[ROOT/'docs'/name for name in ('krk-half-board-method.md',
               'krk-quarter-board-method.md', 'kqk-cage-knight-method.md')]]


def main():
    failed = []
    for path in CURRENT:
        text = re.sub(r'```.*?```', '', path.read_text(encoding='utf-8'), flags=re.S)
        for target in re.findall(r'\]\(([^)]+)\)', text):
            target = target.split('#',1)[0]
            if not target or ':' in target:
                continue
            if not (path.parent / target).exists():
                failed.append(f'{path.relative_to(ROOT)}: {target}')
    if failed:
        sys.exit('Missing document links:\n'+'\n'.join(failed))
    print(f'Local links in {len(CURRENT)} current documents resolve.')


if __name__ == '__main__':
    main()
