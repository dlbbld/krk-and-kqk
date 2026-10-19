# Gemini KRK quarter-board first-stage receipt

Candidate instruction/source commit: `ec8b3428e28eaa6d37f0b62584bcad356ff6cbd9`.
Candidate runtime source identity: `5aea58a16fad4193`.
Received-artifact commit: `8ef807d5608e02f90e7224b63d58d836a75e192d`.
Independent selector raw SHA-256:
`89b377d636fc9ef515226b190c2bf42723752394fd56da00c2f497daef0fcbd4`.
Receiving reviewer: Codex. Date: 2026-10-19. No full-domain measurement performed.

- **GQ1 — Interpretation requiring later assessment.** Gemini's main reported
  uncertainty is C4's second rook-route segment: it requires both segments to
  be clear of both kings now. Preserve that reading for measurement; do not
  change the adopted instruction or its production implementation on receipt.
- **GQ2 — Bounded mating task.** Gemini returns all moves forcing mate within
  the remaining task budget, rather than restricting to shortest mates. The
  retained search code agrees with its declared reading. The second phase
  must explore all these choices while preserving the budget and continuations.
- **GQ3 — Scope of evidence.** The reviewer reports clear geometric definitions
  and continuation semantics, and explicitly audits player memory and target
  boundaries. Cage-area alternatives are listed for completeness, not as an
  actual uncertainty. Local-count and equivalence claims are not independently
  reproduced project measurements. No human-practice evidence is supplied.
- **GQ4 — Preservation and checks.** All three supplied outputs are retained
  byte for byte, including line endings; Git blobs match their raw hashes.
  Expected inputs match the frozen first packet. The selector parses, but
  was not executed by the receiver. The access history is self-reported; no
  full conversation/tool trace was received. Documentation and whitespace
  checks pass. The original packet and production source remain unchanged.

The permanent receipt and findings are in
`decisions/krk-quarter-independent-2026-10-19.md`; data is under
`decisions/evidence/krk-quarter-independent-2026-10-19/gemini-stage1/`.
TASKS.md records measurement, later comparison and the unresolved C4 question.
Next provide only the prepared measurement prompt. Author code and resolutions
remain later inputs, after the measurement artifacts are frozen.
