# Remaining work

## Review procedure

- [ ] Start the separate Gemini instruction-first review of KRK quarter-board with the review programs of `784165da`: `tools/review_checker.py` `f379ab58…b561c` and `tools/review_paired_compare.py` `e922cffd…07ba7`. Claude Code audited the B2 repair and found no remaining blocker; the [audit record](decisions/selector-return-repair-audit-2026-12-01.md) gives the verdict. Codex establishes and records the isolation of the reviewer workspace at launch.
- [ ] Decide on two points of the selector form that the audit observed, neither blocking: `one_move` given as `None` is now a bad selector result, and a memory that Python hashes by identity passes the check but lets the states multiply until the state limit. Either the programs or one sentence each in `docs/litmus/selector-interface.md` can settle them; a change to that file changes the bytes of the initial packet.
- [ ] Time the first instruction-first review run with the shared checker and count its tokens per stage. Compare with the estimate in the [adoption record](decisions/shared-review-checker-2026-12-01.md): roughly 40–50% fewer tokens and half or more of the time.
- [ ] After that run, decide whether to remove the separate [high-level review](docs/high-level-review.md): its procedure, its request `docs/litmus/high-level.md` and the packet command of `tools/prepare_high_level_review.py`. The optional fourth stage needs the builder's written material and `tools/high_level_review_compare.py`. If the instruction-first review is not about as short as estimated, the high-level review keeps its use as the fast development check.

## Article candidate

- [ ] Obtain the second independent instruction-first review of KRK half-board using the adopted 1.2 “Reach the edge” and the revised 2.R2 and 2.F2 conditions. [Gemini reviewed this wording at 3323d740](decisions/gemini-krk-half-instruction-first-2026-12-01.md).
- [ ] Repeat the two instruction-first reviews of KRK quarter-board using the revised 2.3 sentence, “Move the rook to a square diagonally next to our king”, its note, the revised phase-two heading and entry, and the headings of rules 1.2 and 2.2. The earlier reviewers received the wording that distinguished our king's rank from our king's file, and the heading “Build the quarter cage”.
- [ ] Reconcile the earlier Knight Follow [Grok](decisions/grok-kqk-knight-follow-review-2026-11-26.md) and [Gemini](decisions/gemini-kqk-knight-follow-strict-2026-11-26.md) inputs and continuation findings with the final candidate, including the revised wording of 3.1 and 4.3, and identify which raw artifacts were checked locally.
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
