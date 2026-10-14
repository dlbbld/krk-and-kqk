# KQK F4: freedom to move the king

Development research, 2026-10-10, on
`experiment/mandatory-one-strip-switch`, starting from `97f4ad4`.
Historical comparison of the distance rule at `97f4ad4` with alternatives.
Daniel subsequently adopted any king step outside the cage on 2026-10-10;
see [current adoption verification](kqk-f4-adoption.md). The measurements below
remain the original investigation.

## Finding

In every position actually reaching F4, **any king move outside the cage works**.
Removing the distance condition preserves correctness, the maximum phase-three
length of **23 White moves**, and the overall maximum of **32 White moves**.
The mean longest line across all legal starts increases by **0.369502034 White
moves**, from 14.290004706 to 14.659506740.

The cost is uneven: some individual starting positions gain up to six White
moves in their longest line. That is compatible with an unchanged global maximum:
those positions were below the maximum before the change.

Given Daniel's stated preference for freedom to concentrate on queen play, this
is a strong simplification candidate. Its benefit to actual human play has not
been measured in practice.

## Candidate playing instruction

> **F4 King march.** Move our king to any square outside the cage - Then
> after any Black move, continue with F1.

Ordinary chess legality remains assumed. The condition that our king stays
outside the cage remains essential: it includes staying off the queen's walls.
For example, with White Kb1/Qc7 and Black Kd5, Kc1 is an ordinary legal king move,
but lands on the cage wall; it is excluded. The candidate removes only the
distance test and its reduce-or-maintain branch.

F1–F3 still take priority. F4 is used only when none of them supplies a move.
The formal instructions' missing general statement of first-applicable-rule
priority remains the separate issue already recorded in PROJECT_DNA.md and
TASKS.md. This investigation uses that intended priority, as the current
implementation and independent instruction model do.

## Reachable scope and mechanism

The baseline graph contains **171,108 position-and-memory states**, reachable
from all **144,508 legal White-to-move starts**. There are **37,600 active
phase-three states**, including **1,840 F4 states representing 920 distinct board
positions**. Multiple remembered phases can select the same instruction on the
same board, so these counts must not be confused.

At every F4 board position, the queen is already at knight distance and is off
the board edges. F1, F2 and F3 have no available move. Queen safety is therefore
already provided by knight distance; a legal king step outside the rectangle
preserves the valid cage.

Across all **3,712 distinct king choices** admitted by the broad proposal, and
all their Black replies, the next White instruction is always a queen move:
**F3 Follow or F1 Corner finish**. Counting both memory versions gives **18,944
reply edges**: 18,736 to F3 and 208 to F1. There are no consecutive F4 moves and
no newly reachable states outside the baseline population.

This explains why reducing distance to Black is unnecessary for the next queen
move. It does not by itself prove a bound on the whole method; that comes from
the complete graph calculation, including every later choice and reply.
The guarantee concerns reachable F4 positions, not arbitrary KQK boards or
arbitrary positions assigned phase-three memory.

## Cost compared with the current rule

All figures count White moves. Each longest line maximizes over **both** every
permitted White choice and every legal Black reply; White is not silently
choosing a faster move. Move-clock draw rules are excluded, as in the existing
project measurements.

| Quantity | Current F4 | Any square outside the cage |
| --- | ---: | ---: |
| Starts with a failing continuation | 0 | 0 |
| Maximum phase-three length | 23 | 23 |
| Overall longest mating line | 32 | 32 |
| Mean longest mating line across starts | 14.290004706 | 14.659506740 |
| Mean longest phase-three length across starts | 7.975807568 | 8.033991198 |
| Available F4 king choices per board | 1–2 | 1–5 |

These means describe uniformly weighted starting positions and their **longest**
lines. They are not estimates of the average game played by a person.
The phase-three mean includes zero for starts that skip that phase. It maximizes
the number of phase-three moves separately from the overall game length; these
two maxima need not come from the same line. The phase-three mean increases by
only **0.058183630 White moves**.

| Extra White moves in a starting position's longest line | Number of starts |
| --- | ---: |
| 0 | 106,416 |
| 1 | 30,308 |
| 2 | 3,072 |
| 3 | 2,128 |
| 4 | 2,408 |
| 5 | 128 |
| 6 | 48 |

Thus **73.64%** of starts retain their longest-line length, while **26.36%** gain
one to six moves. No starting position becomes shorter, because every current
F4 choice remains allowed.

For continuations starting at an active phase-three state, **37,120 of 37,600**
retain their phase-three length. The remaining 480 increase: 240 by one move,
144 by two, 64 by three, 16 by four, and 16 by five. No such continuation grows
by more than five moves; the longest across the entire phase remains 23.

One example of the largest full-game cost starts with White **Kc3/Qg1**, Black
**Kd5**. Its longest line increases from **18 to 24 White moves**. After
**1.Qg4 Ke5**, current F4 requires **Kd3**. The freedom proposal also permits
**Kb2**, increasing king distance to Black from two to three. The saved
[current-rule line](evidence/kqk-f4-current-largest-cost.pgn) and
[freedom line](evidence/kqk-f4-any-largest-cost.pgn) show both complete worst continuations.
They maximize each method separately; they are not the same Black line with
one White move changed.

The unchanged global bounds have explicit witnesses:
[32-move mate](evidence/kqk-f4-any-longest.pgn) and
[23-move phase three](evidence/kqk-f4-any-phase-three-longest.pgn).
The latter stops at phase-three completion rather than continuing to mate.

## Other investigated choices

The numerical comparison also checks several more selective alternatives.
All retain every permitted tie and all Black replies.

| F4 alternative | Phase-three maximum | Overall maximum | Mean longest line |
| --- | ---: | ---: | ---: |
| Current reduce-or-maintain distance to Black | 23 | 32 | 14.290005 |
| Any outside step not increasing distance to Black | 23 | 32 | 14.303734 |
| Reduce-or-maintain king distance to the queen | 22 | 32 | 13.978216 |
| Current rule, prefer smaller rank-plus-file distance to Black | 23 | 32 | 14.195699 |
| Step straight towards the queen, staying outside the cage | 22 | 32 | 13.919977 |

The last choice is particularly interesting: **exactly one** straight step
towards the queen is available in each of the 920 F4 board positions. It agrees
with minimizing rank-plus-file distance to the queen, but a human would not need
that additional distance concept. Diagonal-first movement towards the queen
also produces the same moves because its diagonal step is unavailable in all
these F4 positions.

This selective choice shortens 21,280 starting-position longest lines and
lengthens none, with improvements of up to eight White moves. It reduces the
phase-three maximum by one but leaves the overall maximum unchanged. It is an
alternative for a player who values shorter lines more than freedom of choice.
The broad any-outside rule is the better match for Daniel's stated aim in this
investigation: no distance comparison, no directional selection, and attention
left for the queen.

A benchmark with perfect future knowledge chooses the best outside-cage king
move at F4 while still maximizing over every White choice at other instructions
and every Black reply. Even that benchmark has an overall maximum of **32** and
a phase-three maximum of **22**. Thus no change to F4 alone, restricted to such
king steps and leaving the other instructions unchanged, can lower the global
32-move maximum. The straight step towards the queen attains the best possible
phase-three maximum in that comparison. This benchmark is a numerical lower
bound, not a proposed human playing instruction.

## Verification and reproduction

The [checker](../tools/checks/kqk_f4_check.py) exports the current executable's baseline graph,
then uses python-chess and the pure functions from the existing independent
[instruction model](../tools/checks/review07_check.py). It verifies all **470,360 baseline White
choices**, all **1,665,600 reply edges**, and every successor phase.
It independently derives each alternative's F4 choices and complete Black
replies, checks cage preservation, and reconstructs the reachable population.

The longest-line calculation waits until **every** successor is resolved.
Missing moves, captures, stalemates and cycles therefore cannot count as a
guaranteed finite mate. Both whole-game and phase-three values are independently
recomputed. All proposed alternatives have zero failing starts and zero
unresolved reachable phase-three states. The saved witness games are replayed
with python-chess and their measured lengths checked.

Reproduce the historical comparison at research commit `1931ae7`, with
python-chess installed. The current independent instruction model has since
changed to the adopted F4 rule; running this comparison on a later checkout
does not reproduce the original baseline.

```text
cargo build --release --bin kqk_daniel
python ../tools/checks/kqk_f4_check.py
```

The complete graph is regenerated in ignored `target/kqk-f4-research`.
The [results](evidence/kqk-f4-results.json) record the base commit, runtime source identity,
checker and instruction-model hashes, distributions and witnesses.
The retained [verification log](evidence/kqk-f4-verification.log) records the full run.

This is an independent software check of the graph producer, performed within
the same AI investigation. It is not an independent AI review or human practice
evidence. This investigation preceded adoption; the subsequent instruction,
implementation and PROJECT_DNA.md changes are recorded in the adoption report.
