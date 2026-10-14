#!/usr/bin/env python3
"""Classify every tracked file in the exchange folder: retain, cut or delete.

Phase 1 of the restructure plan. This moves nothing. It prints a reason for
every file so the selection can be reviewed rather than trusted, and it
classifies every checker individually for verification.

    python tools/restructure_manifest.py
    python tools/restructure_manifest.py --manifest <folder>/manifest.md
    python tools/restructure_manifest.py --expect 191/144      # non-zero on drift

The classifier revision and the input-tree revision are independent. To
reproduce a historical classification, check out the *input tree* and run *this*
copy of the script against it, rather than the copy that tree happens to carry:

    git worktree add --detach /tmp/tree <input-tree-commit>
    cp tools/restructure_manifest.py /tmp/tree/tools/
    (cd /tmp/tree && python tools/restructure_manifest.py --folder review --expect 191/144)

The retain set is the closure of the seeds -- files cited from outside the folder
-- over HARD dependencies: a record needs the evidence it links, the records it
links and the checker its reproduction command names; a script needs the paths it
reads or writes and the siblings it imports. Mentions in prose are not
dependencies; they are reworded. Eleven edges are cut by declared decision, and
each cut carries an action. See "The cut set, declared" in the plan.
"""
from __future__ import annotations

import argparse
import ast
import collections
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Documents that may legitimately cite the exchange folder's contents today.
OUTSIDE = ['README.md', 'AGENTS.md', 'CLAUDE.md', 'PROJECT_DNA.md', 'TASKS.md',
           'RELEASING.md', 'CHANGELOG.md', 'publication-readiness.md']

# --- the declared cut set ----------------------------------------------------
# Each cut severs edges that a closure would otherwise follow. A cut is a
# decision with an action, never a measurement.
KEEP_AS_RECORD = {'review08-h4-response.md'}        # the KQK 32 in the README table
KEEP_AS_CODE = {'review07_check.py', 'review12_check.py'}   # loaded by retained checkers
# Evidence of a retained record: its name begins "review08" only because the
# record was misfiled as a review response. Renamed on the move.
KEEP_AS_EVIDENCE = {'review08-h4-alignment.log', 'review08-h4-audit.log',
                    'review08-h4-graph.log', 'review08-h4-longest.pgn'}
REVIEW_ARTIFACT = re.compile(r'^review(\d|-process)')
# This migration's own working papers, which go when the migration completes.
MIGRATION_PAPER = re.compile(r'^restructure-(plan-\d+|manifest)\.md$')

CUTS = {
    'A': 'index replaced by the protocol in AGENTS.md',
    'B': 'review artifact: throwaway, citing prose is reworded',
    'C': 'superseded 4 October report: extract the summary, then drop the link',
    'D': "this migration's own working paper",
}
CUT_ACTION = {
    'A': 'delete; AGENTS.md carries the protocol instead',
    'B': 'restate any open finding in TASKS.md, then delete',
    'C': 'extract the historical summary into provisional-verification.md, '
         'remove the backward link, then delete',
    'D': 'delete in the final phase, with the exchange folder',
}

FNV = {'cbf29ce484222325', 'ffffffffffffffff', '100000001b3'}
DATA = {'.json', '.log', '.pgn', '.txt', '.patch'}
CODE = {'.py', '.rs'}


def as_git_path(value: str) -> str:
    """Git lists paths with forward slashes on every platform; match that.

    `str(Path(...))` yields backslashes on Windows, so comparing its output
    against the tracked-file set silently lost every dependency edge there and
    the classifier reported 107 retained of 335 instead of 191.
    """
    return str(value).replace('\\', '/')


def tracked(folder: str) -> list[str]:
    out = subprocess.run(['git', 'ls-files', folder], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.split()
    return sorted(out)


def outside_text() -> str:
    paths = [ROOT / name for name in OUTSIDE]
    paths += sorted(ROOT.joinpath('docs').rglob('*.md'))
    for sub in ('tools', 'tests'):
        paths += sorted(p for p in ROOT.joinpath(sub).rglob('*') if p.is_file())
    chunks = []
    for path in paths:
        if path.resolve() == Path(__file__).resolve():
            continue                            # this script names files by design
        try:
            chunks.append(path.read_text(encoding='utf-8', errors='ignore'))
        except OSError:
            pass
    return '\n'.join(chunks)


def cut_reason(target: str, folder: str) -> str | None:
    name = Path(target).name
    if target == f'{folder}/README.md':
        return 'A'
    if target == f'{folder}/current-verification.md' or \
            target.startswith(f'{folder}/current-verification/'):
        return 'C'
    if REVIEW_ARTIFACT.match(name) and name not in KEEP_AS_RECORD \
            and name not in KEEP_AS_CODE and name not in KEEP_AS_EVIDENCE:
        return 'B'
    if MIGRATION_PAPER.match(name):
        return 'D'
    return None


def dependencies(path: str, folder: str, files: set[str],
                 by_name: dict[str, str]) -> set[str]:
    """The files `path` needs in order to work or to be read."""
    try:
        text = (ROOT / path).read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return set()
    found: set[str] = set()
    if path.endswith('.md'):
        parent = str(Path(path).parent)
        for target in re.findall(r'\]\(([^)]+)\)', text):
            target = target.split('#')[0].strip()
            if not target or target.startswith(('http', '#', 'mailto:')):
                continue
            for candidate in {as_git_path(Path(parent) / target),
                              target if target.startswith(f'{folder}/')
                              else f'{folder}/{target}'}:
                candidate = as_git_path(candidate)
                if candidate in files:
                    found.add(candidate)
        for name in re.findall(r'(?:python3?|run)\s+(?:' + folder + r'/)?([A-Za-z0-9_]+\.py)', text):
            if name in by_name:
                found.add(by_name[name])
    else:
        for literal in re.findall(folder + r'/[A-Za-z0-9._/-]+', text):
            if literal in files:
                found.add(literal)
        for name in re.findall(r"ROOT\s*/\s*'" + folder + r"'\s*/\s*\(?'([A-Za-z0-9._-]+)", text):
            if f'{folder}/{name}' in files:
                found.add(f'{folder}/{name}')
        for module in re.findall(r'^\s*(?:from|import)\s+([a-z0-9_]+)', text, re.M):
            if f'{module}.py' in by_name:
                found.add(by_name[f'{module}.py'])
    return found


def pin_of(path: str) -> tuple[str | None, str | None]:
    """The historical source identity a script asserts, and its enclosing scope."""
    try:
        source = (ROOT / path).read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return None, None
    identity = None
    line_no = None
    for match in re.finditer(
            r"""(?:==|!=)\s*['"]([0-9a-f]{16})['"]|['"]([0-9a-f]{16})['"]\s*(?:==|!=)""",
            source):
        value = match.group(1) or match.group(2)
        if value not in FNV:
            identity = value
            line_no = source[:match.start()].count('\n') + 1
            break
    if identity is None:
        return None, None
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return identity, 'unknown'
    scope = 'module'
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            last = max(getattr(child, 'lineno', node.lineno) for child in ast.walk(node))
            if node.lineno <= line_no <= last:
                scope = node.name
    return identity, scope


def classify(folder: str):
    files = tracked(folder)
    fileset = set(files)
    by_name = {Path(p).name: p for p in files}
    text = outside_text()

    seeds_all = [p for p in files
                 if Path(p).name in text and Path(p).name != 'README.md']
    seeds, cut_seeds = [], []
    for seed in seeds_all:
        (cut_seeds if cut_reason(seed, folder) else seeds).append(seed)

    reason = {s: ('retain', 'cited from outside the folder') for s in seeds}
    cuts: list[tuple[str, str, str]] = []
    for seed in cut_seeds:
        cuts.append((seed, 'outside documents', cut_reason(seed, folder)))

    frontier = set(seeds)
    while frontier:
        nxt = set()
        for item in sorted(frontier):
            for dep in sorted(dependencies(item, folder, fileset, by_name)):
                cut = cut_reason(dep, folder)
                if cut:
                    if not any(c[0] == dep and c[1] == Path(item).name for c in cuts):
                        cuts.append((dep, Path(item).name, cut))
                    continue
                if dep not in reason:
                    reason[dep] = ('retain', f'needed by {Path(item).name}')
                    nxt.add(dep)
        frontier = nxt

    for path in files:
        if path not in reason:
            cut = cut_reason(path, folder)
            reason[path] = (('cut', cut) if cut else ('delete', 'nothing retained needs it'))
    return files, seeds, cut_seeds, reason, cuts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--folder', default='review',
                        help="the exchange folder (default: review; use review-process after the rename)")
    parser.add_argument('--manifest', type=Path,
                        help='write the full per-file manifest here as markdown')
    parser.add_argument('--expect', help='RETAIN/GO, e.g. 188/147, where GO is cut+delete; '
                             'non-zero exit on drift')
    args = parser.parse_args()

    folder = args.folder.rstrip('/')
    files, seeds, cut_seeds, reason, cuts = classify(folder)
    retain = sorted(p for p in files if reason[p][0] == 'retain')
    delete = sorted(p for p in files if reason[p][0] == 'delete')
    cut = sorted(p for p in files if reason[p][0] == 'cut')

    print(f'{folder}/: {len(files)} tracked files, '
          f'{len({str(Path(p).parent) for p in files})} directories')
    print(f'  seeds cited from outside: {len(seeds) + len(cut_seeds)} '
          f'({len(seeds)} retained, {len(cut_seeds)} cut)')
    print(f'  RETAIN {len(retain)}   CUT {len(cut)}   DELETE {len(delete)}'
          f'   -> {len(cut) + len(delete)} to go')
    print(f'  retain by kind: '
          f'{dict(sorted(collections.Counter(Path(p).suffix for p in retain).items()))}')
    print(f'  delete+cut by directory: '
          f'{dict(sorted(collections.Counter(str(Path(p).parent) for p in delete + cut).items()))}')

    print(f'\n  cut edges: {len(cuts)}')
    for key, label in CUTS.items():
        rows = [c for c in cuts if c[2] == key]
        if rows:
            print(f'    {key} ({len(rows)}): {label}')
            for target, src, _ in rows:
                print(f'       {Path(target).name:44} reached from {src}')

    scripts = [p for p in retain if p.endswith('.py')]
    pinned = {p: pin_of(p) for p in scripts}
    guard = {p: v for p, v in pinned.items() if v[0]}
    print(f'\n  retained checkers: {len(scripts)}')
    print(f'    guard verified (own historical pin): {len(guard)}')
    for path, (identity, scope) in sorted(guard.items()):
        print(f'       {Path(path).name:44} {identity} in {scope}()')
    print(f'    experiment reproduced (no own pin):  {len(scripts) - len(guard)}')

    if args.manifest:
        write_manifest(args.manifest, folder, files, seeds, cut_seeds,
                       reason, cuts, pinned)
        print(f'\n  manifest written to {args.manifest}')

    if args.expect:
        want_retain, want_go = (int(x) for x in args.expect.split('/'))
        if (len(retain), len(cut) + len(delete)) != (want_retain, want_go):
            print(f'\nDRIFT: expected {want_retain} retained and {want_go} to go, '
                  f'got {len(retain)} and {len(cut) + len(delete)}', file=sys.stderr)
            return 1
        print(f'  matches --expect {args.expect}')
    return 0


def write_manifest(path: Path, folder, files, seeds, cut_seeds, reason, cuts, pinned):
    retain = [p for p in files if reason[p][0] == 'retain']
    delete = [p for p in files if reason[p][0] == 'delete']
    cut = [p for p in files if reason[p][0] == 'cut']
    head = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    out = [f'# Restructure manifest for `{folder}/`', '',
           f'Generated by `tools/restructure_manifest.py` at commit **{head}**. '
           f'Phase 1 of [restructure-plan-02.md](restructure-plan-02.md); nothing has moved.',
           '', f'| | files |', '| --- | ---: |',
           f'| tracked | {len(files)} |',
           f'| retain | **{len(retain)}** |',
           f'| cut by declared decision | {len(cut)} |',
           f'| delete | **{len(delete)}** |', '']

    guard = {p: v for p, v in pinned.items() if v[0]}
    out += ['## Checkers, classified individually', '',
            'A pin fires only on direct execution: every one sits inside `main()` '
            'under the `__main__` guard, so importing a pinned script does not '
            'inherit its pin. That does not make an importer unpinned -- each is '
            'classified on its own pin, not on what it imports.', '',
            '| checker | pin | scope | verification |', '| --- | --- | --- | --- |']
    for p in sorted(pinned):
        identity, scope = pinned[p]
        if identity:
            out.append(f'| `{Path(p).name}` | `{identity}` | `{scope}()` | guard verified + paths verified |')
        else:
            out.append(f'| `{Path(p).name}` | — | — | experiment reproduced + paths verified |')
    out += ['', f'{len(guard)} of {len(pinned)} retained checkers carry their own pin. '
            'Paths are verified for every one of them, pinned or not: a wrong-build '
            'rejection proves the guard and says nothing about relocated input and '
            'output paths.', '']

    out += ['## Cut edges', '',
            '| file | reached from | cut | action |', '| --- | --- | --- | --- |']
    for target, src, key in sorted(cuts):
        out.append(f'| `{target}` | {src} | **{key}** — {CUTS[key]} | {CUT_ACTION[key]} |')

    for title, group in (('Retain', retain), ('Cut', cut), ('Delete', delete)):
        out += ['', f'## {title} ({len(group)})', '', '| file | reason |', '| --- | --- |']
        for p in sorted(group):
            kind, why = reason[p]
            why = f'**{why}** — {CUTS[why]}' if kind == 'cut' else why
            out.append(f'| `{p}` | {why} |')
    path.write_text('\n'.join(out) + '\n', encoding='utf-8')


if __name__ == '__main__':
    sys.exit(main())
