# Codex recheck of the KRK half-board coordinator repairs

Audited commit `6a5aa13940fc8176b0c3b7e6614052897a8ce673`.
Chess runtime source identity `443117dacc17f82e`.
Packet candidate `ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67`.

**Hold the live review on this commit.** All 105 controls pass and both
original cases are repaired. Additional local stand-ins reproduced
three acceptance and recovery gaps.

- **C1a.** Two records with missing turn IDs are accepted as one
  answered turn. Require valid IDs for completed-request evidence.
- **C1b.** Manual freeze can treat stage one's response as stage-two
  evidence when stage two has no launch record. Require a recorded
  stage baseline and an answered turn after it.
- **C2a.** The manual refusal for missing response evidence returns
  exit 13 without persisting the disqualification. A subsequent
  restart sends requests. Reconcile this path with the documented
  meaning of exit 13.

[Permanent recheck with evidence and hashes](../../decisions/codex-krk-half-preparation-recheck-2026-12-05.md)
