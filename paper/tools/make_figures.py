#!/usr/bin/env python3
"""Export the manuscript's positions with the corresponding method book's board renderer."""
import argparse
from io import BytesIO
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[2]
BOOKS = ROOT / 'docs/methods/book'

# data-pos is White king, White rook/queen, Black king, as in the HTML books.
FIGURES = {
    'krk-half-board': {
        'krk-half-board-game-start': dict(pos='e2 b1 d4'),
        # Mate as in the book's g6 b8 g8: the checking rank is shaded.
        'krk-half-board-game-mate': dict(pos='g6 a8 g8', turn='mate', control='rank'),
        # Appendix B.1: after 1.Rb3, before 7.Kc3 and before 18.Rh7+.
        'krk-half-board-overview-1': dict(pos='e2 b3 d4', turn='black', cage='rank', fence=''),
        'krk-half-board-overview-2': dict(pos='c2 g4 b5', cage='rank', fence='', approach='c3', moves='c2c3'),
        'krk-half-board-overview-3': dict(pos='c5 h6 c7', cage='rank', fence='', moves='h6h7'),
    },
    'krk-quarter-board': {
        'krk-quarter-board-game-start': dict(pos='d1 g8 c3'),
        # Mate as in the book's final position c7 a6 a8, mirrored: the rook's
        # file and our king's squares are shaded, the corner block closed.
        'krk-quarter-board-game-mate': dict(pos='f7 h6 h8', turn='mate',
                                            control='h1 h2 h3 h4 h5 h6 e6 f6 g6 e7 g7 h7 e8 f8 g8 h8',
                                            closed='g7 h7 g8 h8'),
        # Appendix B.2: after 2...Ke3, before 5.Rd3 and after 18...Kh8.
        'krk-quarter-board-overview-1': dict(pos='d1 c2 e3', corner='h8'),
        # No cage is drawn while our king stands on the shrink target, as in
        # the book's 3.2(2) diagrams.
        'krk-quarter-board-overview-2': dict(pos='e2 d2 f4', moves='d2d3'),
        'krk-quarter-board-overview-3': dict(pos='f7 g6 h8', corner='h8', locks='g6 f7'),
    },
    'kqk-knight-follow': {
        'kqk-knight-follow-game-start': dict(pos='a5 a1 e3'),
        # Mate as in the book's final position c3 b2 b1, mirrored.
        'kqk-knight-follow-game-mate': dict(pos='f3 g2 g1', turn='mate',
                                            control='f1 g1 h1 f2 g2 h2', closed='f1 g1 h1 f2 g2 h2'),
        # Appendix B.3: after 2...Kd5, before 8.Qe3 and after 10...Kh1.
        'kqk-knight-follow-overview-1': dict(pos='a5 c3 d5', corner='h8', atKnight=''),
        'kqk-knight-follow-overview-2': dict(pos='a4 e1 g2', corner='h8', atKnight='', knight='e3', moves='e1e3'),
        'kqk-knight-follow-overview-3': dict(pos='a4 e2 h1', corner='h1', locks='e2 f3', control='f1'),
    },
}

# makeBoard belongs to the open method book. Embed the definitions its SVG
# references so the resulting file can also be printed or opened on its own.
EXPORT_BOARD = """({attributes, artworkNotice}) => {
    const figure = document.createElement('figure');
    Object.assign(figure.dataset, attributes);
    document.body.appendChild(figure);
    makeBoard(figure);
    const svg = figure.querySelector('svg');
    const ns = svg.namespaceURI;
    const metadata = document.createElementNS(ns, 'metadata');
    metadata.textContent = artworkNotice;
    const defs = document.createElementNS(ns, 'defs');
    const references = new Set();
    for (const use of svg.querySelectorAll('use')) {
        references.add(use.getAttribute('href').slice(1));
    }
    for (const fill of svg.querySelectorAll('[fill^="url(#"]')) {
        references.add(fill.getAttribute('fill').slice(5, -1));
    }
    for (const id of references) {
        defs.appendChild(document.getElementById(id).cloneNode(true));
    }
    const width = svg.viewBox.baseVal.width, height = svg.viewBox.baseVal.height;
    svg.setAttribute('width', width);
    svg.setAttribute('height', height);
    svg.setAttribute('font-family', getComputedStyle(svg.querySelector('text')).fontFamily);
    svg.prepend(metadata, defs);
    const xml = new XMLSerializer().serializeToString(svg);
    figure.remove();
    return {xml, width, height};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'paper/figures')
    parser.add_argument('--channel', help='use an installed Chromium channel, e.g. msedge or chrome')
    args = parser.parse_args()
    sources = args.output / 'source'
    sources.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=args.channel)
        book = browser.new_page()
        plate = browser.new_page()
        for method, figures in FIGURES.items():
            book.goto((BOOKS / f'{method}-method-book.html').as_uri())
            # Keep the book's artwork notice with individually downloaded figures.
            notice = book.locator('#artwork-licence').evaluate("""heading => {
                const credit = heading.nextElementSibling;
                const conditions = credit.nextElementSibling;
                const disclaimer = conditions.nextElementSibling;
                return [credit, ...conditions.children, disclaimer].map(e => e.textContent).join(' ');
            }""")
            for name, attributes in figures.items():
                board = book.evaluate(EXPORT_BOARD, dict(attributes=attributes, artworkNotice=notice))
                svg = sources / f'{name}.svg'
                svg.write_text(board['xml'] + '\n', encoding='utf-8', newline='\n')
                width, height = board['width'], board['height']
                plate.set_content(f'<style>@page {{ size: {width}px {height}px; margin: 0 }} '
                                  'body { margin: 0 } svg { display: block }</style>' + board['xml'])
                pdf = PdfReader(BytesIO(plate.pdf(prefer_css_page_size=True, print_background=True)))
                if len(pdf.pages) != 1:
                    raise ValueError(f'{name}: expected one board per page')
                # Copy just the board page, omitting browser timestamps.
                writer = PdfWriter()
                writer.add_page(pdf.pages[0])
                writer.add_metadata({'/Rights': notice})
                writer.write(args.output / f'{name}.pdf')
        browser.close()


if __name__ == '__main__':
    main()
