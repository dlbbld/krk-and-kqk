# KQK phase three: inversion, ordinary L cage, then king march

Development decision and verification, 2026-10-08. Runtime source identity:
`22e6b808595d787c`. Publication readiness remains pending.

## Instructions

Phase three now has four instructions, in this order:

1. H1 builds the final cage whenever possible.
2. H2, **L-cage inversion**, applies when the queen is on an edge and Black
   is already at knight distance. Move orthogonally inward to the next L cage.
   There is no additional availability check.
3. H3 makes any permitted ordinary L cage without crossing Black's rank or file.
4. H4 combines the two king steps: stay outside the cage and reduce Manhattan
   distance if possible; otherwise keep king distance unchanged.

The inversion has exactly one destination. Exhaustive geometry checking covers
all 2,304 legal board positions with a valid L cage and an edge queen: 960 have
a two-square inversion and 1,344 a four-square inversion. All resulting cages
are valid. In the complete method graph, these appear in 4,616 states because
the same board can occur with different remembered phases. Independent
instruction evaluation checks existence, uniqueness, move length and strict
cage shrink in every such state. The move length is not an extra playing rule.

Being on an edge alone does not guarantee an inversion. With White Ka1/Qb1,
Black Ke2, **1. Qc1 Kf2 2. Qd1** uses H3 after Black leaves knight distance.

## Effect on permitted choices

The preceding rule gave an available orthogonal inward L-cage move priority
even when Black was not currently at knight distance. H2 now requires current
knight distance. Other edge positions use ordinary H3, with its crossing
restriction.

This changes complete move sets in 2,304 remembered states. It removes 2,304
crossing choices and adds 960 ordinary choices. For example, White Ka1/Qd1,
Black Kf4 in phase three previously allowed Qd3 or Qd5; H3 now allows Qd3 or
Qe2. Both new choices stay on the same side of Black's rank and file. All other
move sets, including the combined king-march choices, are unchanged.

## Full-method result

All **144,508 legal starting positions mate under every permitted White
choice and every legal Black reply**, with zero failing starts. The maximum
remains **32 White moves**. The mean longest line changes from 14.235170371
to **14.201677416 White moves**. Exactly 2,380 starts have a shorter longest
line, 142,128 are unchanged, and none becomes longer.

The reachable graph still has 173,468 states and now has 473,176 distinct White
choices. Theoretical lengths exclude move-clock draw rules.

## Verification

- All 26 KQK instruction tests pass, including the inversion, ordinary edge
  restoration after Black leaves knight distance, final-cage priority and both
  king-march cases.
- Formatting, Clippy with warnings denied, the release build and local
  document-link checks pass.
- Independent python-chess instruction alignment checks every state, complete
  White move set and next phase. Phase one still completes within three White
  moves; phase two within two. The existing full example still mates in 13.
- Independent graph replay verifies every legal reply, failure flag and
  all-successor longest-line value. A further 400 complete longest-line games
  replay legally to mate.

Evidence: [audit](evidence/kqk-l-cage-inversion-audit.log),
[instruction alignment](evidence/kqk-l-cage-inversion-alignment.log),
[independent graph replay](evidence/kqk-l-cage-inversion-replay.log), and
[comparison with the preceding implementation](evidence/kqk-l-cage-inversion-comparison.json).
