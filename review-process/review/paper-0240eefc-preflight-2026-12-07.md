# Paper preflight, 7 December 2026

Reviewed commit `0240eefca925536652386147b5ded6adea34d66f` on `codex/post-0.8.0`. The runtime source identity printed in Table 3 is `dfb8de021c2f3b69`.

| Item | Identity |
| --- | --- |
| Codex | `0.171.0-alpha.13.2`, GPT-6.2 Sol (`gpt-6.2-sol)), effort `ultra` |
| `paper/paper.pdf` SHA-256 | `03a27d95cbdf3793b9ae34e3e63f021f52572f042b9018ee39e088833518cf5e` |
| `pdftotext -layout` SHA-256 | `4bbc660e33b3fd26798a8e86d8159791ee8a9952533dd10fb559be4602fd3a59` |

The page-text digest uses the raw output of Poppler `pdftotext` 26.01.0 on Linux, with LF line endings and page separators preserved. Codex co-developed the paper. This diagnostic cross-check is separate from the independent AI reviews required by the publication gate.

## Verdict

**Go after the listed small correction.** The Table 2 caption should identify the build used for the complete recorded run before Daniel makes the readiness decision.

## Required correction

1. **Attribute Table 2 to the build used for the complete verification run.** PDF p. 11 in both builds, `paper/paper.tex:685–686`. The caption identifies its coverage with the source in Table 3. On p. 12, Table 3 now identifies `dfb8de021c2f3b69`. The complete run recorded the coverage at `443117dacc17f82e` on `0bc5bba0e9a0d7c808f8631dc005ffd05d7ae371`. The later audit confirms that the graph bodies match and that the Table 3 results carry forward. The candidate record still calls for release-branch verification before tagging. The smallest fix is to change the caption to “Coverage by procedure in the whole-method verification run on the earlier build described in Section 6. All listed checks passed.” The coverage rows and Table 3 figures can stay as printed. [Whole-method run](../../decisions/whole-method-verification-2026-12-06.md#what-ran) · [Candidate record](../../decisions/readiness-1.0.0-2026-12-06.md) · [Controller follow-up](codex-followup-5b0fa760-2026-12-07.md)

## Optional clarification

2. **Name the comparison behind the differing pair counts.** PDF p. 10 in both builds, `paper/paper.tex:722–724`. The Lean and instruction-model pairings agree with each other. The quarter-board and Knight Follow counts differ from the independent-review pairings in the list immediately below. Add “from the review comparisons” after “different counts” to make that relationship explicit.

## Checks completed

- Compared `git diff c4f3c9a0 0240eefc -- paper/` with the rendered changes in both builds. The correction to the Lean trust statement appears on p. 2, the manoeuvre length on p. 5, and the revised arrows, ring labels and shading on pp. 6–7 and 31–33. Section 5.3 names the starting phases in method order and gives the scope of the reviewers’ code and the playing guarantees on pp. 9–11. Page 11 states that each bound is attained. Section 6 gives the earlier runtime identity and the graph equivalence recorded in `665c933d` and the controller follow-up. The generated instruction text diff changes headings and anchors. Appendices A and B, their cross-references and all three methods follow the agreed order.
- Compared printed values with the retained records. Table 3 gives 175,168 / 175,168 / 144,508 starts, 242,840 / 176,672 / 195,148 graph nodes, bounds of 37 / 36 / 31 White moves and means of 18.14 / 24.91 / 14.38. The Lean and instruction-model comparisons each give 313,984 / 289,888 / 288,336 paired states. The six independent-review records agree with Section 5.3, which gives 313,984 / 288,928 / 288,280 paired states per reviewer across the three methods. The figures, tables, captions and appendix references agree. In-paper appendix references use A and B.
- Built the 20 tracked source files in an empty directory using pdfLaTeX 1.40.28, BibTeX 0.99d and two final pdfLaTeX passes. Visually inspected all 33 A4 pages of each PDF. Headings stay with their content and “Concretely:” stays with the four-step list on p. 9 in both builds. The figures and captions are legible and aligned. The final pdfLaTeX log has one underfull line in bibliography entry [20] on p. 15 and no overfull boxes or unresolved references. The underfull line needs no correction.
- Inspected all internal link destinations and all 26 bookmarks in each PDF. The reading copy has 87 internal link annotations and the arXiv build has 89 because two Half-board links span two lines there. The two trap-mate links lead to their respective headings on p. 20, and the two Quarter-board links on p. 23 lead to the rare-corner manoeuvre on p. 26. Every versioned repository destination was checked against the reviewed Git tree.
- Checked the author, affiliation and copyright on p. 1, and the licence, AI assistance, artwork credit and software reference on p. 13. The title retains “Human-Readable.” The claims match the stated playing domain and the independent AI work is described as a cross-check. No playing-rule issue surfaced in the reading. This pass used the retained evidence for the technical claims and bibliography.

## Links pending publication of their targets

The nine `blob/1.0.0/` links and the `tree/1.0.0` repository root link will resolve once tag `1.0.0` is pushed. The paths and the README heading exist at the reviewed commit.

| PDF location | Release-tag targets |
| --- | --- |
| p. 10 in both builds | `decisions/gemini-krk-half-shared-2026-12-06.md`, `decisions/grok-krk-half-shared-2026-12-02.md`, `decisions/gemini-krk-quarter-shared-2026-12-02.md`, `decisions/grok-krk-quarter-shared-2026-12-02.md`, `decisions/gemini-knight-follow-shared-2026-12-02.md`, `decisions/grok-knight-follow-shared-2026-12-02.md` |
| Reading copy pp. 12–13, arXiv p. 12 | `proof/README.md`, `decisions/whole-method-verification-2026-12-06.md`, `README.md#verify-the-methods` |
| p. 13 in both builds, software reference [1] | Repository root at `tree/1.0.0` |

The reserved software DOI `10.5281/zenodo.24607246` in reference [1] on p. 13 will resolve once that Zenodo record is published.
