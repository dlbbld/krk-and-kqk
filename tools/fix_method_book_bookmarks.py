"""Fix repeated or joined Chromium bookmark titles in printed method books."""

import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject


def duplicated_title(title):
    """Return the original heading when Chromium wrote it twice."""
    title = str(title).strip()
    midpoint = (len(title) + 1) // 2
    heading = title[:midpoint].rstrip()
    if heading and heading == title[midpoint:].lstrip():
        return heading
    return None


def outline_items(parent):
    item = parent.get("/First")
    while item is not None:
        entry = item.get_object()
        yield entry
        yield from outline_items(entry)
        item = entry.get("/Next")


def corrections(document):
    outline = document.root_object.get("/Outlines")
    if outline is None:
        raise ValueError("PDF has no bookmark outline")
    metadata = document.metadata
    book_title = (metadata.title or "").partition(" · ")[0] if metadata else ""
    for index, entry in enumerate(outline_items(outline.get_object())):
        title = entry["/Title"]
        heading = duplicated_title(title) or title
        if index == 0 and "".join(heading.split()) == "".join(book_title.split()):
            heading = book_title
        if heading != title:
            yield entry, heading


def fix(path, check):
    found = sum(1 for _ in corrections(PdfReader(path)))
    if check:
        print(f"{path}: {found} malformed bookmark titles.")
        return int(found > 0)
    if not found:
        print(f"{path}: bookmark titles already clean.")
        return 0

    # Write only the modified outline objects so existing pages, links and
    # accessibility tags remain in the original part of the PDF.
    writer = PdfWriter(path, incremental=True)
    for entry, heading in corrections(writer):
        entry[NameObject("/Title")] = TextStringObject(heading)

    with NamedTemporaryFile(dir=path.parent, suffix=".pdf", delete=False) as output:
        temporary = Path(output.name)
    try:
        writer.write(temporary)
        if any(corrections(PdfReader(temporary))):
            raise ValueError("corrected PDF still has malformed bookmark titles")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"{path}: corrected {found} bookmark titles.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check without editing")
    parser.add_argument("pdfs", nargs="+", type=Path, metavar="PDF")
    args = parser.parse_args()
    return max(fix(path, args.check) for path in args.pdfs)


if __name__ == "__main__":
    raise SystemExit(main())
