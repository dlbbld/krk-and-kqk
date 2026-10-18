# Local Gemini KRK half-board intake

Reviewed commit: `c6468ebb0f0c8feb2120af79bd2a834d9d281471`.
Repository runtime source identity: `85c2b8f9c8206ca2`, derived from committed
source; no new production build measured. Submitted Python raw SHA-256:
`95da72f8a3c725738c9e581d0db88df9f24eeb5b9cffb1c86dc7d8c99a94d263`.
Reviewer: Codex coordinator. Date: 2026-10-18.

This is a bounded intake of the local Antigravity submission, not an independent
instruction-only derivation by Codex or an exhaustive measurement.

- **A1 — Invalid failure witness.** For White Kc7/Re7 against Ka8, `Rb7` is
  illegal because the rook would cross its own king on c7. Gemini's selector
  returns B2 `Rh7` and `Re1` under both cage readings. The claimed stalemate
  does not justify a method correction.
- **A2 — Interpretation scope.** The selector defaults to `unattacked`, whereas
  the written cage definition uses capture safety. Keep `legal_capture` and
  other implemented alternative readings separate in the measurement stage.
  This intake does not establish whether the different predicates change the
  full reachable candidate graph.
- **A3 — Ready for measurement, not certified.** All three first-stage files
  are present, the available packet hashes match, and both CLI commands run.
  The sample mates in 11 White moves. No exhaustive or draw-history result was
  supplied. Access scope and model identity remain self-reported.

The permanent record and exact artifacts are retained in
`decisions/instruction-litmus-gemini-agy-krk-half.md` and its evidence directory.
Send only the existing measurement request for the next independent stage;
freeze those outputs before disclosing this assessment or intended resolutions.
No adopted instructions or production source were changed.
