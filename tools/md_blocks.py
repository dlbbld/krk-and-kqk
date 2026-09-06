#!/usr/bin/env python3
"""ONE Markdown fence parser, shared by the publication tool and the harness.

There were two, and they recognised different subsets.  The publication parser
accepted only a triple-backtick fence whose optional info string was lower-case
alphabetic and whose very next line began with `[Event`, so an upper-case `PGN`
tag, an info string with two words, a tilde fence, or a blank line before the
first header all made a real published game INVISIBLE to publication — while
the harness's notation gate, using its own expression, read the same block as
loose prose.  A game the corpus can hide from one gate and trip the other is
the worst of both.  (Codex review 29, P2-6.)

This follows the fence structure Markdown actually specifies: three or more
backticks or tildes, indented no more than three spaces, closed by a line of at
least as many of the same character; a backtick fence's info string may not
contain a backtick.
"""
import re

_OPEN = re.compile(r"^(?P<ind>[ ]{0,3})(?P<fence>`{3,}|~{3,})(?P<info>[^\n]*)$",
                   re.M)


def fenced_blocks(text):
    """(content_start, content_end, indent, info) for every fenced block.

    `content_end` is the offset just past the last content character, so
    `text[content_start:content_end]` is the block body without its fences.
    An unclosed fence runs to the end of the document, which is what a reader
    sees too.
    """
    out, pos = [], 0
    while True:
        m = _OPEN.search(text, pos)
        if not m:
            return out
        ch, n = m.group("fence")[0], len(m.group("fence"))
        info = m.group("info")
        if ch == "`" and "`" in info:
            pos = m.end()                    # an inline-code run, not a fence
            continue
        cstart = min(m.end() + 1, len(text))
        close = re.compile(r"^[ ]{0,3}" + re.escape(ch) + "{" + str(n) + r",}[ \t]*$",
                           re.M)
        c = close.search(text, cstart)
        cend = (c.start() - 1) if c else len(text)
        out.append((cstart, max(cstart, cend), m.group("ind"), info.strip()))
        pos = c.end() if c else len(text)


_INDENTED = re.compile(r"^ {4}\[Event ", re.M)


def game_blocks(text):
    """(start, end, indent) for every PGN game block, fenced or indented.

    `start` is the offset of the record's own `[Event` — leading blank lines
    inside a fence belong to the fence, not to the record.
    """
    out = []
    for cstart, cend, ind, _info in fenced_blocks(text):
        body = text[cstart:cend]
        lead = re.match(r"(?:[ \t]*\n)*", body).end()
        s = cstart + lead
        if text[s:].startswith(ind + "[Event "):
            out.append((s + len(ind), cend, ind))
    for m in _INDENTED.finditer(text):
        i = m.start()
        lines = text[i:].split("\n")
        for k, ln in enumerate(lines):
            st = ln.strip()
            if st.endswith("1-0") or st.endswith(" *") or st == "*":
                out.append((i, i + sum(len(x) + 1 for x in lines[:k + 1]) - 1,
                            "    "))
                break
    return sorted(out)
