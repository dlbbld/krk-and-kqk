# Adjacent-wall C1, with knight preparation removed

Development research, 2026-10-10, on `02c36ac`, runtime source
`296768064c0f1e99`. Daniel proposes replacing cage-area minimization with
visible adjacency: a valid cage whose queen rank or file is next to Black's
rank or file. C1 establishes it; the former phase two is removed. The adopted
instructions and implementation remain unchanged.

## Result

**The proposal works with an explicit condition on F1. All 144,508 legal starts
mate under every permitted White choice and every legal Black reply.**

The overall maximum remains **32 White moves**, and the former phase-three
maximum remains **23**. The mean of the starts' longest permitted lines rises
from **14.659507 to 15.284164**, a cost of **0.624657 White moves**. Individual
costs can be much larger: up to **21 extra White moves**, from 9 to 30.

It removes one main phase and two rules, leaving four main phases and twelve
rules, plus the existing phase-zero quick check. Selecting the smallest cage
disappears. The valid-cage condition is retained; the tiny invalid cages of
size one or two still need to be excluded, but no cage-area comparison is used.

Removing preparation without adjusting F1 fails the guarantee for **21,520
starts**. Its current corner finish relies on a placement the new C1 does not
always establish.

## Exact experimental instructions

Phase and rule labels below retain their old names for comparison. Renumbering
has not been adopted.

- Phase one is entered when there is no **valid cage with an adjacent queen
  wall**. A valid cage already on the board does not suffice if neither wall
  is adjacent to Black. This entry change is essential, and is implied by
  Daniel's supplied example, which already has a valid non-adjacent cage.
- C1 allows every queen move creating a valid cage for which either the queen's
  file is adjacent to Black's file or the queen's rank is adjacent to Black's
  rank. There is no cage-size preference and no rank/file-crossing restriction
  on this cage-building move. Retain every qualifying choice.
- After C1, advance directly to the former phase three after Black's reply,
  or phase four/five if the final cage was completed. Adjacency is established
  by White's move; it is not rechecked after Black moves away from that wall.
- C2 and C3 are unchanged and continue directly with C1. They do not restart
  the phase entry check. There are 448 reachable retries where Black's reply
  has already made a cage adjacent; C1 is still tried as written.
- K1 and K2 and their phase are removed.
- F1 applies if Black is in a corner **and the queen is two squares from one
  of that corner's edges and three squares from the other**. It keeps its
  unique one-square straight move towards the nearest edge. Otherwise use
  F2, F3 and F4 in their existing order.
- F2–F4 and the target-band and mate phases are unchanged. Every permitted
  Follow choice and every king step outside the cage remain available.

At startup, an already adjacent valid cage skips phase one; an existing final
cage skips directly to the target-band or mating task. There is no restart or
return to an earlier phase after C1 has been played.

## Measurements

| Measurement | Current implementation | Adjacent-wall C1 with conditional F1 |
| --- | ---: | ---: |
| Guaranteed mating starts | 144,508 / 144,508 | 144,508 / 144,508 |
| Cage-building phase, maximum White moves | 3 | 3 |
| Former phase three, maximum White moves | 23 | 23 |
| Overall maximum White moves | 32 | 32 |
| Mean longest permitted mating line across starts | 14.659507 | 15.284164 |
| Mean maximum former-phase-three moves across starts | 8.033991 | 9.184682 |

Each mean averages maxima over the starting positions. These are not averages
over human games. The phase-three maximum is maximized independently of total
mating length; the separate phase averages must not be added as a decomposition
of the overall maximum.

The complete alternative graph contains **164,740 position-and-memory states,
437,320 White choices and 1,222,560 reply edges**. Every state resolves to a
finite mate bound. No state permits capture or stalemate or lacks an instructed
move. F2 remains possible and unique whenever selected.

After every permitted F4 and Black reply, a queen move is available: F1 on
104 reply edges and F3 on 45,544. No F4 is followed by another F4.

## Daniel's example

White Kh2/Qf1, Black Kc7:

`8/2k5/8/8/8/8/7K/5Q2 w - - 6 3`

All three proposed moves qualify. The full set includes three more choices:

| C1 move | Interior cage size, for comparison only | Longest permitted line, including this White move |
| --- | ---: | ---: |
| Qd1 | 21 | 13 |
| Qd3 | 15 | 13 |
| Qf6 | 10 | 14 |
| Qa6 | 14 | 20 |
| Qb5 | 18 | 26 |
| Qf8 | 35 | 30 |

The proposal does not ask the player to compute the middle column. Qd1 and Qd3
put the queen's file next to Black's; Qf6 and Qf8 put its rank next to Black's.
Qa6 and Qb5 also meet the condition, while changing the cage's orientation.
Those changes are permitted by C1, as they are in its current unrestricted
cage-building rule.

The larger Qd1 and Qd3 cages give shorter longest continuations than Qf6.
Cage area does not directly measure remaining game length. The freedom also
allows Qf8, whose longest continuation is 30 moves from this same position.

## Costs for individual starts

- **37,392 starts (25.875%)** have a shorter longest line.
- **74,496 (51.551%)** have the same longest line.
- **32,620 (22.573%)** have a longer longest line.

The maximum improvement is 16 moves; the maximum increase is 21. The complete
delta histogram is in the [results](evidence/kqk-adjacent-cage-results.json).

The largest increase occurs with White **Ka1/Qc2**, Black **Kg7**:

`8/6k1/8/8/8/8/2Q5/K7 w - - 0 1`

The current implementation's longest line is **9 moves**. The new freedom
permits **1. Qc8**, followed by a **30-move** longest line. The
[retained game](evidence/kqk-adjacent-c1-guarded-corner-largest-cost.pgn) includes every
rule label and replays legally to mate.

The [overall longest game](evidence/kqk-adjacent-c1-guarded-corner-longest.pgn) still
takes 32 moves. The [former-phase-three witness](evidence/kqk-adjacent-c1-guarded-corner-phase-three-longest.pgn)
takes 23 White moves to establish the final cage.

### Six permitted band moves versus five with better choices

Daniel identified a shorter band approach in the largest-increase witness.
After 23...Kh1, White has Ka3/Qe2 and the target band is f3, g3, h3.
The initial band distance is five. The retained continuation is:

`24. Kb3 Kg1 25. Kc2 Kh1 26. Kd1 Kg1 27. Kd2 Kh1 28. Ke3 Kg1 29. Kf3 Kh1 30. Qg2#`

Its successive band distances are 5, 4, 3, 2, 2, 1, 0. Kd1 satisfies
T2, but the cage wall prevents an immediate closer move from d1, so Kd2
uses T3. The five-step alternative is:

`24. Kb3 Kg1 25. Kc3 Kh1 26. Kd3 Kg1 27. Ke3 Kh1 28. Kf3 Kg1 29. Qg2#`

Every move in both continuations satisfies the independently derived
current instructions, and both replay legally to mate. Kc2 itself need
not cause a detour: White can follow it with Kd3 instead of Kd1.

Recomputing the current graph's phase-four bounds at source
`296768064c0f1e99` gives six as the maximum over all 848 active band
positions. Their longest permitted king-move counts are: one in 80
positions, two in 128, three in 160, four in 192, five in 224, and six
in 64. This count excludes the subsequent mating move. A five-step
shortest approach does not imply that every permitted approach takes
five steps. The 30-move witness and the individual maximum increase of
21 therefore remain valid for the unrestricted current T1–T3 rules.
Restricting T2 to avoid this detour would be a separate method change.

## The remaining corner condition

An adjacent-wall cage does not always put the queen two and three squares from
Black's corner after its reply. For example, White Ka1/Qg1, Black Kh8 already
has a valid adjacent-wall cage, but the queen is on a board edge. The present
F1 instruction cannot take a step towards a nearer edge, and the cage is not
final. The conditional F1 skips that step; F4 lets Black leave the corner and
F3 can then establish the final cage.

There are **3,056 reachable corner positions** violating the current F1
guarantee: 1,936 lack its promised unique valid step and 1,120 have a step that
does not establish the final cage. With the condition explicit, all such
positions are handled by the remaining rules. This is the necessary adjustment
to accompany the phase deletion; it is not silently supplied by the checker.

## Human-facing assessment

Daniel reports that comparing cage areas is cumbersome and unsuitable for
his blitz play. The proposal replaces that calculation with spotting a
neighbouring rank or file, removes the repeated preparation phase, and keeps
forward phase progress. These are concrete structural changes addressing his
reported difficulty. Whether readers learn and play the entire revised method
more easily still needs practice.

This is a stronger simplicity candidate than requiring a minimum cage on every
preparation move. The cost is a modest increase in the mean worst continuation,
some large individual regressions, and an explicit F1 placement condition.
The unchanged overall maximum is an exhaustive result, not an assumption that
all individual positions get equally easy or equally quick.

## Reproduction

Run `python ../tools/checks/kqk_adjacent_cage_check.py` with python-chess installed and
the current native release executable available. The
[checker](../tools/checks/kqk_adjacent_cage_check.py) first independently compares every current
White choice, complete Black reply set and remembered successor phase, then
recomputes the reported universal mating values. It then builds both new graphs
afresh from all legal starting boards; it does not limit them to states reachable
under the current method.

Chess legality, capture, stalemate, remembered continuations and every Black
reply are included. The universal solver resolves a state only when all
successors resolve; cycles and failures remain unresolved. The conditional
F1, F2 uniqueness, unrestricted F4 continuation and finite bounds are checked
throughout the complete successful graph. Exported witness games are replayed
to mate, or to the verified final cage for the phase-only witness.

The JSON records the source, checker and reused helper identities. No Rust
source or adopted instruction has been changed. This is development evidence;
independent review and human practice remain separate from this computation.
