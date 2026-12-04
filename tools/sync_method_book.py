"""Sync the formal quotations in the KRK half-board and KQK Knight Follow method books.

Each book quotes its own formal method word for word: the definitions after
the contents, the complete phase below each illustrated phase heading, each
rule beside its lesson and the whole procedure again in the playing
instructions. The half-board book also collects its rank and file
instructions, with their trap mates, in two appendices.

Run from the repository root:

    python tools/sync_method_book.py --write
    python tools/sync_method_book.py --check

Without --book both books are processed. The quarter-board book has its own
tool, tools/sync_quarter_book.py.
"""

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
NUMBERS = ("zero", "one", "two", "three", "four", "five")
BLOCK = re.compile(
    r"(?P<open><!-- formal:(?P<view>front|overview|lesson|reference|appendix-rank|appendix-file)"
    r" (?P<key>[^<>\r\n]+?) -->)(?P<body>.*?)(?P<close><!-- /formal -->)",
    re.DOTALL,
)
FRONT = ("definitions", "asterisk")


class Method:
    """What differs between the two books."""

    def __init__(self, **settings):
        self.__dict__.update(settings)
        self.source = METHODS / f"{self.stem}-method.md"
        self.book = METHODS / "book" / f"{self.stem}-method-book.html"


HALF = Method(
    name="half-board",
    stem="krk-half-board",
    rule=r"[0-2]\.[RF]?[1-9]",
    phase_ids=("chapter-begin", "cage-build", "cage-play"),
    asterisk="An instruction marked (*)",
    aliases={"half cages": "half cage", "depths": "depth", "tighten": "tightening",
             "move it towards that square": "moving our king towards a square",
             "black's king does not attack": "square attacked by black's king",
             "black's king attacks": "square attacked by black's king",
             "our king guards": "square guarded by our king",
             "our own king guards": "square guarded by our king"},
    manoeuvres={"Trap mate in rank play (2.R5)": "trap-rank", "Trap mate in file play (2.F5)": "trap-file"},
    steps={"0.1": ("prepare", "wait", "mate"), "0.2": ("prepare", "wait", "mate"),
           "trap-rank": ("wait", "mate"), "trap-file": ("wait", "mate")},
    tip="why",
    appendices={"rank": ("2.R", "trap-rank"), "file": ("2.F", "trap-file")},
    # A manoeuvre belongs to the lesson of the rule that calls it.
    manoeuvre_rules={"trap-rank": "2.R5", "trap-file": "2.F5"},
)

KNIGHT_FOLLOW = Method(
    name="Knight Follow",
    stem="kqk-knight-follow",
    rule=r"[0-4]\.[1-9]",
    phase_ids=("corner-mate", "build", "approach", "follow", "finish"),
    asterisk="Whenever you enter a phase or resume",
    aliases={"queen cage lock square": "queen cage lock squares",
             "attacked by black's king": "square attacked by black's king",
             "black's king does not attack": "square attacked by black's king",
             "our king guards": "square guarded by our king"},
    manoeuvres={},
    steps={},
    tip="note",
    lesson_order=lambda rules: list(rules),
    appendices={},
    manoeuvre_rules={},
)


def piece_order(rules):
    """Group the phase 2 lessons by piece: the rook waiting move (7) closes the
    rook moves and king approach (6) follows on its own, in rank and file play."""
    ordered = []
    for rule in rules:
        if rule.startswith("2.") and rule.endswith("6"):
            continue
        ordered.append(rule)
        if rule.startswith("2.") and rule.endswith("7"):
            ordered.append(rule[:-1] + "6")
    return ordered


HALF.lesson_order = piece_order
BOOKS = {"half-board": HALF, "knight-follow": KNIGHT_FOLLOW}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower().replace("'", "")).strip("-")


def github_anchor(heading):
    """The fragment GitHub gives a Markdown heading, as the method's own links use it."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def section(text, heading, following):
    start = text.index(heading + "\n") + len(heading) + 1
    return text[start:text.index(following + "\n", start)].strip()


def phase_passages(number, body, rule):
    """Split a phase at its rules, headings, notes and closing directions."""
    current, kind, lines, blank = f"phase-{number}-entry", "entry", [], False
    for line in body.splitlines():
        key = None
        item = re.match(rf"^- \*\*({rule}) ", line)
        if item:
            key, new_kind, line = item[1], "rule", line[2:]
        elif line.startswith("#### "):
            key, new_kind = slug(line[5:]), "heading"
        elif line.startswith("**Note:**"):
            key, new_kind = f"phase-{number}-note", "note"
        elif kind == "rule" and blank and line[:1].strip():
            key, new_kind = f"phase-{number}-after", "after"
        if key:
            yield current, "\n".join(lines).strip()
            current, kind, lines = key, new_kind, [line]
        else:
            lines.append(line)
        blank = not line.strip()
    yield current, "\n".join(lines).strip()


class Source:
    """The formal passages of one method, in source order."""

    def __init__(self, method, markdown):
        self.method = method
        self.blocks = {}
        self.headings = {}
        self.phases = {}
        self.phase_titles = {}
        definitions = section(markdown, "## Definitions", "## How to follow the instructions")
        overview = section(markdown, "## How to follow the instructions", "## Playing instructions")
        asterisk, = [p for p in overview.split("\n\n") if p.startswith(method.asterisk)]
        self.add("definitions", definitions)
        self.add("asterisk", asterisk)
        playing = section(markdown, "## Playing instructions", "## Explanations")
        parts = re.split(r"(?m)^### (.+)\n", playing)
        if parts[0].strip():
            raise ValueError("Unexpected text before the first playing-instructions heading")
        expected_phase = 0
        for heading, body in zip(parts[1::2], parts[2::2]):
            phase = re.fullmatch(r"Phase (\w+): .+", heading)
            if heading == "How this is organized":
                if self.phases:
                    raise ValueError("The phase introduction must precede phase zero")
                self.add("organization", body.strip())
            elif phase:
                number = NUMBERS.index(phase[1])
                if number != expected_phase:
                    raise ValueError(f"Expected phase {NUMBERS[expected_phase]}, found {heading}")
                expected_phase += 1
                self.phase_titles[number] = heading
                keys = []
                for key, passage in phase_passages(number, body, method.rule):
                    self.add(key, passage)
                    keys.append(key)
                self.phases[number] = keys
            elif heading in method.manoeuvres:
                key = method.manoeuvres[heading]
                self.add(key, body.strip())
                self.headings[key] = heading
            else:
                raise ValueError(f"Unexpected playing-instructions heading: {heading}")
        if expected_phase != len(method.phase_ids):
            raise ValueError(f"Expected {len(method.phase_ids)} phases, found {expected_phase}")
        if set(self.headings.values()) != set(method.manoeuvres):
            raise ValueError("Missing manoeuvre sections")

    def add(self, key, passage):
        if not passage or key in self.blocks:
            raise ValueError(f"Empty or duplicate source passage: {key}")
        self.blocks[key] = passage

    @property
    def rules(self):
        return [key for key in self.blocks if re.fullmatch(self.method.rule, key)]

    def playing_keys(self):
        """Everything quoted in the playing instructions, in source order."""
        return [key for key in self.blocks if key not in FRONT]

    def lesson_keys(self):
        """Rules, notes, closing directions, sub-procedures and manoeuvres quoted beside lessons."""
        keys = []
        for key in self.playing_keys():
            if key == "organization" or key.endswith("-entry") or self.is_heading(key):
                continue
            keys.append(key)
        return keys

    def is_heading(self, key):
        passage = self.blocks[key]
        return passage.startswith("#### ") and "\n" not in passage

    def appendix_keys(self, side):
        prefix, manoeuvre = self.method.appendices[side]
        return [key for key in self.rules if key.startswith(prefix)] + [manoeuvre]


def term_links(definitions, aliases):
    """Map each defined term, and the method's aliases, to its definition anchor."""
    links = {}
    for term in re.findall(r"(?m)^\*\*([^*\n]+)\.\*\*", definitions):
        links[term.partition(" (")[0].lower()] = "def-" + slug(term.partition(" (")[0])
    for alias, term in aliases.items():
        links[alias] = links[term]
    return links


class Renderer:
    def __init__(self, source, view):
        self.source = source
        self.method = source.method
        self.view = view
        self.side = view.split("-")[1] if view.startswith("appendix-") else None
        self.prefix = {"lesson": "lesson-", "reference": "guide-", "overview": "lesson-"}.get(
            view, f"{self.side}-ref-")
        self.terms = term_links(source.blocks["definitions"], self.method.aliases)
        words = sorted(self.terms, key=len, reverse=True)
        self.references = re.compile(
            r"\b(?:" + self.method.rule + r"|phase (?:" + "|".join(NUMBERS) + r")|"
            + "|".join(map(re.escape, words)) + r")\b", re.I)

    def anchor(self, suffix):
        return "" if self.view in ("overview", "front") else f' id="{self.prefix}{suffix}"'

    def manoeuvre_target(self, key):
        if self.view in ("lesson", "overview"):
            return "lesson-" + key
        if self.view == "reference":
            return "guide-" + key
        return f"{self.side}-ref-trap"

    def text(self, text, used_terms):
        def link(match):
            label = match[0]
            word = label.lower()
            if re.fullmatch(self.method.rule, label):
                if self.side and not label.startswith(self.method.appendices[self.side][0]):
                    raise ValueError(f"Appendix rule refers outside its direction: {label}")
                target = self.prefix + slug(label)
            elif word.startswith("phase "):
                number = NUMBERS.index(word.split()[1])
                target = (self.method.phase_ids[number] if self.view in ("lesson", "overview")
                          else f"guide-phase-{number}")
            else:
                target = self.terms[word]
                if target in used_terms:
                    return html.escape(label, quote=False)
                used_terms.add(target)
            return f'<a href="#{target}">{html.escape(label, quote=False)}</a>'

        return self.references.sub(link, html.escape(text, quote=False))

    def inline(self, markdown, used_terms):
        result = []
        for part in re.split(r"(\*\*.+?\*\*|\[[^\]]+\]\(#[^)]+\))", " ".join(markdown.split())):
            if not part:
                continue
            if part.startswith("**"):
                label = part[2:-2]
                value = html.escape(label, quote=False)
                number = label.partition(" ")[0]
                if self.view == "overview" and re.fullmatch(self.method.rule, number):
                    value = f'<a href="#example-{slug(number)}">{value}</a>'
                result.append(f"<strong>{value}</strong>")
            elif part.startswith("["):
                label, anchor = re.fullmatch(r"\[([^\]]+)\]\(#([^)]+)\)", part).groups()
                key = {github_anchor(heading): key for heading, key in self.method.manoeuvres.items()}.get(anchor)
                if not key:
                    raise ValueError(f"Unknown internal link in the method: #{anchor}")
                result.append(f'<a href="#{self.manoeuvre_target(key)}">{html.escape(label, quote=False)}</a>')
            elif self.view == "front":
                result.append(html.escape(part, quote=False))
            else:
                result.append(self.text(part, used_terms))
        return "".join(result)

    def render(self, key):
        passage = self.source.blocks[key]
        result = []
        used_terms = set()
        heading = self.source.headings.get(key)
        if heading:
            level = 6 if self.view == "lesson" else 3
            attribute = "" if self.view == "overview" else f' id="{self.manoeuvre_target(key)}"'
            result.append(f"<h{level}{attribute}>{html.escape(heading)}</h{level}>")
        for paragraph in passage.split("\n\n"):
            paragraph = paragraph.strip()
            if key == "organization" and paragraph.startswith("**Tip · "):
                title, body = paragraph[2:].split("**\n", 1)
                result.append(self.tip(title, self.inline(body, used_terms)))
            elif paragraph.startswith("### "):
                result.append(f"<h3>{html.escape(paragraph[4:])}</h3>")
            elif paragraph.startswith("#### "):
                if self.view == "lesson":
                    continue  # the lesson heading names the procedure
                result.append(f"<h4{self.anchor(slug(paragraph[5:]))}>{html.escape(paragraph[5:])}</h4>")
            elif paragraph.startswith("|"):
                result.append(self.table(paragraph))
            elif re.match(r"^(?:\d+\. |- )", paragraph):
                result.extend(self.list_items(paragraph, key, used_terms))
            else:
                anchor = ""
                if not result and re.fullmatch(self.method.rule, key):
                    anchor = self.anchor(slug(key))
                if key == "definitions":
                    term = re.match(r"^\*\*([^*]+)\.\*\* ", paragraph)
                    if term:
                        anchor = f' id="def-{slug(term[1].partition(" (")[0])}"'
                result.append(f"<p{anchor}>{self.inline(paragraph, used_terms)}</p>")
        return "\n".join(result)

    def tip(self, title, body):
        if self.method.tip == "why":
            return ('<aside class="why remember"><svg class="bulb" viewBox="0 0 24 24" aria-hidden="true">'
                    f'<use href="#tip-compass"/></svg><p class="tip-title">{html.escape(title)}</p>'
                    f'<p>{body}</p></aside>')
        return ('<aside class="note remember"><svg aria-hidden="true" viewBox="0 0 24 24">'
                f'<use href="#tip-compass"/></svg><div><b>{html.escape(title)}</b><p>{body}</p></div></aside>')

    def table(self, paragraph):
        rows = [[cell.strip() for cell in line.strip().strip("|").split("|")]
                for line in paragraph.splitlines()]
        if len(rows) < 3 or not all(re.fullmatch(r"-+", cell) for cell in rows[1]):
            raise ValueError("Unexpected table in the method")
        head = "".join(f'<th scope="col">{html.escape(cell)}</th>' for cell in rows[0])
        body = "\n".join("<tr>" + "".join(f"<td>{html.escape(cell)}</td>" for cell in row) + "</tr>"
                         for row in rows[2:])
        return f"<table>\n<thead><tr>{head}</tr></thead>\n<tbody>\n{body}\n</tbody>\n</table>"

    def list_items(self, paragraph, key, used_terms):
        ordered = re.match(r"^\d+\. ", paragraph) is not None
        marker = r"\d+\. " if ordered else "- "
        items = re.split(r"(?m)^[ \t]*" + marker, paragraph)[1:]
        tag = "ol" if ordered else "ul"
        actions = self.method.steps.get(key)
        if actions and len(actions) != len(items):
            raise ValueError(f"Expected {len(actions)} manoeuvre steps in {key}")
        yield f"<{tag}>"
        for index, item in enumerate(items):
            attribute = ""
            if actions:
                attribute = self.anchor(f"{slug(key)}-{actions[index]}")
                if self.source.headings.get(key) and self.view not in ("overview", "front"):
                    attribute = f' id="{self.manoeuvre_target(key)}-{actions[index]}"'
            yield f"  <li{attribute}>{self.inline(item, used_terms)}</li>"
        yield f"</{tag}>"


class Reading(HTMLParser):
    """Record the quotations, headings and figures in reading order."""

    def __init__(self):
        super().__init__()
        self.order = []
        self.ids = Counter()
        self.targets = set()
        self.in_quotation = False
        self.stack = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids[attrs["id"]] += 1
        href = attrs.get("href") or ""
        if self.in_quotation and href.startswith("#"):
            self.targets.add(href[1:])
        if self.in_quotation:
            return
        classes = set((attrs.get("class") or "").split())
        if tag == "div" and {"phase-overview", "method-excerpt"} <= classes:
            self.order.append("phase-overview")
        elif tag in ("h2", "h3", "h4", "h5", "h6") and attrs.get("id"):
            self.order.append(f"{tag}#{attrs['id']}")
        elif tag == "nav":
            self.order.append("nav")
        elif tag == "section" and attrs.get("aria-labelledby") == "definitions":
            self.order.append("definitions-section")
        else:
            self.order.append(tag)

    def handle_endtag(self, tag):
        if not self.in_quotation:
            self.order.append("/" + tag)

    def handle_data(self, data):
        if data.strip() and not self.in_quotation:
            self.order.append("text")

    def handle_comment(self, comment):
        marker = comment.strip()
        if marker.startswith("formal:"):
            self.in_quotation = True
            self.order.append(marker)
        elif marker == "/formal":
            self.in_quotation = False


def check_structure(source, reading):
    method = source.method
    order = reading.order
    # The definitions follow the table of contents.
    start = order.index("/nav") + 1
    while order[start] == "text":
        start += 1
    if order[start] != "definitions-section" or "formal:front definitions" not in order[start:order.index("/section", start)]:
        raise ValueError("The complete Definitions section must follow the table of contents")
    lesson_start = None
    # Every illustrated phase opens with its complete formal block.
    previous = -1
    for number, heading in enumerate(method.phase_ids):
        start = order.index(f"h2#{heading}")
        content = order.index("/h2", start) + 1
        expected = ["phase-overview", f"formal:overview phase-{number}", "/div"]
        if start <= previous or order[content:content + len(expected)] != expected:
            raise ValueError(f"Expected the complete phase {number} block immediately after its heading")
        previous = start
        lesson_start = lesson_start or start
    if order.index("formal:front definitions") > lesson_start:
        raise ValueError("The definitions must precede the lessons")
    # Each quoted rule is explained or illustrated before the next lesson quotation.
    lessons = [item for item in order if item.startswith("formal:lesson ")]

    def attached(key):
        """A note or closing direction belongs to the rule quoted before it."""
        return key.endswith(("-note", "-after"))

    for index, marker in enumerate(lessons):
        key = marker.split(" ", 1)[1]
        if key == "organization" or attached(key) or key in source.headings:
            continue
        following = [item for item in lessons[index + 1:] if not attached(item.split(" ", 1)[1])]
        start = order.index(marker) + 1
        end = order.index(following[0]) if following else len(order)
        if not any(tag in ("p", "figcaption") for tag in order[start:end] if tag != "formal:lesson"):
            raise ValueError(f"Expected an explanation or captioned example after the quoted {key}")
    # A manoeuvre is quoted complete in the lesson of the rule that calls it, before its examples.
    for manoeuvre, rule in method.manoeuvre_rules.items():
        quoted = order.index(f"formal:lesson {manoeuvre}")
        rule_index = order.index(f"formal:lesson {rule}")
        later = [order.index(item) for item in lessons if order.index(item) > rule_index
                 and item.split(" ", 1)[1] in source.rules]
        if not rule_index < quoted < min(later, default=len(order)):
            raise ValueError(f"Expected {manoeuvre} in the lesson of {rule}")
        if "figure" in order[rule_index:quoted] and "figure" not in order[quoted:min(later, default=len(order))]:
            raise ValueError(f"Expected the examples of {manoeuvre} after its quotation")
    invalid = sorted(target for target in reading.targets if reading.ids[target] != 1)
    if invalid:
        raise ValueError("Expected one destination for each quotation link: " + ", ".join(invalid))


def check_phase_titles(source, book):
    """The contents, the lessons and the playing instructions copy each formal phase title literally."""
    contents = re.search(r'<nav class="book-contents".*?</nav>', book, re.S)[0]
    for number, title in source.phase_titles.items():
        heading = source.method.phase_ids[number]
        for pattern, text in ((rf'<a href="#{heading}">([^<]*)</a>', contents), (rf'<h2 id="{heading}">([^<]*)</h2>', book),
                              (rf'<h3 id="guide-phase-{number}">([^<]*)</h3>', book)):
            found = re.findall(pattern, text)
            if found != [title]:
                raise ValueError(f"Expected the phase title {title!r} once, found {found}")


def synchronized(book, source):
    method = source.method
    expected = {("front", key) for key in FRONT}
    expected |= {("overview", f"phase-{number}") for number in source.phases}
    expected |= {("lesson", key) for key in source.lesson_keys()}
    expected.add(("lesson", "organization"))
    expected |= {("reference", key) for key in source.playing_keys()}
    for side in method.appendices:
        expected |= {(f"appendix-{side}", key) for key in source.appendix_keys(side)}
    renderers = {}
    found = []
    stale = []

    def replace(match):
        view, key = pair = (match["view"], match["key"])
        if pair in found or pair not in expected:
            raise ValueError(f"Duplicate or unknown formal block: {view} {key}")
        found.append(pair)
        renderer = renderers.setdefault(view, Renderer(source, view))
        if view == "overview":
            number = int(key.split("-")[1])
            rendered = "\n".join(renderer.render(k) for k in source.phases[number])
        else:
            rendered = renderer.render(key)
        newline = "\r\n" if match["body"].startswith("\r\n") else "\n"
        content = newline + rendered.replace("\n", newline) + newline
        if content != match["body"]:
            stale.append(f"{view} {key}")
        return match["open"] + content + match["close"]

    updated = BLOCK.sub(replace, book)
    if len(found) != book.count("<!-- formal:") or len(found) != book.count("<!-- /formal -->"):
        raise ValueError("Unmatched or malformed formal block markers")
    missing = sorted(expected.difference(found))
    if missing:
        raise ValueError("Missing formal blocks: " + ", ".join(f"{view} {key}" for view, key in missing))
    if [key for view, key in found if view == "reference"] != source.playing_keys():
        raise ValueError("The playing instructions must follow the formal source order")
    for side in method.appendices:
        if [key for view, key in found if view == f"appendix-{side}"] != source.appendix_keys(side):
            raise ValueError(f"The {side} appendix must follow the formal source order")
    lesson_rules = [key for view, key in found if view == "lesson" and key in source.rules]
    if lesson_rules != method.lesson_order(source.rules):
        raise ValueError("The illustrated rules must follow the order of the lessons: "
                         + " ".join(lesson_rules))
    reading = Reading()
    reading.feed(updated)
    reading.close()
    check_structure(source, reading)
    check_phase_titles(source, updated)
    return updated, stale


def process(method, write):
    book = method.book.read_bytes().decode("utf-8")
    source = Source(method, method.source.read_text(encoding="utf-8"))
    updated, stale = synchronized(book, source)
    if stale and not write:
        print(f"Stale formal quotations in the {method.name} book: " + ", ".join(stale), file=sys.stderr)
        return 1
    if stale:
        temp = tempfile.NamedTemporaryFile(dir=method.book.parent, delete=False)
        path = Path(temp.name)
        try:
            with temp:
                temp.write(updated.encode("utf-8"))
            path.chmod(method.book.stat().st_mode)
            os.replace(path, method.book)
        finally:
            path.unlink(missing_ok=True)
        print(f"{method.name} quotations updated: {len(stale)} blocks.")
    else:
        print(f"{method.name} quotations match the method.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="replace stale quotations in the book")
    mode.add_argument("--check", action="store_true", help="report stale quotations (default)")
    parser.add_argument("--book", choices=sorted(BOOKS), help="process only this book")
    args = parser.parse_args()
    status = 0
    for name, method in BOOKS.items():
        if args.book and name != args.book:
            continue
        try:
            status |= process(method, args.write)
        except (OSError, ValueError) as error:
            print(f"Cannot synchronize the {method.name} book: {error}", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
