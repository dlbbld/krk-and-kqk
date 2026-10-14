#!/usr/bin/env python3
"""Build the review exchange: wipe `exchange/`, copy the round's files in, and
write one self-contained `exchange/bundle.md` that inlines every one of them.

The point is a stable path. `exchange/bundle.md` is always the current round, so
another assistant can be given one raw URL, or that single file can be uploaded
by hand — and fenced blocks keep code and markdown intact, which copy and paste
does not.

    python tools/make_exchange.py review/review10.md review/review10_check.py
    python tools/make_exchange.py --blind docs/methods/kqk-cage-knight-method.md

`--blind` is for a publication-gate review round: it bundles the instruction
document alone, with no implementation, no prior review and no conclusions, as
review/publication-readiness.md requires.
"""

import argparse
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCHANGE = ROOT / 'exchange'
INLINE_LIMIT = 200_000
FENCE = {'.md': 'markdown', '.py': 'python', '.rs': 'rust', '.json': 'json',
         '.txt': 'text', '.log': 'text', '.pgn': 'text', '.toml': 'toml'}


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()


def build_id():
    executable = ROOT / 'target/release/kqk_daniel'
    if not executable.exists():
        return 'unknown — run cargo build --release --bins'
    return subprocess.run([str(executable), 'build-id'], capture_output=True,
                          text=True, cwd=ROOT).stdout.strip()


def fence_for(path, text):
    marker = '```'
    while marker in text:
        marker += '`'
    return marker, FENCE.get(path.suffix, '')


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('files', nargs='+', type=Path,
                        help='the files of this round, report first')
    parser.add_argument('--blind', action='store_true',
                        help='a gate review round: instructions only')
    parser.add_argument('--note', default='',
                        help='one line of context for the other assistant')
    options = parser.parse_args()

    sources = []
    for name in options.files:
        path = (ROOT / name).resolve() if not name.is_absolute() else name
        if not path.is_file():
            raise SystemExit(f'make_exchange.py: not a file: {name}')
        if ROOT not in path.parents:
            raise SystemExit(f'make_exchange.py: outside the checkout: {name}')
        sources.append(path)
    if options.blind and len(sources) != 1:
        raise SystemExit('make_exchange.py: --blind takes the instruction document alone')

    if EXCHANGE.exists():
        shutil.rmtree(EXCHANGE)
    EXCHANGE.mkdir()

    commit = git('rev-parse', '--short', 'HEAD')
    branch = git('rev-parse', '--abbrev-ref', 'HEAD')
    dirty = ' (uncommitted changes present)' if git('status', '--porcelain') else ''

    lines = ['# Review exchange' + (' — blind round' if options.blind else ''), '']
    if options.note:
        lines += [options.note, '']
    lines += [
        f'Repository `{git("config", "--get", "remote.origin.url") or "local"}`, '
        f'branch `{branch}`, commit `{commit}`{dirty}.',
        f'Implementation source identity `{build_id()}`.',
        '',
    ]
    if options.blind:
        lines += [
            'This round is a blind review. You are given the playing instructions '
            'only — no implementation, no earlier review, no other reviewer\'s '
            'conclusions. Please derive the method from the prose alone, play full '
            'games, and record ambiguities and failures rather than repairing them.',
            '',
        ]
    else:
        lines += [
            'Everything below is inlined verbatim. The same files exist in the '
            'repository at the paths given. To reproduce the measurements:',
            '',
            '```bash',
            'cargo build --release --bins',
            './target/release/kqk_daniel audit',
            'python tests/evidence_harness.py',
            '```',
            '',
        ]
    lines += ['## Contents', '']
    for path in sources:
        relative = path.relative_to(ROOT)
        size = path.stat().st_size
        lines.append(f'- `{relative}` ({size:,} bytes)'
                     + ('' if size <= INLINE_LIMIT else ' — too large to inline, see the repository'))
    lines.append('')

    for path in sources:
        relative = path.relative_to(ROOT)
        shutil.copy2(path, EXCHANGE / path.name)
        lines += [f'## `{relative}`', '']
        if path.stat().st_size > INLINE_LIMIT:
            lines += [f'Not inlined ({path.stat().st_size:,} bytes). It is in the '
                      f'repository at `{relative}`.', '']
            continue
        text = path.read_text(encoding='utf-8')
        marker, language = fence_for(path, text)
        lines += [marker + language, text.rstrip('\n'), marker, '']

    (EXCHANGE / 'bundle.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    (EXCHANGE / 'response.md').write_text(
        '# Response\n\nPaste or commit the other assistant\'s reply here. This file '
        'and everything else in `exchange/` is wiped by the next round.\n',
        encoding='utf-8')

    print(f'exchange/bundle.md written: {len(sources)} file(s), '
          f'{(EXCHANGE / "bundle.md").stat().st_size:,} bytes')
    for path in sources:
        print(f'   {path.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
