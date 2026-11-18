"""Round-trip the longest-defence PGNs copied from Markdown and PDF text.

Requires python-chess and PyMuPDF. No chess program integration is assumed:
the check parses exactly the exported headers, moves and rule comments.
"""
import argparse
import io
import json
from pathlib import Path
import re

import chess.pgn
import fitz

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'target/longest-pgn-roundtrip.json')
    args = parser.parse_args()
    results = {}
    for method, stem in [('krk-half-board', 'krk-half'), ('krk-quarter-board', 'krk-quarter'),
                         ('kqk-knight-follow', 'kqk-knight-follow')]:
        with (ROOT / f'docs/methods/examples/{stem}-illustrated-longest.pgn').open(encoding='utf-8') as stream:
            original = chess.pgn.read_game(stream)
        markdown = (ROOT / f'docs/methods/illustrated/{method}.md').read_text(encoding='utf-8')
        markdown_pgn = re.search(r'```pgn\n(.*?)\n```', markdown, re.S)[1]
        with fitz.open(ROOT / f'output/pdf/{method}-illustrated.pdf') as pdf:
            page_text = next(p.get_text() for p in pdf if '[Event ' in p.get_text())
        pdf_pgn = page_text[page_text.index('[Event '):]
        for exported in (markdown_pgn, pdf_pgn):
            game = chess.pgn.read_game(io.StringIO(exported))
            assert game and not game.errors
            assert game.headers['SetUp'] == '1' and game.headers['FEN'] == original.headers['FEN']
            assert game.headers['Result'] == original.headers['Result'] == '1-0'
            assert list(game.mainline_moves()) == list(original.mainline_moves())
            for node, old in zip(game.mainline(), original.mainline(), strict=True):
                if node.parent.board().turn:
                    assert node.comment == re.search(r'\[%rule ([\w.()]+)\]', old.comment)[1]
            assert game.end().board().is_checkmate()
        results[method] = dict(white_moves=len(list(original.mainline())[::2]),
                               markdown_and_pdf_pgn_roundtrip=True,
                               starting_position_and_rules_preserved=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
