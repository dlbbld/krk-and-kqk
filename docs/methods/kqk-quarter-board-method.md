# The KQK quarter-board method — unfinished development draft

2026-10-15. **This assembled draft has known move gaps and stalemating choices.**
It is published for development and review, not as a complete playing method.
Daniel requested publishing the development draft and findings after these
failures were reported. The verified parts and the proposed assembly must be
kept distinct. No general stalemate filter conceals the failures.

The standalone example controller is `src/kqk/quarter.rs`, selected with
`kqk_daniel --quarter`. Its audit reports failures. The other four methods keep
their existing choices. Additional method corrections require Daniel's explicit
approval before implementation.

## Status of the parts

- The corner-start preparation, including the approved king step off the wall,
  and its continuation through the fixed-square finish are checked separately
  from the unfinished assembly.
- The two forbidden guarded-cage pictures and the two-line king-target
  restriction have bounded checks.
- Connection, cage building and their handovers in the assembly below are
  incomplete. In particular C4 can stalemate, B4 can supply no move, and C3
  can hand over a corner trap to a stalemating king rule.
- C1/B1's corner re-entry, the extra connection exclusions and the unguarded
  one-line king approach are proposals in this assembled draft. They have not
  been adopted as a complete method.

See the [checked components](../../decisions/kqk-quarter-local-stalemate.md).
The [fixed-square finish record](../../decisions/kqk-quarter-fixed-finish.md)
describes the current finish and its verification.

## The words

**King distance.** The larger of the file difference and the rank difference.
**Connected** means that our king and queen are adjacent, including diagonally.
A **guarded square** is adjacent to our king.

**Guarded cage.** The queen's rank and file and two board edges bound a
rectangle containing Black's king. The rectangle includes its queen walls.
Our king is outside this inclusive rectangle and guards the queen. There is
no cage if Black stands on either queen line.

**Cage size.** The number of squares including the queen walls. **Interior
size** excludes those walls. **Smaller** compares cage sizes.

**Forbidden cage pictures.** Do not build either of these two-square-interior
cages (rotate or reflect the a8 examples):

- Black is on a8, with our queen on c7 or b6: stalemate.
- Black is on b8 with Qc7+, or on a7 with Qb6+: the check forces Ka8 and
  leaves the same trapped position. Checking does not make this cage usable.

A one-square-interior guarded cage is immediate mate and is allowed when
building a cage. Reduction instead stops at at least three interior squares
to reach the new finishing geometry.

**Shrink targets.** The two squares adjacent to the queen towards Black, one
on the queen's rank and one on its file.

**Two-line target restriction.** When the smaller interior dimension is two,
Black is on a board edge, and our queen is at knight distance from Black,
our king must not step onto a shrink target. State this in R3 and R5; merely
skipping R3 would leave the same move available under R5.

**One-line enclosure.** The queen confines Black to a single edge rank or
file with at least three interior squares. From the two-line queen advance
onwards, the queen may be unguarded if Black cannot capture it. Our king
must remain outside the inclusive rectangle.

**Target corner.** The corner on Black's side of the queen along that edge.
Once the one-line enclosure is made, keep this corner while constructing
the finish. Its **cage lock square** is where the queen stays during
our king's final approach. The **king guide** is the construction square used
in phase four, two files and two ranks inward from the corner.

**Final cage.** The queen and board edges confine Black to two neighbouring
edge squares, one a corner. Our king is outside the inclusive rectangle;
the queen is unattacked or guarded, and the interior has more than two squares.

**Support mating square.** The inward knight-distance square from the final
cage's corner that is not on the queen's rank or file.

**Mating square.** The square one step diagonally inward from that corner.

Use the row matching the corner and cage lock square. These finishing squares
stay fixed while Black alternates between its two edge squares.

| Corner | Cage lock square | King guide | Support mating square | Mating square |
| --- | --- | --- | --- | --- |
| a8 | d7 | c6 | b6 | b7 |
| a8 | b5 | c6 | c7 | b7 |
| h8 | e7 | f6 | g6 | g7 |
| h8 | g5 | f6 | f7 | g7 |
| a1 | d2 | c3 | b3 | b2 |
| a1 | b4 | c3 | c2 | b2 |
| h1 | e2 | f3 | g3 | g2 |
| h1 | g4 | f3 | f2 | g2 |

**Opposition.** The kings share a rank or file with one square between them.
**Knight distance.** Two files and one rank apart, or one file and two ranks.

## Assembled instruction draft

We play White's king and queen against Black's king. We assume White has
the move.

### How to perform the instructions

Start with phase zero. Enter a phase if its entry condition holds;
otherwise skip it.

Use the first rule in the phase that supplies a candidate. If it supplies
several candidates, any may be chosen.

**Note:** The design goals are to supply a move with one pass through the
rules in phases that play moves, and to reach mate within 50 White moves.
We assume that the half-move clock is zero in the starting position. These
goals are not yet met by this unfinished draft: some positions have no prescribed move, and some permitted choices
stalemate.

### Phase zero: finish from the corner starting pictures

**Enter if:** Black is in a corner and either the kings are in opposition
or our queen is at knight distance from Black. **Result:** mate, through
the explicit finishing continuation. Remember the original corner.

- **Z1 Corner opposition mate.** If the kings are in opposition, play any
  mate in one.
- **Z2 Shift the queen.** If the cage lock square is unoccupied, move
  the queen one square along its rank or file away from the corner. With
  Ka8, Qc7 goes to d7 and Qb6 goes to b5 - Then after any Black move,
  continue with Z5 if our king is on the queen wall; otherwise proceed to
  phase five.
- **Z3 Leave the blocked line.** Our king occupies Z2's destination. Move
  the queen one square perpendicularly away from the nearer board edge.
  With Ka8, Qc7 or Qb6 goes to c6 - Then after any Black move, continue
  with Z4.
- **Z4 Complete the corner cage.** Move diagonally to the other cage lock square:
  with Ka8, Qc6-b5 if d7 was blocked, or Qc6-d7 if b5 was blocked - Then
  after any Black move, proceed to phase five.
- **Z5 Leave the wall.** Move our king one square along the board edge
  away from the original corner - Then after any Black move, proceed to
  phase five. For Kd8/Qc7 against Ka8: Qd7 Kb8, Ke8 Ka8, then phase five.

### Phase one: connect king and queen

**Enter if:** our pieces are not connected and there is no final cage.
**Result sought:** connected pieces or mate. **Known failures remain.**

- **C1 Corner entry.** If phase zero's starting condition applies, perform
  its finishing route through mate. Otherwise continue with C2 without a move.
- **C2 Build the cage.** Move the queen to create a guarded cage, excluding
  both forbidden cage pictures - Then after any Black move, proceed to phase
  three.
- **C3 Connect.** Move the queen to a guarded square. With Black in a corner,
  exclude destinations at knight distance from Black. With Black on an edge
  and the kings in opposition, also exclude knight-distance destinations.
  If the move creates a cage, exclude both forbidden cage pictures - Then
  after any Black move, proceed to phase two.
- **C4 Prepare the connection.** If no permitted direct connection exists,
  choose a guarded target reachable by a file-then-rank or rank-then-file
  route. Play only its first leg, to an unattacked square. Apply C3's
  destination exclusions to this first leg too - Then after any Black move,
  continue with C1. **These exclusions do not yet prevent every C4 stalemate.**

### Phase two: build the cage

**Enter if:** our pieces are connected, there is no guarded cage and no
final cage. **Result sought:** a cage or mate. **Known move gaps remain.**

- **B1 Corner entry.** If phase zero's starting condition applies, perform
  its finishing route through mate. Otherwise continue with B2 without a move.
- **B2 Build with the queen.** Move the queen to make a guarded cage,
  excluding the forbidden cage pictures - Then after any Black move,
  proceed to phase three.
- **B3 Build with the king.** Move our king to make a guarded cage,
  excluding the forbidden cage pictures - Then after any Black move,
  proceed to phase three.
- **B4 Step off the shared line.** Move the queen one square perpendicular
  to its shared rank or file with our king, remaining guarded. Apply C3's
  destination exclusions - Then after any Black move, proceed to phase three
  if there is a cage; otherwise continue with B1. **The assembly can reach
  B4 without a shared line, leaving no move.**

### Phase three: reduce to one line

**Enter if:** there is a guarded cage with both interior dimensions greater
than one. **Result sought:** a one-line enclosure. The bounded two-line result
does not certify this assembled method as a whole.

- **R1 Shrink.** With two lines remaining, first prefer a safe queen move
  making the final cage, otherwise one making another one-line enclosure.
  The queen may leave protection if unattacked. Otherwise make the smallest
  guarded cage available. In each case do not cross Black's rank or file,
  and retain at least three interior squares - Then if the move makes a
  one-line enclosure, after any Black move proceed to phase four; otherwise
  after any Black move continue with R1.
- **R2 Restore.** After R3, move the queen to re-establish a guarded cage
  with at least three interior squares - Then after any Black move, proceed
  to phase four if one line remains; otherwise continue with R1.
- **R3 Reach a shrink target.** Move our king onto a legal shrink target,
  applying the two-line target restriction - Then after any Black move,
  continue with R2.
- **R5 Approach.** Move our king orthogonally while guarding the queen,
  applying the same two-line target restriction - Then after any Black move,
  continue with R1. R4 is omitted in this draft.

### Phase four: build the final cage

**Enter if:** there is a one-line enclosure but no final cage.
**Result sought:** the final cage. The unguarded king-connection rule below
is a new proposal in this assembly.

Use FR for a rank enclosure and FF for a file enclosure:

- **FR1/FF1 Shrink along the line.** Move the queen straight along its
  confined line towards the target corner, as far as possible without
  passing the cage lock square. Remain guarded, except that an unattacked move
  directly to the cage lock square is allowed - Then after any Black move, proceed
  to phase five if the final cage is present; otherwise restart this group.
- **FR2/FF2 Connect the king.** If the queen is unguarded, keep it fixed.
  Among legal king destinations outside the inclusive rectangle, choose any
  with minimum king distance to the queen - Then after any Black move,
  restart this group.
- **FR3/FF3 Approach the guide.** Among legal king destinations that guard
  the queen and stay outside the inclusive rectangle, choose any with minimum
  king distance to the king guide - Then after any Black move, restart this
  group.

### Phase five: reach the support mating square and move the queen

**Enter if:** the final cage is present. **Result:** mate.

- **M1 Move to the mating square.** If our king is on the support mating
  square, move the queen to the mating square.
- **T1 Reach the support mating square.** Move our king to an available square
  outside the inclusive rectangle with the smallest king distance to the
  support mating square. Keep the queen on the cage lock square - Then after
  any Black move, play M1 if our king reached the support mating square;
  otherwise continue with T1.

For the a8 corner with Qd7, our king must reach b6. The queen then moves to
b7, which is mate against either Ka8 or Kb8. For Qb5, the support mating
square is c7 and the mating square is again b7. The king guide c6 belongs to
construction in phase four; it is not the support mating square.

## Known failures in the assembly

These are failures to resolve, not extra tasks for a player to calculate:

- **Connection stalemate:** Kb1/Qg4 against Ka3 permits C4 Qc4, which
  stalemates. Its local destination exclusions are insufficient.
- **Building gap:** Kd1/Qe2 against Ka1 has no prescribed move after the
  forbidden cages are excluded. The king and queen are diagonal neighbours;
  B4's shared-line instruction does not apply.
- **Connection handover:** Kd1/Qd3 against Ka2 permits C3 Qc2+ Ka1. The
  continuation skips to final construction, whose FR3 Kd2 stalemates. The
  corner finish needs an explicit local entry from this route.

The first assembly also had an implementation error in R1's existing exit:
an ordinary guarded queen shrink making a one-line cage sometimes stayed in
reduction. That error produced an apparent R2 restoration gap. The controller
was corrected to follow the already written exit; it is not an adopted change
to R1's playing instruction. Both source snapshots and audits are retained.

Additional playing-rule corrections require explicit approval before
implementation. A full audit and recorded counterexamples accompany this
development snapshot.
