# Remaining work

## Article candidate

- [ ] Repeat whole-method verification on the final committed sources. Identify the source, checker and result record for every row in the paper. Check the mating bounds, both-turn repetition and agreement with the instructions. Follow the [publication gate](publication-readiness.md). The [run of 2026-12-05](decisions/whole-method-verification-2026-12-05.md) on commit `d1ed7c9a` passed. Before the release, repeat it on the final commit or show that no runtime source and no method document changed since.
- [ ] Finish the bibliography checks against the original publications. Check precedents before claiming historical priority for systematic use of the mate trap.
- [ ] Confirm the 1.0.0 DOI in Zenodo and assemble and test the archive. Record the final version tag and its exact commit. See the [publication plan](docs/authorship-and-publication.md#zenodo).
- [ ] After cutting the checked release, confirm the arXiv category, complete endorsement if requested, and inspect the submission preview. See the [submission steps](RELEASING.md#after-a-readiness-release-submit-the-paper-to-arxiv).

## Method books and companions

- [ ] Once the `1.0.0` tag exists, open the standalone-instructions link in the KRK half-board print edition and verify its destination before distribution. Check the measurement and project links against the same tag when preparing the release edition.

- [ ] Arrange an HTML-only reading of the current three method books. The requests are the book notes for [half-board](decisions/development/method-books/krk-half-board-method-book-notes.md), [quarter-board](decisions/development/method-books/krk-quarter-board-method-book-notes.md) and [Knight Follow](decisions/development/method-books/kqk-knight-follow-method-book-notes.md). The notes name the editions at commit `19ded626`.

## Deferred questions

- Quarter-board book polish from the 4 December review: distinguish the formal and illustrated corner-start headings in PDF bookmarks, reconsider the placement of the first-reading skip link, and decide whether the verification box should say that the checker represents the board. The separate 3.1 illustration idea is below.

- Decide which remaining wording proposals from Claude's 5 December half-board review to adopt. They include explaining when the approach square is defined, clarifying legal candidates and the 0.2 and 1.1 conditions, and illustrating the approach and trap. Check the optional merger of the tightening-square and rook-evasion rules separately if pursued. [Review and proposals](decisions/claude-krk-half-shared-2026-12-05.md#proposals-for-daniels-decision)

- Optional teaching idea for quarter-board rule **3.1 Shrink**: add a **How it works** box in the phase 3 lesson showing a one-square rook shrink and a two-square rook shrink, and explaining why two squares is the most the rook can move under this rule. Exercise A3.1 lets readers practise the two-square move. The proposed box would teach it before practice.
- Before making a stronger recovery guarantee, check both-turn repetition over every compliant prefix, one cage-preserving king-approach error and its complete permitted suffix. Cage loss, repeated errors, a nonzero clock and axis switching are separate cases.
- The introductory target wording (O3), two-by-two cage explanation (O7) and optional guarantee sentence (O9) remain proposals. See the [wording record](decisions/round-two-wording-followup.md).
- Decide whether to adopt any of the measured rook tie-breaks. The [potential improvements record](decisions/experiments-not-adopted-2026-11-23-to-25.md) gives the alternatives and their costs.
- Decide whether the explanations of the Knight Follow instructions keep the verb “restore” for a 3.4 move after Black has stepped out of knight distance. The rule is named Follow, and the method book says “follow” throughout since 2026-11-24. The verb is in the explanation of phase three, in two examples and in the heading “Restoring knight distance can also establish the target cage”, and once in the Knight Follow book notes.
