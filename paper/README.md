# Paper draft

**Status: draft, not a submission candidate.** The
[publication gate](../publication-readiness.md) reads NOT READY FOR FURTHER
PUBLICATION. Submitting to arXiv, depositing on Zenodo or announcing the paper
requires Daniel's explicit request for that action after the gate passes.

The draft covers the three methods with illustrated companions: KRK
half-board (core method, without optional switching), KRK quarter-board and
KQK Knight Push. It follows the claim scope Daniel set on 2026-10-29: complete,
human-readable and human-understandable instructions, computationally
verified for every legal White-to-move start, with practical usability
untested and unclaimed. The verification section follows
[the verification methodology](../docs/verification-methodology.md).

## Files

| File | Content |
| --- | --- |
| `main.tex` | The paper. `\todo{...}` marks every place still to complete. |
| `references.bib` | Bibliography. Every entry must be checked against the original. |
| `generated/instructions-*.tex` | Appendix: the exact instruction excerpts, generated. |
| `figures/*.png` | Diagrams rendered from the illustrated companions, generated. |
| `tools/instructions_to_tex.py` | Writes the appendix from the method documents. |
| `tools/make_figures.sh` | Renders the figures (macOS Quick Look). |

The appendix uses the same instruction excerpt as the independent review
packets (`tools/make_instruction_litmus.py`). Each generated file records
the excerpt's SHA-256 digest. Only Markdown markup is converted: headings,
bold text, lists and the finishing table. A wrapped `- Then ...` line is
rendered as the rule's continuation, not as a sub-item.

## Rebuild and compile

```text
python paper/tools/instructions_to_tex.py
zsh paper/tools/make_figures.sh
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
engines close. The [PDF reading copy](../output/pdf/paper-draft.pdf) was compiled
with Tectonic from the paper sources (`main.tex`, `references.bib`, `generated/`
and `figures/`) of commit `55cd1cc`; the commit that adds it changes none of
them. Recompile `main.tex` after any later source change; the reading copy is
not updated automatically. The valid/invalid-cage terminology refinement of
2026-10-31 and the king shrink-target naming are included in the current
TeX and generated appendix, but not in that saved reading copy.

arXiv compiles LaTeX source but does not run BibTeX: include the generated
`main.bbl` with the source files.

## Open items before the gate

- Author name, affiliation and contact (Daniel's choice).
- Related work: verify the remaining references (the 2019 LMCS paper is
  checked); survey teaching literature on KRK and KQK, and verified
  strategies for other elementary endgames, including KQK. A comparison
  with the verified Bratko-style KRK strategy (Marić, Janičić and Maliković)
  is drafted: exhaustive and proof-assistant verification of a KRK strategy
  already exist. Listing four differences from that work does not complete
  the novelty assessment; it needs the wider survey.
- Per-method verification coverage and figures regenerated at the final
  candidate, with its commit, runtime source identity and archive DOI.
- Two qualifying independent instruction-first reviews of the final
  candidate for each method.
- AI-assistance disclosure completed per the publication plan and the
  venue's policy; citation for the optimal KRK/KQK mate lengths.
- arXiv subject category (to assess, see
  [the publication plan](../docs/authorship-and-publication.md)).
