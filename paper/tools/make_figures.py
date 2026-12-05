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
        'krk-half-board-overview-1': dict(pos='c3 a4 b6', cage='rank', fence=''),
        'krk-half-board-overview-2': dict(pos='c3 h5 c6', cage='rank', approach='d4', moves='c3d4'),
        'krk-half-board-overview-3': dict(pos='f6 b8 f8', turn='mate', control='rank'),
        'krk-half-rank-06': dict(pos='e4 h3 g1', cage='rank', unsafe='h3h2', moves='h3a3'),
        'krk-half-rank-07': dict(pos='e4 a3 f2', cage='rank', approach='e4', moves='a3b3'),
        'krk-half-rank-08': dict(pos='e4 b3 e1', cage='rank', moves='b3b2'),
        'krk-half-rank-12': dict(pos='e3 g1 e1', turn='mate', control='rank'),
    },
    'krk-quarter-board': {
        'krk-quarter-board-overview-1': dict(pos='c5 d4 e2', corner='h1'),
        'krk-quarter-board-overview-2': dict(pos='d5 d4 e1', corner='h1', targets='e4 d3', moves='d5e4'),
        'krk-quarter-board-overview-3': dict(pos='e4 d4 e2', corner='h1', moves='d4d3'),
    },
    'kqk-knight-follow': {
        'kqk-knight-follow-overview-1': dict(pos='f1 c2 e3', corner='h8', atKnight=''),
        'kqk-knight-follow-overview-2': dict(pos='e1 a4 b6', corner='h8', atKnight='', knight='c4', moves='a4c4'),
        'kqk-knight-follow-overview-3': dict(pos='e1 d7 a8', corner='a8', locks='d7 c6', control='c8'),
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
