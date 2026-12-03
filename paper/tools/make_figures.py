#!/usr/bin/env python3
"""Render the paper's figures from their SVG sources.

Requires svglib and reportlab. Reportlab's invariant mode omits the creation
time so the vector PDFs can be compared byte for byte.
Usage: python paper/tools/make_figures.py [--output DIR]
"""
import argparse
from pathlib import Path

from reportlab import rl_config
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / 'paper/figures/source'
FIGURES = (
    'krk-half-board-overview-1',
    'krk-half-board-overview-2',
    'krk-half-board-overview-3',
    'krk-quarter-board-overview-1',
    'krk-quarter-board-overview-2',
    'krk-quarter-board-overview-3',
    'kqk-knight-follow-overview-1',
    'kqk-knight-follow-overview-2',
    'kqk-knight-follow-overview-3',
    'krk-half-rank-06',
    'krk-half-rank-07',
    'krk-half-rank-08',
    'krk-half-rank-12',
)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'paper/figures')
    args = parser.parse_args()
    rl_config.invariant = 1
    args.output.mkdir(parents=True, exist_ok=True)
    count = 0
    for name in FIGURES:
        source = SOURCES / f'{name}.svg'
        drawing = svg2rlg(str(source))
        assert drawing is not None, source
        renderPDF.drawToFile(drawing, str(args.output / f'{name}.pdf'), autoSize=1)
        count += 1
    print(f'{count} figures written to {args.output}')


if __name__ == '__main__':
    main()
