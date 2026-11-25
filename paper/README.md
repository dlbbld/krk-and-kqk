# Paper draft

**Status: draft, not a submission candidate.** The
[publication gate](../publication-readiness.md) reads NOT READY FOR FURTHER
PUBLICATION. Submitting to arXiv, depositing on Zenodo or announcing the paper
requires Daniel's explicit request for that action after the gate passes.

The draft covers the three methods of the article scope confirmed on
2026-11-11: KRK half-board, KRK quarter-board and KQK Knight Follow, which
replaced the earlier Knight Push selection on 2026-11-14. Each has an
illustrated companion. It follows the claim scope Daniel set on 2026-10-29: complete,
human-readable and human-understandable instructions, computationally
verified for every legal White-to-move start in the stated domain. The methods
are explicit, step-by-step procedures intended for human play. Reader feedback
is welcome and may inform future revisions.

The verification section follows
[the verification methodology](../docs/verification-methodology.md).
It also reports the [Lean results](../proof/README.md) at `b23eb4f2`:
the exact half-board bound, exclusion of threefold repetition on either
turn, and the first quarter-board theorem for the target-cage finish.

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
| `figures/*.pdf` | Diagrams rendered from the illustrated companions, generated. |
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
`generated/` and `figures/`). The current copy was built with Tectonic on
2026-11-25; an earlier copy of the same day was built with pdfLaTeX and
BibTeX. The 2026-11-25 copy identifies the edition of
Knight Follow phase one used in the two instruction-first reviews. All three result rows are measured at source commit `b18c781`, runtime
identity `c2ae5cb5aed561e8`: longest lines of 37, 36 and 31 White moves,
means of 18.14, 24.91 and 14.38. The revision pass of 2026-11-24 added the per-method coverage table, the
account of what the six reviews cover after Knight Follow's change of
2026-11-23, and the optimal-play comparison with its own retrograde
analysis. Later on 2026-11-24 Knight Follow's rules 3.4 and 3.5 were merged
without a change in play. On 2026-11-25 Knight Follow got the corner mate as
phase zero and a phase two that establishes knight distance in place of the
one shrink; the procedure description, the account of what the reviews
cover, the Knight Follow results row and its overview figure were rewritten.
All 34 live checks of `tools/live_checks.py` passed at commit `94e6def`,
which has the same runtime source. The appendix is regenerated from the current method documents.
Recompile `main.tex` after any later source change; the reading copy is not
updated automatically.

arXiv compiles LaTeX source but does not run BibTeX: include the generated
`main.bbl` with the source files.

The [six-review reconciliation](../decisions/two-independent-reviews-2026-11-19.md)
closes the current review milestone. The paper links all six records and
identifies which inputs preceded the descriptive exit-state clarification.
It retains Gemini half-board's rule-attribution qualification. The current
KRK prefaces explicitly state the no-castling-rights condition used in the
reviewed domain. Knight Follow's support
mating square changed on 2026-11-23, after its two reviews, on 2026-11-24
its rules 3.4 and 3.5 were merged into 3.4 Follow without a change in play,
and on 2026-11-25 its phases before phase three changed;
the paper says what the reviews cover, and the independent review of the
changed text is still to come. Later changes to the publication candidate still need a scoped
evidence assessment.

## Open items before the gate

- Author name, affiliation and contact (Daniel's choice). A separate e-mail
  address for publishing is needed first; see [TASKS.md](../TASKS.md).
- The independent review of the changed Knight Follow instructions.
- Related work: the references were compared with catalogue records on
  2026-11-15, as noted above each entry in `references.bib`; a check against
  the printed originals remains, and the page range of the ICGA Journal
  article is unconfirmed. Also survey teaching literature on KRK and KQK, and verified
  strategies for other elementary endgames, including KQK. A comparison
  of player obligations with the verified Bratko-style KRK strategy (Marić, Janičić and Maliković)
  is drafted: exhaustive and proof-assistant verification of a KRK strategy
  already exist. Listing four differences from that work does not complete
  the novelty assessment; it needs the wider survey.
- Per-method verification coverage and figures confirmed at the final
  candidate, with its commit, runtime source identity and archive DOI. The
  draft states both at commit `1f9a719`.
- AI-assistance disclosure completed per the publication plan and the
  venue's policy.
- A published source for the KQK optimal maximum of 10. The KRK maximum of
  16 is cited from the UCI King-Rook vs. King dataset, and
  `tools/optimal_maxima.py` reproduces both maxima.
- arXiv subject category (to assess, see
  [the publication plan](../docs/authorship-and-publication.md)).

## Instructions for printing

The [older three-method instruction PDF](../output/pdf/three-methods-playing-instructions.pdf)
still prints Knight Follow's previous support squares and shrink rule. For the
current instructions, print appendices A–C of the [paper PDF](../output/pdf/paper-draft.pdf).
Knight Follow is in appendix C.
Rebuild the separate instruction PDF with
`python tools/build_playing_instructions_pdf.py`. The printing copy uses Aptos
for body text and list numbers, and Aptos Display for headings, with embedded
font subsets. The builder finds the installed Office cloud fonts on Windows.
On another system, supply `--font-dir PATH` with locally licensed Aptos regular,
bold, italic and bold italic TTF files and Aptos Display bold, either directly
in that directory or in its `Aptos` and `Aptos Display` subdirectories. Font
files are not redistributed in the repository. It includes the definitions,
plan, how-to-play section and complete instructions, with the Knight Follow
table. It is a development draft, like the paper.
