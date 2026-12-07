# Remaining work

## Article candidate

- [ ] After Codex has rebuilt `paper/paper.pdf` from today's paper changes, rewrite the [readiness record](decisions/readiness-1.0.0-2026-12-06.md) once for the new candidate (Daniel, 2026-12-07; T4 of the release-day paper review of 7 December). Name the new candidate and runtime source identity `dfb8de021c2f3b69`; the removal of the unadopted experiments (`3d0a722b`) and the re-pinned games; the Lean comment change (`691845d6`) with its rebuild and comparison; the paper changes O3 to O9 and M1; the rebuilt print editions; and the closing review of `398a2496` and the release-day review of `c4f3c9a0` in the “Claim scope and manuscript” row. Base it on a full check run of the candidate.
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
- [ ] After the release, give all three methods one shared **How to follow the instructions** section (Daniel, 2026-12-07; M1 and O4 of the release-day paper review of 7 December). Only its first line differs: “Start with phase zero.” for KRK Half-board and KQK Knight Follow, “Start with phase one.” for KRK Quarter-board. The list of manoeuvres (“The numbered steps in … are the moves of a manoeuvre”) and the phase-zero rule sentences go, because every manoeuvre is announced in its rule. “Rule numbers” becomes “Rule labels”, also in the three method books and in Section 2 of the paper. Knight Follow defines “manoeuvre” although it has none; Daniel accepts this one exception to defining only words a method uses for the shared section. The move guarantees take Knight Follow's form with its scope paragraph, which also limits them to rules play actually reaches (O4). Claude's adjustments [A] to [C], which make the text read as one, are marked; Daniel approved them on 2026-12-07:

  > Start with phase one. *(KRK Half-board and KQK Knight Follow: “Start with phase zero.”)*
  >
  > A **manoeuvre** is a sequence of numbered White moves, with a Black reply between successive moves. Perform its steps in order before resuming the rule checks as instructed.
  >
  > Each rule and each manoeuvre step begins with a bold heading that describes its purpose. The headings add no instruction.
  >
  > Rule labels identify the phase and the rule within it. For example, **1.1** is the first rule of phase one. **R** and **F**, where present, identify rank and file play.
  >
  > [A] Enter a phase only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check.
  >
  > **Note:** Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it.
  >
  > When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate.
  >
  > On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen.
  >
  > **Scope of the move guarantees.** From every legal starting position, first check the entry condition of [B] the phase you start with. A guarantee about a rule applies only when the instructions actually lead you to check that rule in that position. This covers every permitted White choice and every legal Black reply. To test a proposed counterexample, show how the method reaches both the board position and the rule being checked.
  >
  > Whenever you enter a phase or [C] resume checking at the rule you are referred to, one pass through the applicable rules supplies a move. When you reach a rule whose condition holds, it supplies at least one move. An instruction marked (*) allows exactly one move when it applies. These guarantees add no check for the player.
  >
  > **Exit state** describes the position in which a phase is left: after Black's reply to the phase's last White move, or immediately after that White move if it gives checkmate. A phase that can end the game says so in its exit state. It adds no check for the player.

  [A] replaces “Enter it only if …”, whose “it” referred to the start sentence. [B] replaces Knight Follow's “phase zero”, which would be wrong for Quarter-board. [C] replaces Knight Follow's “resume at a specified rule” with the wording of the paragraph above it.
- [ ] After the release, label the branches of the KRK Quarter-board [rare corner start mate](docs/methods/krk-quarter-board-method.md#rare-corner-start-mate) so every move has its own label (Daniel, 2026-12-07). Today the program labels both the first move of the three-move manoeuvre and the single mating move “1.1(1)”, which Gemini's quarter-board review flagged ([record](decisions/gemini-krk-quarter-shared-2026-12-02.md)). A (kings sharing a file) gets **A.1**, “If the rook is on the kings' file or an adjacent file, perform this three-move manoeuvre”, with steps A.1(1) Prepare rook waiting move, A.1(2) Rook waiting move and A.1(3) Rank mate, and **A.2**, “Otherwise”, the single Rank mate. B (kings sharing a rank) gets B.1 and B.2 in the same way. A.2 has no step number, because the single mate is not a manoeuvre; a one-move rule such as 5.R1 Mate has none either. Program labels, annotated games and method book captions follow the new labels; this changes the runtime source identity.
- [ ] In KQK Knight Follow, the introduction says the instructions include “the mating manoeuvres”, and the explanations say “Where the rule is a manoeuvre”, although the method has no manoeuvre in the sense of the paper's Section 3. Knight Follow is frozen; change it only if Daniel names it (M1 of the release-day paper review of 7 December).
- [ ] Simplify step 2 of the KRK Half-board [king approach square definition](docs/methods/krk-half-board-method.md#king-approach). Proposed wording for rank play is “From that square, step one square along the rank towards the farther edge of the board.” Use “along the file” in file play.

## Deferred questions

- Decide which remaining wording proposals from Claude's 5 December half-board review to adopt. They include clarifying legal candidates and the 0.2 and 1.1 conditions, and illustrating the approach and trap. Check the optional merger of the tightening-square and rook-evasion rules separately if pursued. [Review and proposals](decisions/claude-krk-half-shared-2026-12-05.md#proposals-for-daniels-decision)

- Before making a stronger recovery guarantee, check both-turn repetition over every compliant prefix, one cage-preserving king-approach error and its complete permitted suffix. Cage loss, repeated errors, a nonzero clock and axis switching are separate cases.
- The introductory target wording (O3), two-by-two cage explanation (O7) and optional guarantee sentence (O9) remain proposals. See the [wording record](decisions/round-two-wording-followup.md).
- Decide whether to adopt any of the measured rook tie-breaks. The [potential improvements record](decisions/experiments-not-adopted-2026-11-23-to-25.md) gives the alternatives and their costs.
- Decide whether the explanations of the Knight Follow instructions keep the verb “restore” for a 3.4 move after Black has stepped out of knight distance. The rule is named Follow, and the method book says “follow” throughout since 2026-11-24. The verb is in the explanation of phase three, in two examples and in the heading “Restoring knight distance can also establish the target cage”, and once in the Knight Follow book notes.
