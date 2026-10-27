# Claude local reviews: both KRK methods completed

Instruction commit: `2d007c8`, runtime source identity `228c59ff10688b16`.
Author-code comparison commit: `8778492`, identity `e4e7d81c5b593e36`.
The written inputs are unchanged between those commits. Development review only.

Claude Opus 5.5 at high effort completed both local assignments. Each first
reading used isolated written inputs before separately frozen measurement and
author-code comparison. The original readings, independent selectors, games,
usability predictions, access accounts, commands, results and full structured
traces are retained in the [permanent record](../../decisions/claude-review-2026-10-26.md).

| Method | Starts | Paired states | Maximum White moves | Comparison mismatches |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 | 382,496 | 47 | 0 |
| KRK quarter-board | 175,168 | 461,412 | 36 | 0 |

Both comparisons examine every reached candidate, reply and successor memory;
aggregate equality is not their evidence. Full per-state files and comparator
controls are retained. Quarter-board additionally compares all 3,616 finishing
target memories. Both measurements report no reached draw or instruction gap;
quarter-board permits second occurrences, with no third occurrence.

Equivalence concerns histories permitted by the methods, not arbitrary manually
constructed memories. Inert code departures and original wording uncertainties
remain identified. The quarter-board comparison supplements earlier provenance
gaps with byte-exact reconstructions from the saved trace; it preserves the
missing pre-run plan/ready file and discarded original graphs as limitations.
No production instruction or controller was changed. Human usability remains
unconfirmed.

The separate Claude cloud KQK knight-approach comparison is complete: all
144,508 starts, 405,332 paired states, zero mismatches under both readings.
Gemini 4 Argon High handles the other two KQK methods under the
[revised allocation](../../decisions/review-allocation-2026-10-26.md).
