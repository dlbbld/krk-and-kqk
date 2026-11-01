# KRK quarter-board: explicit corner-mate draft — 2026-10-30

Status: experimental draft requested by Daniel; not adopted instructions.
Retained base: `bd0eaea`. Production runtime identity: `3fa5bf58e15d524e`.
No production source or instruction document is changed.

Daniel proposed replacing the general mate-within-three task with explicit
rook moves for corner opposition, with the rook allowed anywhere. He requested
separate phase-zero A/B descriptions for kings sharing a file or a rank.
The following is the draft, with no additional move choice or tactical search.
The last move is interpreted as a rook move: the rook gives the mating check.

## Draft instruction text

### Phase zero: stalemate trap

**Enter if:** Black's king is in a corner and our king is in opposition
along either bordering edge, with one square between the kings.

**Exit state:** checkmate.

Keep our king where it is throughout this phase. Follow A if the kings
share a file; follow B if they share a rank. The rook may be anywhere.

#### Phase zero A: kings sharing a file

- **0.A1 Three-move corner mate.** If the rook is on the kings' file or
  an adjacent file, play the following sequence. Wait for Black's reply
  after each of the first two moves.

  1. Move the rook along its rank to the file **two files inward from the
     kings' file**.
  2. Move the rook one square along its file **farther from Black's king's
     rank**. If that would leave the board, move it one square the other
     way instead.
  3. Move the rook along its file onto **Black's king's rank**. This is mate.

- **0.A2 Mate.** Move the rook along its file onto **Black's king's rank**.
  This is mate.

#### Phase zero B: kings sharing a rank

- **0.B1 Three-move corner mate.** If the rook is on the kings' rank or
  an adjacent rank, play the following sequence. Wait for Black's reply
  after each of the first two moves.

  1. Move the rook along its file to the rank **two ranks inward from the
     kings' rank**.
  2. Move the rook one square along its rank **farther from Black's king's
     file**. If that would leave the board, move it one square the other
     way instead.
  3. Move the rook along its rank onto **Black's king's file**. This is mate.

- **0.B2 Mate.** Move the rook along its rank onto **Black's king's file**.
  This is mate.

**Note:** In each three-move sequence, Black has exactly one legal reply
after the first move and exactly one after the second. No mating search
is required. Read 0.A1 before 0.A2, or 0.B1 before 0.B2, in the usual order;
the second rule covers the remaining rook locations.

## Examples and historical comparison

With White Ka3/Rb2 and Black Ka1, A gives
**1.Rc2 Kb1 2.Rc3 Ka1 3.Rc1#**.

With White Ka3/Rb8 and Black Ka1, A gives
**1.Rc8 Kb1 2.Rc7 Ka1 3.Rc1#**.

With White Ka3/Rd5 and Black Ka1, A gives **1.Rd1#**.

The old half-board phase-zero A/B at `c43aed2^` already gave the corresponding
three-rook-move pattern for a rook on the adjacent rank/file. The new draft
also covers a rook on the kings' own line and supplies the direct mate from
all other rook lines. The new A/B order follows Daniel's current request:
A is a shared file, B a shared rank.

## Focused validation

The standalone experimental checker
`tools/checks/krk_quarter_explicit_corner_mate_check.py`, retained in the same
commit as this draft, constructs every legal White-to-move position satisfying
the draft entry condition and follows exactly the specified sequence. It uses
python-chess for legality, unique Black replies and checkmate, without calling
the production controller or searching for mates.

- 432 legal starting positions in the entry family: 216 A and 216 B.
- 336 direct mates: 168 A and 168 B.
- 96 explicit three-move mates: 48 A and 48 B.
- All 192 intermediate Black replies are forced.
- Our king never moves. No illegal move, capture or stalemate was found.

These are checks of this complete local entry family, not a verification of
a modified full KRK quarter-board procedure. No new overall move bound or
mean is claimed. Production remains unchanged at the retained base.

Reproduce with Python and python-chess:

```text
python tools/checks/krk_quarter_explicit_corner_mate_check.py
```

## Integration remains a proposed correction

**Method correction proposed!!!!!!** A startup-only phase zero, even with
the rook anywhere, still does not replace the checks for traps that arise
later. The previous witnesses start with Black away from the corner:

- White Ka3/Rc5, Black Kb1: **1.Rb5+ Ka1** reaches the trap in phase one.
- White Kc1/Rd1, Black Ka2: **1.Rd2+ Ka1** reaches it in phase two.

Proposal for Daniel's agreement: keep 1.1 and 2.1 as short calls to the
explicit A/B mating sequence, replacing their generic mate-search task.
These calls execute the sequence to mate; they do not re-enter an earlier
phase, recheck initial phase entry or resume ordinary play afterwards.
Phase zero can use the same sequence at startup. This differs from Daniel's
request to remove both rules, so it is not adopted without his agreement.

No alternative guard or additional move restriction is hidden in the draft's
local checker. The controller, main instructions and manuscript await a
decision on this routing and any subsequently required implementation checks.
