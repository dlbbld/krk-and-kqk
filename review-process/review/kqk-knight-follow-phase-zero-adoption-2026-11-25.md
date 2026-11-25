# Review of the Knight Follow phase-zero adoption

Reviewed commit `9b0217ba33f1cbfe8b2bb5bb10fc8edce4e8b0b3`. Adopted runtime source identity `c2ae5cb5aed561e8`. The range starts with `7c630aac`, against its parent `0f66b8d3`. The unrelated KRK Lean probe at `9eaaf80b` is outside this review.

The rebuilt controller mates from all 144,508 legal starts. The longest line takes 31 White moves, and the mean of the per-start longest lines is 14.382788496. The formal phase-two continuations agree with the controller. The standalone book teaches a different continuation, and the explanation given for the teaching-game selection has counterexamples.

## KF-1 · The book can keep the player in phase two after 2.1

The playing guide says “After the reply, repeat this step unless she is then at knight distance.” The lesson gives the same direction. This applies the test for leaving 2.2 to a move made under 2.1. With White Ka1/Qb1 against Kg7, 2.1 requires **1.Qf5**. After **1...Kh8**, the queen is outside knight distance. The adopted method proceeds to phase three and requires **2.Qg5** under 3.1. Repeating the book's phase-two step also permits **2.Qd7** and **2.Qg4**. The Rust test `knight_distance_then_corner_finish_needs_no_reposition_rule` exercises this exact position. State the two continuations separately in both places. After a move to knight distance, proceed after every Black reply. After the adjacent-line move, use Black's reply to decide whether to proceed or resume at 2.1. [Book lesson and playing guide](../../docs/methods/illustrated/kqk-knight-follow-method-book.html#approach) · [Adopted rules](../../docs/methods/kqk-knight-follow-method.md#phase-two-establish-knight-distance)

## KF-2 · Edge preparation, 2.2 and a king wait can occur together

The handoff says no game from an edge-preparation start shows both 2.2 and a king wait. A traversal of the adopted graph finds **48 of the 176 starts whose first rule is 1.2** admit both on a single path. White Ke7/Qf7 against Kc6 gives this ten-move example. The queen reaches the king-free h-file, builds on move 2, uses 2.2 on move 3, and the king waits on move 6. It also keeps the d7/c6/b7 finish.

```text
1. Qh5 Kb6 2. Qd1 Ka6 3. Qb3 Ka5 4. Qc4 Kb6 5. Qd5 Kc7
6. Ke6 Kb8 7. Qd7 Ka8 8. Kd6 Kb8 9. Kc6 Ka8 10. Qb7#
```

An a-file preparation **and** subsequent a-file inversion are also possible. With White Kf1/Qd7 against Ke3, 3.Qc4 is 2.2, 6.Ke1 is the wait and 11.Qc6 is the inversion. This game locks on b5.

```text
1. Qa7+ Ke4 2. Qa2 Kf5 3. Qc4 Ke5 4. Qd3 Kf4 5. Qe2 Kg3
6. Ke1 Kf4 7. Qd3 Ke5 8. Qc4 Kd6 9. Qb5 Kc7 10. Qa6 Kb8
11. Qc6 Ka7 12. Qb5 Ka8 13. Kd2 Ka7 14. Kc3 Ka8 15. Kc4 Ka7
16. Kc5 Ka8 17. Kc6 Ka7 18. Qb7#
```

I replayed both scores and their rule labels with the stateful Rust controller, the document model and python-chess. The committed 15-move game also replays correctly. A narrower selection trade-off does hold in the graph search: requiring a non-corner edge-file first move, 2.2, a wait, an inversion from the a-file and the final move d7-b7 together yielded no line. The separate 2.2 example is a valid editorial choice. [Committed teaching game](../../docs/methods/examples/kqk-knight-follow-illustrated-complete.pgn)

## KF-3 · The book carries an experimental count over from the shrink method

The inversion lesson says removing the inversions loses the guarantee from **50,492** starts. That was the November 23 measurement. On the November 25 controller the corresponding number is **53,252**. The illustrated repetition still explains the need for inversion. Date the historical figure or replace it with a measurement for the current rules. [Inversion lesson](../../docs/methods/illustrated/kqk-knight-follow-method-book.html#why-invert)

**Patched-build measurement.** In a separate copy of `9b0217ba`, inside `reach_final_cage` in `src/kqk/knight_follow.rs`, delete the complete outer `if knight_distance(queen, black) {` block immediately before `let queen_moves = cage_moves(`. This removes only the two inversion returns and falls through to ordinary following. With LF source this produces runtime identity `5f492582106dee6b`. The release binary's `--knight-follow audit` reports 91,256 guaranteed mating starts and 53,252 failing starts. These experimental counts describe the disabled inversions.

## KF-4 · The paper overstates the coverage of the two earlier reviews

The paper says the reviewers covered phase one “as printed here.” Both the meaning and the body of 1.1 changed. In the reviewed text, Kb6/Qc7 against Ka8 permits Qb7# as a cage-building move and 1.1 explicitly handles mate. Today 0.1 takes that position, the four-square result is excluded from 1.1, and 1.1 has a different continuation and exit. Identify the text and phase-one behavior the reviewers actually saw. The article already makes the corresponding qualification for phase two. [Paper, independent reviews](../../paper/main.tex) · [Gemini's exact input](https://github.com/dlbbld/krk-and-kqk/blob/db07505a/docs/methods/kqk-knight-follow-method.md)

## KF-5 · The separate exit-state checker still accepts a four-square block

The Knight Follow phase-one and phase-two predicates still call the shared `kqk_cage`, which excludes only six-square blocks. Passing Kc6/Qb7 against Ka8 to the phase-one predicate returns true. The method's document model rejects that block as a valid cage. This is a predicate-level negative control using a mated placement. Terminal graph edges are checked separately, and the adopted graph has no erroneous exit here. Use the revised validity test for Knight Follow in this checker and preserve the other queen methods' definitions. [Exit predicates](../../tools/checks/exit_state_check.py)

## KF-6 · The book-review request sends the reviewer to an older edition

The updated checklist asks for the corner mate and 2.2 while its first instruction opens book commit `d4305108`, which teaches the shrink. Its cross-check links instructions at `384146f1`, it asks for a 32-move longest game, and it asks the reader to test a Manhattan-distance explanation that the current book explicitly omits. Pin the new book and its matching instructions and identify the 31-move longest defence before using this brief for another review. [Book-review request](../../docs/methods/illustrated/kqk-knight-follow-method-book-notes.md)

## KF-7 · Correct the remaining reader-facing descriptions of the opening

The root README still says Knight Follow has no phase zero and phase one handles those starts (line 89). The development-history paragraph also opens by saying phase two “now makes one maximum” shrink (line 228). Date those earlier descriptions so readers reach the adopted opening. The method explanation itself says “Only 0.1 moves the queen there” (line 261), although 4.2 also moves to the square diagonally next to the cage corner. Qualify that statement to the opening or name both mating rules. [README](../../README.md) · [Method explanation](../../docs/methods/kqk-knight-follow-method.md#explanations)

## KF-8 · The teaching-game check emits a stale move count

The check asserts four occurrences of 3.4 and then writes `following_moves=3` into a successful result. The actual moves are 5.Qb3, 6.Qa4, 8.Qc6 and 9.Qd7. Three start at knight distance. The fourth restores it after Black's reply. Report the total from the verified moves, or name the field for the subset it counts. [Teaching-game checker](../../tools/checks/knight_follow_complete_game.py)

## KF-9 · The high-level review packet gives away the opening count

I generated the high-level packet at `9b0217ba` from the matching graph. The builder succeeded and the reviewer-facing `method.md` says precisely **192** legal starting positions enter phase zero. That gives a reviewer a measured target for interpreting the new opening. The existing removal list for Knight Follow is empty. Remove this sentence from the exported high-level packet and check for the leak there, keeping the count in the author-facing method document. The instruction-first excerpt already stops before this explanation.

The same packet contains the obsolete `illustrated-shrink-first-01.svg` and `illustrated-tied-shrink-01.svg` diagrams, even though the corresponding games have been removed or renamed and the current companion links neither image. The builder copies the whole images directory. Selecting current companion image references would keep these retired examples out of the reviewer's inputs. [High-level packet builder](../../tools/prepare_high_level_review.py) · [Packet policy](../../docs/high-level-review.md#hidden-figures)

## Verification scope

- The current release-build graph SHA-256 is `a58110db9ea7e06f35443825628a76ffb13b6eb6b5e2fc090c25da1a4e7ed761`, matching the adoption receipt byte for byte. The document-model rerun reached 288,744 pairs with zero gaps and zero mismatches. Phase zero supplies the first move in 192 starts. Rule 2.2 offers two to five moves and occurs at most twice on a path.
- I also built the immediate baseline, runtime identity `fc46cb6b5a29dbd7`, and joined the two exported root tables by FEN. All 144,508 pairs matched the receipt's change histogram and both extreme examples. The counts are 10,152 shorter, 32,464 longer and 101,892 equal. The current graph has 64 starts at the maximum.
- The two focused Rust test binaries passed all 37 tests. The six-method interface check passed, including generated appendices. The illustrated-guide checker replayed all 58 games and 525 White choices, including all thirteen Knight Follow rules. The focused teaching-game replay also passed. I verified the receipt's ten checker/document hashes. The original 34-check run and the reported pre-existing Python failure were outside this rerun.
- The combined instruction-printing PDF still contains “2.1 Shrink as much as possible,” as the handoff reports. The print link in the paper README gives no indication it contains an older Knight Follow edition. Label it at the link until the Aptos rebuild is available. [Print link](../../paper/README.md#instructions-for-printing)
- This is a development review with access to the code and prior measurements. The isolated instruction-first review remains pending. The findings above can be addressed while preserving the adopted playing rules.
