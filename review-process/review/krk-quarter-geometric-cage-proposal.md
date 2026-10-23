# KRK quarter-board geometric cage proposal check

Reviewed commit: `835d46a98e80c0ffe3eac30a7fba61bb131a6ed0`.
Runtime source identity: `85c2b8f9c8206ca2`; source unchanged.
Reviewer: Codex. Date: 2026-10-18. No changed production build.

- **QG1 — Requested scope understood.** Remove the guarded-cage clause and
  persistence note; put guarding in C2, B2, B3, R1, FR1 and FF1. Preserve
  R1's minimum and existing continuations.
- **QG2 — Additional R2 condition needs agreement.** Starting from Ka1/Rb1
  against Kd2, R3 Kb2 Ke2 leaves Rc1 and Rd1 as geometric restorations.
  Only Rc1 is guarded; Rd1 allows Kxd1. R2's "only rook move" relies on
  the old guarding clause. Proposed wording is "the only rook move to a
  guarded square that re-establishes it", retaining the continuation.
  The example was replayed legally with python-chess 1.11.2 and already
  appears in the production Rust R3/R2 tests.
- **QG3 — No premature adoption.** The extra R2 condition was prominently
  proposed under AGENTS.md, and explicit agreement is pending. No adopted
  method or controller changed. The helper would become geometric, with
  R1/R2 guarding moved to local code filters after agreement and verification.

The complete pending task is in `TASKS.md`; lasting scope and the concrete
counterexample are in `decisions/krk-quarter-geometric-cage-proposal.md`.
No exhaustive comparison or mating-bound measurement is claimed for this
proposal at this stage.
