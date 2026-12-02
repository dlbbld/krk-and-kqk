# Explanations review

Date: 2026-12-02.

The playing instructions are the frozen `instructions.md`. The reading of those instructions is the frozen `selector.py` (SHA-256 `9909c060fba0c04ff8d6a44703265b8a3e9c09821dbf90a1bd5e5292fd948433`). Stage two produced no corrected selector. The new text is the Plan of play and the Explanations section in `method.md`, and `companion/companion.md` with its games and diagrams. Definitions and playing instructions decide. Nothing below changes `reading.md`.

Positions were run with `decide` and `after_reply`. The command is `python3 replay_companion.py`.

## 1. Recorded uncertainties

### Terms

**One-rank and one-file.** The explanations do not redefine them. The companion uses them for the two-rank and two-file rectangles. In the rank game, after `Rd2`, the caption says the cage "occupies only ranks 1 and 2" and then fixes locks `f2` and `g3` for the h1 cage. The position before the next move, `Kd3`, is a valid cage of 5 by 2, corner h1. The file game's matching caption, files a and b, locks `b6` and `c7`, is a cage of 2 by 5, corner a8. That is the reading: "one-rank" is the two-rank rectangle. The labels "rank finishing" and "file finishing" are new names for those branches. They are discussed in part 4.

**Valid quarter cage and quarter cage.** Settled the way the instructions were read. A 2×2 is still a quarter cage and is not valid. The companion's 2.1 diagram shades `a1`, `b1`, `a2`, and `b2`, and the caption says that cage is invalid. The selector's first move there is `b2c2`, rule 2.1, step 1. The explanations' 4.R1 example uses the same test on the result: with the king on `c3`, the rook on `d2`, and the black king on `c1`, `Rc2+` is legal and the white king guards `c2`, and the resulting position has no quarter cage because the black king stands on the rook's file. The only permitted move is `c3d3`, rule 4.R3.

**Target cage.** Both senses in the instructions remain, and the new text uses both. Phase four stores the two squares: the rank and file games say the locks stay fixed, and the red rings stay on those two squares through the phase (`f2` and `g3`; `b6` and `c7`). The position called a target cage appears when the pieces stand on those squares. With the king on `c2` and the rook on `e3` against `Ka1`, `Rb3` is rule 1.2 and leaves the target cage (locks `b3` and `c2`, king already on `c2`). After `Ka2` the only move is `b3c3`, rule 5.F2, step 1. The two-replies variation's `12.Rc7` is labelled as completing the target cage, and the next rule is 5.R2. The explanations do not collapse the stored squares and the finished position into one object.

**Builds.** In the games, 2.2 is a rook move to a guarded square whose result is a valid cage, the same test as 1.2's "so that there is". The 4.R1 example above is that test: a guarded square that does not leave a valid cage is not chosen. No example resumes at 2.1 while a valid cage is already on the board, which is the case where "builds" and "there is one afterwards" could split. Phase two's entry is the absence of a valid cage, so the played 2.2 positions do not contain that case. The word stays open for that resume. The instructions stand without a gloss.

**Keeps the rook guarded.** The explanations' pair and the companion's 3.4 moves are king moves that finish next to the rook. With the king on `e5`, the rook on `d4`, and the black king on `e3`, the only move is `e5d5`, rule 3.4. With the king on `d5` instead, the only move is `d5e5`, rule 3.4. In the rank game, `Kc5` is the only 3.4 move and stays next to the rook on `c4`. None of these starts with the rook unguarded, so they do not show a king move that first arrives beside the rook. The reading's choice, the destination is next to the rook, fits every shown move. The new-arrival case is unshown.

**The square** in the second bullet of 4.R4 and 4.F4. Not settled. See wording point 1.

### Inferences

1. **Empty described set is a gap, not fall-through.** The explanations and the companion never mention an empty candidate set, a gap, or going on to the next rule when a condition holds and no described move is legal. Nothing here settles the fall-through ban. The instructions stand on the reading already recorded.

2. **At most one quarter cage.** Not discussed. Every cited position had one cage or none. The definition still does the work.

3. **"Move the rook to file c" keeps the other coordinate.** The shown prepares do that. In the 1.1 rank line the rook goes from `h2` to `h3`. In the 2.1 file line it goes from `b2` to `c2`. No example moves the rook to the named file on a different rank. Ordinary rook movement already gives that. The examples agree with the reading and do not add a second geometry.

4. **"Onto Black's king's rank or file" is every legal rook move to that line.** The mating moves in these games are the unique rook move onto that line (`Ra3`, `Rc1`, `Rd1`, `Rf1`, `Ra6`). No mate in this material offers two squares on the named line. The reading is consistent with the moves. A tie on the mating line is unshown.

5. **2.2 is the resulting valid cage.** The played 2.2 moves create a cage that was absent. The 4.R1 failure of `Rc2` is the same resulting-position test. The resume with a cage already present is unshown, as under "Builds".

6. **Shrink targets are recomputed, not stored.** Settled the way it was read. The rank game's 3.2 caption says: "Across Black's reply, remember only that the second move of 3.2 is still to be played." The instructions already say to carry out the manoeuvre in order and to determine the targets from the rook's current square. The companion does not store the target squares. In the rank game the targets before `Ke4` are `d3` and `e4`; the king goes to `e4`; the diagram's green ring is on `e4`; after the reply the rook step is `Rd3`.

7. **"Keeps the rook guarded" is the destination beside the rook. "Breaks opposition" is the position after the move.** The shown 3.4 moves do both, and the king was already beside the rook. See the term above. "Breaks opposition" matches `Kd5` in the explanation pair: `e5` and `e3` are in opposition, and `d5` is not. The other half, "move into opposition", matches `Ke5` from `d5`.

8. **3.3's "onto" is one king move.** The companion's 3.3 captions say the king is two king steps from both targets and then steps onto the rook's line. In the rank game, before `Kd5`, the targets are `d3` and `e4` and the selector permits `c5d5` and `c5c4`, both rule 3.3. That is arrival in one move from the distance the rule already requires. A king farther than one square from the line, with the distance condition true and neither arrival legal, is not shown. The gap recorded for that case stays open.

9. **The diagonal bullet returns every matching legal move.** See wording point 1. The two positions that use the bullet each have one matching move.

10. **3.1 and 3.2 test one-line immediately; 2.3 tests the cage after the reply.** The captions follow that split. On 2.3, `b4.pgn` says "after the reply, inspect whether a valid quarter cage exists." On 3.2, the rank game says that `Rd2` leaves a cage on ranks 1 and 2 and that rank finishing follows. After `Ke1` the cage is still 5 by 2, corner h1, and the next rule is 4.R3. The stored one-line decision is the one taken on the rook move; the reply in that game does not change the rectangle. Black also has `Kf1-g1` there, still on rank 1, so the other legal reply keeps the same rectangle.

11. **Phase-four locks are fixed at entry, and a referral to 5.R1 or 5.F1 keeps the track.** Settled the way it was read, and the instructions already say to keep the same two squares. The rank game fixes `f2` and `g3` and every later diagram of that phase rings those squares, through `5.R2`. The file game does the same with `b6` and `c7`, through `5.F2`. In `b4.pgn` the locks named on move 3 are `b3` for the king and `c2` for the rook, and the mate is `Rc1` under 5.R1.

12. **5.R1's missing corner is a failed `if`, and 5.R2 follows.** Not discussed. Every 5.R1 and 5.F1 position in the companion has a one-line cage: the entry diagrams, and `b4.pgn` before `Rc1` (cage 3 by 2, corner a1). The no-cage reading stays an alternative the new text does not take up. The played mates all had a cage, as in the original reading.

13. **Headings add nothing. The halfmove clock is not a filter. "Within 50" is a claim.** The companion says to read the phase and rule label, and that the linked instructions supply the priority order. The headings are used as labels. The games are set up with a zero halfmove clock, which matches the assumption already in the instructions. The new text does not turn the clock or a heading into a selection rule.

14. **Square names in memory are a representation.** The companion talks about what the player carries (the pending 3.2 step, the two lock squares). It does not discuss the 6-tuple. This representation point stays as recorded.

### Findings

**Continuation mismatch (DEEP RED).** The explanations and the companion do not grant a silent exception when a rule still asks for a reply. No game in the companion ends on a move whose text asks for a reply. The mates are the moves the text calls mate, and each of those positions is checkmate. The recorded rule stands: a mating move whose text still asks for a reply would be returned with `expect` `reply` and a `DEEP RED` note. Nothing here withdraws that.

**Starred rules and ties.** Every starred move in the fourteen games is the only permitted move at that node. The explanations' 3.4 pair is one move each. That agrees with the star on the positions that appear. It does not show the first position where two legal moves both meet a starred description, so it does not decide between returning the whole set and treating the star as a gap. The instructions' star still says exactly one on positions the method reaches. The return-the-whole-set behaviour stays in the selector for a position that has a tie.

**Latent gaps.** Phase four without a one-line cage, phase five without a one-rank or one-file cage, a 3.2 step with no direction, a 3.3 or 3.4 or 4.R4 branch with no legal arrival, and a 1.4 or 2.3 with no described square are not mentioned and not given a substitute move. The instructions stand. The selector still stops on those gaps.

**2.2's verb.** See "Builds". The companion paraphrases it as "creates a valid quarter cage". On the played entries that is the resulting cage.

**Notes outside the instructions.** "2.3 is played at most once" and "the rook moves at most two squares" under 3.1 are already notes in the playing document. The explanations do not repeat them as selection rules. Each companion game that plays 2.3 plays it once. No 3.1 rook move in these games travels more than two squares. The notes were not turned into filters.

### Main wording points

**1. The second bullet of 4.R4 and 4.F4.** Still open as a choice about several squares. Two companion moves use that bullet, and each has one legal destination.

- `b4.pgn`, move 4, `Kc3`. The king is on `d2`, on the rook's rank, and not on the lock's rank. The only permitted move is `d2c3`, rule 4.R4. `c3` is diagonal from `d2`, next to the rook on `c2`, and outside the 3 by 2 cage.
- The longest game, move 33, `Kf6`. The king is on `e7`, on the rook's rank. The only permitted move is `e7f6`, rule 4.R4.

The caption on `Kc3` says the king approaches `b3` while staying outside the cage and next to the rook. That describes this one square. It does not say what to return if two squares match, and it does not pick a square from the rook alone that the king cannot reach. The reading, every legal diagonal guarding square outside the cage, and a one-canonical-square reading do not diverge on these positions. A king on the rook's rank and farther from the rook is not in the examples.

**2. "Towards" and "onto".** "Towards" is shown as one square from a distance greater than one, which is what the instruction already says ("one square ... towards") and what the selector plays.

In `b3.pgn` the 4.F4 moves are one step along the lock file from distances 5, 4, 3, and 2 (`c2c3`, `c3c4`, `c4c5`, `c5c6`). In the rank game, `Kd3` to `Ke3` is one step toward `g3` from three squares away, and the caption says "Step along that rank to e3." The file game's `Kc4` to `Kc5` is the same pattern toward `c7`.

"Onto" is shown once, at distance one. In `b4.pgn`, move 3: "Our king on d1 shares neither rank, so it steps along the d-file to d2, onto the rook's rank." The king on `d1` is one rank from the rook on `c2`. The only move is `d1d2`, rule 4.R4. A reading that steps toward the line from any distance agrees here because the king is already one away. No example puts the king two or more squares off the line in that bullet. That part of the wording point stays open. Under this reading a farther king is a gap. The explanations do not say to step closer.

**3. 3.4's "only" move.** Not settled for a tie. The explanation gives one position for each branch, and each branch has one legal move (`Kd5`, then `Ke5`), as quoted under "Keeps the rook guarded". Every 3.4 move in the companion games is likewise the only permitted move. The text still says "the only king move". The selector still returns every legal move of the branch if a position has two. The new examples do not contain that position, so they do not add a tie-break and do not turn the tie into a gap.

The timing sentence of 3.1 and the ban on returning to an earlier phase were already clear. The games follow them. Phase numbers along each played line stay the same or go forward. The two-replies variation completes the target cage on `Rc7` and the next rule is 5.R2. With `Kc2`, `Re3`, and `Ka1`, `Rb3` builds the target cage and the next rule after `Ka2` is 5.F2. Phase three and phase four are not re-entered.

## 2. Added rules

These sentences state a restriction or a permission the playing instructions do not contain. They are not selection rules. The instructions stand without them.

**Phase lengths, in the Explanations.** "Ordinary connection takes at most two White moves." "This phase takes at most four White moves." "This phase takes at most 30 White moves." "This phase takes at most 12 White moves." The playing rules do not cap a phase. In the companion games the lengths fit those sentences. The longest game spends two moves in ordinary phase one (`1.4`, then `1.3`), one move in phase two, twenty-nine moves in phase three (moves 4 through 32), and two moves in phase four. `b3.pgn` spends ten moves in phase four (moves 3 through 12). The 1.1 line in `c1.pgn` is three moves, which the same paragraph sets aside as the corner mate. No companion game exceeds a stated cap. This stage did not search the other legal starts. No move in the shown games is chosen by applying the cap.

**Connection, in the Plan of play and in the companion's opening.** "Once our king and rook are connected, they stay connected, except during the rare corner start mate and on the mating move of phase five." The Plan of play is marked as outside the playing instructions. The playing rules do not say to reject a disconnecting move. In the fourteen games, the only moves from a connected position to a disconnected one are `2.1` step 1 (`Rc2` in the 2.1 game, and `Rd3` in the two-replies main line) and the mating rook moves of phase five (`5.R1`, `5.F1`, and step 2 of `5.R2` and `5.F2`). Those are the two exceptions the sentence names. No black reply in these games disconnects the pieces. Other starts were not searched. The sentence does not change any shown choice.

**"Either piece may move", phases three and four in the Explanations.** Read across the phase, the examples do move both pieces, on different turns. Read as a permission on the turn itself, the 3.4 example differs from the instructions. With the king on `e5`, the rook on `d4`, and the black king on `e3`, the only permitted move is `Kd5`. The rook has no permitted move on that turn. The sentence is a phase summary. It is not a rule that both pieces are legal whenever the phase applies.

**"One square" as a gloss of 2.3.** Several captions say to step the rook one square off the shared line. The instruction says to move the rook to a square diagonally next to the king, which can be more than one square of travel. At every 2.3 node in these games the selector's moves are exactly the one-square steps: `d2d1` and `d2d3` in `b3.pgn`, and one move in each of the other 2.3 positions. No shown position separates the gloss from the instruction.

No other sentence in the explanations or the companion adds a condition, a priority, or a permitted move. The companion's own opening says the examples add no playing rule. The played moves match the selector, so that sentence holds for the moves. The connection sentence is a description of results, recorded above, and the games do not use it to delete a move.

## 3. Contradictions

**`b4.pgn`, move 2, against the instructions at the resulting position.** The comment says: "Move the rook to a guarded square that creates a valid quarter cage. After Black replies, proceed to phase three."

The line is `1.Re2 Ka1 2.Rc2 Kb1`, from `8/8/8/8/8/8/8/1k1KR3`. After `Kb1` the position is `8/8/8/8/8/8/2R5/1k1K4 w - - 4 3`. The cage is a valid one-rank cage, 3 by 2, corner a1, size 6. The selector's only move is `d1d2`, rule 4.R4. Phase three is entered only when there is no one-line quarter cage. The referral in 2.2 says to proceed to phase three, and the how-to-follow text then checks that entry and goes on when it fails. The caption stops at phase three. The next comment in the same game is already rule 4.R4.

The same situation is described the other way in `b3.pgn`: "It is a one-file quarter cage, so after Black replies phase three is skipped." After that reply the next rule is 4.F1. The two captions disagree. The `b3` caption agrees with the selector.

No other contradiction showed up between the instructions, the explanations, the examples, and the companion. The shared examples agree with the selector: `Re2+` under 1.4 and the corner mate that follows; `Rd2+` under 2.3 and `Rd3` under 2.1 after `Ka1`; the 3.4 pair; `Kd3` under 4.R3; `Rc1` under 5.R1 and `Rc3` under 5.R2. The companion's compare section plays those same lines, including `2.Re3 Ka2 3.Rf3 Ka1 4.Ra3#` and the stalemate after `2.Rb2`.

References in the method document and the companion that point at removed measurement or artwork sections lead nowhere. That was expected and is not a finding.

## 4. Undefined or inconsistent terms

**Rank finishing and file finishing.** Not in the definitions. The companion uses them for the one-rank and one-file branches: a cage on ranks 1 and 2 "enters rank finishing", and a cage on files a and b "enters file finishing". In those positions the cages are the defined two-rank and two-file rectangles. The words are not used for a single rank or a single file.

**Ordinary connection.** Not defined. The explanations set it against the rare corner start: ordinary connection is the phase-one play that is not rule 1.1. The longest game and the rank game each take two such moves. The three-move 1.1 line is the case the sentence sets aside.

**"Shares neither rank."** In `b4.pgn`, move 3: "Our king on d1 shares neither rank, so it steps along the d-file to d2, onto the rook's rank." "Neither rank" is not a defined term. In that position the king is on neither the lock square's rank (`b3`) nor the rook's rank (`c2`). The move is the third bullet of 4.R4, and the king is one rank from the rook.

No other term in the explanations or the companion is used against its definition. Opposition, guarded, attacked, connected, cage size, shrink targets, and the two lock squares are used in the defined senses. "Rectangle" in the companion's opening is the rectangular block from the quarter-cage definition. "Current cage" in the diagram legend includes the invalid 2×2, which is a quarter cage under the definition; the 2.1 caption says that block is invalid.
