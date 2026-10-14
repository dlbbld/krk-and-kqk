# KQK phase three: extending the corner trigger to its edge neighbours

Development research, 2026-10-09. Runtime source identity:
`c8f7fee9c367a45f`. The playing instructions and implementation are unchanged.

## Proposal and result

The proposed H1 condition was: if Black is in a corner, or one square along
an edge from a corner, build the final cage. The intention is to give the player
a visible completion instruction and an explicit exit from phase three.

**The proposed location condition does not guarantee a final-cage queen move.**
The three examples from the 776 H1/Follow overlap positions demonstrate cases
where it works, but those examples were selected from positions where a finish
was already known to be available.

## Counts

Count distinct piece placements, retaining rotations and reflections separately,
among all reachable positions whose current rule is H1, H2, H3 or H4.

| Black's location | H1: finish available | H2: invert | H3: follow | H4: king march | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Corner | 416 | 0 | 0 | 0 | 416 |
| Edge square next to a corner | 1,632 | 320 | 672 | 16 | 2,640 |
| Total | 2,048 | 320 | 672 | 16 | 3,056 |

Thus 1,008 positions satisfy the proposed location condition but do not permit
an immediate final cage. Every current H1 position satisfies the location
condition; the converse fails. The earlier corner-only guarantee remains true.

## Counterexample at phase-three entry

White **Ka1, Qf1**; Black **Kh2**; White to move.

`8/8/8/8/8/8/7k/K4Q2 w - - 0 1`

The cage is valid and non-final, and the queen is at knight distance. All entry
conditions for phase three hold. Black is one square from h1 along the h-file.

The only queen post that would create a final cage with these kings is **g4**,
confining Black to h1/h2. A queen on f1 cannot reach g4 in one move.
Current H2 instead supplies the unique inversion **Qf3**.

## Counterexample with the queen off the edge

Start with White **Ke5, Qd4**, Black **Kb2**, White to move in phase two.
The permitted L1 move **1. Qd3** reaches knight distance. After the legal reply
**1...Ka2**, White continues phase three with the queen off every edge.

Black is next to a1, but no queen move can build a final cage. H3 supplies
**2. Qc3**. Thus excluding edge queens would not repair the proposed condition.

## Consequence for the instructions

Retain current H1's availability condition. An unconditional finish based only
on Black occupying a corner or its edge neighbour would sometimes supply no move.
The presentation aim remains useful: investigate explicit completion and phase
exit wording separately from this disproved geometric guarantee. Track that
work in the development tasks.

## Verification

For historical reproduction, use commit `0c86e9f`, source
`c8f7fee9c367a45f`. Build and export that checkout's KQK graph, then run
its original `python review/kqk_near_corner_trigger.py <historical-graph.tsv>`.
The relocated driver refuses today's source.
The checker verifies the checkout, executable and graph identity, deduplicates
all active phase-three positions satisfying the proposed location condition,
and independently enumerates legal final-cage queen moves in each. It also checks
both counterexamples, their phase membership and the prescribed continuations.

Evidence: [checker](../tools/checks/kqk_near_corner_trigger.py) and
[counts and assertions](evidence/kqk-phase-three-near-corner-trigger-count.log).
