# KQK phase three: give the final cage priority

Development decision and verification, 2026-10-08. Runtime source identity:
`3b7b4fc144d49b37`. Publication readiness remains pending.

## Instruction changes

Phase three enters after an L cage has been reached, unless the final cage
has already been reached. This records phase completion before Black replies;
Black stepping out of knight distance does not return play to phase two.

H1 now builds the final cage whenever a queen move can do so without crossing
Black's rank or file. H2 makes an L cage: first take an available orthogonal
move from an edge into an interior L cage; otherwise make any permitted
non-crossing L-cage move. The inward edge move remains the only crossing
exception. H3/H4 and the valid-cage definition are unchanged.

This makes the important final-cage task explicit and puts the two ways of
making an L cage under one instruction.

## An edge queen cannot always move inward

White Ka1/Qb1, Black Ke2, White to move:

`8/8/8/8/8/8/4k3/KQ6 w - - 0 1`

Phase two permits **1. Qc1 Kf2**. Phase three then requires **2. Qd1**.
There is no orthogonal move from c1 to an interior L cage against Kf2.
Qd1 restores knight distance while keeping the queen on the edge.

Across the 39,104 phase-three states in the preceding verified graph
(`4b2d91e16e14f91e`), an edge
queen has an inward move in all 4,616 states already at knight distance.
After Black has left knight distance, an inward move exists in 2,304 edge
states and does not exist in 1,280. None of these edge states offers an
immediate non-crossing final-cage move, so final-cage priority does not change
this edge analysis.

## Priority changes choices

White Ka1/Qc4, Black Ka7, in remembered phase three: H1 now requires Qb5,
making the final cage. The previous combined instruction also allowed Qc6,
making another valid L cage.

Comparing complete move sets across the preceding graph, the new policy
removes one alternative L-cage move in each of 776 states. Every new move set
is a subset of the preceding permitted move set. The graph has the same
173,468 states and now has 474,520 distinct White choices.

## Full-method result and checks

All **144,508 legal starting positions mate under every permitted White
choice and every legal Black reply**, with zero failing starts. The maximum
remains **32 White moves**, and the mean longest line remains
**14.235170371 White moves**. Move-clock draw rules are excluded.

- All 25 KQK instruction tests pass, including edge restoration, final-cage
  priority over a valid L cage, and rejecting the corner-stalemate alternatives.
- Formatting, Clippy with warnings denied, the release build and document-link
  checks pass.
- The independent python-chess instruction evaluator compares all 173,468
  states, all 474,520 White choices and every next phase. Phase one still takes
  at most three White moves; phase two at most two. All 9,224 permitted
  orthogonal inward edge moves strictly shrink the cage.
- Both new short examples and the existing complete example follow the
  instructions. The complete example still mates in 13 White moves.
- Independent graph replay verifies every legal reply, failure flag and
  all-successor longest-line value. A further 400 complete longest-line
  games replay legally to mate.

The full Rust test-suite command could not launch its library test executable
because Windows Application Control blocked that file. The targeted KQK
instruction test executable ran successfully. No policy bypass was attempted.

Evidence: [audit](kqk-final-cage-priority-audit.log),
[instruction alignment](kqk-final-cage-priority-alignment.log), and
[independent graph replay](kqk-final-cage-priority-replay.log).
