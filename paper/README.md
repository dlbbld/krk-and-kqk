# Paper draft

**Status: draft, not a submission candidate.** The
[publication gate](../publication-readiness.md) reads NOT READY FOR FURTHER
PUBLICATION. Submitting to arXiv, depositing on Zenodo or announcing the paper
requires Daniel's explicit request for that action after the gate passes.

The draft covers KRK half-board, KRK quarter-board and KQK Knight Follow.
Each method has an illustrated method book and annotated example games. The article presents explicit
instructions for human play and verifies their mating guarantees for every
legal White-to-move start in the stated domain.

The verification section follows
[the verification methodology](../docs/verification-methodology.md).
It also reports the [Lean results for all three methods](../proof/README.md).
Lean establishes the mating bounds and excludes threefold repetition on either
turn. The kernel replays longest games for half-board and Knight Follow.
For quarter-board the exhaustive graph establishes attainment of the bound.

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
| `main.tex` | The paper. `\todo{...}` marks every place still to complete. |
| `references.bib` | Bibliography. Each entry records how far it has been checked. |
| `generated/instructions-*.tex` | Appendix: the exact instruction excerpts, generated. |
| `figures/source/*.svg` | The 13 diagrams used by the paper. The chess-piece artwork is by Colin M. L. Burnett, as credited in the article. |
| `figures/*.pdf` | Vector PDFs rendered from the SVG sources. |
| `tools/instructions_to_tex.py` | Writes the appendix from the method documents. |
| `tools/make_figures.py` | Renders the figures (svglib and reportlab; any platform). |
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

Compile with [Tectonic](https://tectonic-typesetting.github.io/) (installed
on the iMac with Homebrew); it runs BibTeX itself:

```text
cd paper
tectonic main.tex
```

With TeX Live instead: `pdflatex main && bibtex main && pdflatex main && pdflatex main`.
Tectonic uses the XeTeX engine, while arXiv uses pdfLaTeX; compile once with
pdfLaTeX before submission. The source is ASCII-only, which keeps the two
engines close. The [PDF reading copy](../output/pdf/paper-draft.pdf) is compiled
from the paper sources (`main.tex`, `references.bib`,
`generated/` and `figures/`). The reading copy uses Tectonic. The KRK half-board measurement at `9bce7c72` (runtime identity
`e12c53eb938e0188`), the KRK quarter-board measurement at `b18c781`
(runtime identity `c2ae5cb5aed561e8`) and the KQK Knight Follow measurement
at `2db6041f` (runtime identity `893b5879864c4c90`) give longest lines of
37, 36 and 31 White moves and means of 18.14, 24.91 and 14.38.
The software reference cites snapshot `781f949f`, which includes the
instructions, Rust reference implementation, Lean sources and Grok's review
of an earlier version of the Knight Follow instructions. For the final citation, use release
`1.0.0`, its exact commit and the version-specific archive DOI. Recompile after
changing the manuscript or regenerating the appendices.

For arXiv, supply the LaTeX source, generated instruction excerpts, figures
and bibliography. The compiled PDF is the reading copy. See the
[arXiv instructions for TeX submissions](https://info.arxiv.org/help/submit_tex.html).

The [six-review reconciliation](../decisions/two-independent-reviews-2026-11-19.md)
identifies the inputs to the instruction-first reviews and records their
findings, including the half-board rule-attribution discrepancy. The paper
distinguishes those reviews from coverage of the exact Knight Follow text.

## Open items before the gate

- Confirm the author name and affiliation with Daniel.
- Obtain instruction-first comparisons of the revised Knight Follow instructions.
  [Gemini](../decisions/gemini-kqk-knight-follow-strict-2026-11-26.md) and
  [Grok](../decisions/grok-kqk-knight-follow-review-2026-11-26.md) both
  completed their comparisons of an earlier frozen text. Appendix C includes
  the revised wording of rules 3.1 and 4.3.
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
[paper PDF](../output/pdf/paper-draft.pdf). Knight Follow is in appendix C.
