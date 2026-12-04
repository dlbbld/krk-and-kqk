"""Independent verbatim check of the formal passages in the KRK quarter-board method book.

Written for the structural review of 4 December 2026 (krk-quarter-method-book-structure-2026-12-04.md)
from the requirement text, not from tools/sync_quarter_book.py. It reads the source Markdown
directly, turns it into visible words, and compares those words with the visible text of the
book's formal blocks (<!-- formal:VIEW KEY --> ... <!-- /formal -->), group by group: the
definitions, the (*) paragraph, How this is organized, each phase opening, each phase in
The playing instructions, both copies of the rare corner start mate and every lesson quotation.
It also lists every link and every list inside the formal blocks.

Run from the repository root:
    python3 review-process/review/quarter_book_verbatim_check.py \
        docs/methods/krk-quarter-board-method.md docs/methods/book/krk-quarter-board-method-book.html
"""
import difflib
import html
import re
import sys
from html.parser import HTMLParser


def md_section(md, start_heading, stop_pattern):
    i = md.index(start_heading + "\n") + len(start_heading) + 1
    m = re.compile(stop_pattern, re.M).search(md, i)
    return md[i:m.start()] if m else md[i:]


def md_words(text):
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        s = re.sub(r"^#{1,6}\s+", "", s)        # headings
        s = re.sub(r"^-\s+", "", s)              # bullets
        s = re.sub(r"^\d+\.\s+", "", s)          # numbered steps (numbering comes from <ol>)
        s = s.replace("**", "")
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
        out.extend(s.split())
    return out


class Blocks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []       # (view, key, line, words, links, structure)
        self.cur = None
        self.skip = 0

    def handle_comment(self, data):
        c = data.strip()
        m = re.match(r"formal:(\w+) (.+)$", c)
        if m:
            self.cur = {"view": m[1], "key": m[2], "line": self.getpos()[0], "text": [],
                        "links": [], "struct": [], "href": None, "atext": []}
        elif c == "/formal" and self.cur is not None:
            words = "".join(self.cur["text"]).split()
            self.blocks.append(self.cur | {"words": words})
            self.cur = None

    def handle_starttag(self, tag, attrs):
        if self.cur is None:
            return
        a = dict(attrs)
        if tag in ("svg", "script", "style"):
            self.skip += 1
        if tag in ("ol", "ul", "li", "h3", "h4", "h5", "p", "aside", "table", "tr"):
            self.cur["struct"].append(f"<{tag}{(' id=' + a['id']) if a.get('id') else ''}>")
        if tag == "a":
            self.cur["href"] = a.get("href")
            self.cur["atext"] = []
        if a.get("id") and tag not in ("ol", "ul", "li", "h3", "h4", "h5", "p"):
            self.cur["struct"].append(f"id={a['id']}")

    def handle_endtag(self, tag):
        if self.cur is None:
            return
        if tag in ("svg", "script", "style"):
            self.skip -= 1
        if tag in ("ol", "ul"):
            self.cur["struct"].append(f"</{tag}>")
        if tag == "a" and self.cur["href"] is not None:
            self.cur["links"].append((" ".join("".join(self.cur["atext"]).split()), self.cur["href"]))
            self.cur["href"] = None
        # block-level boundaries become spaces
        if tag in ("p", "li", "h3", "h4", "h5", "div", "aside", "b"):
            self.cur["text"].append(" ")

    def handle_data(self, data):
        if self.cur is None or self.skip:
            return
        self.cur["text"].append(data)
        if self.cur["href"] is not None:
            self.cur["atext"].append(data)


def compare(label, src_words, book_words):
    if src_words == book_words:
        print(f"OK    {label}: {len(src_words)} words identical")
        return True
    print(f"DIFF  {label}: source {len(src_words)} words, book {len(book_words)} words")
    sm = difflib.SequenceMatcher(a=src_words, b=book_words, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            ctx_a = " ".join(src_words[max(0, i1 - 6):i2 + 6])
            print(f"      {op}: source[{i1}:{i2}]={' '.join(src_words[i1:i2])!r} book[{j1}:{j2}]={' '.join(book_words[j1:j2])!r}")
            print(f"            source context: …{ctx_a}…")
    return False


def main():
    md = open(sys.argv[1], encoding="utf-8").read()
    book = open(sys.argv[2], encoding="utf-8").read()
    p = Blocks()
    p.feed(book)
    blocks = p.blocks
    print(f"{len(blocks)} formal blocks in the book")

    defs = md_section(md, "## Definitions", r"^## ")
    asterisk = next(par for par in md.split("\n\n") if par.startswith("An instruction marked (*)"))
    org = md_section(md, "### How this is organized", r"^### ")
    phases = {}
    for n, word in enumerate(["one", "two", "three", "four", "five"], 1):
        head = re.search(rf"^### Phase {word}: .*$", md, re.M)[0]
        phases[n] = md_section(md, head, r"^### ")
    corner = md_section(md, "### Rare corner start mate", r"^## ")

    def group(view, keys):
        sel = [b for b in blocks if b["view"] == view and b["key"] in keys]
        return [w for b in sel for w in b["words"]], sel

    ok = True
    # Definitions and front matter
    ok &= compare("Definitions (front definitions)", md_words(defs), group("front", {"definitions"})[0])
    ok &= compare("(*) paragraph (front asterisk)", md_words(asterisk), group("front", {"asterisk"})[0])
    ok &= compare("How this is organized + Tip (lesson)", md_words(org), group("lesson", {"organization"})[0])
    ok &= compare("How this is organized + Tip (reference)", md_words(org), group("reference", {"organization"})[0])

    # Phase openings: every lesson/overview block between the phase entry and the end of the overview
    for n in range(1, 6):
        lines = [b["line"] for b in blocks if b["view"] == "overview" and b["key"] == f"phase-{n}"]
        entry = [b for b in blocks if b["view"] == "lesson" and b["key"] == f"phase-{n}-entry"]
        ov = [b for b in blocks if b["view"] == "overview" and b["key"] == f"phase-{n}"]
        opening = entry + ov
        words = [w for b in opening for w in b["words"]]
        ok &= compare(f"Phase {n} opening block (lesson phase-{n}-entry + overview phase-{n}), lines {[b['line'] for b in opening]}",
                      md_words(phases[n]), words)

    # Playing reference per phase: reference blocks from phase-n-entry up to the next phase entry
    ref = [b for b in blocks if b["view"] == "reference"]
    keys = [b["key"] for b in ref]
    for n in range(1, 6):
        i = keys.index(f"phase-{n}-entry")
        j = keys.index(f"phase-{n + 1}-entry") if n < 5 else keys.index("corner-intro")
        words = [w for b in ref[i:j] for w in b["words"]]
        ok &= compare(f"Playing instructions phase {n} ({', '.join(keys[i:j])})", md_words(phases[n]), words)
    i = keys.index("corner-intro")
    ok &= compare(f"Playing instructions rare corner start mate ({', '.join(keys[i:])})", md_words(corner),
                  [w for b in ref[i:] for w in b["words"]])

    # Lesson copy of the shared corner manoeuvre under 1.1
    lw, sel = group("lesson", {"corner-intro", "corner-file", "corner-rank", "corner-note"})
    ok &= compare(f"Lesson rare corner start mate under 1.1 (lines {[b['line'] for b in sel]})", md_words(corner), lw)

    # Individual rule quotations in the lessons: each must be a contiguous run of the phase source text
    print("\nRule and part quotations in the lessons (each must occur verbatim, contiguously, in its phase source):")
    for b in blocks:
        if b["view"] != "lesson" or b["key"] in ("organization",) or b["key"].startswith("corner"):
            continue
        if re.match(r"phase-\d-entry$", b["key"]):
            continue
        m = re.match(r"(\d)\.", b["key"]) or re.match(r"phase-(\d)", b["key"])
        n = int(m[1]) if m else 3 if b["key"] in ("shrink-note", "targets-check") else None
        src = md_words(phases[n])
        bw = b["words"]

        def contiguous(words):
            return any(src[k:k + len(words)] == words for k in range(len(src) - len(words) + 1))

        found = contiguous(bw)
        note = ""
        # The requirements ask for the phase 3 sentence on the king shrink targets immediately
        # before the illustrated rules 3.2 and 3.3: accept it as a separate verbatim part.
        targets = md_words(next(par for par in phases[3].split("\n\n") if par.startswith("Before checking rules 3.2")))
        if not found and b["key"] in ("3.2", "3.3") and bw[:len(targets)] == targets:
            found = contiguous(bw[len(targets):])
            note = " [targets sentence + rule, each verbatim]"
        print(f"  {'OK  ' if found else 'MISS'} lesson {b['key']:<14} line {b['line']:>4} ({len(bw)} words): {' '.join(bw[:14])} …{note}")
        ok &= found

    print("\nLinks inside formal blocks (text -> href):")
    for b in blocks:
        if b["links"]:
            print(f"  {b['view']} {b['key']} (line {b['line']}): " + "; ".join(f"{t!r}->{h}" for t, h in b["links"]))
    print("\nList structure inside formal blocks:")
    for b in blocks:
        s = [x for x in b["struct"] if x.startswith(("<ol", "</ol", "<ul", "</ul", "<li", "<h"))]
        if s:
            print(f"  {b['view']} {b['key']} (line {b['line']}): {' '.join(s)}")
    print("\nRESULT:", "all compared passages verbatim" if ok else "differences found")


if __name__ == "__main__":
    main()
