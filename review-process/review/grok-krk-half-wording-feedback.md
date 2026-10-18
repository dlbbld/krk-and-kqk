# Grok KRK half-board diagnostic feedback and joint wording assessment

Reviewed repository commit: `b36daff481f7b3de2777129a5b051ca508f42276`.
Runtime source identity: `85c2b8f9c8206ca2`; no new production build.
Frozen Grok source/first reading: `1dfed8a`. Feedback and extended checker:
`4db1c7f`. Feedback raw SHA-256:
`26599dece76e7fb36516008577287057f9244322d97ded62bb5616447de565e3`.
Reviewer: Codex coordinator. Date: 2026-10-18.

- **W1 — Different reviewer difficulties confirmed.** Capture/attack was clear
  to Grok. Its genuine uncertainties were B1's separate minima, phase entry
  versus continuation, and which rook line constrains king movement. These
  correspond to its original open-readings list. Gemini's actual difficulty
  was capture/attack, with B1 parameterized only as a precaution.
- **W3 — Do not adopt the proposed general re-entry check.** Grok recommends
  testing phase entry at every resumed B1. That is the general playing check
  Daniel rejected, not a clarification of the existing direct continuation.
  Its dormant behavior does not justify adding player burden.
- **W4 — Shared support for a depth definition.** Both now support defining
  "tighten" once using depth while retaining the natural verb in the rules.
  This is prompted retrospective clarity feedback, not evidence of an
  independently reported initial tightening failure by both reviewers.
- **W7 — Boundary example qualified.** From Kc5/Re7 against Kg8, FR5 Kd6
  remains on the White side of both lines. The first move is not excluded by
  the extra boundary. The separate legal start Kd6/Re7 against Kg8 supplies
  FR5 Ke6, which illustrates the unused-file conflict directly. The checker
  verifies geometry only and does not adopt or measure the extra restriction.
- **W5 — Diagnostic collection complete.** Both responses, receipts and
  checks are retained. The permanent synthesis supplies five focused draft
  clarifications. TASKS now tracks choosing and validating wording rather
  than requesting more diagnostic feedback from these original reviewers.

The permanent assessment and draft text are in
`decisions/krk-half-wording-review-2026-10-18.md`. Original source, reading,
access record, measurement source and report hashes remain unchanged. No
playing document or production controller has been edited.
