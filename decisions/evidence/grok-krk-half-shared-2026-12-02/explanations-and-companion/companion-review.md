# Companion review

The replay uses frozen `selector.py`. There is no `selector-corrected.py`. Command: `python3 replay_companion.py` from this directory. It reads `04-written-material.zip`.

## Correctness

### What was checked completely

All 15 games in `companion/games/` were replayed from the starting FEN with `start_memory`, then `decide` and `after_reply`, including every parenthesized variation. For each of the 134 White moves the played move is one the selector permits under the memory the game has reached, and the `[%rule]` comment is the rule and manoeuvre step that selects it. `0.1(2)` in a comment matches rule `0.1` and step 2. The same holds for `2.R5(1)`, `2.R5(2)`, `2.F5(1)`, and `2.F5(2)`. Every Black reply in the main line and in each variation is legal. Every game's Result is `1-0`, the main line ends in checkmate, `WhiteMoveCount` matches the main line, and `RulesCovered` matches the rules printed on the moves, variations included. The copy of the longest game inside `companion.md` has the same moves as `krk-half-illustrated-longest.pgn` (73 plies, 37 of them White).

The same pass checked the captions' claims about the position: a stated depth is the selector's rank or file depth before the move, after the move, or after a listed reply; a named approach square is the definition's square for that direction; a king said to be already on the approach square is on it; "covers" and "guards" name squares next to the White king; a named attacked square, or the rook when the caption says Black attacks it, is next to Black's king; a "only" or "one reply" claim has exactly one legal Black move; a "must retreat" claim has every legal reply leaving a strictly smaller cage of the direction in use; and a caption that lists the edge squares or the other permitted corner names exactly the selector's set. The four short trap games name the other legal replies and which side of the rook's line they take. Those lists match the legal moves and the cages after them. The corner game's "after any Black reply, only a file cage exists" holds for Ka1, Ka2, and Kb2 after 2.Rc8.

The positions in "Positions to compare" were run separately. Each claim matches the selector:

| Position | Selector |
| --- | --- |
| Kc4, Rd1, Ka6 | `d1b1` and `d1d5`, both 1.1. File depth 2 and rank depth 4 after those moves. |
| Ke3, Rc5, Ka7, FEN `8/k7/8/2R5/8/4K3/8/8 w - - 0 1` | `c5c6` rule 2.R1 and `c5b5` rule 2.F1. Depths 4 and 3. |
| Kb1, Rh1, Kd2 | `h1c1`, rule 1.1. |
| Kc5, Rb6, Ka7, rank play | `b6h6`, rule 2.R3. The White king is next to the rook, and Black attacks the rook. |
| Ka3, Rb8, Ka1 | `b8c8`, 0.1 step 1. After Kb1 the only step 2 is `c8c7`. |
| Kc1, Rb2, Ka1 | `b2b3`, 0.2 step 1, while a file cage exists. |
| Kb2, Rc3, Ka7, rank play | `c3c6`, rule 2.R1. Depth goes from 6 to 3. |
| Kd1, Rb2, Ke3, rank play | `b2a2`, rule 2.R7. |

The longest-game paragraph matches the selector on the first two moves. From `8/8/8/8/8/1k6/8/K1R5 w - - 0 1` the only move is `c1h1`, rule 1.3. Square c2 is next to Black's king on b3 and is not next to the White king on a1. After 1...Kc2 there is no cage, and `h1b1` is rule 1.1. After 2...Kd2 only a file cage exists, depth 7. The remaining 35 White moves of that PGN are permitted and carry the printed file-play rules. The line mates on White move 37. The frozen stage-two measurement's maximum is also 37, for this start. This replay did not enumerate starts again. The companion line and the measurement's witness line diverge in Black's replies; both are length 37.

All 45 diagrams were read as SVG markup: the `<desc>` board, the piece `translate` coordinates, the orange arrow's line and arrowhead, the blue arrow's `data-uci`, the green circle, and the pale and orange square fills. The desc board matches the piece coordinates in every file. Piece coordinates match the PGN position before the move, or the position after the move when the diagram is a mate. Orange arrows match the White move. Blue arrows match the Black reply on that branch. Green rings match the king approach square on the 2.R6, 2.R7, 2.F6, and 2.F7 diagrams, including waiting moves where the king already stands there. Where a half cage exists, the pale squares are exactly that cage, ranks or files from the rook's line through Black's edge, including the rook's line.

The three overview diagrams are checkpoints from game 1. Overview 1 is the position before 4.Rh4, after 3...Kb6, with the depth-five rank cage. Overview 2 is the position before 6.Kd4, after 5...Kc6, with the depth-four rank cage. Overview 3 is the position after 15.Rb8#. None of the three has a move arrow. Their shading matches that cage, or the mating line in overview 3.

### What was checked in part

The sentence "Black's king is highlighted in orange" was checked only as an extra square fill. Mating diagrams that shade a line paint the king's square `#efc6ae` and the rest of the line pale. Walkthrough diagrams do not add that fill. The king glyph itself is the ordinary black king. No pixel rendering was viewed.

"Pale squares show the mating line where marked" was checked from the fills. Two final mates and overview 3 shade the whole mating line. Four mating diagrams do not.

### What was not checked

The printable PDF is not in the archive. "See reproduction and artwork credits" and the method's "island book" link lead nowhere; the stage instructions say those dead references are expected. Arrow curvature, fonts, and colours were not judged by eye beyond the coordinates and fill values in the markup.

### Wrong or misleading items

**Four mating diagrams mark only the king's square.** The companion says: "Pale squares show the mating line where marked." These diagrams have no pale squares. The only marked square is the black king's, in orange:

| Diagram | Game and move | Marked square | Mating line |
| --- | --- | --- | --- |
| `krk-half-illustrated-trap-03.svg` | 0.1, after 3.Rc1# | a1 | rank 1 |
| `krk-half-illustrated-phase-zero-file-03.svg` | 0.2, after 3.Ra3# | a1 | the a-file |
| `krk-half-illustrated-complete-rank-variation-5-1-07.svg` | game 1 variation, after 7.Ra5# | a3 | the a-file |
| `krk-half-illustrated-complete-file-variation-5-1-07.svg` | game 2 variation, after 7.Re1# | c1 | rank 1 |

The positions, the pieces, and the absence of a reply arrow are right. `complete-rank-15.svg`, `complete-file-15.svg`, and `overview-3.svg` do shade the whole mating line and paint the king square orange.

**Overview 2's caption leads with the other branch.** The caption says: "Refusal leads to mate on move 7. Retreat leaves a depth-four cage and a longer game." The drawing is the retreat, before 6.Kd4, after 5...Kc6. The refusal mate is the variation diagram `complete-rank-variation-5-1-07.svg`. Both sentences are true of game 1. The picture shows the second sentence.

**The orange-king sentence covers more diagrams than the markup does.** "Black's king is highlighted in orange" is true of the mating diagrams' king square. Walkthrough diagrams do not highlight that square.

No replayed White move, printed rule, Black reply, result, depth, approach square, guard, attack, or "only move" claim in the captions was found to disagree with the selector. The method examples are recorded in `explanations-review.md`. Under the direction each example names, every listed set is the selector's full set.

## Coverage

The companion shows:

- Phase zero, both orientations, through mate, with the king unmoved. The file-cage corner `krk-half-illustrated-trap-rank.pgn` shows phase zero while a file cage exists. The Rb8 line shows the waiting step that comes back onto the board.
- Phase one: 1.1, 1.2, 1.3, and 1.4, including the resume at 1.1 and the entry to phase two after 1.1. Game 1 lists every 1.2 move (Rc1, Ra2, Rh2) and both 1.3 corners (Ra1, Rh1). The corner game is the one-move 1.4 case.
- Phase two, every rank rule and every file rule, including both trap steps. Refusal and retreat are both played for 2.R5 and for 2.F5, in the long games and in the four short games. The both-checks game plays an opposition check and, later, the trap, on one rank-play line, and its variation takes the retreat. The interior-check game shows an opposition check that is not yet mate, then the edge mate.
- Remembered facts that the games actually use: no memory at the start, resume at 1.1, a direction chosen when phase two begins and kept afterwards, and the trap memory after a reply that drops the cage. `StartingAxis` is `rank` only on the interior-check game, whose only cage is a rank cage, and `not chosen` on the phase-zero and corner starts.
- The longest defence, 37 White moves, file play, from Ka1, Rc1, Kb3.

That covers the ordinary path: build a cage, choose a direction, tighten, meet an attacked tightening square, evade, check in opposition, use the trap and both replies, approach on a diagonal and then straight, wait inward, and mate on the edge. The transpose game shows the same path on files.

What is missing or thin, most important first:

**1. Both directions are one sentence, not two games.** The sentence "Choose rank play with Rc6 or file play with Rb5 and keep that direction" matches the selector, and then the companion never plays either continuation. A reader sees the choice and does not see that the later rules stay on the chosen side.

From FEN `8/k7/8/2R5/8/4K3/8/8 w - - 0 1`, Black's king moves to the legal square closest to the centre (`|file − 3.5| + |rank − 3.5|`, UCI order breaking a tie). The first White move is one of the two permitted moves. A later White position that permits more than one move takes the first move the selector returns. The lines are:

- Rank: 1.Rc6 {2.R1} Kb7 2.Rh6 {2.R3} Kc7 3.Kd4 {2.R6} Kd7 4.Ke5 {2.R6} Ke7 5.Rh7+ {2.R4} Kd8 6.Ke6 {2.R6} Ke8 7.Rh8# {2.R4}.
- File: 1.Rb5 {2.F1} Ka6 2.Rb1 {2.F3} Ka5 3.Kd4 {2.F6} Ka4 4.Kc5 {2.F6} Ka5 5.Ra1# {2.F4}.

**2. The equal-distance waiting step is absent.** The off-board flip is shown (Rc8, then back to c7). The case in which both neighbours are on the board and equally far is not. All 56 legal phase-zero entry positions were checked: four corners, the one opposing king on the shared file and the one on the shared rank, and every square of the neighbouring file or rank, dropping illegal boards. After step 1 and every legal Black reply, step 2 has one move. The tie is a memory position, FEN `8/8/8/8/2RK1k2/8/8/8 w - - 0 1`, memory `('man', '0.1', 2)`. The selector returns `c4c5` and `c4c3`, both under 0.1 step 2, and the starred rule's single-move mark is false there. No from-start line among those 56 entries reaches it.

**3. The stalemating moves in the phase-zero corner are not drawn.** `krk-half-illustrated-trap-rank.pgn` plays 1.Rb3 {0.2(1)} and mates in three, which is correct, and its title says "stalemate prevention." From FEN `8/8/8/8/8/8/1R6/k1K5 w - - 0 1` the legal stalemates are `b2c2`, `b2d2`, `b2e2`, `b2f2`, `b2g2`, `b2h2`, and `c1c2`. There is no legal mate on the first move. The caption explains phase zero's priority and does not show one of those moves.

**4. Rule 1.4 with two safe corners is absent.** The corner game has one reachable safe corner, Rh8. Game 1's two-corner choice is rule 1.3. A start that shows two 1.4 moves is FEN `8/8/8/8/1k6/8/2K5/R7 w - - 0 1` (Kc2, Ra1, Kb4). The selector returns `a1a8` and `a1h1`, both rule 1.4.

**5. The instruction failures in the frozen reading are not shown.** They use a stored direction or a resume that these games do not reach. They are recorded here so the coverage list includes them; the companion says itself that rule coverage is not a proof. Reconfirmed with the selector:

- 1.1 stalemate: `8/8/8/8/8/8/2R5/k1K5 w - - 0 1`, memory `('p1', '1.1')`, `c2b2`.
- Edge check that is not mate: `8/8/8/8/1R6/8/8/k1K5 w - - 0 1`, memory `('p2', 'rank', '2.R1')`, `b4b1`.
- 2.R4 with the rook already on Black's rank: `8/8/8/8/8/8/8/k1KR4 w - - 0 1`, memory rank play, no move.
- 2.R7 with the inward square occupied: `8/8/8/8/8/8/8/k5KR w - - 0 1`, memory rank play, no move.
- Phase two with neither cage: `8/8/8/8/3R4/4k3/8/4K3 w - - 0 1`, memory `('p2',)`, gap `Select rank or file`.
- 2.R4's geometric move does not check: `R7/8/8/8/2K1k3/8/8/8 w - - 0 1`, memory rank play, `a8a4`, and the next decision gaps.

The 1.1 tie of different depths is shown as a position and as a method example, and not as two continued games. That is thinner than the both-directions gap, and the same start can be played on from FEN `8/8/k7/8/2K5/8/8/3R4 w - - 0 1` by taking `d1b1` or `d1d5`.

## Explanation

**"Build a fence. Keep it."** The next sentences tell the player to shrink the cage, and the games do move the rook's line. A reader who takes the slogan on its own can conclude that the fence stays on its original rank or file. Prediction: that reading is available to someone who stops at the slogan. Proposed wording: "Build a fence, then move it closer."

**"Both checking techniques can shrink the cage."** The next sentence says the trap check either makes Black retreat into a smaller cage or, on a refusal, allows the trap mate, and that the trap check itself is not the mating move. The first sentence on its own says that both checks shrink. In the trap games the check puts the rook on Black's line, so the cage is gone until Black steps to the far side. A refusal leaves no cage. The following sentence prevents the wrong conclusion if it is read with the first. Proposed wording: "An opposition check is answered by a retreat into a smaller cage. A trap check is answered either by that retreat or by the trap mate."

**"A check in king opposition forces Black to retreat into a smaller cage; at the edge, it is mate."** Every opposition check in the companion games does that. The edge mates in those games are mates. The sentence is the instruction's edge sentence, stated as a general fact. It is false in the stored-direction position in coverage item 5, `b4b1` from `8/8/8/8/1R6/8/8/k1K5 w - - 0 1`, where the check is on rank 1 and Black can play to a2. A reader who trusts the sentence for every opposition check the instructions describe will include that position. Prediction: a reader of the companion alone, who never meets that position in the games, will not notice. Proposed wording, if the sentence is meant to describe the games: "In these games Black's reply to an interior opposition check leaves a smaller cage, and the edge opposition check is mate."

**Overview 2.** Named in the correctness section. Proposed caption: "After 5...Kc6 the rank cage has depth four. The refusal 5...Ka4 mates on move 7."

**Phase zero, told two ways.** The method's informal plan is "Build a half cage. Shrink it until mate." The method explanation then says phase zero mates in three rook moves while the king stays in place, including when a cage exists. The companion's first slogan also omits phase zero, and the following paragraph states it. The trap-rank title adds "stalemate prevention," which the method explanation does not say. The played move is the same. Prediction: a reader who learns only the two-step plan will not look for the corner manoeuvre.

**The same preparation line.** The method explanation says that after the line Rc8, Kc1, Rh8, Kd2, Rh3, play resumes at 1.1. The companion game of that start labels Rh3 as 1.1 and sends the next decision to phase two. The companion agrees with the instructions. The details are in `explanations-review.md`.

**The same 1.1 tie.** The method document gives the position twice, under a rank heading and a file heading, and both bodies list Rb1 and Rd5. The companion says "Rb1 or Rd5, the smallest file and rank cages respectively." The moves agree. The companion says which move builds which cage.

## Wording proposals

Predictions about readers are marked above. The proposals are:

- Slogan: "Build a fence, then move it closer."
- Checks: "An opposition check is answered by a retreat into a smaller cage. A trap check is answered either by that retreat or by the trap mate."
- Edge sentence, if it is about the games: "In these games Black's reply to an interior opposition check leaves a smaller cage, and the edge opposition check is mate."
- Overview 2: "After 5...Kc6 the rank cage has depth four. The refusal 5...Ka4 mates on move 7."
