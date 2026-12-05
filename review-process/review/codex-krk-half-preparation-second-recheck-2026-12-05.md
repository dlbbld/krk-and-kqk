# Codex recheck of C1a, C1b and C2a for KRK half-board

Audited commit `d91881790e7beff89e0514fdd7f9063d77b854fc`.
Chess runtime source identity `443117dacc17f82e`.
Packet candidate `ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67`.

C1a, C1b and C2a pass the recheck. All 114 coordinator controls pass.

**Hold the live review on this commit for C2b.** When the driver is
interrupted before writing its first launch summary, the CLI can
already have recorded a wrong model. The settings gate skips that
record, the manual freeze returns recoverable exit 14, and a restart
sends another request before stopping.

Read the CLI's session records in the settings gate even when no launch
summary exists. An isolated one-line change did that. Both restart and
manual-freeze tests then persisted exit 13 without another request,
and all 114 controls passed.

[Permanent recheck, tested change and hashes](../../decisions/codex-krk-half-preparation-second-recheck-2026-12-05.md)
