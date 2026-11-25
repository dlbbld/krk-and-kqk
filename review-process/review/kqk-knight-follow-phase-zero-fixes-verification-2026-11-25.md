# Verification of Codex's review and fixes of the Knight Follow phase-zero adoption

Verified commit `b4ed883b33d486c40746e4605a392c0f1584f9c9`, runtime source
identity `c2ae5cb5aed561e8`. The source files are unchanged since the adoption
at `9b0217ba`.

Verified by Claude on 2026-11-25 at Daniel's request. It covers
[Codex's review](kqk-knight-follow-phase-zero-adoption-2026-11-25.md) of the
adoption at `9b0217ba` and
[its reply](../feedback/kqk-knight-follow-phase-zero-adoption-2026-11-25.md)
with the fixes at `6a5c90ee`. Claude wrote the reviewed adoption, so this is a
check of the findings and fixes, not an independent review. It does not count
towards the two independent AI reviews of the publication gate.

## Result

All nine findings are correct, and all nine fixes do what the reply says. The
playing rules and the controller are unchanged by the fixes. Three small
points remain; they are listed after the table.

Two of the findings were errors of substance in Claude's work:

- **KF-1.** The book told the player to repeat the phase-two step after any
  reply that left the queen away from knight distance, also after a move of
  2.1. The instructions proceed to phase three after 2.1 whatever Black
  replies.
- **KF-2.** Claude's statement that no game from an edge-preparation start
  shows both rule 2.2 and a king waiting move was wrong. The search behind it
  also demanded a move of 2.1, an inversion and both kinds of king step. The
  statement stood in the commit message of `bb967591` and in the chat report;
  no document in the repository repeats it.

## Finding by finding

| Finding | Is the finding correct? | Is the fix correct? |
| --- | --- | --- |
| KF-1 | Yes. White Ka1, Qb1 against Black Kg7: the controller gives 1. Qf5 (2.1) and, after 1...Kh8, only 2. Qg5 (3.1). Repeating phase two there would also permit Qd7 and Qg4. | Yes. The lesson and the playing guide give one continuation for the move to knight distance and one for the move to an adjacent rank or file, and both agree with rules 2.1 and 2.2. |
| KF-2 | Yes. Of the 176 starts whose first rule is 1.2, 48 have a path with both 2.2 and 3.5. Both example games replay move by move with the stated rules. The narrower statement also holds: no start has a path with a non-corner edge-file first move, 2.2, a king waiting move, an inversion from the a-file and the final move d7-b7 together. | Yes. The ten-move game in the method's examples replays: 1. Qh5 (1.2), 2. Qd1 (1.1), 3. Qb3 (2.2), 4. Qc4 and 5. Qd5 (3.4), 6. Ke6 (3.5), 7. Qd7 (3.4), 8. Kd6 and 9. Kc6 (4.1), 10. Qb7 mate (4.2). |
| KF-3 | Yes. The count 50,492 belonged to the method before 2026-11-25. | Yes. The patch applied to the source of `9b0217ba` builds with identity `5f492582106dee6b`; its audit reports 91,256 starts that mate and 53,252 that fail. The book states 53,252. |
| KF-4 | Yes. The text the reviewers saw (`db07505a`) has 1.1 "Build a quarter cage" with "if this move produces mate, we are finished" and the exit state "a valid quarter cage, or checkmate". | Yes. The paper names the earlier build and lists what awaits review. The rebuilt PDF has 26 pages and prints the current rules 0.1 to 4.2 in appendix C. |
| KF-5 | Yes. The shared predicate accepts White Kc6, Qb7 against Black Ka8 as a cage. | Yes. The Knight Follow predicates of phases one and two reject that block, the other queen methods keep their definition, the new test passes, and all five phase exits hold on the adopted graph. |
| KF-6 | Yes. | Yes. The request names `6a5c90ee` for the book and for the instructions; both files are the same at `b4ed883b`. The 32-move figure, the Manhattan-distance task and the older identity are gone. |
| KF-7 | Yes. Rule 4.2 also moves the queen to the square diagonally next to the corner. | Yes. The README dates the earlier opening and the shrink, and the explanation names both 0.1 and 4.2. |
| KF-8 | Yes. | Yes. The check reports four following moves for the fifteen-move game. |
| KF-9 | Yes. | Yes. A packet built from `b4ed883b` has 37 files and the 21 images the companion links. No text file in it contains 192 or another measured figure, and neither retired diagram is included. The new test passes. |

## Three points that remain

1. **The paper's summary of phase two.** `paper/main.tex`, line 378, says of
   rule 2.2: "after Black's reply the test is repeated". It leaves out that
   phase two ends when Black's reply leaves the queen at knight distance.
   Read literally, a queen at knight distance after 2.2 would again be moved
   by 2.1, which is the mirror image of KF-1. The appendix prints the rule
   correctly. The sentence is Claude's.
2. **The paper's account of the reviews** now names only the follow of phase
   three. Rules 1.2, 1.3, 3.1 to 3.3 and the king waiting move are worded as
   the reviewers saw them; the earlier sentence said so and the new one does
   not.
3. **The book's own links.** Its three links to the instructions and the
   measurements, and its link "Explore this project version", name commit
   `d9e4902d`. The playing instructions there are the same, but the book in
   that tree is the one before the fix of KF-1.

None of the three touches a playing rule.

**Fixed on 2026-11-25** at Daniel's request, in commit `b2512076`. The
paper's summary of phase two now says when the phase ends, its account of
the reviews names the rules worded as the reviewers saw them (compared with
both reviewed versions, `db07505a` and `063a1e81`), and the book's links
name `6a5c90e`, whose tree holds the corrected book. The paper reading copy
is rebuilt with Tectonic. The book-review request names the new book commit.

## What was run

- The exported graph of the controller, SHA-256
  `a58110db9ea7e06f35443825628a76ffb13b6eb6b5e2fc090c25da1a4e7ed761`, for the
  replays and the counts of KF-1 and KF-2.
- The no-inversion build of KF-3, from `git archive 9b0217ba` with the
  committed patch.
- `tools/live_checks.py` in a clean checkout of `b4ed883b`: 34 of 34 pass,
  among them the document model, the continuations, the five exit states and
  the example games.
- The guides check: 58 illustrated games and 525 White choices; all thirteen
  Knight Follow rules are covered.
- `cargo test --release --all-targets`: 143 pass, none fail.
- The Python suite: 141 pass and one fails,
  `tests/test_half_board_examples.py`, as before the adoption; it concerns the
  KRK half-board example inventory.
- The document gates pass.

Not checked: the fonts and page layout of the rebuilt paper beyond its page
count and text, and the Aptos printing PDF, which still shows the older rules
as its link now says.

## State of the branch tip, later on 2026-11-25

Checked at `8fb42a26`, the tip after the three fixes above. Codex's latest
Knight Follow commits on the branch are `5dee757f`, `6a5c90ee` and
`b4ed883b`, the ones verified above; no later commit of Codex's is on the
remote. The source is unchanged, runtime identity `c2ae5cb5aed561e8`.

- `tools/live_checks.py` in a clean checkout: 34 of 34 pass.
- `cargo fmt --check` and `cargo clippy -D warnings` are clean;
  `cargo test --release --all-targets`: 143 pass.
- The guides check replays 58 games and 525 White choices; the teaching-game
  check, the document gates and the method surface check pass.
- The Python suite: 141 pass, with the one failure it had before the
  adoption (`tests/test_half_board_examples.py`).
- The book: all 66 diagrams are legal positions with legal moves, the 15
  diagrams of the complete game show exactly the moves the controller
  permits, and both copyable games replay to mate.
- A search of the current Knight Follow instructions, companion, book, games
  and generated paper text finds no leftover of the shrink rule or of the
  old rule and phase names.
