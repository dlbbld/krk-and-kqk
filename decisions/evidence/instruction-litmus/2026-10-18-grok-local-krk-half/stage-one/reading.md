# KRK half-board: first reading

White plays king and rook against the black king. The program returns every
candidate of the first rule that supplies one, and it returns the remembered
state that goes with each candidate. A person chooses among ties. Nothing
below is a claim that running the program shows a person can keep these
calculations over the board.

## Priorities

Start in phase zero. A phase is entered when its entry condition holds.
Phase zero has no entry test. Its rules are Q1, then Q2. If neither position
condition holds, go on to phase one in the same turn.

Inside a phase, use the first rule that produces a legal candidate. Later
rules in that pass are not consulted. A rule whose own condition is false is
skipped. A rule that names squares but has no legal move to them supplies
nothing.

Phase two never moves. It chooses rank play, file play, or either, then phase
three moves in the same turn. B1 and the corner sequences spend the turn.
B2, B3, and B4 spend the turn and resume at B1 after Black's reply.

The half-move clock is ignored. The note that mate comes within 50 white
moves is the author's assurance. It is not a selection rule. The parenthetical
on FF2, "never increases distance to mate", is the same kind of assurance.
No distance-to-mate and no tablebase is consulted.

## Remembered state

Each candidate carries the state to store after that move:

- `phase` and `rule`: where to resume after Black replies.
- `sequence_step`: the next step of Q1 or Q2. Steps 2 and 3 do not ask again
  whether the black king is still in the corner.
- `play`: `rank` or `file` once phase two has chosen. Phase three keeps that
  choice on later turns.

Resume points the text names:

| After this | Next White turn |
| --- | --- |
| Q1 or Q2 step 1 | step 2 of that sequence |
| Q1 or Q2 step 2 | step 3 |
| Q1 or Q2 step 3, and the position is checkmate | done |
| B1 | phase two, then phase three if a cage is still there |
| B2, B3, B4 | phase one at B1, if there is still no cage |
| S1, S2, or S3 | the move just chosen already locked `play` |
| FR1, FR2, FR3, FR5, FR6 | phase three at FR1 |
| FR4, check not on rank 1 or 8 | phase three at FR3, skipping FR1 and FR2 once |
| FF1–FF3, FF5, FF6 | phase three at FF1 |
| FF4, check not on the a-file or h-file | phase three at FF3 |

A prescribed mate that is not checkmate, or a sequence step with no legal
move, stores `gap`. The next call reports that gap and does not invent a
rule.

These are recomputed from the current board every turn: cage depths, which
side is ours, the king target, opposition, the farther edge, and the
tightening direction. No rule freezes a direction independently of the
position. King distance is Chebyshev distance, the larger of the file
difference and the rank difference. The king step toward a square is one
square along a shared rank or file, or one diagonal square when neither is
shared. That step reduces the king distance by one.

## What a player calculates

On each turn, from the board and the remembered state:

- Phase zero only at the start: black king on a1, a8, h1, or h8; our king
  sharing that rank with one square between, and the rook on the neighbouring
  rank (Q1); or the same on a file (Q2).
- Rank cage: the kings are strictly on opposite sides of the rook's rank.
  Depth is how many ranks lie on Black's side of that rank. Rook on rank 7
  and the black king on rank 8 is depth 1. A file cage is the same with
  files. Both can exist. On White's turn that geometry is the whole test.
  After our move, it is a cage only when the black king cannot capture the
  rook. A capture is impossible when the kings are not adjacent to the rook,
  and also when our king stands next to the rook, because the capture would
  touch our king.
- Empty edge: rank 1, rank 8, the a-file, or the h-file, with neither king
  on it.
- Opposition in rank play: the kings share a file with one square between
  them. In file play they share a rank with one square between them.
- King target, rank play: on the rank next to the rook on our king's side,
  and a knight move from the black king, toward the h-file when Black is on
  a–d, toward the a-file when Black is on e–h. File play swaps the axes and
  uses ranks 1–4 toward rank 8, ranks 5–8 toward rank 1. Our king has a side
  only when it is off the rook's cutting line.
- Farther end of a rank: the a-file or the h-file, whichever has the greater
  file-distance from the black king. Farther end of a file uses rank-distance.
  For a king on one file or rank those two distances are never equal.
- Attack: the black king attacks the eight neighbouring squares. "Does not
  attack" is required only where a rule says so (FR1, FF1, B2, B3, B4).
  B1 uses "cannot capture" instead, so a protected neighbouring square can
  still make a cage.
- Legality: the path is clear, the mover does not land on either king, and
  our king is not left in check. Stalemate and a hanging rook are not extra
  filters.

## Arrival, occupation, ties, Black's reply

Arrival on the king target is an ordinary king step under FR5 or FF5. That
rule then resumes at FR1 or FF1. If the king is still on the target when
those earlier rules supply nothing, the approach condition "if our king is
not on the king target square" is false, and the wait rule is reached.
Already standing on the target was checked with our king on d6, the rook on
a7, and the black king on e8: the move is FR6, `a7b7`, one square inward
from the farther edge, which the rook already occupies.

Rules emit moves. A piece already standing on a named square does not
"move" there. If that was the rule's only square, the rule supplies nothing
and the pass continues.

Ties, all returned:

- B1: the smallest rank cage the rook can make, and the smallest file cage
  it can make. The depths may differ. "Which of the two is free."
- B2: every safe square on an empty edge the rook can reach.
- B3 and B4: every safe corner the rook can reach.
- S3: the first supplying move of rank play and the first supplying move of
  file play. The chosen move stores which play was taken.
- A king-target or farther-edge calculation that produced two squares would
  return both. On the definitions used here the farther edge is unique, and
  the wing direction leaves at most one knight-move square.

A cage reached by Black's reply is the result phase one asked for. Phase
one's entry condition is "there is no cage". Resuming at B1 therefore
happens only when there is still no cage. If Black has just made a cage,
that turn goes to phase two and, when a cage is present, on into phase
three. The program does not answer a missing cage at phase two by going
back to B1 on its own.

## Mating moves

Q1 step 3, Q2 step 3, an FR4 check on rank 1 or rank 8, and an FF4 check on
the a-file or h-file are the mates the rules delegate. Each one is a
described rook move, not a search for some other mate.

The three corner moves are taken from the board as it stands when the step
is played. Step 1 moves one rank (Q1) or file (Q2) farther from the kings'
line. Step 2 moves one step farther from the black king along the other
axis. If that step would leave the board, the rook takes one step the other
way. Step 3 steps onto the black king's file (Q1) or rank (Q2). Our king
stays where it is during the sequence. If the Q1 position condition holds,
Q2 is not a fallback, including when step 1 has no legal move.

FR4 and FF4 fire only when the described move is legal and gives check.
The edge cases are then treated as the prescribed mate. python-chess
decides whether the position is actually checkmate. When it is, the stored
state is done. When a prescribed mate is not checkmate, the stored state is
a gap.

## Readings that were open, and the one used

1. B1's "smallest rank cage or the smallest file cage". Used: each type
   keeps its own minimum, and both minima are candidates. The other reading
   keeps only the smaller of those two depths. The separate "smallest …
   or the smallest …" and "which of the two is free" are why both survive.

2. Where a continuation sits relative to a phase's entry test. Used: entry
   is tested when the turn arrives at that phase. "Continue with B1" is the
   resume point inside phase one. A cage already on the board fails the
   entry test and the turn moves to phase two. The other reading would run
   B1 even after Black had made a cage.

3. Whether every turn restarts at Q1. Used: the remembered phase and rule
   are the program counter. Q1 and Q2 are only the opening pass. FR4's
   instruction to continue at FR3 would be empty if FR1 were always tried
   again first. The other reading restarts at phase zero every move.

4. King target. Used: the square must meet all three written conditions,
   including being a knight move from the black king. If no square does,
   FR5 or FF5 does not apply. The other reading always takes one file
   (or rank) toward the named wing, on the adjacent line, even when that
   square is not a knight move. See the census below for where the literal
   square exists.

5. "Farther" from the black king, for an end of a rank or file. Used:
   distance along that rank or file. The wait rule's "that file" and "that
   rank" are singular, and this distance picks one edge. The other reading
   uses king distance. King distance can tie. A black king on the d-file
   and a rook four or more ranks away gives both ends the same Chebyshev
   distance, while the file-distances are 3 and 4. That reading would
   return both ends.

6. Which line the approaching king must stay outside. Used: in rank play,
   our king's side of the rook's rank; in file play, our king's side of the
   rook's file. The sentence "the rook's rank or file" is read as the line
   of the chosen play. The other reading keeps the king outside both cages
   whenever both exist. That reading fights the target. With the rook on
   e7, the black king on g8, and our king on c5, both cages exist, and the
   rank-play target is f6, a knight move from g8 on the rank beside the
   rook. f6 is on Black's side of the e-file, inside the file cage. A king
   required to stay outside both cages could not be asked to approach it.

7. Corner-step squares. Used: each step is read from the position on that
   turn, so Black's reply can change "the black king's file" before step 2.
   The other reading would fix all three squares before Black moves.

8. "Does not attack" versus "cannot capture". Used only as each sentence
   is written. B1, and the after-our-move cage test, use capture. FR1,
   FF1, and the edge and corner rules use attack, so a protected square
   still does not qualify there. On White's turn the cage test does not
   add a safety condition the sentence does not state.

## Unresolved wording

The king-target paragraph says the square is used in the king-approach and
waiting rules. FR5 and FF5 use it. FR6 and FF6, as written, move the rook
to the farther edge, or one square inward, and do not mention the target.
No wait behaviour was added from the paragraph.

FR2's "again" is read as one rook move to the farther end, not as two
moves in the turn.

If Q1's condition holds and step 1 is illegal, nothing says to try Q2.
The program stops with a gap. The same is true of a later sequence step
with no legal move, and of phase two with no cage.

## Census of legal positions

python-chess treated a position as legal when the material was king, rook,
and king, White was to move, the kings were not adjacent, and the rook was
not already checking the black king. There are 175168 such positions.
The selector was run on them. This checks the rules against that set. It
is not a played match and it is not a measure of human use.

- From the opening state, every one of those positions produced a move.
- Phase one, on the positions with no cage and no corner-mate condition,
  always produced a move.
- With a rank cage (50176 positions), the rank rules from FR1 always
  produced a move. Resuming at FR3 did too. The file rules did the same
  on the 50176 positions with a file cage.
- Which rank rule was first: FR1 28000, FR5 13104, FR3 4704, FR2 3360,
  FR4 504, FR6 504.
- Whenever the first rank rule was FR5 or later, a knight-move target
  existed. The missing-target case did not occur while a rank cage existed.
  The pattern behind that result: if the black king is not on the rank
  next to the rook, one forward rank still leaves a cage, so FR1 or FR2
  applies; if the black king is on that next rank, the target rank on our
  side is a knight move away.
- Q1 has 28 legal roots (four corners, one king square, seven rook squares
  on the neighbouring line; the eighth rook square would already check).
  Q2 has 28. In every branch Black had a reply until step 3, White had one
  prescribed move, and step 3 was checkmate. No root stalemated Black on
  the way.
- After every B1 move from a cageless, non-corner position, every legal
  black reply left a cage. Phase two's entry test held for those replies.
- There are 10044 positions in which remembered rank play produces no
  move, and 10044 for file play. In all of them our king stands on the
  rook's cutting line, so there is no cage and no "our side" for a target.
  Entering the matching play requires that cage, so our king is off the
  line at entry. Across all 50176 rank-cage positions, no rank-rule
  candidate put our king onto the rook's rank. Across all 50176 file-cage
  positions, none put our king onto the rook's file. Black cannot move
  our king or the rook, so those gap positions are not reached by later
  turns of a phase that started from a cage. They are still reported as
  gaps if a caller asks for rank or file play in one of them. No fallback
  was added.
- The 504 FR4 moves chosen from rank-cage positions did not leave the rook
  on a square the black king could capture. No extra protection filter
  was added to get that.

Full defences beyond the corner trees were not enumerated, so this reading
does not confirm the assurance of mate within 50 white moves.

## Command

```
python krk_half.py "5K1k/R7/8/8/8/8/8/8 w - - 0 1"
python krk_half.py "FEN" --state q1:2
python krk_half.py --self-check
```

`--state` accepts `start`, `q1:2`, `q1:3`, `q2:2`, `q2:3`, `b1`, `phase2`,
`rank`, `rank:FR3`, `file`, `file:FF3`, `done`, `gap`, or a JSON object.
`--json` prints the same result as JSON. Each candidate line is the move,
the selecting rule, the phase-two choice when that choice happened on this
turn, and the state to store.
