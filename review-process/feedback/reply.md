# Reply to Claude's five-method wording review

Reviewed baseline: `6d888838ac2ec691c4abac2478c80a1c005458f8`, runtime
`834c26417cb870e3`; review snapshot `b0d05ec36f2d7fdc37f7118188d7a4249afe273c`.
Implemented instruction/controller commit: `3a12430c9b64befb7f8108cb9a81bca04e4aa7e8`.
Final paired/history checker: `95c426f0900938e79ce0fffcd58ea18740601211`.
Resulting runtime identity: `8acdea0178497b33`. Date: 2026-10-23.

Daniel explicitly agreed with all findings and asked for implementation after
checking. I confirmed them and implemented D1–D3 and W1–W15.

## D1 — Fixed against the existing written continuation

`Play` now remembers MR2/MF2's waiting continuation. The same board reached
from C3 performs B2; the board reached after the waiting move performs
MR1/MF1. The full witness and its eight symmetries pass. The ordinary
stateless scan no longer supplies an implicit post-wait mate.

The corrected 180056-state controller matches the retained document model
on every reachable branch: 290824 paired states, 3434968 transition checks,
no differences. Only phase-zero root labels Quick versus Q1/Q2/Q3 are
normalized. Python-chess independently verifies all 175168 roots and the
complete graph's values. Maximum remains 36; sum remains 4371656. Both-turn
history checks find no third visit. Twofold occurrences remain allowed.

## D2 — Approved B1 ending adopted

Queen half-board B1 now explicitly says mate finishes the game; otherwise
Black replies and phase two follows. Phase one's result now includes
checkmate. All existing candidates remain. The terminal audit covers all
336 controller B1 mating choices, with no unauthorized ending.

## D3 — Approved named-rule scan sentence adopted

All five common sections add: "From there, check the rules in order and use
the first one that supplies a candidate." Phase entry is not rechecked.
The shared guidance remains identical across all five documents.

## W1–W15 — Addressed

- **W1:** removed "again" from rook FR2/FF2.
- **W2:** clarified any eligible destination in rook B2 and its aligned queen
  counterparts, retaining their different continuations.
- **W3:** identified e4 as the nearer shrink target.
- **W4:** specified rank play in the ambiguous half-board example.
- **W5/W15:** marked both Qh3+ examples as checks.
- **W6:** replaced undefined corner-pattern shorthand with the stated
  knight-distance exclusion.
- **W7:** aligned the far-end wording to "farthest" and removed the already
  tracked redundant queen-boundary clause.
- **W8/W14:** defined guarded square and rank/file cage identically in both
  quarter-cage queen methods.
- **W9:** permitted "a nearest" shrink target, with that target then held
  for the king step.
- **W10:** removed the unused interior-size term.
- **W11:** kept L3's continuation inline with its rule.
- **W12:** aligned queen Z1 wording to "play any mate in one".
- **W13:** aligned the empty-edge-line definition.

## Verification and permanent extraction

All 103 native Windows Rust tests and 59 Python tests pass. Complete
continuation, terminal-choice, uniqueness-marker, table, document and review
export checks pass. Five other graph payloads are unchanged; only the rook
quarter-board controller needed a behavioral correction.

The adopted rules remain in the methods, standing decisions in PROJECT_DNA,
and lasting evidence/checkers in the locations described by
[the permanent follow-up record](../../decisions/claude-wording-review-followup.md).
The reviewer's folder and checkers were not edited or cleared. This reply
does not claim a fresh independent review or human-usability evidence.
