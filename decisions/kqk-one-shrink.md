# One smallest shrink in phase two

Development investigation, 2026-10-10, at `02c36ac`, runtime identity
`296768064c0f1e99`. Daniel requested one shrink followed by phase three;
repeated shrinking and returning to phase two's entry are excluded.
The adopted playing instructions and Rust implementation are unchanged.

## Findings

One smallest valid shrink can replace K1/K2 preparation, but the current F1
corner instruction cannot be retained unconditionally. The resulting new
positions invalidate its promised one-square finish. The straightforward
replacement has **26,908 starting positions with a permitted failing line**.
This does not mean those positions cannot be mated by other choices.

With F1's existing geometric fact made an explicit condition, the alternative
mates from **all 144,508 legal starts**, for every permitted White choice and
Black reply. Both phase-three and overall maxima remain **23 and 32 White
moves**. Phase two now makes at most one White move and never returns to it.

## Exact alternatives measured

1. **One shrink:** keep the current phase-two entry condition (no final cage,
   queen not at knight distance). Replace its two rules with one rule selecting
   all smallest valid, strictly shrinking queen moves without crossing Black's
   rank or file. After the move, proceed to phase three, or directly to phase
   four/five if the final cage has been completed. No K1 move is given priority.
   All other rules are unchanged.
2. **One shrink with conditional F1:** as above, but F1 requires Black in a
   corner **and the queen two squares from one of that corner's edges and three
   from the other**. If that condition fails, continue down F2/F3/F4. F1's move
   remains the unique one-square straight step towards the nearest edge.
3. **Shrink regardless of knight distance, with conditional F1:** also remove
   phase two's knight-distance entry test. Make one smallest valid shrink if
   possible; if none is possible, skip forward to phase three immediately.
   This is a forward skip, not a restart. Keep the same F1 condition as option 2.

S1 is the research checker's temporary label for the single shrink rule.
No formal labels or wording have been adopted.

| Method | Guaranteed mating starts | Phase-three maximum | Overall maximum | Mean longest line |
| --- | ---: | ---: | ---: | ---: |
| Current implementation | 144,508 | 23 | 32 | 14.659507 |
| One shrink, current F1 | 117,600 | No universal bound | No universal bound | Not comparable |
| One shrink, conditional F1 | 144,508 | 23 | 32 | 14.551084 |
| Shrink regardless of knight distance, conditional F1 | 144,508 | 23 | 32 | 14.517757 |

The mean averages each legal start's longest permitted continuation. It is not
the mean of ordinary games. Failed variants must not be presented with a finite
overall bound or compared using an average that omits their failing starts.

## Why the current F1 fails

White **Ka1/Qc1**, Black **Kg8**:

**1. Qc7 Kh8** is permitted under the one-shrink proposal. Qc7 is the unique
smallest valid shrink, leaving a cage of five interior squares. Black's reply
leaves a non-final cage with the queen five files and one rank from h8.

The current F1 says to step straight towards the nearest board edge. That
would be **2. Qc8+**. Black is then on the queen's rank, so there is no cage;
the promised final cage has not been reached. This is a legal chess move but
does not perform the method's task. The problem occurs with our king far away.

In option 2, F1's condition fails. F2 does not apply and no valid knight-distance
queen move exists against a corner king. F4 supplies a king move, for example
**2. Kb1 Kg8 3. Qe7**, completing the final cage. The whole continuation moves
forward through the phases. The current implementation instead uses a second
K2 move, **2. Qe7**, directly after Kh8; that is one reason the proposed structure
can cost an extra move in some positions.

## Knight distance and king obstruction

For option 2, the 62,800 permitted S1 choices leave the following positions
immediately after White's shrink:

| State after White's shrink | White choices |
| --- | ---: |
| Final cage already established | 8,640 |
| Queen already at knight distance | 38,904 |
| A valid knight-distance queen move is available | 12,896 |
| Black is in a corner; no valid knight-distance placement exists | 2,360 |

Across all 127,968 legal reply edges after S1:

| State after Black's reply | Reply edges |
| --- | ---: |
| Final cage present | 8,840 |
| Queen already at knight distance | 44,952 |
| A valid knight-distance queen move is available | 67,056 |
| Black in a corner | 7,120 |

**There are no other cases.** In particular, outside a corner, an off-knight-distance
queen can always reach knight distance after this minimum shrink and any reply.
The king does not obstruct that initial restoration in any of those cases.

It can obstruct the next Follow move when the queen is already at knight
distance. This includes a king lying on the wall of the cage that the new queen
placement would create, not only a king physically blocking the queen's path.
For example, White **Kd1/Qc6**, Black **Ka1** permits **1. Qc3+ Kb1**. The queen
is now at knight distance, but neither a valid Follow nor a valid further shrink
is available. F4 permits **2. Kd2, Ke1 or Ke2**.

Over the full option-2 graph, F4 occurs in 1,840 king-obstruction states and
1,096 additional corner-geometry states. Every permitted king step and reply
is followed by a queen move: F1 in 208 reply edges, F3 in 29,376. There are
no consecutive F4 moves. F2 remains possible and unique throughout the graph.

Knight distance against a corner king cannot give a valid cage: its one-by-two
interior has size two. This geometric exception is essential; inability to
reach knight distance is not always caused by our king.

## Individual costs and human effort

Option 2 shortens the longest line for **19,792 starts**, leaves **108,300**
unchanged, and lengthens **16,416**. The largest increase is **nine White moves**:
White Ka1/Qg3, Black Kd7 goes from 14 to 23. The retained
[largest-cost game](evidence/kqk-one-shrink-guarded-corner-largest-cost.pgn) and
[overall longest game](evidence/kqk-one-shrink-guarded-corner-longest.pgn) replay to mate.

Option 3 shortens **25,112 starts**, leaves **101,140** unchanged, and lengthens
**18,256**. Its largest increase is **thirteen moves**, from 3 to 16 with White
Kc1/Qb1 and Black Ka3. See its
[largest-cost game](evidence/kqk-one-shrink-any-distance-guarded-corner-largest-cost.pgn)
and [longest game](evidence/kqk-one-shrink-any-distance-guarded-corner-longest.pgn).

The proposal removes one rule and makes the phase flow strictly forward.
However, selecting the smallest cage becomes the usual preparation, whereas
the current method first offers the simpler knight-distance move. The minimum
search is performed in 57,984 graph states under option 2, compared with 10,688
K2 states in the current graph. These are state counts, not frequencies in
human games. Its mental cost needs practice rather than a claim based on the
reduced rule count alone. Option 3 also removes the initial knight-distance
test, but its large individual regressions deserve particular attention.

Recommendation: retain option 2 as a concrete candidate for human comparison.
The one-shrink idea needs a corresponding F1 adjustment, and its performance
benefit is modest. The unconditional current F1 cannot accompany the change.

## Reproduction and scope

Run `python ../tools/checks/kqk_one_shrink_check.py` with python-chess installed and
the current native release executable available. The
[results](evidence/kqk-one-shrink-results.json) retain identities, complete counts,
histograms and witnesses; the [checker](../tools/checks/kqk_one_shrink_check.py) retains the
alternative definitions.

The checker first independently compares every current White choice, full
Black reply set and remembered successor phase against the Rust graph, then
recomputes its universal longest values. It builds each alternative's entire
reachable graph afresh from all legal starts using the independent review07
chess predicates and python-chess legality. It does not restrict the experiment
to positions reachable under the current method. A node resolves only when all
successors resolve; capture, stalemate, missing moves and cycles fail the
guarantee. Every selected alternative move is checked for legality, and every
legal Black reply is included.

Option 2 has **176,508 states, 482,216 White choices and 1,690,232 reply edges**.
Option 3 has **175,548 states, 478,840 White choices and 1,681,184 reply edges**.
All their states resolve to finite mate bounds. The naive alternative fails
at 1,096 distinct newly reachable corner positions. No Rust implementation
change or Rust test run is part of this development investigation, and this
does not satisfy the publication or human-practice gates.
