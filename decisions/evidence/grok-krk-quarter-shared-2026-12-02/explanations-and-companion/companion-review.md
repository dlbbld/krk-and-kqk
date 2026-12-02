# Companion review

Date: 2026-12-02. The moves below were checked with the frozen `selector.py`. The command is `python3 replay_companion.py`.

## Correctness

### Games

All fourteen PGNs in `companion/games/` were replayed, main line and variations. For every White move the selector permits the played move at the memory reached so far, and the printed rule and step are the rule and step that select it. Every Black reply is legal. Every line ends in checkmate with result `1-0`. Each `WhiteMoveCount` header matches the main line.

The rule labels that occur are 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 3.1, 3.2 (both steps), 3.3, 3.4, 4.F1–4.F4, 4.R1–4.R4, 5.F1, 5.F2 (both steps), 5.R1, and 5.R2 (both steps).

Where a caption says another move is also permitted, that move is among the selector's options. The ties are:

| Game and move | Played | Also permitted | Rule |
| --- | --- | --- | --- |
| Rank game, move 1 | `Rd6` | `Rc6`, `Re6` | 1.3 |
| Rank game, move 2 | `Rc6` | `Re6` | 2.3 |
| Rank game, move 6 | `Kd5` | `Kc4` | 3.3 |
| File game, the same three turns | `Rf4`, `Rf3`, `Ke4` | `Rf3` and `Rf5`; `Rf5`; `Kd3` | 1.3, 2.3, 3.3 |
| `rank.pgn`, move 1 | `Rb5` | `Ra5`, `Rc4`, `Rc3` | 1.4 |
| `rank.pgn`, move 2 | `Rb4` | `Rb3` | 1.2 |
| `file.pgn`, move 1 | `Rd1` | `Rd2`, `Rd3` | 1.3 |
| Longest game, move 1 | `Ra8` | `Rb8`, `Rc8`, `Rh1`, `Rh2` | 1.4 |
| Longest game, move 2 | `Ra1` | `Ra2` | 1.3 |
| `b3.pgn`, move 1 | `Rd1` | `Rd3` | 2.3 |

Each of those lists is the whole option set. Later 3.3 captions in the longest game name the other king move (`Kb1`, `Kc2`, `Kd3`, `Ke4`, `Kf5`), and each of those is the other 3.3 option.

Captions that say Black has only one reply match the legal-move list: `Ka2` after `Rh3`; `Kh1` after the rank-game `Rf3`; `Ka8` after the file-game `Rc6`; the same single corner reply in `b3.pgn`, `file.pgn`, `rank.pgn`, and the longest game. After `Rg3` in the 1.1 line, Black's only move is `Ka1`. After `Rc3` in the explanation's 5.R2 line, Black's only move is `Ka1`, and `Rc1` is mate.

### Positions named in the text

Checked against the selector.

- Rank game, move 3: `Rc4` leaves a valid cage, corner h1, six files by four ranks, 24 squares. Move 5, `Rd4`, takes that cage from 24 to 20. The king stays on `c5`. Move 8, `Rd3`, takes the cage from 20 to 15. Before move 4 the shrink targets are `c3` and `d4`, and the black king on `d3` attacks `d4`. The only move is `Kc5`, rule 3.4. The green ring on that diagram is `d4`.
- Before move 6 the targets are `d3` and `e4`. The king is two steps from both. `Kd5` and `Kc4` are both rule 3.3.
- Moves 7 and 9: the king steps to a shrink target (`e4`, then `e3`) and the valid cage is gone on the next diagram. The green rings are those squares. Moves 10's `Rd2` leaves ranks 1 and 2. After `Ke1` the locks are `f2` and `g3`, and the red rings are those squares from move 11 through move 17.
- Move 11, `Kd3`, is the only move, rule 4.R3. Black's only legal reply is `Kf1`. The king move is not check.
- Move 12, `Re2`, is the only 4.R1 move. Move 14, `Rf2`, lands on the rook lock. Move 16, `Kg3`, is 4.R2. Move 17, `Rf3`, is 5.R2 step 1, and Black's only reply is `Kh1`. Move 18, `Rf1`, is checkmate. The king on `g3` attacks `f2`, `g2`, and `h2`.
- The file game is the same geometry with ranks and files exchanged, including the 24-square a8 cage, the shrink from 24 to 20 and from 20 to 15, targets `c3` and `d4` then `c4` and `d5`, locks `b6` and `c7`, and `Ra6` mate with the king on `c7` attacking `b6`, `b7`, and `b8`.
- `rank.pgn`, after `Rb5+ Kc2`: the rook on `b5` bounds a valid cage of 7 by 5, corner h1, size 35. `Rb4` and `Rb3` are both rule 1.2. The next rule after `Kd3` is 3.2.
- Two replies, from `Kc1`, `Rd1`, `Ka2`. The only move is `Rd2`, rule 2.3. After `Ka1` the kings are in corner opposition and the only move is `Rd3`, rule 2.1, step 1, continuing `Re3`, `Ra3` mate. After `Kb3` there is a valid cage of 28 squares and the move is `Rc2`, rule 3.1. In the variation, `12.Rc7` is 3.2 step 2 and the next rule is 5.R2.
- Corner preparation, from `Kc1`, `Re3`, `Ka2`. Rule 1.4 permits `e3c3`, `e3d3`, `e3e1`, and `e3e2`. The stated line is `Re2+ Ka1`, `Re3` (1.1 step 1), `Rf3` (1.1 step 2), `Ra3` mate (1.1 step 3). From the position after `Re2 Ka1`, `Rb2` is not a selector move, and the position after `Rb2` is stalemate.
- Work already done. From `Kc2`, `Re3`, `Ka1`, the only move is `Rb3`, rule 1.2, and the result is the target cage, locks `b3` and `c2`. After `Ka2` the only move is `Rc3`, rule 5.F2, step 1. From `Ka1`, `Rc2`, `Kd1`, the only move is `Rb2`, rule 1.2. After `Kc1` the cage is one line, 7 by 2, corner h1, locks `f2` and `g3`, and the only move is `Ka2`, rule 4.R4.
- Shrinking by two squares. From `Kb1`, `Ra2`, `Kd3`, the cage has size 56, corner h8. `Rb2` would leave 49 and `Rc2` leaves 42, same corner. The only move is `Rc2`, rule 3.1. From `Kb3`, `Ra2`, `Kd1`, the cage has size 16, corner h1. `Rb2` would leave 14 and `Rc2` leaves 12. The only move is `Rc2`, rule 4.R1. `Ra3` and `Ra4` leave no cage.
- Explanations' 5.R2 line, king `b3`, rook `c2`, black king `b1`: `Rc3` is 5.R2 step 1, the king and rook then share rank 3, and `Rc1` is mate.
- The longest game is 36 White moves and ends in mate. From `4.Ka1` onward the moves are the same as the 36-move line recorded in `measurement.md`. That record's maximum is 36. The two lines meet with White to move after `3.Ra2 Kb3`: white king on `b1`, rook on `a2`, black king on `b3`. The sentence that both king moves at a 3.3 node preserve a 36-move defence was not re-measured. The played 3.3 move is the one in the recorded line. The other 3.3 move is permitted.

### Diagrams

All 48 SVG files were read as markup: the piece letters in the description, the orange arrow, the blue reply's `data-uci`, pale cage fills, green and red rings, and the mate tint. They were not viewed as rendered pixels.

The eighteen rank diagrams and the eighteen file diagrams match the main line. Diagrams 1–17 are the position before that White move, with the orange arrow on the move and the blue arrow on the reply. Diagram 18 is the position after mate, with no arrow, the black king's square tinted, and no rings. Cage shading matches the current quarter cage, including its size (24, then 20, and the later sizes above). Green rings sit on the shrink target the king moves to (`e4`, `e3`, `d5`, `c5`) or on the attacked target `d4` in the 3.4 diagrams. Red rings sit on both lock squares from the first phase-four diagram through the waiting-move diagram, and they do not move.

The eight single diagrams and `rank-02` match the first decision, or the second in the case of `rank-02`: pieces, arrow, reply, and shading. The 2.1 diagram shades `a1`, `b1`, `a2`, and `b2`. That is the invalid 2×2, and the caption says it is invalid.

The three overview pictures are checkpoints with no arrows. Overview 1 is the rank game after `Rd6 Kd3`: the king on `d5` guards the rook on `d6`, and there is no cage. Overview 2 is the position after `Rc4 Kd3`, with 24 shaded squares. Overview 3 is the position after `Rd4 Ke2`, with 20 shaded squares and the king still on `c5`.

### Wrong or misleading

**`b4.pgn`, move 2.** Quotation: "After Black replies, proceed to phase three." After `1.Re2 Ka1 2.Rc2 Kb1` the position is `8/8/8/8/8/8/2R5/1k1K4 w - - 4 3`. The cage is already a one-rank cage of 3 by 2, corner a1. The only permitted move is `Kd2`, rule 4.R4. Correction: phase three's entry fails, and phase four plays `Kd2`. The `b3.pgn` caption for a new one-line cage says phase three is skipped, and that caption matches the selector.

No other caption, compare-paragraph, or diagram that was checked is wrong. "Black must move away and allow further shrinking", on move 11 of both main games, is true of the only legal reply (`Kf1` in the rank game, `Ka6` in the file game). Those king moves are not checks. A reader who takes "must" to mean check will misread the position. The correction is the wording note below.

### What was checked

Checked completely: every White move, rule, and step in the fourteen PGNs, including variations; every Black reply; every result; every "also permitted" list; every "Black has only one reply" claim; the cage sizes, targets, locks, and attack claims quoted above; all 48 diagrams' encoded pieces, arrows, shading, rings, and mate tint.

Checked in part: the longest game. The played line is a permitted mate in 36 and joins the recorded maximum line. The claim that each unplayed alternative also preserves that length was not re-measured. This stage did not enumerate the 175168 starts and did not look for a position outside these games.

Could not check: a pixel rendering of the SVGs, beyond the coordinates and colours in the files. There are no diagrams for `b3.pgn`, `b4.pgn`, `file.pgn`, `connect-target.pgn`, or for later moves of the short entries. Those moves were checked from the PGNs. The companion's sentence that the PGNs were checked against the author's controllers is not re-tested here; stage three is unchanged. The dangling "reproduction and artwork credits" link was ignored, as the stage note says to do.

## Coverage

The companion shows the whole method in two long games and then the entries that those games do not start from.

Shown, with a diagram or a full annotated line:

- Phase one: 1.3 and 1.4 in the main games and the longest game; 1.2 after the prepared cage in `rank.pgn`; 1.1 as the three-move rank manoeuvre (`Rh3`, `Rg3`, `Ra3`) and as the immediate file mate (`Rd1`).
- Phase two: 2.3 with one reply and with two replies, including both later phases; 2.2 building a 24-square cage and building a one-line cage; 2.1 as the three-move file manoeuvre and, in the two-replies main line, as the three-move rank manoeuvre.
- Phase three: 3.1, both steps of 3.2, 3.3 with the other move named, and 3.4, including the attacked target that makes 3.2 supply nothing.
- Phase four: 4.R1–4.R4 and 4.F1–4.F4. The along-the-lock step is shown from several squares away. The diagonal step is played in `b4.pgn` (`Kc3`) and in the longest game (`Kf6`), in comments only. 4.R3 and 4.F3 are the "only legal reply" positions above.
- Phase five: 5.R1, 5.F1, and both steps of 5.R2 and 5.F2.
- Remembered facts: the pending 3.2 step, stated in `rank.pgn`, and the two lock squares held fixed, stated and drawn.
- Continuations: both replies to one 2.3 move, played to mate; a target cage reached by 1.2, by 2.2's one-line result, and by a 3.2 rook step, each skipping the phases whose entry fails; the corner mate resumed after 1.4; the stalemate if White connects instead, stated in words.
- The longest defence: a 36-move game, which is the recorded maximum.

That covers the main path: connect, build, shrink, locks, mate, the two tracks, the skips, and a maximum-length line.

Missing or too brief, most important first.

**The diagonal bullet has no picture.** `b4.pgn` and the longest game play it, and neither has a diagram. The illustrated walk-throughs only show the along-the-line step. A complete game from the selector, White king `f2`, rook `e2`, black king `c1` (`8/8/8/8/8/8/4RK2/2k5 w - - 0 1`):

1. `Ke3` (4.R4, the diagonal bullet) `Kb1`
2. `Rd2` (4.R1) `Ka1`
3. `Kd3` (4.R4) `Kb1`
4. `Rc2` (4.R1) `Ka1`
5. `Kc3` (4.R4) `Kb1`
6. `Kb3` (4.R2) `Ka1`
7. `Rc1` (5.R1) mate

Each of those is the only permitted move. The locks are `c2` and `b3` on the rank track.

**The three-move file manoeuvre under 1.1 is absent.** The companion has that manoeuvre under 2.1, and it has the immediate file mate under 1.1. The unconnected file manoeuvre, from `8/8/8/R7/8/K7/8/k7 w - - 0 1`:

1. `Rc5` (1.1 step 1) `Kb1`
2. `Rc6` (1.1 step 2) `Ka1`
3. `Rc1` (1.1 step 3) mate

Each step is the only permitted move. Black has one legal reply after each of the first two.

**The immediate rank mate under 1.1 is absent.** The file immediate mate is shown. From `8/8/8/8/4R3/8/8/k1K5 w - - 0 1`, White king `c1`, rook `e4`, black king `a1`, the only move is `Ra4`, rule 1.1 step 1, and it is mate. The rook is not on rank 1 or rank 2, so the three-move manoeuvre does not apply.

**The other 3.3 move is named and not played.** In the rank game, before move 6, the position has the king on `c5`, the rook on `d4`, and the black king on `e2`. The selector permits `Kd5` and `Kc4`, both rule 3.3. The companion plays `Kd5` and says `Kc4` is permitted. It does not show the later moves of `Kc4`. The same is true of `Kd3` in the file game and of the second king move at each 3.3 node of the longest game.

**The stalemate is a sentence, not a diagram.** After `Re2 Ka1` in the corner-preparation line, the selector's move is `Re3`, rule 1.1 step 1. `Rb2` leaves `8/8/8/8/8/8/1R6/k1K5 b - - 3 2`, which is stalemate. The compare section says so. No diagram shows that position.

Starred rules do not offer two moves anywhere in these games. The companion therefore does not illustrate a starred tie. This stage did not search for one outside the games. Unstarred ties are shown, as in the table above.

The third bullet of 4.R4, with the king more than one square from the rook's line, does not occur. The one example of that bullet is `Kd2` in `b4.pgn`, and the king is already one rank away. Under this reading a farther king is a gap, so there is no method move there to draw.

## Explanation

**The phase-three sentence in `b4.pgn`.** Quoted in the correctness section. A reader who follows the caption, and does not apply the phase-three entry test, will look for a phase-three rule. The selector is on 4.R4. The `b3.pgn` caption teaches the skip; this caption teaches the opposite. Wording is below.

**"Either piece may move"** in the method's phase-three and phase-four explanations. The companion does not use that sentence. The method document and the companion explain 3.4 and 4.R3 with specific moves, one piece on the turn. A reader who takes the method sentence as a free choice of piece on every turn of the phase will play rook moves the rules do not allow. On the explanation's own 3.4 position only `Kd5` is legal for the method.

**"Black must move away"** in both main games, move 11. The only legal reply does move away, and the position is not check. A reader who concludes that 4.R3 or 4.F3 gives check has a false general rule. The forcing fact is that one reply is legal.

**The diagonal caption in `b4.pgn`, move 4.** "Our king approaches the king cage lock square, b3, while staying outside the valid quarter cage and next to the rook." That is true of `Kc3`. The instruction's bullet says to move diagonally to the square that guards the rook and is outside the cage. A reader who generalises the caption to "any king step toward the lock that stays next to the rook" will apply it on turns where the first bullet, one square along the lock line, is the rule. The rank game's captions for that first bullet are specific ("Step along that rank to e3") and do not have this problem.

**"Shares neither rank"** in `b4.pgn`, move 3. The move `Kd2` is the right 4.R4 step. The phrase is not defined. It can be read as a new geometric test. The position is simply: the king is on neither the lock's rank nor the rook's rank, and one step along the file lands on the rook's rank.

The method's worked examples and the companion's compare section tell the same stories for 1.4 then 1.1, for 2.3 then 2.1, for the two 3.4 branches, for 4.R3, and for 5.R1 against 5.R2. The squares in the method's 3.4 pair (`e5` or `d5`, rook `d4`, black king `e3`) are not the squares in the main games. The branch each position uses is the same branch the companion describes. The cage-disappears sentence in the method matches the companion's 3.2 captions, and the diagrams show the cage gone after the king step.

No caption was checked as evidence about a human reader. "No tactical mate search is required" says that the text names the mating move. The shown mates are the selector's moves. Any conclusion about how a person would find them is a prediction. This play does not test it.

### Wording proposals

These are separate from the findings.

- `b4.pgn`, move 2: "After Black replies the cage is already one rank, so phase three does not begin. Phase four plays Kd2."
- Method, phases three and four: "On different turns the king or the rook moves, according to the first rule that supplies a move."
- Main games, move 11: "Black's only legal move is off the shared line. The king move is not check."
- `b4.pgn`, move 4: "Move the king diagonally to c3, next to the rook and outside the cage."
- `b4.pgn`, move 3: "The king is on neither the lock's rank nor the rook's rank. Step one square along the d-file onto the rook's rank."
