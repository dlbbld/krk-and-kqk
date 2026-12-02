# Grok half-board launch after repair

Reviewed `8d1613b653b336a540ea8a1b22960c33699f5f0f`. Packet candidate `02e32c5af0cc1eb298b31e47ee018de22f553905`. Chess runtime identity `443117dacc17f82e`.

**Approve the supervised Grok launch** once Claude’s local packet manifest matches `7805fd53c2e9a0f870ff194813a4e21c9aef5796a4c178f04056cb6b71cd01d5` and the repaired preflight passes. All 50 coordinator controls passed. The normal stage gates now stop the missing-assessment and invalid-comparison cases. The manifest check matters because I reproduced acceptance of a quarter-board packet by the half-board driver.

Only freeze interrupted work manually if every protected file still matches. Leave automatic shared-temp cleanup unused until it is restricted to this run’s paths. I did not launch Grok. [Findings, receipts and limits](../../decisions/grok-krk-half-preparation-reaudit-2026-12-02.md)
