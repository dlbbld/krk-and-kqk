"""Sync the KRK quarter-board book's phase-three quotations with its method."""

import argparse
import html
import os
from pathlib import Path
import re
import sys
import tempfile


METHODS = Path(__file__).resolve().parents[1] / "docs" / "methods"
SOURCE = METHODS / "krk-quarter-board-method.md"
BOOK = METHODS / "book" / "krk-quarter-board-method-book.html"
LESSON_TARGETS = {
    "3.1": "shrink",
    "3.2": "paired",
    "3.3": "approach-shrink-target",
    "3.4": "wait",
    "phase four": "chapter-target",
}
REQUIRED_BLOCKS = (
    "phase-entry", "targets-check", "3.1", "3.2", "3.3", "3.4", "asterisk",
    "Quarter cage", "Valid quarter cage", "Square guarded by our king",
    "Quarter cage size", "One-rank quarter cage", "One-file quarter cage",
    "One-line quarter cage", "King shrink targets",
    "King distance (Chebyshev distance)", "Opposition",
)
BLOCK = re.compile(
    r"(?P<open><!-- formal:(?P<view>lesson|reference) (?P<key>[^<>\r\n]+?) -->)"
    r"(?P<body>.*?)(?P<close><!-- /formal -->)",
    re.DOTALL,
)


def section(text, heading, following):
    start = text.index(heading + "\n") + len(heading) + 1
    return text[start:text.index(following + "\n", start)].strip()


def excerpts(markdown):
    definitions = section(markdown, "## Definitions", "## How to follow the instructions")
    blocks = {}
    for paragraph in definitions.split("\n\n"):
        term = re.match(r"^\*\*([^*]+)\.\*\* ", paragraph)
        if term:
            blocks[term[1]] = paragraph

    overview = section(markdown, "## How to follow the instructions", "## Playing instructions")
    asterisk = [p for p in overview.split("\n\n") if p.startswith("An instruction marked (*)")]
    if len(asterisk) != 1:
        raise ValueError("Expected one paragraph defining the asterisk")
    blocks["asterisk"] = asterisk[0]

    instructions = section(markdown, "## Playing instructions", "## Explanations")
    phase = section(
        instructions, "### Phase three: reduce the quarter cage to one line",
        "### Phase four: build the target cage",
    )
    rules, note = phase.split("\n\n**Note:** ", 1)
    blocks["shrink-note"] = "**Note:** " + note
    intro, *items = re.split(r"(?m)^- (?=\*\*3\.)", rules)
    entry, exit_state, targets = intro.strip().split("\n\n")
    blocks["phase-entry"] = entry + "\n\n" + exit_state
    blocks["targets-check"] = targets
    if len(items) != 4:
        raise ValueError("Expected four rules in phase three")
    for number, item in enumerate(items, 1):
        key = f"3.{number}"
        if not item.startswith(f"**{key} "):
            raise ValueError(f"Expected phase-three rule {key}")
        blocks[key] = item.strip()
    return blocks


def inline(markdown, view):
    def link(match):
        label = match[0]
        target = LESSON_TARGETS[label]
        if view == "reference":
            target = "guide-phase-4" if label == "phase four" else "guide-" + label.replace(".", "-")
        return f'<a href="#{target}">{label}</a>'

    parts = re.split(r"(\*\*.+?\*\*)", " ".join(markdown.split()))
    rendered = []
    for part in parts:
        if part.startswith("**"):
            rendered.append("<strong>" + html.escape(part[2:-2], quote=False) + "</strong>")
        else:
            rendered.append(re.sub(r"\b(?:3\.[1-4]|phase four)\b", link, html.escape(part, quote=False)))
    return "".join(rendered)


def render(markdown, view, key):
    result = []
    for paragraph in markdown.split("\n\n"):
        if not paragraph.lstrip().startswith("1. "):
            result.append(f"<p>{inline(paragraph, view)}</p>")
            continue
        steps = re.split(r"(?m)^[ \t]*\d+\. ", paragraph)[1:]
        if key != "3.2" or len(steps) != 2:
            raise ValueError(f"Unexpected numbered steps in {key}")
        result.append("<ol>")
        for step, piece in zip(steps, ("king", "rook")):
            anchor = f' id="guide-3-2-{piece}"' if view == "reference" else ""
            result.append(f"  <li{anchor}>{inline(step, view)}</li>")
        result.append("</ol>")
    return "\n".join(result)


def synchronized(book, blocks):
    found = set()
    stale = []

    def replace(match):
        view, key = match["view"], match["key"]
        if (view, key) in found or key not in blocks:
            raise ValueError(f"Duplicate or unknown formal block: {view} {key}")
        found.add((view, key))
        newline = "\r\n" if match["body"].startswith("\r\n") else "\n"
        content = newline + render(blocks[key], view, key).replace("\n", newline) + newline
        if content != match["body"]:
            stale.append(f"{view} {key}")
        return match["open"] + content + match["close"]

    updated = BLOCK.sub(replace, book)
    if len(found) != book.count("<!-- formal:") or len(found) != book.count("<!-- /formal -->"):
        raise ValueError("Unmatched or malformed formal block markers")
    for view in ("lesson", "reference"):
        for key in REQUIRED_BLOCKS:
            if (view, key) not in found:
                raise ValueError(f"Missing formal block: {view} {key}")
    return updated, stale


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="replace stale quotations in the book")
    mode.add_argument("--check", action="store_true", help="report stale quotations (default)")
    args = parser.parse_args()
    try:
        book = BOOK.read_bytes().decode("utf-8")
        updated, stale = synchronized(book, excerpts(SOURCE.read_text(encoding="utf-8")))
        if stale and not args.write:
            print("Stale formal quotations: " + ", ".join(stale), file=sys.stderr)
            return 1
        if stale:
            temp = tempfile.NamedTemporaryFile(dir=BOOK.parent, delete=False)
            path = Path(temp.name)
            try:
                with temp:
                    temp.write(updated.encode("utf-8"))
                path.chmod(BOOK.stat().st_mode)
                os.replace(path, BOOK)
            finally:
                path.unlink(missing_ok=True)
    except (OSError, ValueError) as error:
        print(f"Cannot synchronize phase three: {error}", file=sys.stderr)
        return 1
    print("Phase-three quotations updated." if stale else "Phase-three quotations match the method.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
