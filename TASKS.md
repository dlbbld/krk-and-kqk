# Remaining work

## Article candidate

- [ ] Repeat whole-method verification on the final committed sources. Identify the source, checker and result record for every row in the paper. Check the mating bounds, both-turn repetition and agreement with the instructions. Follow the [publication gate](publication-readiness.md). The [run of 2026-12-05](decisions/whole-method-verification-2026-12-05.md) on commit `d1ed7c9a` passed. Before the release, repeat it on the final commit or show that no runtime source and no method document changed since.
- [x] Corrected the half-board count in the [proof notes](proof/README.md). Both comparison scripts report 313,984 pairs with 1,405,240 compared edges and zero differences. See the [verification record](decisions/whole-method-verification-2026-12-05.md#lean-proofs).
- [ ] Finish the bibliography checks against the original publications. Check precedents before claiming historical priority for systematic use of the mate trap.
- [x] Confirmed the author name, affiliation and correspondence email in the [manuscript](paper/paper.tex).
- [x] Finalised the manuscript's AI-assistance disclosure against the arXiv policy.
- [x] Regenerated and inspected the paper and its three instruction appendices together. The arXiv source ZIP compiled from a clean extraction. The [candidate record](decisions/readiness-1.0.0-2026-12-06.md) identifies the files and documents why the existing independent reviews apply to the explicit starting-phase wording.
- [x] Made the GitHub repository public and verified that the published branch exposes all three HTML books and their A4 PDFs without signing in.
- [ ] Confirm the 1.0.0 DOI in Zenodo and assemble and test the archive. Record the final version tag and its exact commit. See the [publication plan](docs/authorship-and-publication.md#zenodo).
- [ ] After cutting the checked release, confirm the arXiv category, complete endorsement if requested, and inspect the submission preview. See the [submission steps](RELEASING.md#after-a-readiness-release-submit-the-paper-to-arxiv).

## Method books and companions

- [x] Built and checked the three Windows A4 print editions dated 6 December 2026. Added the PDF downloads to the [book index](docs/methods/book/README.md).
- [ ] Once the `1.0.0` tag exists, open the standalone-instructions link in the KRK half-board print edition and verify its destination before distribution. Check the measurement and project links against the same tag when preparing the release edition.

- [x] Decide whether the worked answers are shown the same way in all three method books. Done: all three books now fold the answers of each practice section behind a closed “Answers” heading, so a reader can try the exercises first in every book.
- [x] Gave the king approach more space in the KRK half-board method book. The book covers it in [A knight’s move across the fence](docs/methods/book/krk-half-board-method-book.html#approach), the explanation of the knight’s move, and separate rank and file examples near the edge.
- [ ] Decide the remaining optional editorial suggestions from the 4 December quarter-board book review.
  - [x] Applied Daniel’s seven decisions, removed the separate 5.F1 diagram after the reflected game, and checked all 23 rule links from the phase openings. Phases 1–2 link to lesson headings and phases 3–5 to the quoted rules.
  - [x] Verified that all 20 practice links open the closed answers in Chrome and Edge, and that their return links work.
  - [x] The placement of **If you miss a step** and the duplicated tip. Done on 4 December: each tip stands once, and the playing instructions hold no tip.
- [ ] Arrange an HTML-only reading of the current three method books. The requests are the book notes for [half-board](docs/methods/book/krk-half-board-method-book-notes.md), [quarter-board](docs/methods/book/krk-quarter-board-method-book-notes.md) and [Knight Follow](docs/methods/book/kqk-knight-follow-method-book-notes.md). The notes name the editions at commit `19ded626`.
  - [x] Checked the three closing chapters against the method graphs and applied the approved corrections. See the [closing chapter check](decisions/method-books-why-the-method-works-check-2026-11-28.md).

## Deferred questions

- Decide which remaining wording proposals from Claude's 5 December half-board review to adopt. They include explaining when the approach square is defined, clarifying legal candidates and the 0.2 and 1.1 conditions, and illustrating the approach and trap. Check the optional merger of the tightening-square and rook-evasion rules separately if pursued. [Review and proposals](decisions/claude-krk-half-shared-2026-12-05.md#proposals-for-daniels-decision)

- Optional teaching idea for quarter-board rule **3.1 Shrink**: add a **How it works** box in the phase 3 lesson showing a one-square rook shrink and a two-square rook shrink, and explaining why two squares is the most the rook can move under this rule. Exercise A3.1 lets readers practise the two-square move. The proposed box would teach it before practice.
- Before making a stronger recovery guarantee, check both-turn repetition over every compliant prefix, one cage-preserving king-approach error and its complete permitted suffix. Cage loss, repeated errors, a nonzero clock and axis switching are separate cases.
- The introductory target wording (O3), two-by-two cage explanation (O7) and optional guarantee sentence (O9) remain proposals. See the [wording record](decisions/round-two-wording-followup.md).
- Decide whether to adopt any of the measured rook tie-breaks. The [potential improvements record](decisions/experiments-not-adopted-2026-11-23-to-25.md) gives the alternatives and their costs.
- Decide whether the explanations of the Knight Follow instructions keep the verb “restore” for a 3.4 move after Black has stepped out of knight distance. The rule is named Follow, and the method book says “follow” throughout since 2026-11-24. The verb is in the explanation of phase three, in two examples and in the heading “Restoring knight distance can also establish the target cage”, and once in the Knight Follow book notes.
