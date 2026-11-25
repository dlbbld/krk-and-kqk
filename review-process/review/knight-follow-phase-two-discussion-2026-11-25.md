# Knight Follow: the phase-two discussion with Daniel, 2026-11-24 and 2026-11-25

Written by Claude on 2026-11-25 at Daniel's request, so that the discussion
can be reviewed with Codex. It is the course of a design discussion in chat.
**Nothing in it is adopted**: the instructions and the controller are
unchanged.

All figures come from the
[experiment record](knight-follow-skip-shrink-2026-11-24.md), which has the
tables, the example positions and the reproduction notes. The experiments are
a patched build of commit `70a9ac13`, whose unpatched graph has the source
identity `b3b10fc94a20f447`. Rules 3.4 Restore and 3.5 Follow were merged into
3.4 Follow after the experiments began; this record uses today's numbers
(3.4 Follow, 3.5 King waiting move). The letters A to P name the measured
readings as in the experiment record.

This is not an independent instruction-first review and does not count
towards the two independent AI reviews of the publication gate.

## Where the discussion stands

### The draft offered for adoption

Daniel dictated the direction on 2026-11-24 and 2026-11-25. Put together
with the points he agreed to, the draft reads:

- **Phase one: build a valid quarter cage.** Enter if there is no valid
  quarter cage.
  - **1.1 Build a two-by-two quarter cage** (new). If Black's king is in a
    corner and the queen can move to the square diagonally next to it, a
    square guarded by our king, play it. The move is mate.
  - **1.2 Build a valid quarter cage** (today's 1.1, renamed).
  - **1.3 Reach a king-free edge line** and **1.4 Reach a corner** (today's
    1.2 and 1.3).
- **Phase two: establish knight distance.** Enter if there is a valid
  quarter cage, there is no target cage, and the queen is not at knight
  distance. Exit state: a valid quarter cage with the queen at knight
  distance, reached by the queen's move or by Black's.
  - **2.1** If the queen can move to knight distance, keeping a valid
    quarter cage with the same quarter cage corner, play it. Then proceed
    to phase three.
  - **2.2** Move the queen to a rank or file adjacent to Black's king, to a
    square guarded by our king or not attacked by Black's king, keeping a
    valid quarter cage with the same quarter cage corner. Then, after
    Black's move, proceed to phase three if the queen is at knight
    distance; otherwise continue with 2.1.
- **Phase three,** rules unchanged. Daniel proposes the name "knight follow
  until we reach the target cage".
- **Phase four,** unchanged.

Measured as reading O: all 144,508 starts mate, longest game 31 White moves
(adopted 31), mean of each start's longest game 14.385 (adopted 14.048).
Against the adopted method 10,152 starts get shorter and 32,576 longer.
Phase two is played at most twice in a game.

### What it replaces and why

Today's phase two is one move, the largest shrink of the cage. Daniel's
reasons for replacing it:

- The shrink asks the player to compare cage sizes. In fast play that is an
  estimate, and an estimate can be wrong.
- The purpose of phase two is to let the queen reach knight distance. A move
  that reaches knight distance should therefore always be permitted, and the
  shrink should not be required when such a move exists.
- A mate should not appear as an accident inside a building rule. The player
  should have to look for it at most once.
- Playing instructions are not the place for playing tips.

### Decisions still open

1. Whether to adopt the draft into the instructions and the controller.
2. Whether the two-by-two block stays a valid quarter cage for the other
   rules. Claude recommends that it does not (reading O): then neither 1.2
   nor phase two can give mate, and their exit states need no mention of it.
   If it stays valid (reading P), phase two can still mate in 96 starts.
3. The name of phase three.
4. Whether the texts outside the Knight Follow island book still say
   "restore": the companion guide, the illustrated README, the book review
   notes and the explanations in the instructions. The book itself was
   changed on 2026-11-24.

## Course of the discussion

### 1. The game that raised it

Daniel played White Ka2, Qh1 against Black Kc5 and built the cage with
6. Qe4, at knight distance. After 6...Kb6 he played 7. Qd5, a move to knight
distance. The method prescribes 7. Qc4 (2.1, a cage of 15 squares against
16). His question: what if 1.1 led straight to phase three when the queen is
at knight distance?

### 2. From 1.1 straight to phase three (readings A, B, C)

Three readings of "at knight distance" were measured: after White's building
move (A), after Black's reply (B), and at every entry to phase two (C). All
three always mate, longest game 31, means 14.063, 14.077 and 14.078. Each
makes more starts longer than shorter. Only A permits the move Daniel played.

Removing phase two altogether fails: 39,476 starts are not guaranteed.
Phase three has no move that brings a distant queen closer. This confirmed
Daniel's expectation that the shrink is what brings the queen within reach
of knight distance.

### 3. The shrink only when knight distance is out of reach (readings D, E)

Daniel's core idea: a move to knight distance is always permitted; the
shrink is for when there is none. He asked how else this could be built.

- **D:** phase two stays one move, entered only when the queen is not at
  knight distance and cannot move to it. Always mates, longest 31, mean
  14.324.
- **E:** no phase two; the largest shrink stands in phase three before the
  king waiting move. Always mates, longest 29, mean 13.573, up to three
  shrinks in a game. It needs rule 3.1 to apply only when the queen can move
  to a queen cage lock square.

E is the shortest reading measured, but it keeps the count of cage squares.

### 4. The name of 1.1

Daniel proposed "Build a valid quarter cage" for 1.1. Claude agreed for
Knight Follow, including the phase heading, and advised leaving the frozen
Knight Push method as it is.

### 5. A move to an adjacent rank or file instead of the shrink (readings G, H)

Daniel's proposal: when the queen is not at knight distance and cannot
establish it, move her to a rank or file adjacent to Black's king, keeping
the valid quarter cage. No count of squares.

- **G, as a one-move phase two:** fails. 17,156 starts are not guaranteed.
  After White Ka1, Qb1 against Black Kg8, 1. Qf1 Kh8 leaves no instructed
  move: 3.1 asks for e7 or g5 and the queen reaches neither.
- **H, inside phase three:** always mates, longest 31, mean 14.359, the rule
  played at most twice. It needs the same condition on 3.1 as E.

Claude proposed H with the condition on 3.1 as a method correction. Daniel
answered: discuss first. The later reading J made the condition on 3.1
unnecessary.

### 6. The word "follow" in the island book

Daniel: "follow" is now the one term for every queen move to knight
distance, as in rule 3.4 of the instructions. The Knight Follow book was
changed accordingly (commit `2e871ee7`); where the two cases differ it says
"follow when not at knight distance". Open decision 4 above remains.

### 7. A diagonal move first (reading I)

Daniel asked whether a diagonal queen move to an adjacent rank or file
always tightens the cage more than a move along a rank or file, and whether
taking the diagonal first would always leave knight distance in reach.

Both answers are no. In 5,504 of 10,168 positions with both kinds of move, a
move along a rank or file gives the smaller cage. With diagonal first as a
one-move phase two, 11,160 starts are not guaranteed; the failures are again
Black stepping into a corner.

### 8. A repeating phase two (readings J, K)

Daniel: let phase two repeat as long as the queen can move to an adjacent
rank or file, and leave it only then.

- **K, without a condition on knight distance:** the phase can repeat for
  ever. White Ka1, Qc1 against Black Ke4: 1. Qa3 Kd5 2. Qc1 Ke4 repeats the
  position. 85,584 starts are not guaranteed.
- **J, repeated only while the queen is not at knight distance and cannot
  move to it:** always mates, longest 31, mean 14.394, at most two moves of
  the phase in a game. Rule 3.1 keeps its wording.

In both readings, where the phase is left, the queen is at knight distance
or can move to it, or the corner finish or phase four applies.

### 9. Daniel's draft of the phases (reading L)

Daniel dictated the draft given above, without the two-by-two rule. Move for
move it is reading J. Three points were filled in, and Daniel agreed to them
on 2026-11-25:

1. The safe square in 2.2. Without it, White Ka1, Qd1 against Black Kg4
   permits 1. Qf3, and Black takes the queen.
2. After 2.2 and Black's reply, phase three when the queen is already at
   knight distance, so that the inversions 3.2 and 3.3 are checked before
   3.4. The method was not measured without this.
3. No phase two while a target cage is on the board (reading L). Otherwise
   448 starts move the queen off a lock square. L always mates, longest 31,
   mean 14.386.

On Daniel's question whether 2.1 must name the target cage: it need not.
"Proceed to phase three" checks that phase's entry condition, and a target
cage made by 2.1 leads on to phase four.

### 10. The mate by a building move (readings M, N)

Daniel asked for games in which 1.1 mates. There are 72 such starts, all of
one kind: Black's king in a corner, the queen moves to the square diagonally
next to it, guarded by our king. Phase two can mate in the same way.

He considered a rule "if you can mate in one, play it" and did not want the
player to search for mate again after 1.2 and 1.3. The measurements:

- The mates by 1.1 occur only on the first move of a game. No position
  reached by a move of the method has one. (Corrected on 2026-11-25: this
  was first claimed for phase two as well. Codex showed that in reading L a
  phase-two mate can come later, as in White Kc1, Qf1 against Black Ka2:
  1. Qb5 Ka1 2. Qb2 mate. Reading O has no later mate.)
- Removing the mate through the definition (the block with the queen
  diagonally next to its corner is not a valid quarter cage) fails for eight
  starts. White Kc1, Qc2 against Black Ka1: without 1. Qb2 mate, rule 1.2
  permits 1. Qh2, stalemate.

Claude's first recommendation was to keep the moves and state once, in "How
to follow the instructions", that a move giving checkmate ends the game.

### 11. A first rule for the two-by-two mate (readings O, P)

Daniel's proposal: make the mate explicit as the first rule of phase one,
"build a two-by-two quarter cage". He decided against adding a remark that
the case is rare, because that would mix a playing tip into the
instructions.

With this rule all 144,508 starts mate, longest 31, mean 14.385, whether the
two-by-two block stays a valid quarter cage (P) or not (O). The rule applies
in the 72 starts above and only on the first move. The eight starts that
failed in M are mated by it.

## The readings at a glance

| Reading | What it changes | Starts guaranteed, of 144,508 | Longest | Mean |
| --- | --- | ---: | ---: | ---: |
| Adopted | one largest shrink | 144,508 | 31 | 14.048 |
| A | after 1.1, phase three if at knight distance after White's move | 144,508 | 31 | 14.063 |
| B | the same, after Black's reply | 144,508 | 31 | 14.077 |
| C | the same, at every entry | 144,508 | 31 | 14.078 |
| No phase two | | 105,032 | | |
| D | shrink only when knight distance is out of reach | 144,508 | 31 | 14.324 |
| E | shrink inside phase three, condition on 3.1 | 144,508 | 29 | 13.573 |
| G | adjacent rank or file, one-move phase two | 127,352 | | |
| H | adjacent rank or file inside phase three, condition on 3.1 | 144,508 | 31 | 14.359 |
| I | as G, a diagonal move first | 133,348 | | |
| J | adjacent rank or file, repeating phase two | 144,508 | 31 | 14.394 |
| K | repeating, no condition on knight distance | 58,924 | | |
| L | J, no phase two with a target cage on the board | 144,508 | 31 | 14.386 |
| M | L, the two-by-two block not a valid quarter cage | 144,500 | 31 | |
| N | adopted, the two-by-two block not a valid quarter cage | 144,500 | 31 | |
| O | M with the two-by-two mate as first rule | 144,508 | 31 | 14.385 |
| P | L with the two-by-two mate as first rule | 144,508 | 31 | 14.385 |

There is no reading F.

## Limits of what was checked

- Every figure is from the patched experiment build, not from an
  implementation of the drafted instructions. In that build the new rules
  carry the labels of today's 1.1 and 2.1.
- The drafted wording has not been written into the instructions and has
  had no instruction-first review.
- The literal continuation "after 2.2 continue with 2.1" was not measured;
  only the agreed form in step 9 was.
- `worst.py` of the crossing review counts a stalemating move as mate. The
  all-mate results of the adopted graph and of A, B, C, D, E, H, J, L, O and
  P were confirmed against the values the program writes into the graph.
- The experiments were patched before rules 3.4 and 3.5 were merged. The
  unpatched experiment build reproduces the graph of that commit exactly.
