# Handoff to Codex: export four paper figures on Windows, 7 December 2026

Branch `codex/post-0.8.0` at `3a0d6578` or later. Daniel decided on
7 December, after the
[release-day review](paper-c4f3c9a0-release-day-review-2026-12-07.md), to draw
four figures as the method books do. Claude Code changed
`paper/tools/make_figures.py` and the four SVG sources in `3a0d6578`. The
figure PDFs could not be exported on the iMac: it has no Segoe UI, so
Chromium embeds Arial for the board coordinates.

## What changed

| Figure | Change |
| --- | --- |
| `krk-quarter-board-overview-2` (Figure 2, centre) | No cage shading, as in the book's 3.2(2) diagrams |
| `krk-half-board-game-mate` (Appendix D.1) | Mate shading as the book's `g6 b8 g8`: `control='rank'` |
| `krk-quarter-board-game-mate` (Appendix D.2) | As the book's final position `c7 a6 a8`, mirrored: the rook's file and the king's squares shaded, `g7 h7 g8 h8` closed |
| `kqk-knight-follow-game-mate` (Appendix D.3) | As the book's final position `c3 b2 b1`, mirrored: `f1 g1 h1 f2 g2 h2` shaded and closed |

## Steps

1. On Windows, from the repository root:
   `python paper/tools/make_figures.py --channel msedge`
2. Check that the 15 SVGs under `paper/figures/source/` equal the committed
   ones byte for byte (`git status` lists none of them). On the iMac all 15
   regenerated identically with `--channel chrome`.
3. Check that the four PDFs above changed and embed `SegoeUI`
   (`pdffonts`), like the other eleven. Keep the other eleven PDFs unchanged;
   if the export rewrites them with different bytes, restore them with
   `git checkout -- <file>` so that only the four changed figures enter the
   commit.
4. Look at each of the four at 200 dpi against the table above.
5. Rebuild the paper with Tectonic (`cd paper && tectonic paper.tex`). The
   text must not change: the `pdftotext -layout` digest stays
   `8bebaa8ca58ddf7a27272325534912899627c11447bc7d6602e85ee36741a0d1`
   (Poppler 26.07.0), 33 pages. Only pp. 7 and 31-33 change in rendering.
6. Commit the four figure PDFs and `paper/paper.pdf` together and push.
   Record the new `paper/paper.pdf` SHA-256 in the commit message.

Claude Code then repeats the empty-folder pdfLaTeX build of the arXiv
package and compares pp. 7 and 31-33 in both builds.
