"""List every board of the method book with its chapter, lesson heading, board data and caption start.

Columns: line | chapter(h2 id) | nearest h3/h4/h5 | turn | moves/chosen/replies | caption bold text -> href |
notation | target kind. The target kind says whether the caption link lands on a quoted lesson
instruction (#lesson-...), a playing-instructions entry (#guide-...), something else, or nothing.
It also checks that every internal href in the book has a matching id.
Written for the structural review of 4 December 2026 (krk-quarter-method-book-structure-2026-12-04.md).
Run from the repository root:
    python3 review-process/review/quarter_book_caption_table.py docs/methods/book/krk-quarter-board-method-book.html
"""
import html
import re
import sys

text = open(sys.argv[1], encoding="utf-8").read()
ids = set(re.findall(r'\bid="([^"]+)"', text))
line_of = lambda pos: text.count("\n", 0, pos) + 1

events = []
for m in re.finditer(r'<h([2-5])\b([^>]*)>(.*?)</h\1>', text, re.S):
    idm = re.search(r'id="([^"]+)"', m[2])
    inner_id = re.search(r'id="([^"]+)"', m[3])
    title = html.unescape(re.sub(r"<[^>]+>", "", m[3])).strip()
    events.append((m.start(), "h", int(m[1]), (idm[1] if idm else (inner_id[1] if inner_id else "-")), title))
for m in re.finditer(r'<figure\b([^>]*)>(.*?)</figure>', text, re.S):
    events.append((m.start(), "fig", m[1], m[2]))
events.sort(key=lambda e: e[0])

h2 = h_sub = "-"
rows = []
for e in events:
    if e[1] == "h":
        if e[2] == 2:
            h2, h_sub = f"{e[3]}", "-"
        else:
            h_sub = f"h{e[2]} {e[4][:48]}"
        continue
    attrs = dict(re.findall(r'data-([a-z]+)="([^"]*)"', e[2]))
    if "pos" not in attrs:
        continue
    cap = re.search(r"<figcaption>(.*?)</figcaption>", e[3], re.S)
    cap = cap[1] if cap else ""
    b = re.match(r"\s*<b>(.*?)</b>", cap, re.S)
    head, href = "", ""
    if b:
        a = re.fullmatch(r'\s*<a href="([^"]+)">(.*?)</a>\s*', b[1], re.S)
        if a:
            href, head = a[1], html.unescape(re.sub(r"<[^>]+>", "", a[2]))
        else:
            head = "(no link) " + html.unescape(re.sub(r"<[^>]+>", "", b[1]))
    else:
        head = "(no bold heading) " + html.unescape(re.sub(r"<[^>]+>", "", cap))[:50]
    notation = re.search(r'<span class="notation">(.*?)</span>', cap, re.S)
    kind = ("lesson" if href.startswith("#lesson-") else "guide" if href.startswith("#guide-")
            else "none" if not href else "other")
    if href.startswith("#") and href[1:] not in ids:
        kind += " MISSING-TARGET"
    mv = " ".join(f"{k}={attrs[k]}" for k in ("moves", "chosen", "replies") if k in attrs)
    rows.append((line_of(e[0]), h2, h_sub, attrs.get("turn", "?"), mv, head, href, notation[1] if notation else "", kind))

print(f"{len(rows)} boards")
print("line | chapter | lesson heading | turn | arrows | caption heading | href | notation | target")
for r in rows:
    print(" | ".join(str(x) for x in r))

bad = [h for h in re.findall(r'href="#([^"]+)"', text) if h not in ids]
print("\nInternal links without a target:", sorted(set(bad)) or "none")
dups = sorted({i for i in re.findall(r'\bid="([^"]+)"', text) if re.findall(rf'\bid="{re.escape(i)}"', text).__len__() > 1})
print("Duplicate ids:", dups or "none")
ext = sorted(set(re.findall(r'href="(https?://[^"]+)"', text)))
print("\nExternal links:")
for u in ext:
    print("  ", u)
