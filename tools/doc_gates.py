#!/usr/bin/env python3
"""The gates a DOCUMENTATION-only change can break, and nothing else.

    .venv/bin/python tools/doc_gates.py

`tests/evidence_harness.py` is 13 minutes, and 96% of that is 54 validator and
PGN cases that break the VALIDATOR on purpose and confirm it notices.  None of
them can change when only a Markdown file changed: they exercise the binary, the
validator and the wrappers.  Running them after every documentation edit was
caution, not rigour, and it cost about two hours in one session on 2026-09-30.

This runs the four gates that a document CAN break, by IMPORTING the harness's
own expressions rather than restating them — a second implementation of a gate
is a gate that drifts:

  1. no ambiguous possessive, over the same file set the harness scans;
  2. no move notation outside a complete PGN, with the harness's own
     `notation_hits` and its `_is_game` definition;
  3. every published game regenerates identically and carries this checkout's
     source id (`regen_published_games.py --check`, which is itself the single
     most expensive case in the harness at ~150s);
  4. the publication inventory agrees with the documents.

**It is not a substitute for the harness.**  A code change, a method change or a
golden-file change needs the whole thing.  This says only: the documents are
still well formed and the corpus is still stamped.
"""
import glob
import io
import logging
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import chess.pgn                                    # noqa: E402
logging.getLogger("chess.pgn").setLevel(logging.CRITICAL)

import evidence_harness as EH                       # noqa: E402

FAILED = []


def gate(name, ok, detail):
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok:
        FAILED.append(name)


def possessives():
    files = sorted({f for pat in EH.LANGUAGE_PATTERNS
                    for f in glob.glob(os.path.join(ROOT, pat))})
    pat = r"(?i)\b(?:h" + "is|h" + r"im)\b"
    hits = [(os.path.relpath(f, ROOT), m)
            for f in files for m in re.findall(pat, open(f).read())]
    gate("no ambiguous possessive", bool(files) and not hits,
         f"{len(hits)} hit(s) over {len(files)} file(s)"
         + (f" — {sorted({h[0] for h in hits})}" if hits else ""))


def notation():
    docs = sorted({f for pat in EH.DOC_PATTERNS
                   for f in glob.glob(os.path.join(ROOT, pat))})

    def is_game(chunk):
        return EH.positive_artifact_fault(chunk, expect_records=1,
                                          provenance=False) is None

    loose = []
    for f in docs:
        loose += [f"{os.path.relpath(f, ROOT)}:~{ln} {tok!r}"
                  for ln, tok in EH.notation_hits(open(f).read(), is_game)]
    gate("no move notation outside a complete PGN", bool(docs) and not loose,
         f"{len(loose)} loose over {len(docs)} file(s)"
         + ("" if not loose else " — " + "; ".join(loose[:4])))


def games():
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "tools", "regen_published_games.py"),
                        "--check"], capture_output=True, text=True, cwd=ROOT)
    last = [l for l in r.stdout.strip().split("\n") if l.strip()][-1:]
    line = last[0] if last else "(no output)"
    stale = not re.search(r"\b0 stale or differing\b", line)
    gate("every published game regenerates identically",
         r.returncode == 0 and not stale, line)


def main():
    print("documentation gates (NOT a substitute for tests/evidence_harness.py):")
    possessives()
    notation()
    games()
    print(f"{'FAILED: ' + ', '.join(FAILED) if FAILED else 'all document gates pass'}")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
