# KQK: adopt H1 Corner finish

Development decision and verification, 2026-10-09. Runtime source identity:
`3862b13d949db253`. Publication readiness remains pending.

## Playing rule

H1 is now **Corner finish**:

> If Black is in a corner, move the queen to establish the final cage.

It applies within phase three. The final-cage queen move exists and is unique
in every reachable phase-three corner position. H1 has no line-crossing check.

Outside the corner, H3 Follow supplies the moves to queen knight distance,
including moves that establish the final cage. Where Follow allows both a
finishing and a continuing move, retain both choices. A finishing Follow move
completes phase three and records the next phase immediately.

The instructions, phase-three explanations and examples, implementation,
independent instruction checker and project DNA now agree on this decision.
The rejected extension to the edge squares adjacent to corners remains rejected;
see the [counterexamples](kqk-phase-three-near-corner-trigger.md).

## Measured impact

All **144,508 legal White-to-move starting positions mate under every permitted
White choice and every legal Black reply**. The maximum remains **32 White
moves**, and the mean longest line remains **14.201677416 White moves**.
Move-clock draw rules are excluded.

Comparison with the preceding implementation (`c8f7fee9c367a45f`) shows:

- Every starting position retains exactly the same longest-line value.
- The reachable population remains 173,468 position-and-memory states.
- Every previous White move, Black reply and successor memory is retained.
- 776 distinct positions gain one additional, non-final Follow choice.
- White choices increase from 473,176 to 473,952; graph edges increase from
  1,671,104 to 1,671,880.
- 2,056 states change their rule label from H1 to H3. They include the cases
  where Follow supplies the same unique finishing move.
- H1 covers 416 distinct corner positions, with one finishing move each.

Some remembered phase-three states have longer possible continuations: 448
states increase by one White move and 176 by two. These are states reached
after earlier play, whose remembered phase can differ from the phase chosen
when the same board is used as a fresh start. These increases do not change
any starting-position longest line or the overall maximum.

## Verification

All 26 targeted instruction tests pass, including the corner finish and both
Follow choices with their different next phases. Formatting, Clippy with warnings
denied and the release build pass.

The independent instruction checker agrees on all 173,468 states, all 473,952
White choices and every next phase. It checks the unique corner finish and
inversion guarantees, phase one's three-move bound, phase two's two-move bound,
and both documented sequences. The complete documented game still mates in
13 White moves.

The complete graph independently passes legal move replay, Black-reply
completeness, failure detection and recomputation of all longest-line values.
A newly generated longest line is also independently replayed to checkmate in
32 White moves.

Evidence:

- [All-start measurement](kqk-corner-finish-audit.log).
- [Independent instruction alignment](kqk-corner-finish-alignment.log).
- [Independent legal graph replay and maximum recomputation](kqk-corner-finish-graph.log).
- [Replayed longest game](kqk-corner-finish-longest.pgn).
- [Comparison results](kqk-corner-finish-comparison.log) and
  [reproducible comparison checker](kqk_corner_finish_check.py).

Reproduce the comparison with
`python review/kqk_corner_finish_check.py <preceding-graph.tsv> <corner-finish-graph.tsv>`.
The checker verifies graph and executable source identities, matches positions
and remembered phases, and checks retained moves, replies, next phases and
starting-position values. Dated earlier reports describe the earlier policy.
