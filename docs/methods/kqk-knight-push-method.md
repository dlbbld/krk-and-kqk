# The KQK knight push method

**Status: frozen since 2026-11-15.** This method is not part of the article
and carries no publication claim; see the [freeze record](../../FROZEN.md).

Development instructions. The controller and the document model implement
them, and the complete check mates from every legal start.

The instructions are written in detail to minimize ambiguity. Their length
gives little indication of how difficult the individual steps are to play.
In my informal judgment, the steps are generally straightforward for an
average club player, though practical usability has not been tested.

## Plan of play

This plan is an informal overview; the playing instructions follow under
How to play.

1. Build a valid quarter cage.
2. Shrink the valid quarter cage as much as possible.
3. Select rank or file play and create the one-line quarter cage.
4. Reach the final cage.
5. Bring our king to support the mate, then mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Available square.** A square to which the named piece can legally move.

**Free corner.** An unoccupied board corner.

**Knight distance.** Our queen is two squares along a rank and one along
a file from the black king, or two along a file and one along a rank. We also
say the queen is at knight distance from Black.

### Quarter cages

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

**Valid quarter cage.** A quarter cage in which the queen is not a knight's
move from its corner.

**Invalid quarter cage.** A quarter cage in which the queen is a knight's
move from its corner.

Note: This block consists of two times three or three times two squares. With
Black's king in its corner, Black has no legal move. The ordinary building and
shrinking rules therefore require a valid quarter cage.

**Quarter cage size.** The number of squares in the quarter cage. A
smaller quarter cage has fewer squares.

**Rank count.** The number of ranks from the queen's rank to the quarter
cage's corner rank, including both.

**File count.** The number of files from the queen's file to the quarter
cage's corner file, including both.

**One-rank quarter cage.** A valid quarter cage whose squares lie on exactly two ranks.

**One-file quarter cage.** A valid quarter cage whose squares lie on exactly two files.

**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage.

**Final cage.** A valid quarter cage with our queen on a cage lock square of its
corner.

**Waiting move target.** When there is a valid quarter cage and the queen is
on neither an edge rank nor an edge file, one of the four squares diagonally
next to the queen lies in the quarter cage. The waiting move target is
the diagonally opposite square. Always determine it from the current position.

Note: When the queen is on an edge rank or file, this term is not used in play.

### Finishing squares

**Cage lock squares.** Each corner has two, listed in the table.

**Cage lock square of a one-line quarter cage.** For a one-rank quarter cage,
the cage lock square of its corner on the queen's rank. For a one-file quarter
cage, the one on the queen's file.

**Support mating square.** The square in the table row of the one-line quarter cage's
cage lock square. It is a knight's move from the corner.

**Mating square.** The square diagonally next to the corner.

| Corner | Cage lock square | Support mating square | Mating square |
| --- | --- | --- | --- |
| a8 | d7 | b6 | b7 |
| a8 | b5 | c7 | b7 |
| h8 | e7 | g6 | g7 |
| h8 | g5 | f7 | g7 |
| a1 | d2 | b3 | b2 |
| a1 | b4 | c2 | b2 |
| h1 | e2 | g3 | g2 |
| h1 | g4 | f2 | g2 |

### Edges

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file
or the h-file - with neither king standing on it.

## How to play

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.

We play White's king and queen against Black's king, with White to move,
in any legal position.

### How to perform the instructions

Start with the first phase. Enter a phase if its entry condition holds;
otherwise skip it.

Phases go forward only. Once you leave or skip a phase, never return to it.

Check a phase's entry condition when starting the method or when told to
proceed to that phase. When told to proceed to a phase, enter it only if
its entry condition holds; otherwise continue to the next phase and apply
the same check.

When an instruction names a rule, continue at that rule without rechecking
a phase's entry condition. This applies both within a phase and when
continuing in a later phase. From there, check the rules in order and use
the first one that supplies a candidate.

On entering a phase, check its rules in order and use the first one that
supplies a candidate. If it supplies several candidates, any may be chosen.

(*) When this instruction applies, it allows exactly one move.
This describes positions reached by following the method and adds no check
for the player.

**Exit state** describes the position in which a phase is left: the position
after Black's reply to the phase's last White move. A phase that can end the
game says so in its exit state. It adds no check for the player.

**Note:** The instructions are designed so that a rule whose condition holds
always has a move to play. We assume that the half-move clock is zero in the
starting position.

### Phase one: build a quarter cage

**Enter if:** there is no quarter cage or there is an invalid quarter cage.

**Exit state:** a valid quarter cage, or checkmate.
- **1.1 Build a quarter cage.** If a queen move to a square guarded by our
  king or a square not attacked by the black king can build a valid quarter
  cage, play it - Then if this move produces mate, we are finished. Otherwise,
  after any Black move, proceed to phase four if there is a one-line quarter
  cage; otherwise proceed to phase two.
- **1.2 Reach an empty edge line.** If the queen is neither in a corner nor on an
  empty edge line, move it to any empty edge line, to a square not attacked by
  the black king, including a corner of that line, whether the other edge line
  through the corner is empty or occupied by either king - Then after Black's
  move, if there is a valid quarter cage, proceed to phase two. Otherwise,
  continue with 1.1.
- **1.3 Reach a corner.** Move the
  queen to any free corner not attacked by the black king - Then after any Black
  move, continue with 1.1.

### Phase two: shrink the quarter cage as much as possible

**Enter if:** there is a valid quarter cage and a queen move to a square guarded
by our king or a square not attacked by Black can make a smaller valid quarter
cage with the same corner.

**Exit state:** a smaller valid quarter cage, or checkmate.
- **2.1 Shrink as much as possible.** Move the queen along its rank, file or
  diagonal to a square guarded by our king or a square not attacked by Black
  to make the smallest valid quarter cage available with the same corner -
  Then if this move produces mate, we are finished. Otherwise, after any
  Black move, proceed to phase three.

### Phase three: create the one-line quarter cage

**Enter if:** there is a valid quarter cage and no one-line quarter
cage, and no playing direction has been chosen.

**Exit state:** a one-line quarter cage, possibly already the final cage.

#### Select rank or file

Select the playing direction:

- If the rank count is smaller than the file count, choose rank play.
- If the file count is smaller than the rank count, choose file play.
- Otherwise, choose either rank play or file play.

Keep the chosen rank or file play. This selection plays no move. On the same
turn, follow the instructions for the chosen direction.

#### Rank instructions

- **3.R1 Reach knight distance.** If the queen can move to knight distance from
  Black's king, keeping a valid quarter cage with the same corner and reducing
  the number of ranks it spans or keeping that number unchanged, play it -
  Then if after White's move there is a final cage, after any Black move,
  continue with 5.1. Otherwise, after any Black move, continue with 4.1 if
  there is a one-line quarter cage; otherwise continue with 3.R1.
- **3.R2 Make the one-rank quarter cage.** * If the queen can create
  a one-rank quarter cage by moving one square along its rank, file
  or diagonal to a square guarded by our king or a square not attacked by
  Black, create the smallest such valid quarter cage - Then after any Black
  move, continue with 5.1 if there is a final cage; otherwise continue with 4.1.
- **3.R3 Invert from an edge file.** * If the queen stands on an edge file and
  Black's king is at knight distance, move the queen along its rank to another
  square at knight distance from Black's king - Then after any Black move,
  continue with 3.R1.

Note: 3.R3 creates a valid quarter cage at the corner horizontally opposite
the previous valid quarter cage's corner.

- **3.R4 Waiting move approach.** If our king is not on the waiting move
  target, move our king to a square outside the valid quarter cage that
  reduces its king distance to the waiting move target - Then after any Black
  move, continue with 3.R1.
- **3.R5 Waiting move stay.** Our king is on the waiting move target.
  Move our king to another square outside the valid quarter cage at king
  distance one from the queen - Then after any Black move, continue with 3.R1.

#### File instructions

- **3.F1 Reach knight distance.** If the queen can move to knight distance from
  Black's king, keeping a valid quarter cage with the same corner and reducing
  the number of files it spans or keeping that number unchanged, play it -
  Then if after White's move there is a final cage, after any Black move,
  continue with 5.1. Otherwise, after any Black move, continue with 4.1 if
  there is a one-line quarter cage; otherwise continue with 3.F1.
- **3.F2 Make the one-file quarter cage.** * If the queen can create
  a one-file quarter cage by moving one square along its file, rank
  or diagonal to a square guarded by our king or a square not attacked by
  Black, create the smallest such valid quarter cage - Then after any Black
  move, continue with 5.1 if there is a final cage; otherwise continue with 4.1.
- **3.F3 Invert from an edge rank.** * If the queen stands on an edge rank and
  Black's king is at knight distance, move the queen along its file to another
  square at knight distance from Black's king - Then after any Black move,
  continue with 3.F1.

Note: 3.F3 creates a valid quarter cage at the corner vertically opposite
the previous valid quarter cage's corner.

- **3.F4 Waiting move approach.** If our king is not on the waiting move
  target, move our king to a square outside the valid quarter cage that
  reduces its king distance to the waiting move target - Then after any Black
  move, continue with 3.F1.
- **3.F5 Waiting move stay.** Our king is on the waiting move target.
  Move our king to another square outside the valid quarter cage at king
  distance one from the queen - Then after any Black move, continue with 3.F1.

### Phase four: reach the final cage

**Enter if:** there is a one-line quarter cage that is not the final cage.

**Exit state:** the final cage.
- **4.1 Reach the cage lock square.** * If you can move the queen to the cage
  lock square of the one-line quarter cage, the square is guarded by our
  king or not attacked by Black, and the move makes the final cage, do so -
  Then after any Black move, continue with 5.1.
- **4.2 Follow along the line.** * With a one-rank quarter cage, the line is
  the queen's rank; otherwise, with a one-file quarter cage, it is the queen's
  file. If you can move the queen along that line to a square that reduces its
  king distance to the cage lock square, keeps a valid quarter cage with the
  same corner, and is guarded by our king or not attacked by Black, do so,
  choosing the square that reduces that distance most - Then after any Black
  move, continue with 4.1.
- **4.3 Approach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the valid quarter cage
  with the smallest king distance to the support mating square, even if it is
  not closer than now - Then after any Black move, continue with 4.1.
- **4.4 Temporarily leave the support mating square.** Move our king from the
  support mating square to an available square outside the valid quarter cage
  at king distance one from it - Then after any Black move, continue with 4.1.

### Phase five: mate

**Enter if:** the final cage is present.

**Exit state:** checkmate.

Use the support mating square and mating square of the final cage.
- **5.1 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the valid quarter cage
  with the smallest king distance to the support mating square, even if it is
  not closer than now - Then after any Black move, continue with 5.1.
- **5.2 Mate.** * Move the queen to the mating square. This is mate.

## Explanations

These explanations add no playing rule. For the visual plan and complete
rule-labelled games, start with the [illustrated
companion](illustrated/kqk-knight-push.md). The definitions and instructions
above remain authoritative.

### Remember the five goals

Build a valid quarter cage, shrink it once, create a one-line quarter cage,
reach the final cage, then bring our king to support mate. Our king stays
outside the valid quarter cage. The queen does the confining work; the king's
waiting moves are used only when the preceding queen rules supply no move.

The current phase and any chosen rank/file direction are remembered. The
valid quarter cage's corner and the waiting move target are read from the
current position. A phase may be skipped when its entry condition does not
hold. Continuing at a named rule resumes there without rechecking phase entry.

### Quarter cage geometry and the stalemate exclusion

The rectangular block includes the queen's rank and file boundaries. Our king
must be outside the whole block. Queen safety is supplied by the individual
instructions that require a guarded square or a square not attacked by Black.
The geometry alone is not a general queen-safety test.

A quarter cage with the queen a knight's move from its corner is invalid.
With Black in that corner, such a placement leaves Black without a legal
move. The ordinary building and shrinking rules therefore require valid
quarter cages.

1.1 and 2.1 can themselves deliver mate and explicitly end the game when they
do. They do not require a Black reply to a mating move. Otherwise follow their
stated continuations; the explanations add no general search for an early mate.

### Phase one: build the quarter cage

1.1 keeps every queen move satisfying its building and safety conditions;
it does not yet minimise the valid quarter cage's size. 1.2 and 1.3 prepare
access to a 1.1 move when direct construction is unavailable.

After 1.2, inspect the position after Black's reply: an existing valid quarter
cage leads to phase two; otherwise resume 1.1. 1.3 always continues directly
with 1.1. Reaching a corner is preparation, not permission to leave phase one.

The queen can need both preparation moves even when it starts inside the
board. With our king d4, queen f6 and Black's king e2, our king blocks Qc3,
while Qf3 would leave the queen capturable. One permitted continuation is
**1. Qd8 Kd1 2. Qa8 Kc1 3. Qa3+**, using 1.2, 1.3 and 1.1. After the selected
reply **1... Kd1**, direct construction is still unavailable, so the corner
move is needed. This does not mean every permitted first move and Black reply
must take the same route. The companion illustrates this opening problem
and supplies the complete game.

### Phase two: one maximum shrink

2.1 compares the smaller valid quarter cages available on this turn at the
same corner, keeping the stated safety condition. All tied smallest results
are permitted. The queen may move along a rank, file or diagonal.

This is one shrinking move, not a loop that repeatedly minimises the valid
quarter cage. After a nonmating 2.1 and Black's reply, proceed to phase three.
If phase two's entry condition fails, skip it. When phase three is considered,
an existing one-line quarter cage skips that phase and leads to phase four, or
to phase five if it is already the final cage.

### Phase three: direction, one-line construction and knight distance

The direction is selected from the current valid quarter cage's spans. Equal
spans permit either direction. Keep the chosen rule list even if the spans
change later; the direction is not selected again after every Black reply.

3.R1 and 3.F1 come first: reaching knight distance is the method's natural
queen move. They follow their knight-distance, same-corner and
non-increasing-span conditions. Their final-cage test is made after White's
move. A held direction identifies the rule list, not a global restriction on
every resulting one-line quarter cage: 3.R1 can create a one-file quarter cage,
and 3.F1 can create a one-rank quarter cage, when their stated conditions
permit it. Any one-line quarter cage that is not final continues in
phase four; a final cage is finished using its actual cage lock square.

3.R2 specifically creates a one-rank quarter cage; 3.F2 specifically
creates a one-file quarter cage. They are used when knight distance is
not available. Each uses one queen step, possibly diagonal, and selects the
smallest such valid quarter cage available under its conditions. After Black
replies, its continuation tests for the final cage; otherwise phase four
takes over. Phase three is never used with a one-line quarter cage, so
these rules need no condition about an existing one.

### Phase four: the one-line quarter cage is the goal

Once a one-line quarter cage exists, the phase-three rules are no longer used.
Phase four brings the queen to the cage lock square of the one-line quarter
cage, as in the KQK quarter-board method. With our king b2 and queen a1
against Black's king d8, 1.Qa7 (1.1) makes a one-rank quarter cage with corner
h8. After 1...Kc8, play proceeds directly to phase four: 4.3 moves our king
towards the support mating square g6 while Black's king is confined to the
eighth rank.

### Phase three: the edge inversion

With our queen on a5 and Black's king on b7, 3.R3 moves the queen along its rank
to c5. The queen remains at knight distance, and the valid quarter cage's corner
changes horizontally from h8 to a8. 3.F3 is the reflected file-play instruction:
its queen move is along the file and changes the corner vertically.

This example is within held rank play, with our king outside the relevant
valid quarter cages, for example on e1. The earlier rules are still checked
first. The inversion's corner change is intentional; the following turn reads
the corner of the new valid quarter cage.

### Phase three: why the king waits at a particular place

The waiting move target is the diagonal square opposite the one inside the
valid quarter cage. Determine it from the current queen and current corner;
it is not a fixed square for the whole game. It lies outside the valid quarter
cage, on the other side of the queen from its interior.

3.R4/3.F4 approach that target from outside the valid quarter cage. When the
waiting rules are reached with our king already on it, 3.R5/3.F5 move our king
to another outside square next to the queen. After Black's reply, the scan
starts again with 3.R1/3.F1; a newly available queen move takes priority over
another waiting move. Waiting need not reduce the valid quarter cage's size.

For example, with our queen c6, Black's king a7 and our king b4 in rank play,
the corner is a8 and the waiting move target is d5. 3.R4 permits Kc5. After
...Kb8, 3.R1 can make the final cage with Qd7. This is the sequence shown in
the rank-play companion game.

The waiting move target is not used in reached play while the queen is on
an edge rank or file. The earlier queen rules handle those edge positions
before a waiting rule is used. The (*) statements also describe reached play;
they do not make a claim about arbitrary boards forced into a chosen phase.

### Phase five: support first, then mate

The final cage fixes its cage lock square, support mating square and mating
square through the table. The queen holds the final cage while 5.1 brings our
king to the support mating square. 5.2 then moves the queen to the mating
square. There is no longer a choice of rank or file pushing rules in this phase.

5.1 minimises distance among the available outside king destinations. It does
not require the distance to decrease on every move. For example, with our
king e8, queen d7 and Black's king a8, the support mating square is b6.
5.1 plays Ke7: the king distance to b6 remains three. The direct square d8
is inside the valid quarter cage, so it is not a 5.1 destination.

### Verification and scope

The current five-phase method is verified in the [five-phase
audit](../../decisions/knight-push-phase-four-review-2026-10-30.md): all
144,508 legal starting positions, all permitted choices and Black replies
mate, with a maximum of 30 White moves, at runtime source identity
`f1a5913ddc765f01`. The earlier [four-phase
audit](../../decisions/knight-push-overall-review-2026-10-28.md) is historical
evidence for the method before phase four was added; it does not verify the
current instructions. The [verification
methodology](../verification-methodology.md) explains the checks of
instruction interpretation, continuation timing, repetition, geometry and
finishing squares.

This explanation gives the plan and the crucial cases, not a separate formal
proof. The illustrated companion supplies worked examples, not a practical
usability study. Practical usability has not been tested.
