# Phase-zero form: discussion draft

Prepared for Daniel on 2026-10-23. **Not adopted.** This document lays out
proposed phase-zero entry conditions and complete rules for all five
methods. This draft does not change the adopted phase-zero instructions or any controller.
Terms such as cage lock square and opposition retain their definitions in
the linked method documents.

## Common form being discussed

Each section uses an explicit **Enter if**, a **Result** describing the
outcome of that phase, and ordered rules. The existing first-applicable-rule convention selects a rule;
there is no separate "otherwise" attached to the last rule. Under the
existing phase-entry convention, failing phase-zero entry leads to phase one.
An instruction addressing phase zero would check its entry condition under
the same convention as other phases.

Proposed common note:

> In every entered phase that plays moves, one pass through the rules
> always provides a move.

(*) When this instruction applies, it allows exactly one move.

## Decisions still open

- Where later instructions should address phase zero, and which existing
  named-rule calls should remain directed at the named rule.
- How any such reference interacts with an already active mating sequence
  or task and its remembered original corner, sequence step or remaining
  move allowance. The layouts below do not authorize restarting a task.
- Whether to adopt this common layout and replace the existing one-pass note.
  Neither a new re-entry convention nor a repeated automatic phase-zero scan
  is adopted by this draft. The separately approved rank/file selection
  restructure is outside this phase-zero proposal.

KRK quarter-board Q1 retains its full applicability condition because C1
and B1 currently call Q1 directly, without rechecking the phase's entry.
Those existing calls are unchanged. The other rule conditions are retained
where they distinguish the cases within the phase.

## KRK half-board

Based on [KRK half-board method](methods/krk-half-board-method.md).

### Phase zero: check for an early finish

**Enter if:** Black's king is in a corner, the kings are in opposition
along a bordering edge, and our rook stands on the neighbouring rank or
file parallel to that edge.

**Result:** mate.

- **Q1 Corner mate — kings sharing a rank.** If the kings share a rank, play the
  following sequence.
  Keep our king where it is, and wait for Black's reply after each of the
  first two moves.

  1. Move the rook along its file **one rank farther from the rank on which the
     two kings stand**. *
  2. Move the rook along its rank **one file farther from the black king's
     file**.  If that would leave the board, move it one file the other way
     instead. *
  3. Move the rook along its rank onto the **black king's file**.  That is mate. *

- **Q2 Corner mate — kings sharing a file.** If the kings share a file, play the
  following sequence.
  Keep our king where it is, and wait for Black's reply after each of the
  first two moves.

  1. Move the rook along its rank **one file farther from the file on which the
     two kings stand**. *
  2. Move the rook along its file **one rank farther from the black king's
     rank**.  If that would leave the board, move it one rank the other way
     instead. *
  3. Move the rook along its file onto the **black king's rank**.  That is mate. *

## KRK quarter-board

Based on [KRK quarter-board method](methods/krk-quarter-board-method.md).

### Phase zero: check for an early finish

**Enter if:** Either:

- Black's king is in a corner and our king is at king distance two from it; or
- Black's king is one square from a corner along an edge, and our king is
  either in opposition two squares inward from that edge or two diagonal
  steps inward from that corner.

**Result:** mate.

**Mating task:** Find a forced mate in at most three White moves and play
it through to checkmate. The limit applies to the whole task. Once started,
complete it instead of continuing with another rule or phase.

- **Q1 Corner opposition.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, with one square between the kings,
  perform the mating task.
- **Q2 Corner diagonal and knight distance.** If Black's king is in a corner
  and our king is either two squares inward on the diagonal, with one diagonal
  square between the kings, or at one of the two inward knight-distance posts,
  perform the mating task.
- **Q3 Beside the corner.** If Black's king is one square from a corner along
  an edge and our king is either in opposition two squares inward from that
  edge or two diagonal steps inward from that corner, perform the mating task.

## KQK knight approach

Based on [KQK knight approach method](methods/kqk-knight-approach-method.md).

### Phase zero: check for an early finish

**Enter if:** Black's king is in a corner and either:

- our king stands on a bordering edge with one square between the kings; or
- our queen is at knight distance from Black and our king guards the square
  one step diagonally inward from that corner.

**Result:** mate.

- **Z1 Corner opposition.** If our king stands on a bordering edge
  with one square between the kings, play the mate in one.
- **Z2 Guarded corner mate.** * Move the queen to the square one step
  diagonally inward from Black's corner. This is mate.

## KQK half-board

Based on [KQK half-board method](methods/kqk-half-board-method.md).

### Phase zero: check for an early finish

**Enter if:** Black's king is in a corner and either the kings are in
opposition or our queen is at knight distance from Black.

**Result:** mate.

Rotate or reflect the a8 examples for the other corners, using the cage lock
squares and support mating squares in the table.

- **Z1 Corner opposition mate.** If the kings stand in opposition, play
  any move that checkmates.
- **Z2 Shift the queen.** * If the cage lock square is unoccupied, move the
  queen one square along its rank or file away from the corner, to that
  cage lock square. For Black on a8, move Qc7 to d7 or Qb6 to b5 - Then after
  any Black move, continue with Z5.

- **Z3 Leave the blocked line.** * Our king occupies Z2's destination. Move
  the queen one square perpendicularly away from the nearer board edge.
  For Black on a8, move Qc7 to c6 or Qb6 to c6 - Then after any Black move,
  continue with Z4.

- **Z4 Complete the corner cage.** * Move the queen diagonally to the other
  cage lock square: with Black's original corner a8, move Qc6 to b5 if Z2
  was blocked on d7, or to d7 if Z2 was blocked on b5 - Then after any
  Black move, continue with Z5.

- **Z5 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the corner rectangle
  with the smallest king distance to the support mating square. Keep the
  queen on the cage lock square - Then after any Black move, continue with Z6
  if our king reached the support mating square; otherwise continue with Z5.
  If our king is already on the support mating square when entering this rule,
  continue with Z6 without making a move.
- **Z6 Corner mate.** * Move the queen to the mating square.

## KQK quarter-board

Based on [KQK quarter-board method](methods/kqk-quarter-board-method.md).

### Phase zero: check for an early finish

**Enter if:** Black's king is in a corner and either the kings are in
opposition or our queen is at knight distance from Black.

**Result:** mate, or the final cage followed by phase five.

Remember the original corner.

- **Z1 Corner opposition mate.** If the kings are in opposition, play any
  mate in one.
- **Z2 Shift the queen.** * If the cage lock square and its orthogonal neighbour
  on the board edge are both unoccupied, move the queen one square along its
  rank or file away from the corner, to the cage lock square. With Ka8,
  Qc7 goes to d7 if d7 and d8 are unoccupied; Qb6 goes to b5 if b5 and a5
  are unoccupied - Then after any Black move, proceed to phase five.

- **Z3 Leave the blocked line.** * Our king occupies either the cage lock
  square or its orthogonal neighbour on the board edge. Move the queen one
  square perpendicularly away from the nearer board edge. With Ka8, Qc7 or
  Qb6 goes to c6 - Then after any Black move, continue with Z4.

- **Z4 Complete the corner cage.** * Move diagonally to the other cage lock square:
  with Ka8, Qc6-b5 if our king occupies d7 or d8, or Qc6-d7 if it occupies
  b5 or a5 - Then after any Black move, proceed to phase five.
