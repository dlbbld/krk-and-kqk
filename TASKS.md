# Remaining work

## Article candidate

- [ ] Assemble and test the Zenodo archive from the final tag. Record the final version tag and its exact commit. Before publishing the record, set its publication date to the release day and add a description. The DOI `10.5281/zenodo.24607246` is reserved on the draft, which carries the title cited in reference [1]. See the [publication plan](docs/authorship-and-publication.md#zenodo).
- [ ] After cutting the checked release, verify that Logic in Computer Science (`cs.LO`) is selected as the primary category in the submission form, complete endorsement if requested, and inspect the submission preview. See the [submission steps](RELEASING.md#after-a-readiness-release-submit-the-paper-to-arxiv).

## Method books and companions

- [ ] Before creating the `1.0.0` tag, set the printed edition date and the `datetime` attribute in all three HTML method books to the actual release date. Rebuild and verify all three PDFs from those HTML files, confirm the date on their first pages, and commit the HTML and PDFs before tagging.

- [ ] Once the `1.0.0` tag exists, open the standalone-instructions link in the KRK half-board print edition and verify its destination before distribution. Check the measurement and project links against the same tag when preparing the release edition.

- [ ] Arrange an HTML-only reading of the current three method books. The requests are the book notes for [half-board](decisions/development/method-books/krk-half-board-method-book-notes.md), [quarter-board](decisions/development/method-books/krk-quarter-board-method-book-notes.md) and [Knight Follow](decisions/development/method-books/kqk-knight-follow-method-book-notes.md). The notes name the editions at commit `19ded626`.

## Potential method book improvements

- [x] Added the **3.1 Shrink** illustration to the Quarter-board method book. The 3.1 lesson now shows a two-square shrink (Re3) with the position before and after, says that a shrink moves the rook one square or two at most, and says when a two-square shrink occurs (commits `622384d0` and `8db393a4`).
- [x] Distinguished the Quarter-board corner-start worked-example headings from the formal file and rank instructions in the PDF bookmarks.
- Consider the placement of the Quarter-board first-reading skip link and whether the verification box should explain how the checker represents the board.

## Potential method instruction improvements

- [ ] In KRK Half-board, consider making the last sentence of [Select rank or file](docs/methods/krk-half-board-method.md#select-rank-or-file) name the first rule explicitly. Proposed wording is “Start checking at 2.R1 for rank play or 2.F1 for file play.”
- [ ] In KRK Half-board and KRK Quarter-board, limit the guarantee “The instructions guarantee that a rule whose condition holds supplies at least one move” to the rules the player actually reaches by following the instructions. As written it also covers positions or remembered states that play never reaches, where some rules would supply no move. KQK Knight Follow already says “When you reach a rule whose condition holds”. The paper states the limit in Section 5.3 since 2026-12-07 (O4 of the release-day paper review of 7 December).
- [ ] In KRK Quarter-board, stop counting the one-move “Otherwise” branches of the [rare corner start mate](docs/methods/krk-quarter-board-method.md#rare-corner-start-mate) (A: 1. Rank mate; B: 1. File mate) as manoeuvres. “How to follow the instructions” says that the numbered steps of the rare corner start mate are the moves of a manoeuvre, but a manoeuvre is defined as a sequence of moves with Black's replies between them, and the note already speaks only of the three-move manoeuvres. Possible wording: “The numbered steps in 3.2, 5.R2, 5.F2 and the three-move manoeuvres of the rare corner start mate are the moves of a manoeuvre.” No player can play a wrong move from the current text. The paper says “a manoeuvre of up to three numbered moves” since 2026-12-07 (M1 of the release-day paper review of 7 December).
- [ ] In KQK Knight Follow, the introduction says the instructions include “the mating manoeuvres”, and the explanations say “Where the rule is a manoeuvre”, although the method has no manoeuvre in the sense of the paper's Section 3. Knight Follow is frozen; change it only if Daniel names it (M1 of the release-day paper review of 7 December).
- [ ] Simplify step 2 of the KRK Half-board [king approach square definition](docs/methods/krk-half-board-method.md#king-approach). Proposed wording for rank play is “From that square, step one square along the rank towards the farther edge of the board.” Use “along the file” in file play.

## Deferred questions

- Decide which remaining wording proposals from Claude's 5 December half-board review to adopt. They include clarifying legal candidates and the 0.2 and 1.1 conditions, and illustrating the approach and trap. Check the optional merger of the tightening-square and rook-evasion rules separately if pursued. [Review and proposals](decisions/claude-krk-half-shared-2026-12-05.md#proposals-for-daniels-decision)

- Before making a stronger recovery guarantee, check both-turn repetition over every compliant prefix, one cage-preserving king-approach error and its complete permitted suffix. Cage loss, repeated errors, a nonzero clock and axis switching are separate cases.
- The introductory target wording (O3), two-by-two cage explanation (O7) and optional guarantee sentence (O9) remain proposals. See the [wording record](decisions/round-two-wording-followup.md).
- Decide whether to adopt any of the measured rook tie-breaks. The [potential improvements record](decisions/experiments-not-adopted-2026-11-23-to-25.md) gives the alternatives and their costs.
- Decide whether the explanations of the Knight Follow instructions keep the verb “restore” for a 3.4 move after Black has stepped out of knight distance. The rule is named Follow, and the method book says “follow” throughout since 2026-11-24. The verb is in the explanation of phase three, in two examples and in the heading “Restoring knight distance can also establish the target cage”, and once in the Knight Follow book notes.
