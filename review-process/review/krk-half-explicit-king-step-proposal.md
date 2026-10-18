# KRK half-board explicit king-step proposal

Reviewed repository commit: `7125036`.
Runtime source identity: `85c2b8f9c8206ca2`; production source unchanged.
Reviewer: Codex. Date: 2026-10-18. No patched build or graph measurement.

- **K1 — Outside-cage condition is redundant.** A rank-play target is one
  rank behind the rook on our king's side. A step towards it cannot reach
  or cross the rook's rank. Reflection and transposition prove file play.
- **K2 — Proposed two-case wording misses a straight step.** Kd3/Ra6
  against Kc7 requires FR5 Kd4 towards d5. A diagonal move cannot reduce
  the already-zero file difference. The reflected FF5 example Kc4/Rf1
  against Kg3 requires Kd4 towards e4. Both are legal existing examples;
  a read-only check of frozen Gemini selector `330e202` confirmed the moves.
- **K3 — Adoption pending.** Daniel requested moving the glossary movement
  into FR5/FF5. Codex prominently proposed including the missing shared-file
  case (shared rank in file play), requiring explicit agreement under
  AGENTS.md. No playing text or production code was changed.

The geometric argument and examples are retained in
`decisions/krk-half-geometric-cage-proposal.md`; the pending step is stated
in full in `TASKS.md`.
