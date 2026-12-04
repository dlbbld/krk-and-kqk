"""Sync the formal quotations in the KRK quarter-board book with its method."""

import argparse
from collections import Counter
import html
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import sys
import tempfile


METHODS = Path(__file__).resolve().parents[1] / "docs" / "methods"
SOURCE = METHODS / "krk-quarter-board-method.md"
BOOK = METHODS / "book" / "krk-quarter-board-method-book.html"
PHASES = {"one": "connect", "two": "build", "three": "chapter-play",
          "four": "chapter-target", "five": "finish"}
RULE_NUMBER = r"[1-5]\.[RF]?[1-9]\d*"
SHRINK_TARGET_RULES = ("3.2", "3.3")
BLOCK = re.compile(
    r"(?P<open><!-- formal:(?P<view>front|overview|lesson|reference) (?P<key>[^<>\r\n]+?) -->)"
    r"(?P<body>.*?)(?P<close><!-- /formal -->)",
    re.DOTALL,
)


def section(text, heading, following):
    start = text.index(heading + "\n") + len(heading) + 1
    return text[start:text.index(following + "\n", start)].strip()


def phase_blocks(number, body):
    """Split at top-level instructions, retaining all text between them."""
    current = f"phase-{number}-entry"
    lines = []
    for line in body.splitlines():
        rule = re.match(rf"^- \*\*({RULE_NUMBER}) ", line)
        if rule:
            key = rule[1]
            line = line[2:]
        elif line.startswith("**For a one-rank quarter cage, follow "):
            key = f"phase-{number}-rank"
        elif line.startswith("**Otherwise,") and "follow " in line:
            key = f"phase-{number}-file"
        elif line.startswith("Before checking rules "):
            key = "targets-check"
        elif line.startswith("**Note:**") and number in (2, 3):
            key = "phase-2-note" if number == 2 else "shrink-note"
        else:
            lines.append(line)
            continue
        yield current, "\n".join(lines).strip()
        current, lines = key, [line]
    yield current, "\n".join(lines).strip()


def excerpts(markdown):
    definitions = section(markdown, "## Definitions", "## How to follow the instructions")
    overview = section(markdown, "## How to follow the instructions", "## Playing instructions")
    asterisk, = [p for p in overview.split("\n\n") if p.startswith("An instruction marked (*)")]
    blocks = {"definitions": definitions, "asterisk": asterisk}
    playing = section(markdown, "## Playing instructions", "## Explanations")
    phases, corner = playing.split("\n### Rare corner start mate\n", 1)
    items = re.split(r"(?m)^### (Phase \w+: [^\n]+)\n", phases)
    title, _, introduction = items[0].strip().partition("\n\n")
    if title != "### How this is organized" or not introduction:
        raise ValueError("Expected the phase introduction before phase one")
    phase_titles = items[1::2]
    if [title.partition(":")[0] for title in phase_titles] != [f"Phase {word}" for word in PHASES]:
        raise ValueError("Expected the five phase headings from the quarter-board method")
    blocks["organization"] = introduction
    overviews = {}
    for number, body in enumerate(items[2::2], 1):
        passages = list(phase_blocks(number, body))
        # The entry is quoted separately at the beginning of the same block.
        overviews[f"phase-{number}"] = [key for key, _ in passages[1:]]
        for key, passage in passages:
            if not passage or key in blocks:
                raise ValueError(f"Empty or duplicate source passage: {key}")
            blocks[key] = passage
    intro, first, second = re.split(r"(?m)(?=^#### [AB]: )", corner)
    second, note = second.split("\n\n**Note:** ", 1)
    blocks.update({"corner-intro": intro.strip(), "corner-file": first.strip(),
                   "corner-rank": second.strip(), "corner-note": "**Note:** " + note.strip()})
    return blocks, overviews, phase_titles


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower().replace("'", "")).strip("-")


def definition_id(term):
    return "def-" + slug(term.split(" (")[0])


def term_links(definitions):
    """Use the first mention of each defined term in a quotation as a lookup link."""
    links = {}
    for term in re.findall(r"(?m)^\*\*([^*\n]+)\.\*\*", definitions):
        label = term.partition(" (")[0].lower()
        links[label] = definition_id(term)
    links["king shrink target"] = links["king shrink targets"]
    links["attacked by black's king"] = links["square attacked by black's king"]
    links["guarded by our king"] = links["square guarded by our king"]
    # "smaller" compares quarter cages by the size defined under Quarter cage size.
    links["smaller"] = links["quarter cage size"]
    return links


class Renderer:
    def __init__(self, definitions, view):
        self.view = view
        self.prefix = "guide-" if view == "reference" else "lesson-"
        self.terms = term_links(definitions)
        words = sorted(self.terms, key=len, reverse=True)
        self.references = re.compile(
            r"\b(?:" + RULE_NUMBER + r"|phase (?:" + "|".join(PHASES)
            + r")|rare corner start mate|" + "|".join(map(re.escape, words)) + r")\b", re.I
        )

    def text(self, text, used_terms, key):
        def link(match):
            label = match[0]
            word = label.lower()
            if re.fullmatch(RULE_NUMBER, label):
                target = self.prefix + slug(label)
            elif word.startswith("phase "):
                name = word.split()[1]
                index = list(PHASES).index(name) + 1
                target = f"guide-phase-{index}" if self.view == "reference" else PHASES[name]
            elif word == "rare corner start mate":
                target = "guide-corner" if self.view == "reference" else "corner"
            else:
                target = self.terms[word]
                if target in used_terms:
                    return html.escape(label, quote=False)
                used_terms.add(target)
            return f'<a href="#{target}">{html.escape(label, quote=False)}</a>'

        if key == "corner-intro":
            return re.sub(r"\b[AB]\b", lambda m: (
                f'<a href="#{self.prefix}corner-{"file" if m[0] == "A" else "rank"}">{m[0]}</a>'
            ), html.escape(text, quote=False))
        return self.references.sub(link, html.escape(text, quote=False))

    def inline(self, markdown, key, used_terms):
        parts = re.split(r"(\*\*.+?\*\*)", " ".join(markdown.split()))
        result = []
        for part in parts:
            bold = part.startswith("**")
            label = part[2:-2] if bold else part
            if self.view == "front" or (bold and not key.endswith(("-rank", "-file"))):
                value = html.escape(label, quote=False)
            else:
                value = self.text(label, used_terms, key)
            if bold and self.view == "overview":
                number = label.partition(" ")[0]
                if re.fullmatch(RULE_NUMBER, number):
                    target = "example-" if number.startswith(("1.", "2.")) else "lesson-"
                    value = f'<a href="#{target}{slug(number)}">{value}</a>'
            result.append(f"<strong>{value}</strong>" if bold else value)
        return "".join(result)

    def anchor(self, suffix):
        return "" if self.view == "overview" else f' id="{self.prefix}{suffix}"'

    def render(self, markdown, key):
        result = []
        used_terms = set()
        for paragraph in markdown.split("\n\n"):
            paragraph = paragraph.strip()
            if key == "organization" and paragraph.startswith("**Tip · "):
                title, body = paragraph[2:].split("**\n", 1)
                result.append(
                    '<aside class="note remember"><svg aria-hidden="true" viewBox="0 0 24 24">'
                    f'<use href="#tip-compass"/></svg><div><b>{html.escape(title)}</b>'
                    f'<p>{self.inline(body, key, used_terms)}</p></div></aside>'
                )
            elif paragraph.startswith("### "):
                result.append(f"<h3>{html.escape(paragraph[4:])}</h3>")
            elif paragraph.startswith("#### "):
                # Under 1.1 the manoeuvre has its own h4, so its two cases are one level lower.
                level = "h5" if self.view == "lesson" else "h4"
                result.append(f'<{level}{self.anchor(key)}>{html.escape(paragraph[5:])}</{level}>')
            elif re.match(r"^(?:1\. |\- )", paragraph):
                result.extend(self.list_items(paragraph, key, used_terms))
            else:
                anchor = ""
                if not result and re.fullmatch(RULE_NUMBER, key):
                    # These lesson links land on the container, before its shared instruction.
                    if self.view != "lesson" or key not in SHRINK_TARGET_RULES:
                        anchor = self.anchor(slug(key))
                if key == "definitions":
                    term = re.match(r"^\*\*([^*]+)\.\*\* ", paragraph)
                    if term:
                        anchor = f' id="{definition_id(term[1])}"'
                result.append(f"<p{anchor}>{self.inline(paragraph, key, used_terms)}</p>")
        return "\n".join(result)

    def list_items(self, paragraph, key, used_terms):
        ordered = paragraph.startswith("1. ")
        marker = r"\d+\. " if ordered else "- "
        items = re.split(r"(?m)^[ \t]*" + marker, paragraph)[1:]
        tag = "ol" if ordered else "ul"
        yield f"<{tag}>"
        for index, item in enumerate(items):
            anchor = ""
            if key == "3.2":
                anchor = ("king", "rook")[index]
            elif key in ("5.R2", "5.F2"):
                anchor = ("wait", "mate")[index]
            elif key in ("corner-file", "corner-rank"):
                anchor = "direct" if len(items) == 1 else ("prepare", "wait", "mate")[index]
            attr = self.anchor(f"{slug(key)}-{anchor}") if anchor else ""
            yield f"  <li{attr}>{self.inline(item, key, used_terms)}</li>"
        yield f"</{tag}>"


class QuotationLinks(HTMLParser):
    """Record where the quotations appear and where their links lead."""

    def __init__(self):
        super().__init__()
        self.sections = []
        self.glossary_seen = False
        self.in_quotation = False
        self.ids = Counter()
        self.targets = set()
        self.reading_order = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids[attrs["id"]] += 1
        if tag == "section":
            self.sections.append(attrs.get("aria-labelledby") or attrs.get("id"))
        href = attrs.get("href", "")
        if self.in_quotation and href.startswith("#"):
            self.targets.add(href[1:])
        if not self.in_quotation:
            if tag == "h2" and attrs.get("id") in PHASES.values():
                self.reading_order.append("phase-heading " + attrs["id"])
            elif tag == "div" and {"phase-overview", "method-excerpt"} <= set(attrs.get("class", "").split()):
                self.reading_order.append("phase-overview")
            else:
                self.reading_order.append(tag)

    def handle_endtag(self, tag):
        if tag == "section" and self.sections:
            self.sections.pop()
        if not self.in_quotation:
            self.reading_order.append("/" + tag)

    def handle_data(self, data):
        if data.strip() and not self.in_quotation:
            self.reading_order.append("text")

    def handle_comment(self, comment):
        marker = comment.strip()
        if marker == "formal:front definitions":
            if "start" not in self.sections or "definitions" not in self.sections:
                raise ValueError("The formal glossary belongs in the opening Definitions section")
            self.glossary_seen = True
        elif marker.startswith(("formal:lesson ", "formal:reference ")) and not self.glossary_seen:
            raise ValueError("The formal glossary must precede the lessons and playing reference")
        if marker.startswith("formal:"):
            self.in_quotation = True
            self.reading_order.append(marker)
        elif marker == "/formal":
            self.in_quotation = False

    def check_phase_openings(self):
        order = self.reading_order
        preceding = -1
        for number, heading in enumerate(PHASES.values(), 1):
            start = order.index("phase-heading " + heading)
            content = order.index("/h2", start) + 1
            expected = ["phase-overview", f"formal:lesson phase-{number}-entry",
                        f"formal:overview phase-{number}", "/div"]
            if start <= preceding or order[content:content + len(expected)] != expected:
                raise ValueError(f"Expected the complete phase {number} block immediately after its heading")
            preceding = start
        corner = order.index("formal:lesson corner-intro")
        manoeuvre = ["phase-overview", "formal:lesson corner-intro", "formal:lesson corner-file",
                     "formal:lesson corner-rank", "formal:lesson corner-note", "/div"]
        first_board = order.index("figure", order.index("phase-heading " + PHASES["one"]))
        if (order[corner - 1:corner - 1 + len(manoeuvre)] != manoeuvre
                or not order.index("formal:lesson 1.1") < corner < first_board < order.index("formal:lesson 1.2")):
            raise ValueError("Expected the complete rare corner manoeuvre under rule 1.1 before its diagrams")

    def check_rule_lessons(self, rule_order):
        order = self.reading_order
        for index, rule in enumerate(rule_order):
            start = order.index(f"formal:lesson {rule}") + 1
            end = order.index("/article", start)
            if index + 1 < len(rule_order):
                end = min(end, order.index(f"formal:lesson {rule_order[index + 1]}"))
            if not any(tag in ("p", "figcaption") for tag in order[start:end]):
                raise ValueError(f"Expected an explanation or captioned example after illustrated rule {rule}")


def check_examples_follow_quotations(book):
    """A caption links to the quotation that teaches its move, so that quotation comes first."""
    positions = {match[1]: match.start() for match in re.finditer(r'\bid="([^"]+)"', book)}
    caption = re.compile(r'<figure\b[^>]*>\s*<figcaption>\s*<b>\s*<a href="#((?:lesson|guide)-[^"]+)"')
    for figure in caption.finditer(book):
        if positions.get(figure[1], len(book)) > figure.start():
            raise ValueError(f"Expected the quotation #{figure[1]} before the example that links to it")


def synchronized(book, source_excerpts):
    blocks, overviews, phase_titles = source_excerpts
    front = {"definitions", "asterisk"}
    expected = {("front", key) for key in front}
    expected.update(("overview", key) for key in overviews)
    expected.update((view, key) for view in ("lesson", "reference") for key in blocks.keys() - front)
    # In the lessons, this passage opens each of the two rules it applies to.
    expected.remove(("lesson", "targets-check"))
    renderers = {view: Renderer(blocks["definitions"], view) for view in ("front", "overview", "lesson", "reference")}
    rule_order = [key for key in blocks if re.fullmatch(RULE_NUMBER, key)]
    found = []
    stale = []

    def replace(match):
        view, key = pair = (match["view"], match["key"])
        if pair in found or pair not in expected:
            raise ValueError(f"Duplicate or unknown formal block: {view} {key}")
        found.append(pair)
        newline = "\r\n" if match["body"].startswith("\r\n") else "\n"
        keys = overviews[key] if view == "overview" else [key]
        if view == "lesson" and key in SHRINK_TARGET_RULES:
            keys = ["targets-check", key]
        rendered = "\n".join(renderers[view].render(blocks[k], k) for k in keys)
        content = newline + rendered.replace("\n", newline) + newline
        if content != match["body"]:
            stale.append(f"{view} {key}")
        return match["open"] + content + match["close"]

    updated = BLOCK.sub(replace, book)
    for number, (anchor, title) in enumerate(zip(PHASES.values(), phase_titles, strict=True), 1):
        title = html.escape(title, quote=False)
        for opening in (f'<h2 id="{anchor}">', f'<h3 id="guide-phase-{number}">', f'<li><a href="#{anchor}">'):
            pattern = re.escape(opening) + r"[^<]*(?=<)"
            updated, count = re.subn(pattern, lambda _: opening + title, updated)
            if count != 1:
                raise ValueError(f"Expected one phase title after {opening}")
            if opening + title + "<" not in book:
                stale.append(f"phase {number} title after {opening}")
    if len(found) != book.count("<!-- formal:") or len(found) != book.count("<!-- /formal -->"):
        raise ValueError("Unmatched or malformed formal block markers")
    missing = sorted(expected.difference(found))
    if missing:
        raise ValueError("Missing formal blocks: " + ", ".join(f"{view} {key}" for view, key in missing))
    if [key for view, key in found if view == "reference"] != [key for key in blocks if key not in front]:
        raise ValueError("The collected playing instructions must follow the formal source order")
    if [key for view, key in found if view == "lesson" and key in rule_order] != rule_order:
        raise ValueError("The illustrated rules must follow the formal rule order")
    links = QuotationLinks()
    links.feed(updated)
    links.close()
    links.check_phase_openings()
    links.check_rule_lessons(rule_order)
    check_examples_follow_quotations(updated)
    invalid =sorted(target for target in links.targets if links.ids[target] != 1)
    if invalid:
        raise ValueError("Expected one destination for each quotation link: " + ", ".join(invalid))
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
        print(f"Cannot synchronize the quarter-board book: {error}", file=sys.stderr)
        return 1
    print("Quarter-board quotations updated." if stale else "Quarter-board quotations match the method.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
