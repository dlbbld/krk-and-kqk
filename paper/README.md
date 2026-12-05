# Paper draft

**Status: draft, not a submission candidate.** The
[publication gate](../publication-readiness.md) reads NOT READY FOR FURTHER
PUBLICATION. Submitting to arXiv, depositing on Zenodo or announcing the paper
requires Daniel's explicit request for that action after the gate passes.

The draft covers KRK half-board, KRK quarter-board and KQK Knight Follow.
Each method has an illustrated method book and annotated example games. The article presents explicit
instructions for human play and verifies their mating guarantees for every
legal White-to-move start in the stated domain.

Apply the [primary editorial objective](../PROJECT_DNA.md#primary-editorial-objective)
when drafting and reviewing the paper. Each passage should help the reader
understand the procedures, assess a claim or reproduce a result. Keep
internal development history in the decision and review records.

The verification section follows
[the verification methodology](../docs/verification-methodology.md).
It also reports the [Lean results for all three methods](../proof/README.md).
Lean establishes the mating bounds and excludes threefold repetition on either
turn. The kernel replays a longest game of each method: 37, 36 and 31 White moves.

The central design distinction is concrete move selection throughout play,
including the mating manoeuvres. The player applies geometric definitions,
move conditions and continuations. Stalemate avoidance follows from them,
and a general immediate-mate override is deliberately omitted. The paper
compares these obligations with the verified Bratko-style strategy in
Janičić, Marić and Maliković (2019), Section 2.2.1, checked against the
original paper on 2026-11-15. The Rc7 example demonstrates the possible cost
in moves. Prescribed early mates remain part of the methods.

## Files

| File | Content |
| --- | --- |
| `paper.tex` | The paper. `\todo{...}` marks every place still to complete. |
| `paper.pdf` | The compiled paper, committed beside its source. |
| `references.bib` | Bibliography. Each entry records how far it has been checked. |
| `generated/instructions-*.tex` | Appendix: the exact instruction excerpts, generated. |
| `figures/source/*.svg` | The diagrams used by the paper. The chess-piece artwork is by Colin M. L. Burnett, as credited in the article. |
| `figures/*.pdf` | Vector PDFs rendered from the SVG sources. |
| `tools/instructions_to_tex.py` | Writes the appendix from the method documents. |
| `tools/make_figures.py` | Draws the paper's positions with each method book's renderer and exports SVG and vector PDF. |
| `tools/optimal_maxima.py` | Retrograde analysis of optimal play: KRK 16 and KQK 10 White moves at most. |

The appendix uses the same instruction excerpt as the independent review
packets (`tools/make_instruction_litmus.py`). Each generated file records
the excerpt's SHA-256 digest. Only Markdown markup is converted: headings,
bold text, lists and the finishing table. A wrapped `- Then ...` line is
rendered as the rule's continuation, not as a sub-item.

## Rebuild and compile

```text
python paper/tools/instructions_to_tex.py
python paper/tools/make_figures.py
```

To regenerate the figures, install the Python packages `playwright` and
`pypdf` and run `python -m playwright install chromium`. Alternatively,
use an installed browser with `make_figures.py --channel msedge` or
`--channel chrome`. The nine overview positions and the three starting
diagrams for Appendix D are specified in `make_figures.py`. Board styling
and piece drawings come from the method books. Compiling the manuscript alone uses
the checked-in figure PDFs.

Each Appendix D score is a complete longest line from its FEN. The three
lengths (18, 25 and 14 White moves) are the rounded full-domain means in the
results table. The two rook methods use the same FEN. To check a game's
length, pass its FEN to the controller's `game` command with `--half`,
`--quarter` or `--knight-follow`. Tied longest lines can differ in moves.

Compile with [Tectonic](https://tectonic-typesetting.github.io/) (installed
on the iMac with Homebrew); it runs BibTeX itself:

```text
cd paper
tectonic paper.tex
```

With TeX Live instead: `pdflatex paper && bibtex paper && pdflatex paper && pdflatex paper`.
Tectonic uses the XeTeX engine, while arXiv uses pdfLaTeX; compile once with
pdfLaTeX before submission. The source is ASCII-only, which keeps the two
engines close. The [PDF](paper.pdf) is compiled
from the paper sources (`paper.tex`, `references.bib`,
`generated/` and `figures/`) with Tectonic and committed in this folder.
Every compile gives the file a new creation time, so commit it after a
change to the paper and not after a compile that changed nothing. The KRK half-board measurement at `9bce7c72` (runtime identity
`e12c53eb938e0188`), the KRK quarter-board measurement at `b18c781`
(runtime identity `c2ae5cb5aed561e8`) and the KQK Knight Follow measurement
at `2db6041f` (runtime identity `893b5879864c4c90`) give longest lines of
37, 36 and 31 White moves and means of 18.14, 24.91 and 14.38.
The software reference cites release `1.0.0` by its tag and DOI, and every
link to a versioned repository file uses that tag (Daniel, 2026-12-05). A file cannot
name the commit that contains it, so the paper names no commit of its own
release. The links resolve once the tag is pushed;
[the release procedure](../RELEASING.md#publish) has the check. The results
table prints runtime source identity `443117dacc17f82e`: a build of `c142babe`
gives all three rows at that identity, as does the
[verification record of 5 December](../decisions/whole-method-verification-2026-12-05.md)
at `d1ed7c9a`. Recompile after
changing the manuscript or regenerating the appendices.

For the archive, use the exact PDF from the tag. For arXiv, supply the LaTeX
source, generated instruction excerpts, figures and bibliography from that
same tag. The compiled PDF is the reading copy. See the
[arXiv instructions for TeX submissions](https://info.arxiv.org/help/submit_tex.html).

Gemini and Grok reviewed the text of Appendices A–C on 1 and 2 December 2026.
The paper cites their six records; the
[publication status](../publication-readiness.md) lists them. The
[six-review reconciliation](../decisions/two-independent-reviews-2026-11-19.md)
covers the earlier round of November, including the half-board
rule-attribution discrepancy.

## Open items before the gate

- Confirm the author name and affiliation with Daniel.
- Finish the bibliographic checks noted in `references.bib`, including the
  ICGA Journal page range. The related-work section now cites teaching
  examples and research on programmed strategies and verified tablebases.
- Confirm the measurements and review coverage on the final candidate.
  Record its release tag, commit and archival DOI when available.
- AI-assistance disclosure completed per the publication plan and the
  venue's policy.
- arXiv subject category (to assess, see
  [the publication plan](../docs/authorship-and-publication.md)).

## Instructions for printing

For a printed copy of the three methods, use appendices A–C of the
[paper PDF](paper.pdf). Knight Follow is in appendix C.
