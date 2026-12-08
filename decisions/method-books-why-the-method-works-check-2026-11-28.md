# Check of the closing chapters “Why the method works”, 2026-11-28

Commit `e848c317` of 2026-11-27 added a closing chapter **Why the method
works** to each of the three method books. Claude Code read the three
chapters on 2026-11-27 and 2026-11-28 and compared every chess statement in
them with the program's graphs, runtime source identity `c2ae5cb5aed561e8`.
Daniel approved the corrections listed below on 2026-11-28; they are in the
commit that adds this record. No playing rule changed.

The counts below show that each step of the chapters' arguments holds in
every position the methods reach. They are counts on the graph, not a
mathematical proof. The Lean theorems are described in the
[proof notes](../proof/README.md).

## KQK Knight Follow: the cage total

The cage total is the number of files plus the number of ranks of the
quarter cage, the queen's own file and rank included. Phase three is the
following phase, rules 3.1 to 3.5. Counts are over all positions reached
from the 144,508 legal starts.

| Statement in the chapter | On the graph |
| --- | --- |
| No permitted move raises the total. | No exception. After a move the total lies between 6 and 14. |
| A Follow move (3.4) made from outside knight distance lowers the total by one or two. | By one in 8,248 moves, by two in 12,512. |
| A Follow move made from knight distance keeps the total. It is always one diagonal step. | 19,464 moves. |
| A king waiting move (3.5) keeps the total. | 7,424 moves. |
| An inversion from the edge (3.2, 3.3) lowers the total by three or five. | By three in 2,888 moves, by five in 1,920. |
| The corner finish (3.1) lowers the total by one. | 416 moves. |
| From knight distance Black has three replies: a straight step and a diagonal step nearer the corner, which leave knight distance, and a diagonal step that keeps it. | 43,496, 33,344 and 42,304 replies; no other reply. |
| An edge can take replies away; our king cannot. | In all 10,368 positions with Black to move at knight distance, Black's replies are exactly those of the three squares that are on the board: three in 6,304 positions, one in 4,064. |
| Two Follow moves in a row at the same total go in the same diagonal direction. | 13,304 pairs, no exception. |
| If the cage total stays the same through a Follow move, a king waiting move and a second Follow move, the second Follow reverses the direction of the first. | 4,224 such sequences, no exception. |
| While the total stays the same there is at most one king waiting move. | No stretch has two. The longest stretch has 10 White moves. |
| The king waits because it is in the queen's way. | In 448 positions it stands on the square the queen would follow to, in 1,392 it would be inside the new cage. No other cause. |
| A queen on an edge at knight distance, Black not in the corner, inverts. | All 4,808 positions. |
| In a one-line cage at knight distance, with the queen not yet on the lock, the next Follow move lowers the total by one. | All 8,096 replies. |
| Every queen on a cage lock square has total six. | All 2,472 moves onto a lock square. |
| In the three-by-three cage the Follow move locks, or one king waiting move and then the Follow move. | 848 moves and 128 sequences, no exception. |

The whole of phase three lasts at most 23 White moves and holds at most
three king waiting moves; the limit of one applies to a stretch with one
total.

The chapter's example lines are permitted play: the three replies of the
first board with their Follow moves, the line 1.Qb6 Kd5 2.Qc7 Ke6 3.Kc8 Kd5
4.Qb6 Kc4 5.Qa5 from Kd8, Qa7 against Kc4, where 3.Ke8 is also permitted, the
edge walk Qc2 to Qe2, and the Qf3 cage with our king on e1. The book checker
compares the two new boards with the graph.

## Corrections to the Knight Follow chapter

- The caption of the first board said an edge or our king can take a reply
  away. It now says an edge can take replies away.
- The heading “Our king can turn the chase around once” reads “Our king can
  turn a run around once”. A run is the stretch in which Black keeps the
  total; a whole chase can hold three king waiting moves.
- “In the diagram, Qd3 would add …” reads “In the diagram above”, because
  the board printed after the paragraph shows another position.
- “Black leaves her at knight distance” reads “Black’s reply keeps her at
  knight distance”.
- The fifty-move paragraph no longer names castling rights, which do not
  exist with king and queen.

The chapter does not cover how the queen first reaches knight distance. The
book teaches that in “Building the cage”.

## The two rook chapters

KRK half-board. Of the 175,168 legal starts, 4,908 need more than one move
to build a cage. In 3,080 of them the rook cannot reach a separating line in
one move. In 1,828 it can, but only on a square that Black's king attacks and
our king does not guard, for example White Ka1, Rc1 against Kb3. The chapter
named only the first cause.

- “If our king blocks the rook’s direct route to a separating line” reads
  “If the rook cannot reach a separating line safely in one move”.
- “In the special corner start White can force mate straight away” reads
  “In the rare corner start three rook moves force mate”, the book's own
  name and length.
- “the rook tightens the fence at once” now adds that the rook first slides
  along the fence if the tightening square is attacked.

KRK quarter-board. The chapter's statements about the step off the shared
line agree with the
[count of 2026-11-27](experiments-not-adopted-2026-11-23-to-25.md): after
Black's reply the cage is already there, a guarded build follows, or the
rare corner start applies.

- “Corner opposition” and “corner mating task” read “rare corner start”,
  the name the book uses everywhere else.
- “prepares the connection on a safe rank or file” reads “on an unattacked
  square on our king’s rank or file, or on a neighbouring one”.

## All three books

The credits line stood at the end of “The longest defence”. It now closes
the last chapter and with it the book.

## Reproducing the counts

The [checker](../tools/checks/why_the_method_works_counts.py) reads the
unmodified Knight Follow and half-board graphs. Every statement in the table
that holds without exception is an assertion in it. The
[result file](evidence/why-the-method-works-check-2026-11-28/summary.json)
holds the graph hashes and the totals.

```sh
cargo build --release
target/release/kqk_daniel --knight-follow graph > target/kqk-knight-follow-graph.tsv
target/release/krk_daniel --half graph > target/krk-half-graph.tsv
python3 tools/checks/why_the_method_works_counts.py target/kqk-knight-follow-graph.tsv target/krk-half-graph.tsv
```
