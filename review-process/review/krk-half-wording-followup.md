# KRK half-board wording review and diagnostic follow-up

Reviewed repository commit: `a6f895deb5a9342111d70e1a08b23ccd2a06bba8`.
Runtime source identity: `85c2b8f9c8206ca2`; no new build or method measurement.
Independent first-stage sources: Gemini `330e202`, Grok `1dfed8a`.
Reviewer: Codex coordinator. Date: 2026-10-18.

- **W1 — Capture wording has a demonstrated implementation consequence.**
  Gemini defaults to "unattacked" for "cannot capture". Grok distinguishes
  the expressions as written. Do not report this as a shared error by both.
- **W2 — Four Gemini configurations come from two switches.** They combine
  capture/attack with per-axis/global B1 minima in one frozen source. The
  initial prompt requested alternatives, so their number is not a difficulty
  ranking. Both reviewers default to the written per-axis B1 choice.
- **W3 — Continuation and geometry require assessment beyond a pass.** Grok's
  phase-entry recheck at a B1 resume differs from Gemini's direct restart.
  It is dormant on legal-start paths, but remains wording evidence. Both
  reviewers also document active-line and target-geometry interpretations.
- **W4 — "Tighten" is an open clarity question, not a demonstrated failure.**
  Both sources use strict depth reduction and minimum eligible depth. Neither
  first reading identifies the verb as unclear. Ask whether the connection
  was immediate or inferred before adopting a presentation change.
- **W5 — Review procedure improved.** Future first-stage prompts ask for at
  most three actual wording uncertainties, distinguished from precautionary
  alternatives and ordinary implementation/measurement errors. Existing
  frozen packets are unchanged. Focused questions for both existing reviewer
  contexts are ready, but have not been sent by the coordinator.

The permanent synthesis and evidence links are in
`decisions/krk-half-wording-review-2026-10-18.md`; the pending feedback and
wording work is stated in full in `TASKS.md`. PROJECT_DNA records Daniel's
request to assess main wording difficulties as part of the review. No adopted
playing instructions or production source were changed.
