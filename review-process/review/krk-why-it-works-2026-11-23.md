# KRK books: why the method always works

**Status, later on 2026-11-23.** Daniel decided that the two KRK island
books do not carry this explanation; the exhaustive computer check is the
reason the methods are known to work. Both chapters are removed, and both
books are again as they were before commit `06e1c68a`. The chapters as
described below are in the books at commit `06e1c68a`. The checks in this
record are unchanged.

Asked by Daniel in chat on 2026-11-23, after the direct proof in the Knight
Follow book: the two KRK methods need the same kind of explanation, "why it
always works", and he will review it.

My reading of the request: a chapter in each KRK island book, placed after
the playing guide ("Choosing White's move") and before the complete game.
The formal instructions and their Explanations sections are unchanged.

Reviewer: Claude, 2026-11-23. Graphs from `krk_daniel --half graph` and
`krk_daniel --quarter graph`, commit `9e03d172`, runtime source identity
`b3b10fc94a20f447`. No instruction and no controller is changed. This is not
an independent instruction-first review and does not count towards the two
independent AI reviews of the publication gate.

## KRK half-board: the chapter

Claim: from any position with a cage and White to move, the method ends in
checkmate. One number is followed, the depth of the cage.

1. The depth never rises.
2. The depth cannot stay the same for long: at most twelve White moves.
3. At depth two the check is mate.

Step 2 has two cases. Black's king away from the fence: the rook tightens at
once or after one slide. Black's king next to the fence: our king reaches
the rank of the approach square in at most five steps; along that rank
Black's king can keep the square away only by running towards a board edge;
on the approach square each of Black's three kinds of reply costs the depth.

**What is argued and what is counted.** Step 1, step 3, the first case of
step 2 and the three replies on the approach square are complete arguments.
That Black cannot keep the approach square away along the rank is argued in
words; the bound of twelve White moves at one depth is a count. I found no
single simple quantity that falls with every move pair at one depth: the
rook's slides away from an attack give Black free moves, and the approach
square changes sides when Black's king crosses between the d-file and the
e-file.

### Facts checked, rank play (file play is the mirror image)

| Rule | Depth after White's move and Black's reply |
| --- | --- |
| 2.R1 Tighten | falls (140,732 edges) |
| 2.R2 Tightening square attacked | same (41,844) |
| 2.R3 Evade rook | same (35,404) |
| 2.R4 Check in king opposition | falls (2,280) or mate (164) |
| 2.R5 Check with mate trap | falls (1,080), or Black comes forward (440) and 2.R5(1), 2.R5(2) mate |
| 2.R6 King approach | same (92,764) |
| 2.R7 Rook waiting move | same (3,008) |

- Black's king away from the fence: only 2.R1 or 2.R2 is played, and 2.R2
  only when it is exactly two ranks from the fence. 2.R2 is never played
  twice in a row.
- At one depth: at most 12 White moves, among them at most 9 king steps, at
  most 5 king steps below the approach rank, at most 3 slides and evades
  together and at most 1 rook waiting move.
- Our king on the approach square with White to move: the longest remaining
  stay at that depth is 1 plus the distance of Black's king from the nearer
  edge file. After the rook waiting move Black's reply is in front of our
  king (then 2.R4), back (then 2.R1) or away along the fence (then 2.R6).
- At depth two, 2.R4 is mate in all 164 cases.
- Phase one takes at most 4 White moves, phase zero 3, a whole game 37.

## KRK quarter-board: the chapter

Claim: from any position with our king guarding the rook, a valid cage and
White to move, the method ends in checkmate. One number is followed, the
size of the cage.

1. The cage never grows; every rook cut makes it smaller.
2. A rook cut comes at least every four White moves, until Black has one
   line left.
3. On one line, both pieces reach their lock squares.
4. From the lock squares, mate takes at most two moves.

All four steps are complete arguments by small case distinctions. The
lengths of the parts (30, 12, 2 and 6 for connecting and building) are
counts.

### Facts checked

- 3.1 always makes a smaller valid cage (32,080 edges). The two-move shrink
  3.2, 3.2(2) always restores a smaller cage with the same corner and cuts
  exactly one line (28,368). In every 3.2 Black's king is on the target's
  file or rank and at least two lines beyond the target.
- In phase three our king stands on one of five squares next to the rook.
  3.4 is played only from the diagonal square away from the corner. 3.3 is
  played only with Black's king diagonally next to the rook (1,440 of
  1,440).
- After 3.4 comes 3.1, 3.2 or 3.3; after 3.3 comes 3.1 or 3.2. At most 3
  White moves pass in phase three before a rook cut.
- Phase three takes at most 30 White moves, phase four at most 12, phase
  five at most 2, phases one and two together at most 6, a whole game 36.
- Phase four: 4.R1 and 4.F1 always cut (1 or 2 squares); after the backward
  step 4.R3 or 4.F3 Black has exactly one reply (40 of 40) and the rook cuts
  next; at most 3 king moves pass between two rook cuts.

The example positions of both chapters were looked up in the graphs with
`look.py`.

## Reproduction

In [krk-why-it-works-2026-11-23](krk-why-it-works-2026-11-23):

- `half_depth.py <half graph>`: depth change per rule and the longest stay
  at one depth with its line.
- `half_facts.py <half graph>`: the half-board facts above.
- `half_table.py <half graph>`: longest remaining stay by the king's
  distance to the approach square.
- `quarter_phases.py <quarter graph>`: size change per rule, rule
  successions and phase lengths.
- `quarter_cycle.py <quarter graph>`: the shrink cycle, the positions of
  3.3 and 3.4 and the reply after the backward step.
- `quarter_squares.py <quarter graph>`: the five king squares, the king step
  onto a target and the rook cut distances.
- `look.py <graph> K,R,k ...`: the permitted moves in given positions.
