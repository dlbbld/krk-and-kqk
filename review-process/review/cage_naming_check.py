#!/usr/bin/env python3
"""Facts behind the cage naming proposal, written from the method documents.

Enumerates every placement of our king, our piece and Black's king on distinct
squares with the kings not adjacent, and compares definitions that the
proposal renames or merges. It also compares the finishing tables as text.
"""

import itertools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "methods"


def sq(name):
    return (ord(name[0]) - 97, int(name[1]) - 1)


def name(s):
    return "abcdefgh"[s[0]] + str(s[1] + 1)


def tables(doc):
    """Rows (corner, lock, support, mating) per table caption."""
    text = (DOCS / doc).read_text()
    out, caption = {}, "single"
    for line in text.splitlines():
        if line.startswith("Table for a"):
            caption = line.rstrip(":")
        m = re.match(r"\| ([a-h][18]) \| ([a-h][1-8]) \| ([a-h][1-8]) \| ([a-h][1-8]) \|", line)
        if m:
            out.setdefault(caption, []).append(m.groups())
    return out


def block(piece, corner):
    fs = range(min(piece[0], corner[0]), max(piece[0], corner[0]) + 1)
    rs = range(min(piece[1], corner[1]), max(piece[1], corner[1]) + 1)
    return fs, rs


def in_block(s, piece, corner):
    fs, rs = block(piece, corner)
    return s[0] in fs and s[1] in rs


CORNERS = [(0, 0), (7, 0), (0, 7), (7, 7)]


def quarter_cage(wk, p, bk):
    """KQK quarter-board / knight approach / KRK quarter-board 'Cage'."""
    for c in CORNERS:
        if in_block(bk, p, c) and bk[0] != p[0] and bk[1] != p[1] and not in_block(wk, p, c):
            return c
    return None


def corner_rectangle_outside(wk, p, c):
    """KQK half-board: outside if beyond either queen line, away from the corner."""
    beyond_file = (wk[0] - p[0]) * (c[0] - p[0]) < 0
    beyond_rank = (wk[1] - p[1]) * (c[1] - p[1]) < 0
    return beyond_file or beyond_rank


def interior(p, c):
    return abs(c[0] - p[0]), abs(c[1] - p[1])  # interior files, interior ranks


def main():
    report = {}

    # E1: KRK quarter-board rank/file cage equals "exactly one interior rank/file".
    e1 = {"rank": [0, 0], "file": [0, 0], "differences": 0}
    # E2: KQK half-board final cage equals the quarter-type final cage.
    # Since 2026-10-25 all three queen methods have one corner-level table.
    half_rows = tables("kqk-half-board-method.md")["single"]
    q_rows = tables("kqk-quarter-board-method.md")["single"]
    k_rows = tables("kqk-knight-approach-method.md")["single"]
    report["E5 the three queen tables are identical"] = half_rows == q_rows == k_rows
    half_lock = {}
    for c, l, _, _ in half_rows:
        half_lock.setdefault(sq(c), set()).add(sq(l))
    # A one-rank cage's lock square is the corner's lock on the queen's rank;
    # a one-file cage's the one on the queen's file.
    rank_lock = {c: next(l for l in ls if abs(l[1] - c[1]) == 1) for c, ls in half_lock.items()}
    file_lock = {c: next(l for l in ls if abs(l[0] - c[0]) == 1) for c, ls in half_lock.items()}

    e2 = {"half final": 0, "quarter final": 0, "differences": 0,
          "proposed wording": 0, "proposed wording differences": 0}
    e4 = {"cage by quarter definition": 0, "cage by corner rectangle wording": 0, "differences": 0}
    e3 = {"KRK final cage": 0, "quarter-type final cage with a rook": 0, "both": 0}
    placements = 0
    for wk, p, bk in itertools.permutations([(f, r) for f in range(8) for r in range(8)], 3):
        if max(abs(wk[0] - bk[0]), abs(wk[1] - bk[1])) <= 1:
            continue
        placements += 1
        c = quarter_cage(wk, p, bk)

        # E4: corner rectangle wording of KQK half-board defines the same block.
        c_half = None
        for cc in CORNERS:
            if (in_block(bk, p, cc) and bk[0] != p[0] and bk[1] != p[1]
                    and corner_rectangle_outside(wk, p, cc)):
                c_half = cc
        e4["cage by quarter definition"] += c is not None
        e4["cage by corner rectangle wording"] += c_half is not None
        e4["differences"] += c != c_half

        fi, ri = interior(p, c) if c else (None, None)
        # E1
        if c:
            krk_rank = c[1] in (0, 7) and abs(p[1] - c[1]) == 1
            krk_file = c[0] in (0, 7) and abs(p[0] - c[0]) == 1
            e1["rank"][0] += krk_rank
            e1["rank"][1] += ri == 1
            e1["file"][0] += krk_file
            e1["file"][1] += fi == 1
            e1["differences"] += (krk_rank != (ri == 1)) + (krk_file != (fi == 1))

        # E2
        quarter_final = bool(c) and ((ri == 1 and p == rank_lock[c]) or (fi == 1 and p == file_lock[c]))
        half_final = any(
            p in half_lock[cc] and in_block(bk, p, cc) and bk[0] != p[0] and bk[1] != p[1]
            and corner_rectangle_outside(wk, p, cc) for cc in CORNERS)
        e2["half final"] += half_final
        e2["quarter final"] += quarter_final
        e2["differences"] += half_final != quarter_final
        # Proposed shared wording: a quarter cage with our queen on a cage lock
        # square of its corner (either row of the corner).
        proposed = bool(c) and p in half_lock[c]
        e2["proposed wording"] += proposed
        e2["proposed wording differences"] += proposed != quarter_final

        # E3: KRK quarter-board final cage against the KQK picture with a rook.
        krk_final = False
        if c:
            inf = 1 if c[0] == 0 else -1
            inr = 1 if c[1] == 0 else -1
            if ri == 1 and p == (c[0] + 2 * inf, c[1] + inr) and wk == (c[0] + inf, c[1] + 2 * inr) \
                    and bk in {c, (c[0] + inf, c[1])}:
                krk_final = True
            if fi == 1 and p == (c[0] + inf, c[1] + 2 * inr) and wk == (c[0] + 2 * inf, c[1] + inr) \
                    and bk in {c, (c[0], c[1] + inr)}:
                krk_final = True
        e3["KRK final cage"] += krk_final
        e3["quarter-type final cage with a rook"] += quarter_final
        e3["both"] += krk_final and quarter_final

    report["placements"] = placements
    report["E1 KRK quarter rank/file cage vs one interior rank/file"] = e1
    report["E2 KQK half-board final cage vs quarter-type final cage"] = e2
    report["E3 KRK quarter-board final cage vs quarter-type final cage"] = e3
    report["E4 quarter cage vs KQK half-board corner rectangle"] = e4
    print(json.dumps(report, indent=1))
    ok = (e1["differences"] == 0 and e2["differences"] == 0
          and e2["proposed wording differences"] == 0 and e4["differences"] == 0
          and e3["both"] == 0 and all(v for k, v in report.items() if k.startswith("E5")))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
