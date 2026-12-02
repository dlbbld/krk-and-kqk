# Grok KRK half-board preparation audit

Reviewed `f2759d0509959189839f91eebf90b5b511c6a7cd`. Packet/base commit `02e32c5af0cc1eb298b31e47ee018de22f553905`. Chess runtime source identity `443117dacc17f82e`.

**Changes requested before launch.** The packet, graph and 54 checker controls passed. G1 concerns the reviewer terminal’s network access. G2 allows author disclosure before a blind assessment exists. G3 concerns verifying and protecting the frozen inputs actually used. G4 concerns checker and comparator errors. G5 concerns cleanup before the final artifacts are safely retained. Two portable negative controls and the exact affected lines are in the [audit](../../decisions/grok-krk-half-preparation-audit-2026-12-02.md).

Claude Code should correct the coordinator and demonstrate these gates, including a neutral live-terminal isolation probe, before launching. No change to the playing instructions or the audited chess checkers is requested.
