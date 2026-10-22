# Final-cage/table wording follow-up

Reviewed instruction/checker commit: `efdd3718251df197c4adfe7c22720d04f6a7da5d`.
Production source commit: `a35ab95a320f93c4379bcf66fd21a1687e5ef012`.
Runtime source identity: `b0fa722997975e2f`. Date: 2026-10-23.

## FC1 — Approved definitions implemented without circularity

Quarter-board and knight approach use the identical approved sentences:
"Final cage. A one-line cage with our queen on its cage lock square" and
"Cage lock square. The square specified in the table for the cage's corner
and rank or file orientation." Knight approach now includes the same
one-line definition and separate rank/file tables as quarter-board. All
finishing coordinates retain their previous values. The existing playing
instructions, local safety conditions and continuation timing are unchanged.

## FC2 — Complete relevant-domain comparison passes

The committed checker independently reads both tables and compares their
geometry with the shared production finish detector for all 144,508 legal
White-to-move positions. Both identify the same 896 final cages and the same
three finishing squares, with zero differences. The additional immediate
after-White tests on every reached K2/F3 choice also agree: 33,200 K2 and
36,888 F3 choices, zero differences. Production code needs no change.

The comparison scope is legal White-turn positions and the rules' explicit
after-White recognition points, not arbitrary checked-Black positions.
It does not establish human usability or replace a fresh independent review.

## FC3 — Checks and decision status

All five continuation texts, all document links/dependency gates and all
uniqueness markers pass. Fresh review-packet preparation succeeds for both
methods. The existing 100 native Rust and 59 Python tests cover the unchanged
production source; they were not rerun for this wording-only change.

The definitions are adopted and their pending task is removed. The common
phase-zero presentation and its revised one-pass note remain unadopted;
TASKS.md records that proposal in full, separately from this approval.

Permanent evidence, exact receipt/checker hashes, reproduction instructions
and the scope statement are in `decisions/kqk-final-cage-table.md`, with the
receipt in `decisions/evidence/kqk-final-cage-table/`. Nothing permanent
depends on this exchange. The publication gate is unchanged.
