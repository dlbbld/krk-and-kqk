#!/usr/bin/env python3
"""Check local Markdown links, and that nothing permanent depends on the exchange
folder. This does not verify methods or measurements.

Three gates:

1. **Links resolve.** Every relative Markdown link in the governing documents
   points at a file that exists.
2. **No dependency on the exchange folder.** The exchange folder is the
   throwaway correspondence between two assistants; anything that must outlive a
   round is extracted first. Naming the folder in prose is allowed -- `AGENTS.md`
   has to describe it -- but a link or path to a *file* inside it is a dependency
   and fails.

   The second gate is enforced against a **backlog** in
   `tools/exchange-dependency-backlog.txt`, listing the references that still
   exist while the restructure is in progress. A reference not in the backlog
   fails at once, so no new dependency can be added; a backlog entry that no
   longer matches anything also fails, so the list cannot rot. The backlog
   shrinks to empty as the restructure proceeds, and then the gate is absolute.

3. **Shared vocabulary.** The separate definition inventory checks the master
   glossary against each method and its instruction-only export, including
   dependencies, table rows, declared scopes and branch structure. This is
   a consistency check, not semantic proof or a discoverer of new terms.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

# The documents that govern the project. Both gates apply to all of them.
GOVERNING = ['README.md', 'kbbk/README.md', 'uci/README.md', 'AGENTS.md', 'CLAUDE.md', 'PROJECT_DNA.md', 'TASKS.md',
             'RELEASING.md', 'CHANGELOG.md', 'publication-readiness.md']
# Trees whose Markdown is also governed, when they exist.
GOVERNED_TREES = ['docs', 'decisions']
# Trees searched for dependencies on the exchange folder, Markdown or not.
CODE_TREES = ['tools', 'tests', 'src', 'kbbk/src', 'kbbk/tests', 'uci/kbbk/src', 'uci/kbbk/tests']
# Build and project configuration at the root, searched for the same reason.
CODE_FILES = ['Cargo.toml', 'Cargo.lock', 'kbbk/Cargo.toml', 'kbbk/Cargo.lock',
              'uci/kbbk/Cargo.toml', 'uci/kbbk/Cargo.lock']

# The exchange folder, and the only references to it that are not dependencies.
EXCHANGE = 'review-process'
ALLOWED = re.compile(
    rf'^{EXCHANGE}/(review|feedback)/?$'       # the two current folders themselves
)
BACKLOG = ROOT / 'tools/exchange-dependency-backlog.txt'


def backlog():
    """References that still exist while the restructure runs; shrinks to empty."""
    if not BACKLOG.exists():
        return set()
    return {line.strip() for line in BACKLOG.read_text(encoding='utf-8').splitlines()
            if line.strip() and not line.startswith('#')}


def governed_documents():
    paths = [ROOT / name for name in GOVERNING]
    for tree in GOVERNED_TREES:
        paths += sorted((ROOT / tree).rglob('*.md'))
    return [p for p in paths if p.exists()]


# Evidence is a historical record: command transcripts, recorded input lists and
# the restructure manifest legitimately name paths that no longer exist, and
# rewriting them would falsify what was run. Evidence is link-checked but never
# scanned for dependencies.
EVIDENCE = 'decisions/evidence'


def searched_files():
    paths = governed_documents()
    for tree in CODE_TREES:
        paths += sorted(p for p in (ROOT / tree).rglob('*')
                        if p.is_file() and p.suffix in {'.py', '.txt', '.md', '.toml', '.rs'})
    paths += [ROOT / name for name in CODE_FILES if (ROOT / name).exists()]
    # These name exchange paths by design: this script, the backlog, and the
    # negative-control tests whose fixtures are exactly such paths.
    exempt = {Path(__file__).resolve(), BACKLOG.resolve(),
              (ROOT / 'tests/test_doc_gates.py').resolve()}
    out, seen = [], set()
    for path in paths:
        resolved = path.resolve()
        if resolved in seen or resolved in exempt:
            continue
        if (ROOT / EVIDENCE).resolve() in resolved.parents:
            continue
        seen.add(resolved)
        out.append(path)
    return out


def check_links(documents):
    failed = []
    for path in documents:
        text = re.sub(r'```.*?```', '', path.read_text(encoding='utf-8'), flags=re.S)
        for target in re.findall(r'\]\(([^)]+)\)', text):
            target = target.split('#', 1)[0]
            if not target or ':' in target:
                continue
            if not (path.parent / target).exists():
                failed.append(f'{path.relative_to(ROOT)}: {target}')
    return failed


# Four ways this project writes a path, all of which must be caught:
#   ROOT / "review-process/review/x.md"         one literal
#   ROOT / "review-process" / "review" / "x"    segments joined by the / operator
#   ROOT / "review-process"                     the same join wrapped across lines
#        / "review" / "x.md"
#   Path(r"review-process\review\x.md")         Windows separators
# normalise() folds the others into the first. `\s` matches newlines, so the
# join is collapsed across lines too, and the returned map keeps each surviving
# character's original line number so findings still cite the right line.
# A path assembled from a variable cannot be seen by a static check; AGENTS.md
# states that limitation rather than claiming every expressible form is caught.
JOINED = re.compile(r"[\"']\s*/\s*[\"']")


def normalise(text):
    """Fold separator spellings and literal joins, across lines, into one form.

    Returns the folded text and a list giving the original line number of each
    character in it.
    """
    text = text.replace('\\', '/')          # same length, so positions hold
    lines = []
    number = 1
    for character in text:
        lines.append(number)
        if character == '\n':
            number += 1
    while True:
        match = JOINED.search(text)
        if not match:
            return text, lines
        start, end = match.span()
        text = text[:start] + '/' + text[end:]
        lines = lines[:start] + [lines[start]] + lines[end:]


def check_exchange_dependencies(files):
    """A path into the exchange folder naming a file is a dependency, and fails."""
    # Only the current exchange folder. The pre-2026-10-14 `review/` folder no
    # longer exists, so naming it is history, not a dependency.
    pattern = re.compile(rf'\b({EXCHANGE})/[A-Za-z0-9._/-]+')
    failed = []
    for path in files:
        try:
            text = path.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        folded, line_of = normalise(text)
        for match in pattern.finditer(folded):
            reference = match.group(0).rstrip('.,;:)`\'"')
            if ALLOWED.match(reference):
                continue
            number = line_of[match.start()] if match.start() < len(line_of) else 1
            failed.append(f'{path.relative_to(ROOT)}:{number}: {reference}')
    return failed


def main():
    documents = governed_documents()
    broken = check_links(documents)
    if broken:
        sys.exit('Missing document links:\n  ' + '\n  '.join(broken))

    found = set(check_exchange_dependencies(searched_files()))
    known = backlog()
    new = sorted(found - known)
    if new:
        sys.exit(f'New dependencies on the throwaway exchange folder ({len(new)}).\n'
                 f'Extract what must outlive the round, then drop the reference:\n  '
                 + '\n  '.join(new))
    stale = sorted(known - found)
    if stale:
        sys.exit(f'{len(stale)} backlog entries no longer exist. Remove them from '
                 f'{BACKLOG.relative_to(ROOT)}:\n  ' + '\n  '.join(stale))

    from glossary_gate import check_glossary
    glossary_problems = check_glossary()
    if glossary_problems:
        sys.exit('Shared glossary gate:\n  ' + '\n  '.join(glossary_problems))

    remaining = f'{len(found)} known dependencies remain' if found else \
                f'nothing depends on {EXCHANGE}/'
    print(f'Local links in {len(documents)} governing documents resolve, '
          f'and {remaining}.')


if __name__ == '__main__':
    main()
