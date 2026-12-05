# Codex audit of the KRK half-board preparation

Audited commit `b56b8873bb1866d7e1ff366be988bf6a87f24548`.
Chess runtime source identity `443117dacc17f82e`.
Packet candidate `ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67`.

**Hold the live review on this coordinator version.** The published
packet regenerated identically and all 90 coordinator controls passed.
Two local stand-ins reproduced gaps in the new setting checks.

- **C1.** A completed request can pass with turn settings alone and no
  recorded session ID, response model or tool inventory. Require evidence
  tied to the current completed request before freezing.
- **C2.** After exit 13 for a different recorded model, a restart sent
  another request and the manual freeze path accepted the stage. Carry
  the stop through restart and manual freeze.

The iMac probe and rehearsal remain preparation evidence. This check did
not send a live review request.

[Permanent audit with sources, controls and audited hashes](../../decisions/codex-krk-half-preparation-audit-2026-12-05.md)
