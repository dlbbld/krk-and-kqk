# Remaining work

## Article candidate

- [ ] Decide the three points on the explanations of the KRK half-board method document from [Grok’s review](decisions/grok-krk-half-shared-2026-12-02.md): the sentence “After each preparation, play resumes at 1.1”, the duplicated 1.1 example and phase zero in the plan of play. Grok reproduced the method from the same instruction excerpt that [Gemini reviewed at 3323d740](decisions/gemini-krk-half-instruction-first-2026-12-01.md), with complete equivalence on all 175,168 starts. Its comments on the companion are taken up; the playing instructions are unchanged.
- [ ] Repeat whole-method verification on the final committed sources. Identify the source, checker and result record for every row in the paper. Check the mating bounds, both-turn repetition and agreement with the instructions. Follow the [publication gate](publication-readiness.md).
- [ ] Check one count in the [proof notes](proof/README.md). The Knight Follow comparison section says the same script compares 313,336 pairs on the half-board files. The half-board table in the same document gives 313,984, and Codex’s review of 30 November found that both comparison scripts give 313,984 with 1,405,240 edges.
- [ ] Finish the bibliography checks against the original publications, including the ICGA Journal page range. Check precedents before claiming historical priority for systematic use of the mate trap.
- [ ] Finalise author name and affiliation, arXiv category and AI-assistance disclosure. Record the final version tag, exact commit and version-specific archive DOI when available. Regenerate and inspect the paper and its three instruction appendices together. See the [manuscript notes](paper/README.md) and [publication plan](docs/authorship-and-publication.md).

## Method books and companions

- [ ] After the paper review and all other reviews are complete, generate all three method-book PDFs on Windows from the final HTML. Check the A4 editions and add their download links to the book index.
- [ ] Once the `1.0.0` tag exists, open the standalone-instructions link in the KRK half-board print edition and verify its destination before distribution. Check the measurement and project links against the same tag when preparing the release edition.

- [ ] Decide whether the worked answers are shown the same way in all three method books. The half-board and quarter-board books print them open below the questions; the Knight Follow book folds them behind “Worked answers”. A reader who wants to try the exercises first can do so only in the third.
- [ ] Give the king approach much more weight in the KRK half-board method book. Daniel on 2026-11-29: it is a core element of the method. The book now treats it in the sections [A knight’s move across the fence](docs/methods/book/krk-half-board-method-book.html#approach), “Why a knight’s move?” and “The approach square on the last two ranks”. This follows once the playing instructions are finished.
- [ ] Decide the remaining editorial suggestions from the 4 December quarter-board book review. The separate 5.F1 diagram after the reflected game was removed at Daniel’s request. All 23 rule links in the phase openings reach the corresponding lesson. Phases 1–2 link to its heading and phases 3–5 to its quoted rule.
  - Daniel confirmed that the question links open the closed answers. All 20 links and their return links also worked in Chrome and Edge.
  - Daniel and Claude Code are handling the placement of **If you miss a step** and the duplicated tip.
- [ ] Arrange an HTML-only reading of the current three method books, including the new closing chapters. The requests are the book notes for [half-board](docs/methods/book/krk-half-board-method-book-notes.md), [quarter-board](docs/methods/book/krk-quarter-board-method-book-notes.md) and [Knight Follow](docs/methods/book/kqk-knight-follow-method-book-notes.md). The notes name the editions at commit `19ded626`, which hold the closing chapters with their corrections of 2026-11-28.

## Deferred questions

- Optional teaching idea for quarter-board rule **3.1 Shrink**: add a **How it works** box in the phase 3 lesson showing a one-square rook shrink and a two-square rook shrink, and explaining why two squares is the most the rook can move under this rule. Exercise A3.1 lets readers practise the two-square move. The proposed box would teach it before practice.
- Before making a stronger recovery guarantee, check both-turn repetition over every compliant prefix, one cage-preserving king-approach error and its complete permitted suffix. Cage loss, repeated errors, a nonzero clock and axis switching are separate cases.
- The introductory target wording (O3), two-by-two cage explanation (O7) and optional guarantee sentence (O9) remain proposals. See the [wording record](decisions/round-two-wording-followup.md).
- Decide whether to adopt any of the measured rook tie-breaks. The [potential improvements record](decisions/experiments-not-adopted-2026-11-23-to-25.md) gives the alternatives and their costs.
- Decide whether the explanations of the Knight Follow instructions keep the verb “restore” for a 3.4 move after Black has stepped out of knight distance. The rule is named Follow, and the method book says “follow” throughout since 2026-11-24. The verb is in the explanation of phase three, in two examples and in the heading “Restoring knight distance can also establish the target cage”, and once in the Knight Follow book notes.
