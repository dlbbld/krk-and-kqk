# Reading: KQK quarter-board

This is a first reading of the two supplied files. I know ordinary chess, including that a queen can keep a lone king inside a rectangle. I am not carrying a remembered implementation of these rules. The checks below are what the words require of a player. Sample games of the program are evidence about the program only. They do not show that a person can keep this state and do these checks in a game.

## Priority

Start at phase zero unless a remembered continuation says otherwise. Skip a phase whose entry fails. Enter the first phase whose entry holds, then play the first rule in it that has a legal candidate. If that rule has several candidates, every one of them is allowed. The program returns all of them and labels the rule. A demo that must move picks the lexicographically first UCI move. That pick is not a rule.

Phase entries, in order:

- Zero: Black is in a corner, and either the kings are in opposition or the queen is at knight distance.
- One: there is no cage.
- Two: there is a cage, and a safe queen move makes a smaller cage without crossing Black's rank or file, other than a six-square cage.
- Three: there is no one-line cage. Read literally, this is also true when there is no cage at all. On a fresh start, phase one takes that position first.
- Four: a one-line cage is present and it is not the final cage.
- Five: the final cage is present.

"Safe" for a queen destination follows the rule's own words. B1, A1, R1, R2, L1 and L2 allow a square guarded by our king or a square Black does not attack. B2 and B3 allow only an unattacked square.

A queen move crosses, or goes past, Black's rank or file when that line lies strictly between the two ends. R2 also forbids landing on the line. For A1, L1 and L2, landing on the line does not leave the required cage, so the extra word in R2 is the one that changes the test.

Cage size is the rectangle. Smaller means that size, not the interior size. A cage of six squares is forbidden. The example Ka8, Qc7, with our king outside, is that rectangle: six squares.

## Remembered state

Two facts carry from one White move to the next.

The original corner is stored when phase zero is entered. Z2, Z3 and Z4 use it, including after Black leaves the corner. The Ka8 sentences generalize by the same inward steps on every corner. The eight rows of the table are exactly those steps: the lock is three squares in on one axis and one on the other, the support square is the inward knight-distance square off the queen's rank and file, and the mating square is one diagonal step in from the corner.

The continuation is the rule's "then" clause. It is applied on the next White turn, to the position Black left:

- "Proceed to phase N" starts the phase scan at N and skips a later phase whose entry fails.
- "Continue with" a named rule starts at that rule, without the phase entry test, and then tries the later rules of the same phase. "Continue with M1" therefore still reaches M2 when the king is already on the support square. The same pattern lets R1 fall through to R2, R3 and R4, and L1 fall through to L2 and L3.
- B2 waits to see whether Black's reply left a cage, then either proceeds to phase two or continues at B1.
- R1 waits to see whether Black's reply left a final cage, then proceeds to phase five or phase four.
- Z1 and M2 name no continuation. The game should be over. A later fresh start would begin again at phase zero.

If an entered phase has no candidate, the scan stops. The text says to skip a phase when its entry fails. It does not say to skip a phase that was entered and then produced nothing, and it does not say to restart at phase zero. That case did not appear in the corner pictures or the sample games; the instruction is still missing.

Z1 is the delegated mate in one: every legal White move that leaves Black checkmated, found by playing the move and testing the result. It is not a longer search. M2 is the single queen move to the mating square of the final cage. The rule says that move is mate. It is mate in every table position, with Black on the corner or on the neighbouring edge square.

## Checks a player has to make

Identify the cage, if there is one: the rectangle from the queen to a board corner, Black inside it and off the queen's rank and file, our king outside the whole rectangle. At most one corner qualifies.

Interior ranks and files omit the queen's rank and file. One-line means one interior rank or one interior file. The final cage also needs interior size greater than two, the queen unattacked or guarded, and the confinement described below. In a legal position the queen is already unattacked, because an adjacent Black king would be in check on White's turn.

Queen shrink targets are the one-step squares from the queen toward that corner: on the queen's rank when more than one interior file remains, and on the queen's file when more than one interior rank remains.

Distance to a shrink target counts king steps through squares outside the cage, with the target allowed only as the last step. Distance one means the king guards the target from outside. R3, when that distance is greater than one, is any king move outside the cage that reduces the distance to a nearest target. It does not ask for the largest reduction. R4, at distance one, is a king step to another outside square that still guards that same target.

For a one-line cage the lock square is the table square on the line the cage already has. Two ranks deep: the rank-type lock, three files in from the corner. Two files wide: the file-type lock, three ranks in. L1 moves the queen there when the square is safe and the path does not go past Black. L2, only along a rank or file, reduces the queen's Chebyshev distance to that lock as far as the other constraints allow, keeps a one-line cage, and still excludes six squares. L3 and M1 move the king to an outside square of least Chebyshev distance to the support square. They do not require the distance to fall. If every legal step is farther, the least-far step is still the candidate.

The 2×2 cage has both one interior rank and one interior file, so both locks fit the words. Its only interior square is next to the queen, so Black is in check. It is not a legal White-to-move position. The program still returns both locks if that position is presented.

## Arrival, already there, ties, Black's reply

Arrival on the support square is allowed in phase five: distance zero is the smallest distance, so M1 steps onto it when that square is outside the cage and free. The next turn continues at M1, the "if not already there" test fails, and M2 mates.

Already there is written differently in the two phases. In phase four, L3 steps off the support square to another outside square at king distance one. In phase five, M1 does not apply and M2 mates. A shrink target is inside the cage, so R3 and R4 never step onto it; distance one is the guard from outside. The queen already standing on the lock square is not an L1 move.

Ties are part of the rule. M1 from Kh1, Qd7, Ka8 returns both h1g1 and h1g2, each at king distance 5 from b6. R3 returns every outside king step that reduces the distance. A1 returns every safe shrink to the same smallest size.

A goal that depends on Black's reply is retested, where the words say so. After B2, the next turn looks for a cage. After R1, the next turn looks for a final cage. Z2 does not retest: after Black's reply it proceeds to phase five even if the final cage is gone. Phase five's entry then fails, and there is no phase after it.

One fresh-start consequence is easy to miss and follows the order as written. With the king already on the support square and Black on the corner, the queen move to the mating square also builds the 2×2 cage, and that is the smallest cage, so the first rule is A1. The move is mate. With Black on the neighbouring edge square, the same queen move leaves Black on the queen's line, so it builds no cage; phase two does not apply, and the first rule is M2. A remembered "proceed to phase five" uses M2 in both pictures, because the scan no longer opens phase two.

## Wording that affected the implementation

Three phrases needed a choice before a move could be selected. Other readings below were checked and then dropped; they are not open choices I still carry.

1. Phase scan after "proceed".

   The text says: "Check a phase's entry condition when starting the method or when told to proceed to that phase." It also says: "Enter a phase if its entry condition holds; otherwise skip it."

   Chosen reading: "proceed to phase N" starts that same scan at phase N. A failed entry skips forward. A phase that is entered and then has no candidate stops the scan.

   The other reading checks only the named phase and stops if that entry fails. After A1, the continuation is phase three. A1 can already have produced a one-line cage, so phase three's entry fails. Under the other reading the queen would stop there, with phase four or five still fitting the position. The sample lines that go A1, then L1 or M1, depend on the skip.

2. Distance to a queen shrink target.

   The text says: "Count the steps in a shortest king route whose intermediate squares are outside the cage. Allow the target itself only as the route's endpoint. Distance one means guarding the target from outside the cage."

   Chosen reading: a geometric king path. Intermediate squares are outside the cage. The target is only the last square. Squares attacked by Black still count. The king's actual move is still a legal king move.

   The other reading admits only squares the king could legally stand on. Black covering the outside of the cage would lengthen the distance, so R3 and R4 would approach, or fail to approach, on a different set of squares. A square at geometric distance one would sometimes not count as guarding.

3. What "confine" counts.

   The text says: "The queen and board edges confine Black to two neighbouring edge squares, one a corner."

   Chosen reading: the interior squares the queen does not attack are exactly those two squares, they share a side, and one is the cage's board corner. Our king is outside and does not take squares away. Interior size is greater than two. An exhaustive placement of the queen and a corner king, with our king outside and Black not in check, produced only the eight table rows, each of them one-line.

   The other reading counts flights left after our king's attacks as well. A larger cage in which the king covers one extra square would then be final, and phase five would start, while the queen's own rectangle still left three or more squares. On the eight table patterns the king cannot attack those two edge squares from outside the cage, so the two readings agree there. They differ on larger cages.

## Closed after checking

The 2×2 double lock does not arise on White's turn in a legal position, as above.

Every legal position with Black in a corner and the kings in opposition, and with the queen not already at knight distance, supplied a Z1 mate. That was 360 pictures. Knight distance from a corner is one of the two pictured squares, and Z2 or Z3 covers it according to whether the lock square and its edge neighbour are empty. The worry that phase zero could swallow a position and offer no move did not occur in a legal position.

"Crossing", "going past", and "reaching or crossing" were kept as different tests. Only R2's reaching ban changes a result that the cage test would not already reject.
