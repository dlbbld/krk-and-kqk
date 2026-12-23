# Remaining work

## KBBK bishop-only setup

- [ ] Find a human-playable way to reach the correct central pair with
  bishops alone, leaving the king fixed throughout phase one. Phase zero
  stays separate. With [Bc5 or Bd6 under rule 1.7a](decisions/kbbk-corner-entry-2026-12-22.md),
  our king now stays in its corner until the pair is ready or a bishop
  gives mate. Outside the corners, rules 1.1, 1.2, 1.8 and 1.9 still
  allow premature king moves. Check all choices and defences,
  keep early bishop mates separate,
  and show Daniel any positions where the goal cannot be forced.
  Obtain explicit agreement before adopting any new playing rule or
  exception.
- [ ] With Black on g4 the [direct six](docs/methods/examples/kbbk/six.pgn)
  now works. With Black on e6 instead the [32-move game](docs/methods/examples/kbbk/longest.pgn)
  from `8/8/4k3/8/8/8/1K5B/1B6 w - - 0 1` still plays
  1.Kc2 under rule 1.2 and 3.Kd2 under rule 1.8. Investigate how to
  find the bishop route starting with 1.Be4 and 2.Bg1 using a general
  playing instruction. This is an analysis line only.

## Article candidate

- [ ] After cutting the checked release, verify that Logic in Computer Science (`cs.LO`) is selected as the primary category in the submission form, complete endorsement if requested, and inspect the submission preview. See the [submission steps](RELEASING.md#after-a-readiness-release-submit-the-paper-to-arxiv).

## Method books and companions

- [ ] Once the `1.0.0` tag exists, open the standalone-instructions link in the KRK half-board print edition and verify its destination before distribution. Check the measurement and project links against the same tag when preparing the release edition.

- [ ] Arrange an HTML-only reading of the current three method books. The requests are the book notes for [half-board](decisions/development/method-books/krk-half-board-method-book-notes.md), [quarter-board](decisions/development/method-books/krk-quarter-board-method-book-notes.md) and [Knight Follow](decisions/development/method-books/kqk-knight-follow-method-book-notes.md). The notes name the editions at commit `19ded626`.

## Potential method book improvements

- Consider the placement of the Quarter-board first-reading skip link and whether the verification box should explain how the checker represents the board.
- Quarter-board, **Three-move manoeuvre · Rook already connected**, in both the file case and the rank case: in the print edition the mate that follows is set at the right of the page and laid out vertically, where the books otherwise lay such boards out horizontally. Daniel noted it on 2026-12-08 and keeps it for 1.0.0 as a touch of variety.
- Practice: the spacing around the questions and, above all, the answers could be better. Daniel noted it on 2026-12-08 and keeps it as it is for 1.0.0.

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

## Method independence

Found on 2026-12-23 by a read-only check: no method should use code of another
method, apart from genuinely shared code such as the chess rules. Daniel asked
to record these findings and not to fix them yet. No fix changes a playing rule.
Fixes in `src/` or `proof/` change the source identity, so the example games
need re-pinning afterwards.

- [ ] Lean proofs: the KRK Quarter-board proof imports the half-board files
  (`proof/QuarterMethod.lean` imports `Game.lean`, which imports the half-board
  `Method.lean`) and uses `corner`, `opposition` and `smallest` from
  `Method.lean`. The KQK Knight Follow proof imports the half-board `Table.lean`
  (`proof/KnightFollowGame.lean`) and uses `boards`, `unknown` and `dead`. Move
  these six generic definitions into a shared file, so that neither proof loads
  the half-board method.
- [ ] KRK King-Pursuit has a second, outdated implementation:
  `tools/krk_king_pursuit.py` ("Explore the KRK King-Pursuit study") plays the
  prototype of 8 December in `tools/checks/active_krk_probe.py` (audited by
  `tools/checks/krk_dec1_audit.py`), not the adopted rules checked by
  `tools/checks/krk_king_pursuit_all_starts.py`. Nothing refers to it. Decide
  whether to remove it or rename it as the prototype.
- [ ] Move `half_board_cage` (with `Axis`) from the shared `src/board.rs` into
  `src/krk/half.rs`; only the half-board method uses it.
- [ ] Remove `corner_opposition` and `empty_edge_line` from `src/board.rs`; no
  current method uses them (left over from the removed queen methods).
- [ ] `tools/checks/knight_follow_inversion_paths.py` imports `graph_data` from
  the half-board experiment `krk_half_edge_push_experiment.py` but defines its
  own `graph_data`, so the import is unused. Remove the import.

The check scanned the checkers under `tools/` for imports between methods by
file name and did not read each one in full.

## Deferred questions

- Decide how the [reader documentation](docs/README.md) describes KRK King-Pursuit. Its section "Method in development" still says the branch contains "the playable study, experimental rules and verification commands", although Daniel has adopted the King-Pursuit rules for every starting position ([record](decisions/drafts/krk-king-pursuit-all-starts.md)).
- Decide whether to adopt any rules of the King-Pursuit edge-plan experiment: the rook cuts towards the edge nearest Black's king and our king walks along that edge. Four designs mated from every start, with a longest game of 32 to 33 White moves rather than the expected 25, because Black escapes towards the centre. Nothing is adopted. See the [experiment record](decisions/drafts/krk-king-pursuit-edge-plan-experiment.md).
- Decide whether AGENTS.md should only link to [RELEASING.md](RELEASING.md#publish) for the rule that a pushed version tag is permanent. Both state it today in almost the same words, against the rule of one definition in one place.

- Decide which remaining wording proposals from Claude's 5 December half-board review to adopt. They include clarifying legal candidates and the 0.2 and 1.1 conditions, and illustrating the approach and trap. Check the optional merger of the tightening-square and rook-evasion rules separately if pursued. [Review and proposals](decisions/claude-krk-half-shared-2026-12-05.md#proposals-for-daniels-decision)

- Before making a stronger recovery guarantee, check both-turn repetition over every compliant prefix, one cage-preserving king-approach error and its complete permitted suffix. Cage loss, repeated errors, a nonzero clock and axis switching are separate cases.
- The introductory target wording (O3), two-by-two cage explanation (O7) and optional guarantee sentence (O9) remain proposals. See the [wording record](decisions/round-two-wording-followup.md).
- Decide whether to adopt any of the measured rook tie-breaks. The [potential improvements record](decisions/experiments-not-adopted-2026-11-23-to-25.md) gives the alternatives and their costs.
- Decide whether the explanations of the Knight Follow instructions keep the verb “restore” for a 3.4 move after Black has stepped out of knight distance. The rule is named Follow, and the method book says “follow” throughout since 2026-11-24. The verb is in the explanation of phase three, in two examples and in the heading “Restoring knight distance can also establish the target cage”, and once in the Knight Follow book notes.
