# Knight approach Z2 and recent wording follow-up

Reviewed source commit: `a35ab95a320f93c4379bcf66fd21a1687e5ef012`.
Runtime source identity: `b0fa722997975e2f`.
Terminal-auditor commit: `c7810ddf798938f0c892797896cb78b7f84de746`
(same production source). Review date: 2026-10-23.

## Z2-1 — Requested startup rule implemented

Z1 retains priority and its existing mating choices. Z2 applies only at
startup: Black is in a corner, the queen is at knight distance, and our
king guards that corner's inward diagonal neighbour. Move the queen there
to mate. The a8 picture is reflected to all corners. Independent geometry
and python-chess checks identify exactly 16 new positions after Z1, and
every prescribed move is legal checkmate. Another 16 qualifying pictures
are already handled by Z1. Z2 always has one move and receives the common
uniqueness marker.

## Z2-2 — Six-square exclusion is sufficient with Z2

Knight approach now uses the quarter-board forbidden-cage definition exactly:
six squares only. The full comparison replaces 16 initial cage-building
states by one-move Z2 states. The old 16 states have no incoming edges;
none occurs after C2/C3. All other 193,756 semantic states retain the same
outgoing choices, Black replies, successor memories and longest-line values.
All 144,508 starts mate; maximum 33 White moves, sum 2,242,268.
No preparatory rule mates. Thus C1 needs no added terminal exception.

## Z2-3 — Explicit endings are aligned

Terminal choices are knight approach Z1: 784, Z2: 16, M2: 16; quarter-board
Z1: 784, A1: 200, M2: 56. The auditor independently replays every checking
and terminal choice and compares all Black replies. Zero terminal choices
fall outside the explicit written mating instructions. Quarter-board A1's
requested mate-or-continue wording is now present, so its 200 mates are
authorized rather than a continuation mismatch. No generic mate override
has been introduced.

## Z2-4 — Recent decision status

The accepted phase-scan clarification appears identically in all five
methods. Quarter-board A1's explicit ending and the new knight approach
Z2/six-square exclusion are implemented. The table-based final-cage
definition and corresponding noncircular cage-lock wording remain a
separate proposal, recorded fully in TASKS.md. They were not silently
substituted into either method. No unrequested playing correction is adopted.

## Z2-5 — Verification and retained material

All 100 native Windows Rust tests and 59 Python tests pass. Formatting,
documentation gates and all five continuation-text checks pass. Complete
cardinality scans verify every marker across all six controller graphs:
62 markers in the five documents, including five in knight approach.
The current independent-review packet builder smoke check passes.

Permanent adoption, exact source/checker identities, receipt hashes,
reproduction instructions and the scope of inherited draw evidence are in
`decisions/kqk-knight-z2.md`, with receipts under
`decisions/evidence/kqk-knight-z2/`. These do not depend on this exchange.
This is an implementation verification, not a fresh independent AI review
or human-usability result. The publication gate remains unchanged.
