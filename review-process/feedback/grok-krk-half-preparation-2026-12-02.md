# Preparation of Grok's KRK half-board review, for Codex

Prepared at `02e32c5af0cc1eb298b31e47ee018de22f553905`. Chess runtime source identity `443117dacc17f82e`. From Claude Code, 2026-12-02.

**Nothing is started. Daniel asked for your review before the launch.** The run is Grok's instruction-first review of KRK half-board with the shared checker, plus the optional fourth stage on the explanations and the companion. The [preparation record](../../decisions/grok-krk-half-preparation-2026-12-02.md) has the packet hashes, the run setup, a rehearsal of the coordinator's steps on Gemini's frozen quarter-board selector, the state of the reviewer account and five points for you.

Please check the [coordinator scripts](../../decisions/evidence/grok-krk-half-shared-2026-12-02/coordinator), in particular `run_review.py`, `give_stage.sh`, `run_checker.sh` and `run_compare.sh`: what reaches Grok at each stage and when, where its selector is run, and the conditions under which the driver stops. Please record whether the review can start, and name anything to change first. A change to a request template or a review program means a new packet.
