# Preparation: K1 knight distance, K2 adjacency, K3 final cage

Development investigation, 2026-10-12, on `further-grinding` at `ce03656`.
Baseline runtime source: `296768064c0f1e99`. Daniel confirmed that C1 keeps
its current freedom to build any valid cage. This report records the original
pre-adoption experiment. Daniel subsequently adopted the method on 2026-10-12;
see the [implementation verification](kqk-knight-adjacent-finish-adoption.md).

## Exact proposal tested

Retain the current initial and queued phase-entry conditions. In phase two,
try these rules in order:

1. **K1 Bring the queen to knight distance.** Keep the current move test:
   reach knight distance without crossing Black's rank or file, keeping a
   valid cage. After Black's reply, proceed to phase three.
2. **K2 Move a wall next to Black.** If neither queen wall is adjacent to
   Black's rank or file, move the queen without crossing either line to a
   valid cage with that adjacency. There is no minimum-area selection or
   separate strict-area-decrease test. After Black's reply, continue directly
   with K1, without rechecking phase two's entry condition.
3. **K3 Create the final cage.** Move the queen to create the final cage;
   after Black's reply, proceed to phase four.

As in the current method, completion of a final cage by any move is recorded
immediately after White's move and advances directly to the band/mating task
after Black replies. This applies to K1 and K2 as well as K3. All permitted
White choices and all Black replies are retained, including tied choices.
The current F1–F4, T1–T3 and M1 are retained without an added F1 condition.

This is a different order from the 11 October proposal, which tried final
cage first and knight distance last. Its repetition does not carry over to
the present order.

## Result

**All 144,508 legal starting positions guarantee mate under every permitted
White choice and every legal Black reply.** All **193,772 states**, **520,928
White choices** and **1,765,008 reply edges** resolve to finite bounds. There
are no missing moves, queen captures, stalemating choices, cycles or failed
phase-three assertions.

| Measurement | Current method | Proposed preparation |
| --- | ---: | ---: |
| Guaranteed mating starts | 144,508 | 144,508 |
| Phase-two maximum White moves | 2 | 3 |
| Phase-three maximum White moves | 23 | 23 |
| Overall maximum White moves | 32 | 32 |
| Mean longest permitted line per start | 14.659507 | 14.722673 |

The mean cost is **0.063166 White moves**. These means average the longest
allowed line from each starting position; they do not predict average human
game length. The separate phase maxima are not added to obtain the overall
maximum.

Of the starting positions, **139,020 (96.202%)** keep their longest-line
value; **296 (0.205%)** improve and **5,192 (3.593%)** get longer. The maximum
individual increase is **14 moves**, from 10 to 24, with White Ka1/Qh2 and
Black Ke8. See the [largest-increase game](evidence/kqk-knight-adjacent-finish-largest-cost.pgn)
and [32-move witness](evidence/kqk-knight-adjacent-finish-longest.pgn).

## K1 priority removes the disputed K2 branch

Daniel's observation is exact: **no selected K2 move reaches knight distance
before Black's reply**. The complete check finds zero such choices among
all **33,200 K2 choices**. Any candidate satisfying that property, validity
and the crossing restriction would already have been allowed by K1, so the
earlier rule would have supplied a move.

Black's reply can nevertheless leave the queen at knight distance. The
check then tries K1 directly, as instructed; it does not silently advance
to phase three by rechecking entry. The complete graph still resolves.

K2 itself creates a final cage in **3,368** choices; the other **29,832**
choices establish adjacency only. The existing final-cage completion
convention handles those earlier exits. K2 makes the area smaller in
**33,072** choices and preserves it in **128**; none enlarges it in this
reachable graph. The tested rule therefore uses adjacency rather than
strict area decrease. Calling it a strict shrink would exclude permitted
choices and require a different measurement.

## K3's guarantee is exact

K3 is selected in **2,848 reachable states**. In every one:

- Black is in a corner;
- a queen move creating the final cage exists;
- that move is unique.

The proposed ordering makes the corner restriction implicit. No explicit
test of Black's corner is needed in K3 for this checked scope. Its bare
instruction can be "Create the final cage with the queen."

## K2 can still repeat, but the phase terminates

There are **4,904 reply edges** on which K2 is followed by K2. Black can
move away from the wall just established, removing its adjacency. This is
why preparation takes at most three rather than two White moves.

For example, White **Ka1/Qb1**, Black **Kg8**, already entering phase two:

`6k1/8/8/8/8/8/8/KQ6 w - - 0 1`

```text
1. Qf5 Kh8 2. Qd7 Kg8 3. Qe7 Kh8
```

The first two White moves are K2, establishing file adjacency and then rank
adjacency. K1 has no move before either. The third is K1, reaching knight
distance and simultaneously creating the final cage g8/h8. Thus the
repetition of K2 is allowed progress here, not a cycle. After Black's final
reply, the target band is f6/g6/h6.

After K2 and Black's reply, the selected-rule edge counts are K1: 53,896;
K2: 4,904; K3: 2,536; T1: 64; T2: 3,256; T3: 48. These are graph-edge
counts, not probabilities of human play.

## Human-facing work

The proposal removes minimum-area comparison, while retaining a separate
preparation phase and the existing simple F1. It adds one rule, and K2 can
still require a second application. These are concrete structural facts;
ease of memorisation and play remain to be tested with readers.

Daniel's requested task is recorded in [TASKS.md](../TASKS.md): make the
extra size-one/size-two validity check practical and corner-specific,
using visible pictures rather than general counting. This task concerns
the tiny-cage exclusion; the king-outside and queen-safety conditions
belong to the cage definition throughout play.

## Evidence and reproduction

[Results](evidence/kqk-knight-adjacent-finish-results.json),
[checker](../tools/checks/kqk_knight_adjacent_finish_check.py).

In a checkout with baseline source `296768064c0f1e99`, run
`python ../tools/checks/kqk_knight_adjacent_finish_check.py` after the baseline
graph has been produced at `target/kqk-adjacent-cage/baseline.tsv` by the
adjacent-cage checker. Source identity and all 144,508 distinct starting
boards are checked. The alternative graph is built afresh, including
remembered direct K1 restarts. Choices are derived from chess legality and
the independent cage predicates; every Black reply is included. The
all-successor solver recomputes finite bounds. Both exported witness games
are replayed legally to mate by the checker.

This is Python research on the unchanged source, not a new Rust test run
or an independent human-usability review. It does not resume the previously
stopped two-move corner-task checker.
