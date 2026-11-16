#!/usr/bin/env python3
"""Render the paper's figures from the illustrated companions' SVG diagrams.

Portable: needs only svglib and reportlab, which the illustrated companions
already use (tools/build_illustrated_guides.py writes the SVGs). Each figure
is a vector PDF. The output is reproducible byte for byte: reportlab's
invariant mode leaves out the creation time. This script changes no diagram
content. Usage: python paper/tools/make_figures.py [--output DIR]
"""
import argparse
from pathlib import Path

from reportlab import rl_config
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / 'docs/methods/illustrated/images'
METHODS = ('krk-half-board', 'krk-quarter-board', 'kqk-knight-follow')
WALKTHROUGH = ('06', '07', '08', '12')  # KRK half-board, rank game 1


def figures():
    """(source SVG, figure name) for every figure of the paper."""
    for method in METHODS:
        for n in (1, 2, 3):
            yield IMAGES / method / f'overview-{n}.svg', f'{method}-overview-{n}'
    for n in WALKTHROUGH:
        yield IMAGES / 'krk-half-board' / f'krk-half-illustrated-rank-{n}.svg', f'krk-half-rank-{n}'


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'paper/figures')
    args = parser.parse_args()
    rl_config.invariant = 1
    args.output.mkdir(parents=True, exist_ok=True)
    count = 0
    for source, name in figures():
        drawing = svg2rlg(str(source))
        assert drawing is not None, source
        renderPDF.drawToFile(drawing, str(args.output / f'{name}.pdf'), autoSize=1)
        count += 1
    print(f'{count} figures written to {args.output}')


if __name__ == '__main__':
    main()
