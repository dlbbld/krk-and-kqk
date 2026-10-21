# KQK half-board readability adoption follow-up

Instruction commit: `fc39dfb118673e5114c86c325be5fbb22b4b6d42`.
Author runtime source identity: `cb118d80c3a47924`, unchanged.
Original independent candidate commit:
`0e95267ccd2de8123fa6f9c0e6c6be798216103b`; frozen inputs remain unchanged.
Codex, 2026-10-21. Requested editorial adoption, no new all-start measurement.

## WA1 — King approach square aligned with KRK half-board

The definition now has the same domain and construction as KRK half-board,
with queen replacing rook: Black must be on the immediately neighboring
queen rank/file. This makes the existing geometric scope explicit. No
phase-entry condition or player test was added to FR6/FF6.

## WA2 — Diagonal tightening explicitly retained

FR1 and FF1 each say "Diagonal queen moves are allowed." Maximum tightening,
unattacked destinations, corner exclusions and ties remain as reviewed.
The words define tightening as reducing depth. This follows Daniel's
approval to retain diagonal moves rather than adopt an orthogonal-only
variant.

Ka1/Qb1 against Kf2 verifies the benefit: Qe4 leaves a file cage of depth
three, whereas the best eligible orthogonal move Qd1 leaves depth four,
from an initial depth of six. The frozen independent selector already
permits Qe4. No controller or independent-selector change was required.

## WA3 — Validation and retention

The approach definition matches the KRK version after the piece-name and
existing dash-encoding substitutions. All continuation sentences and full
rank/file rule bodies remain symmetric. Document links, dependency and
whitespace gates pass. Permanent source identity, document hash, example
and scope are recorded in `decisions/kqk-half-independent-2026-10-20.md`.
The previous recommendation-only status is superseded by this approval;
original review artifacts and their measured identities are preserved.
