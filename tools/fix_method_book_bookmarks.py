"""Fix repeated or joined Chromium bookmark titles in printed method books.

Every bookmark title must equal a heading of the book's HTML edition. Chromium
can drop the space where a heading wraps onto a second printed line, and it
can write the start of a heading, often its first printed line, before the
whole heading. Once all white space is removed, such a title equals a heading,
or a beginning of that heading followed by the heading itself. The fix
restores that heading. A title that matches no heading even then is reported
and not changed.
"""

import argparse
import html
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject

BOOKS = Path(__file__).resolve().parents[1] / "docs" / "methods" / "book"
HEADING = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1>", re.S | re.I)


def squeeze(text):
    return "".join(text.split())


def html_headings(path):
    """Return the book's headings, keyed by their text without white space."""
    headings = {}
    for match in HEADING.finditer(path.read_text(encoding="utf-8")):
        text = " ".join(html.unescape(re.sub(r"<[^>]+>", "", match.group(2))).split())
        if text:
            if headings.setdefault(squeeze(text), text) != text:
                raise ValueError(f"{path}: headings differ only in spacing: {text!r}")
    return headings


def html_edition(pdf):
    """The HTML beside the PDF, otherwise the book's edition in the repository."""
    beside = pdf.with_suffix(".html")
    return beside if beside.exists() else BOOKS / beside.name


def heading_for(title, headings):
    """Return the heading a bookmark title stands for, or None if there is none."""
    title = str(title)
    if title in headings.values():
        return title
    squeezed = squeeze(title)
    if squeezed in headings:
        return headings[squeezed]
    # A repeated title holds the start of the heading, often only its first
    # printed line, followed by the whole heading.
    repeated = [key for key in headings
                if squeezed.endswith(key) and key.startswith(squeezed[:-len(key)])]
    return headings[max(repeated, key=len)] if repeated else None


def outline_items(parent):
    item = parent.get("/First")
    while item is not None:
        entry = item.get_object()
        yield entry
        yield from outline_items(entry)
        item = entry.get("/Next")


def review(document, headings):
    """Return (corrections, unknown titles) for the document's outline."""
    outline = document.root_object.get("/Outlines")
    if outline is None:
        raise ValueError("PDF has no bookmark outline")
    corrections, unknown = [], []
    for entry in outline_items(outline.get_object()):
        title = str(entry["/Title"])
        heading = heading_for(title, headings)
        if heading is None:
            unknown.append(title)
        elif heading != title:
            corrections.append((entry, heading))
    return corrections, unknown


def fix(path, check):
    headings = html_headings(html_edition(path))
    corrections, unknown = review(PdfReader(path), headings)
    for title in unknown:
        print(f"{path}: no HTML heading matches bookmark {title!r}")
    if check or unknown:
        print(f"{path}: {len(corrections)} malformed bookmark titles.")
        return int(bool(corrections or unknown))
    if not corrections:
        print(f"{path}: bookmark titles already clean.")
        return 0

    # Write only the modified outline objects so existing pages, links and
    # accessibility tags remain in the original part of the PDF.
    writer = PdfWriter(path, incremental=True)
    for entry, heading in review(writer, headings)[0]:
        entry[NameObject("/Title")] = TextStringObject(heading)

    with NamedTemporaryFile(dir=path.parent, suffix=".pdf", delete=False) as output:
        temporary = Path(output.name)
    try:
        writer.write(temporary)
        if any(review(PdfReader(temporary), headings)):
            raise ValueError("corrected PDF still has malformed bookmark titles")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"{path}: corrected {len(corrections)} bookmark titles.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="check without editing")
    parser.add_argument("pdfs", nargs="+", type=Path, metavar="PDF")
    args = parser.parse_args()
    return max(fix(path, args.check) for path in args.pdfs)


if __name__ == "__main__":
    raise SystemExit(main())
