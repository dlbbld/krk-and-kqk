# Remaining work

## Review procedure

- [ ] Using the [measured quarter-board review](decisions/gemini-krk-quarter-shared-2026-12-02.md), decide whether to remove the separate [high-level review](docs/high-level-review.md): its procedure, its request `docs/litmus/high-level.md` and the packet command of `tools/prepare_high_level_review.py`. The optional fourth stage needs the builder's written material and `tools/high_level_review_compare.py`. If the instruction-first review is not about as short as estimated, the high-level review keeps its use as the fast development check.

## Article candidate

- [ ] Decide the three points on the explanations of the KRK half-board method document from [Grok’s review](decisions/grok-krk-half-shared-2026-12-02.md): the sentence “After each preparation, play resumes at 1.1”, the duplicated 1.1 example and phase zero in the plan of play. Grok reproduced the method from the same instruction excerpt that [Gemini reviewed at 3323d740](decisions/gemini-krk-half-instruction-first-2026-12-01.md), with complete equivalence on all 175,168 starts. Its comments on the companion are taken up; the playing instructions are unchanged.
- [ ] Decide the sentence “Either piece may move” in the explanations of phases three and four of the KRK quarter-board method document, from [Grok’s review](decisions/grok-krk-quarter-shared-2026-12-02.md): on a single turn only one piece has a permitted move. Grok reproduced the method from the same instruction excerpt that [Gemini reviewed at 65728fab](decisions/gemini-krk-quarter-shared-2026-12-02.md), with complete equivalence on all 175,168 starts. Its comments on the companion are taken up, except a diagram of the stalemate after connecting too early; the playing instructions are unchanged.
- [ ] Establish the second independent instruction-first review of the final Knight Follow wording. The [December 2 Gemini review](decisions/gemini-knight-follow-shared-2026-12-02.md) covers 3.1 and 4.3. Compare the [November 26 Grok inputs](decisions/grok-kqk-knight-follow-review-2026-11-26.md) against the exact final candidate and obtain a fresh reading for uncovered wording.
- [ ] Repeat whole-method verification on the final committed sources. Identify the source, checker and result record for every row in the paper. Check the mating bounds, both-turn repetition and agreement with the instructions. Follow the [publication gate](publication-readiness.md).
- [ ] Finish the bibliography checks against the original publications, including the ICGA Journal page range. Check precedents before claiming historical priority for systematic use of the mate trap.
- [ ] Finalise author name and affiliation, arXiv category and AI-assistance disclosure. Record the final version tag, exact commit and version-specific archive DOI when available. Regenerate and inspect the paper and its three instruction appendices together. See the [manuscript notes](paper/README.md) and [publication plan](docs/authorship-and-publication.md).

## Method books and companions

- [ ] Decide whether the worked answers are shown the same way in all three method books. The half-board and quarter-board books print them open below the questions; the Knight Follow book folds them behind “Worked answers”. A reader who wants to try the exercises first can do so only in the third.
- [ ] Give the king approach much more weight in the KRK half-board method book. Daniel on 2026-11-29: it is a core element of the method. The book now treats it in the sections [A knight’s move across the fence](docs/methods/illustrated/krk-half-board-method-book.html#approach), “Why a knight’s move?” and “The approach square on the last two ranks”. This follows once the playing instructions are finished.
- [ ] Arrange an HTML-only reading of the current three island books, including the new closing chapters. The requests are the book notes for [half-board](docs/methods/illustrated/krk-half-board-method-book-notes.md), [quarter-board](docs/methods/illustrated/krk-quarter-board-method-book-notes.md) and [Knight Follow](docs/methods/illustrated/kqk-knight-follow-method-book-notes.md). The notes name the editions at commit `19ded626`, which hold the closing chapters with their corrections of 2026-11-28.

## Deferred questions

- Before making a stronger recovery guarantee, check both-turn repetition over every compliant prefix, one cage-preserving king-approach error and its complete permitted suffix. Cage loss, repeated errors, a nonzero clock and axis switching are separate cases.
- The introductory target wording (O3), two-by-two cage explanation (O7) and optional guarantee sentence (O9) remain proposals. See the [wording record](decisions/round-two-wording-followup.md).
- Decide whether to adopt any of the measured rook tie-breaks. The [potential improvements record](decisions/experiments-not-adopted-2026-11-23-to-25.md) gives the alternatives and their costs.
- Decide whether the explanations of the Knight Follow instructions keep the verb “restore” for a 3.4 move after Black has stepped out of knight distance. The rule is named Follow, and the method book says “follow” throughout since 2026-11-24. The verb is in the explanation of phase three, in two examples and in the heading “Restoring knight distance can also establish the target cage”, and once in the Knight Follow book notes.
- If a new print edition is requested, build the Knight Follow method book PDF from the current HTML.
