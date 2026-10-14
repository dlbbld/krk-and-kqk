"""Map runtime identities to retained Git commits, using each tree's source list.

Requires a full clone. This maps the library runtime source list from
66708ec onward, not the earlier standalone kqk_daniel identity (including the
separate executable identity through cd33555). Trees without the library source
list are reported as skipped. This is not a complete history of every executable
identity.

This is a read-only provenance check, not a method measurement. A missing match
means no matching library tree was found in the covered reachable history; it
cannot rule out an external archive or dangling Git object. Output defaults to
ignored target/.
"""
import argparse
import ast
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def scan():
    cache = {}
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT)
    def blob(identity):
        if identity not in cache:
            cache[identity] = git('cat-file', 'blob', identity)
        return cache[identity]
    if git('rev-parse', '--is-shallow-repository').decode().strip() == 'true':
        raise SystemExit('Source history requires a full clone. Run git fetch --unshallow '
                         'before scanning; a shallow clone cannot establish missing sources.')
    identities, skipped, list_mismatches = defaultdict(list), [], []
    commits = git('rev-list', '--all').decode().splitlines()
    for commit in commits:
        tree = {row.split('\t', 1)[1]: row.split()[2]
                for row in git('ls-tree', '-r', commit).decode().splitlines()}
        paths = None
        if 'tools/method_tools.py' in tree:
            module = ast.parse(blob(tree['tools/method_tools.py']).decode('utf-8-sig'))
            for node in module.body:
                if isinstance(node, ast.Assign) and any(
                        isinstance(t, ast.Name) and t.id == 'SOURCE_FILES' for t in node.targets):
                    paths = ast.literal_eval(node.value)
                    break
        if 'src/lib.rs' in tree:
            included = ['src/' + p for p in re.findall(
                r'include_str!\("([^"]+)"\)', blob(tree['src/lib.rs']).decode())]
            if included:
                if paths is not None and list(paths) != included:
                    list_mismatches.append(commit)
                paths = included
        if not paths or any(p not in tree for p in paths):
            skipped.append(commit)
            continue
        value = 0xcbf29ce484222325
        for path in paths:
            for byte in blob(tree[path]).replace(b'\r\n', b'\n'):
                value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
        identities[f'{value:016x}'].append(commit)
    references = defaultdict(list)
    documents = list((ROOT / 'decisions').glob('*.md')) + [ROOT / 'docs/implementation.md']
    for path in documents:
        for identity in set(re.findall(r'(?<![0-9a-f])[0-9a-f]{16}(?![0-9a-f])',
                                      path.read_text(encoding='utf-8'))):
            references[identity].append(path.relative_to(ROOT).as_posix())
    return {'scanned_head': git('rev-parse', 'HEAD').decode().strip(),
            'commits_scanned': len(commits), 'skipped_without_source_list': skipped,
            'python_rust_source_list_mismatches': list_mismatches,
            'identity_commits': dict(sorted(identities.items())),
            'unmatched_references': {k: sorted(v) for k, v in sorted(references.items())
                                     if k not in identities}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'target/source-history.json')
    args = parser.parse_args()
    result = scan()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(f"{result['commits_scanned']} commits; {len(result['identity_commits'])} identities; "
          f"{len(result['unmatched_references'])} unmatched referenced identities")


if __name__ == '__main__':
    main()
