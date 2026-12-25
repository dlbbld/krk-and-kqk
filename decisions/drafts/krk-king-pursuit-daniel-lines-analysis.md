# Daniel's lines against the King-Pursuit rules and the tablebase

**Working analysis of 2026-12-17.** It compares Daniel's two shorter lines from the longest
King-Pursuit start with the adopted rules ([record](krk-king-pursuit-all-starts.md),
[playing instructions](https://github.com/dlbbld/krk-and-kqk/blob/7925983f260cb198996e0d5a4248144e971393a1/docs/methods/krk-king-pursuit-method.md)) and with a KRK tablebase. It
led to the [edge-plan experiment](krk-king-pursuit-edge-plan-experiment.md). The data and programs are
in the [evidence folder](../evidence/krk-king-pursuit-daniel-lines/).

## The longest King-Pursuit games

120 starts need the method's longest game of 39 White moves; up to rotation and reflection they are
16. With White also choosing the slowest permitted moves, all 16 reach the same position after move
8: White Kb2, Ra1, Black Kb4, White to move. Moves 9 to 39 are then the same file push to h8. Three
of these games, with the rule for each White move, are in
[games.txt](../evidence/krk-king-pursuit-daniel-lines/three-longest-games/games.txt).

## Daniel's lines

From White Ka1, Rd1, Black Kc2, White to move
([PGN with variations](../evidence/krk-king-pursuit-daniel-lines/daniel-lines.pgn)):

- the adopted longest game, 39 moves;
- 1.Rh1 Kd3 2.Rh4: the rook steps down to rank 2 and our king walks along rank 1; mate on h1 on move
  13 in the line that is played out;
- after 1.Rf1 Kb3 2.Kb1 Kc3 3.Rf8 Kb3 4.Rc8 the rook shuts Black's king onto the a- and b-files
  (after 4...Ka3, 5.Rb8 shuts him onto the a-file; after 4...Kb4 our king leads with 5.Ka2); our king
  walks up the a-file; mate on a8 on move 14 in both lines that are played out.

## What the adopted rules say

A separate program applied the adopted checker's rules at each of the 83 White moves in the PGN; after a
move the rules do not permit, it restarts in phase one.

- **Both deviations are permitted.** At move 1 rule 1.3c allows Rf1, Rg1 and Rh1; each keeps the
  longest game at 39. At move 4 rule 1.3c allows Ra8 and Rc8; Ra8 keeps 39, Rc8 limits the longest
  game to 26. The 39-move game shows the slowest permitted choice at every move.
- **Where the lines leave the rules.** 59 of Daniel's 83 White moves are permitted. The other 24 are
  rejected by 1.3a (19), 1.3b (2), 1.3d (2) or 1.2 (1), mostly by 1.3a "Move our king off the edge": our
  king walks along the edge (Kb1-Kc1-Kd1, Ka2-Ka3-Ka4) while it could step off. After 4.Rc8 Ka3 the
  rules require 5.Kc2; after 1.Rh1 Kd3 they require 2.Kb2.
- **The long way.** In the 39-move game the push begins at move 9 with White Kb2, Ra1, Black Kb4.
  The push corner is "the corner on Black's side of the rook": the rook on a1 is to the left of and
  below Black's king, so it is h8. Black's king stands one file from the a-file, yet is driven six
  files to the right and four ranks up. Phase one takes moves 1 to 8, phase two moves 9 to 39 (31
  moves: 12 under 2.3, 17 under 2.4 or 2.5, one under 2.2 and the mate).
- From the position after 4.Rc8 the method's own longest line pushes towards a8 from Black's king on
  c4, with 19 phase-two moves out of 26.

Computed once and not cross-checked: over all starts, along each start's longest method game, where
Black's king stands when the push begins.

| Black's king one line from its nearest edge when the push begins; that edge is | Starts | Phase two, mean | Phase two, longest |
| --- | ---: | ---: | ---: |
| the edge the push leads away from | 59,269 | 28.65 | 31 |
| the edge at the push corner | 28,605 | 14.01 | 20 |

Kings on the edge (6,806 starts) and kings one line from edges on both sides (4,654) are left out;
one longest game per start, ties broken by move notation.

## What the tablebase says

A KRK distance-to-mate solver written for this analysis (no project code) gives 16 as the longest
win and agrees with a second, separately written solver on all 175,168 White-to-move positions and
all 201,700 won Black-to-move positions. The Syzygy KRvK file agrees on every position in the PGN.

- The start is mate in 13. Only 1.Rd8 keeps that; 1.Rf1 and 1.Rh1 each lose two moves.
- Before move 4 (White Kb1, Rf8, Black Kb3) it is mate in 11. 4.Rc8 is the only best move; 4.Ra8
  loses four.
- From Daniel's own moves on, his lines are close to best play. After 4.Rc8 only 7.Ka3, 8.Rb8 and 10.Ka5 lose a move
  each; after 1.Rh1 (which loses two) only 6.Kc1
  after 5...Ke1 loses a move. No White move anywhere in the PGN gives away the
  win.
- The adopted 39-move game loses moves at 23 of its 39 White moves, up to five at a time (9.Ra2). It
  still reaches mate within 39 because Black's moves in it are not always the longest defence either.

## Checks

A third agent checked both analyses: it derived the rule moves at move 1 and move 4 from the written
instructions, rebuilt the tablebase separately (with Syzygy for the PGN positions) and compared the
two analyses where they overlap. It confirmed them, corrected two slips in their summaries (7.Ka3 also
loses a move; the phase-two counts above) and left the all-starts table unchecked. The full answers
of the three agents are in
[agent-results.json](../evidence/krk-king-pursuit-daniel-lines/agent-results.json); `tablebase/`,
`rule-trace/` and `cross-check/` hold their programs. These are working files: their paths are the
ones they ran with.
