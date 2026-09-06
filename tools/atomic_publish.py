#!/usr/bin/env python3
"""Publish a set of files as ONE recoverable transaction.

Two publications in this repository wrote their files one after another and
called the result atomic.  The evidence harness wrote the case inventory in
place and then the guard manifest in place, so a failure between them left one
new and one old with no way back.  The publication tool staged its documents
properly but appended each temporary and backup path to its recovery list only
AFTER the write that created it returned, so a partial write left a file the
recovery list did not know about — and its rollback was a fail-fast loop, so
one failed restore abandoned the remaining destinations and the cleanup then
deleted their backups.  (Codex review 29, P2-2 and P2-3.)

The rules this encodes, each paid for by one of those defects:

  * register a path BEFORE opening it, so a partial write is still ours;
  * stage and back up EVERY destination before replacing any of them;
  * roll back best effort across all entries — one failed restore must never
    abandon the rest;
  * never delete a backup that did not restore successfully;
  * leave a journal naming every path while destinations are open, and refuse
    to publish over a journal an earlier run left behind.

    from atomic_publish import publish
    problems = publish({path: text, ...})
    if problems: ...            # nothing was published; the set is unchanged

`hook(stage, path)` is the fault-injection seam the committed fixtures use;
production callers leave it None.
"""
import os

JOURNAL = ".publish-journal"


def _journal_path(paths, journal):
    if journal is not None:
        return journal
    return os.path.join(os.path.dirname(os.path.abspath(sorted(paths)[0])), JOURNAL)


def publish(files, tmp=".pub-tmp", bak=".pub-bak", hook=None, journal=None):
    """Write `{path: text}` as one transaction.  Returns a list of problems.

    An empty list means every destination now holds its new content.  A
    non-empty list means the set was restored to what it was, unless a problem
    says otherwise — a restore that itself failed is reported by name, and its
    backup is left on disk.
    """
    if not files:
        return []
    jpath = _journal_path(files, journal)
    if os.path.exists(jpath):
        return [f"an earlier publication left {jpath}; resolve it by hand "
                f"before publishing again"]

    staged, backed, done, kept = [], [], [], []
    problems = []

    def _h(stage, path):
        if hook is not None:
            hook(stage, path)

    try:
        with open(jpath, "w") as j:
            j.write("# paths this publication has open; delete only after the\n"
                    "# set below is known consistent\n")
            for path in sorted(files):
                j.write(f"{path}\n{path}{tmp}\n{path}{bak}\n")
        for path, text in sorted(files.items()):
            staged.append(path + tmp)        # registered BEFORE the open
            _h("stage", path)
            with open(path + tmp, "w") as f:
                f.write(text)
        for path in sorted(files):
            if not os.path.exists(path):
                backed.append((path, None))  # nothing to restore, only to remove
                continue
            backed.append((path, path + bak))
            _h("backup", path)
            with open(path) as src, open(path + bak, "w") as dst:
                dst.write(src.read())
        for path in sorted(files):
            _h("forward", path)
            os.replace(path + tmp, path)
            done.append(path)
    except Exception as exc:                 # noqa: BLE001 — any failure rolls back
        problems.append(f"{type(exc).__name__}: {exc}")
        for path, b in backed:
            if path not in done:
                continue
            try:
                _h("rollback", path)
                if b is None:
                    os.remove(path)
                else:
                    os.replace(b, path)      # a successful restore consumes it
            except Exception as exc2:        # noqa: BLE001 — best effort, keep going
                problems.append(f"could not restore {path}: "
                                f"{type(exc2).__name__}: {exc2}")
                if b is not None:
                    kept.append(b)           # never delete a backup that did not restore
    finally:
        for t in staged:
            if os.path.exists(t):
                try:
                    os.remove(t)
                except OSError as exc3:
                    problems.append(f"could not remove {t}: {exc3}")
        for _, b in backed:
            if b is None or b in kept or not os.path.exists(b):
                continue
            try:
                os.remove(b)
            except OSError as exc4:
                problems.append(f"could not remove {b}: {exc4}")
        if not kept:
            try:
                os.remove(jpath)
            except OSError:
                pass
    if kept:
        problems.append(f"{len(kept)} backup(s) kept because their restore "
                        f"failed: {sorted(kept)}; the journal at {jpath} is "
                        f"left in place")
    return problems
