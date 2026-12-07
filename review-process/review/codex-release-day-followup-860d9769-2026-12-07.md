# Release-day follow-up on the method books and paper, 7 December 2026

Reviewed shared branch `codex/post-0.8.0` at `860d976952376feec89776f0d74bd8bbb53f0a38`. The runtime source identity printed in the paper is `443117dacc17f82e`. The runtime sources, Lean source files, method documents and Cargo configuration match `c637bd14`. This follow-up checks the changes after Claude Code's pinned reviews and the resulting reader experience.

## Paper

**P1. Fix both Quarter-board rare-corner links before tagging.** In the rebuilt 33-page PDF, the “rare corner start mate” links in rules 1.1 and 2.1 on p. 23 open the end of phase five on p. 25. The destination should be the manoeuvre heading at the top of p. 26. The appendix reorganization changed that heading to an unnumbered formatting macro that creates no hyperlink anchor. The label at `paper/generated/instructions-krk-quarter.tex:176` inherits `Item.32` from the last numbered item on p. 25. Give the linked heading a dedicated anchor in `paper/tools/instructions_to_tex.py` and regenerate the appendix. I tested placing `\phantomsection\label{app:rare-corner-start-mate}` before the heading, immediately after its existing page break, in a temporary build. Both PDF annotations then point to the top of p. 26.

**P2. The committed paper PDF and six figure PDFs predate the latest source.** The committed paper still has the old appendices. Re-export the four overview arrow panels and the two overview panels with labelled plum rings, then rebuild the paper from the current source. I regenerated all 15 figure SVGs and PDFs with Edge on Windows. The SVGs matched the checked-in source after line-ending normalization. The two newly lettered plots embed Segoe UI and Segoe UI Bold. Tectonic produced the expected 33 pages with A.1–A.3 for the instructions and B.1–B.3 for the games. I inspected Figure 2, Figure 3, both appendix openings and the rare-corner spread. The two required Section 5.3 corrections are present, as is the new explanation of what the Lean evaluation trusts.

## Method books

**B1. All three committed print editions need the Windows rebuild.** Their SHA-256 values are still exactly the values in Claude Code's review of `654b5da8`. I built temporary A4 previews from the current HTML and confirmed these changes:

- Half-board has separate e-, f- and g-file stages with the closing boards.
- Quarter-board shows the alternative arrowheads and the new two-square shrink lesson with Re3.
- Knight Follow prints each phase-three practice part's answers immediately after its questions, and the coloured rings are labelled. The three specific diagrams cited as unmarked in the original KF-2 remain unmarked, including the Qb5 Follow lesson. The current change pairs and labels rings on diagrams that already carried a ring.

The HTML rendered all 487 boards, the 66 question/answer pairs linked both ways, and the three formal-quotation checks passed. The A4 previews ran to 76, 71 and 52 pages in method order. The existing bookmark repair corrected 34, 28 and 19 Chromium title defects in the previews. After that, the bookmark checker found no malformed titles, and all 1,502 internal PDF links resolved to destinations.

## Candidate record

Refresh the candidate record after the final exports. Its hashes and printed dates still identify the earlier editions, and the current-status table still refers to the games as Appendix D. I ran a fresh Tectonic preview and scoped presentation checks. The final pdfLaTeX build, full candidate verification and live release-tag links remain outside this check.
