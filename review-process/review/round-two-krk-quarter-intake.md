# Round two intake: KRK quarter-board

Packet commit: `9518a6d` (method text frozen at `5601f5c`; stage-one and measurement
files byte-identical to the `97b67fa` packet). Author build checked: `6eb2a791663519e1`
(`krk_daniel --quarter`). Coordinator: Claude Code (Opus 5.5). Date: 2026-10-24.
Raw evidence: coordinator folder `/Users/claudecode/review-round2/2-krk-quarter` on the iMac.
The setup is the same as in [the KRK half-board intake](round-two-krk-half-intake.md).
This is the first comparison stage with the machine-readable record (`9518a6d`).

## Results

| | Gemini 3.8 Flash (AGY) | Grok 4.7 |
| --- | --- | --- |
| Frozen selector, all starts mate | 175,158 of 175,168; 10 starts can cycle (FR4/FF4) | 175,168 |
| Max / mean L(s) | undefined; cohort 36 / 24.9568 | 36 / 4,371,656/175,168 = 24.956933 |
| One-move violations | 3 starts (FR4/FF4, 6 positions) | 0 |
| DEEP RED in play | 0 (claims an FR4 stalemate case at `k7/1R6/1K6/8/8/8/8/8 w`) | 0 |
| Own comparison verdict | not completely equivalent | moves agree everywhere; complete equivalence withheld for memory and rule-name representation |

## Coordinator state-by-state check

| Selector | Paired states | Mismatching White candidate sets |
| --- | --- | --- |
| Grok, frozen | 296,384 | 0 |
| Gemini, frozen | 379,467 | 584 |

Gemini's differences are its own reading. In 579 states it re-enters phase zero in
mid-game, where the author plays phase-three rules. Example: `8/8/8/8/8/1K6/R7/1k6 w`,
where the author plays FR3 `b3a3`. The text checks a phase's entry condition only
"when starting the method or when told to proceed to that phase". There are also 5
phase-four states, e.g. `3k4/1R6/2K5/8/8/8/8/8 w`, where Gemini offers `c6b6` and the
author `b7c7`. Gemini's cycles and one-move violations come from these states. The
text does not produce them: Grok's independent reading matches the author everywhere.

## Findings

- **Q-G1 — Gemini re-checks phase zero mid-game.** This is a reading error against the
  stated entry convention. It may still be worth a usability note: a player might do
  the same.
- **Q-G2 — Gemini's comparison now states its scope correctly.** It reports 17,440
  candidate-set and 27,708 successor-memory mismatches under its own pairing, and says
  "NOT COMPLETELY EQUIVALENT". The new record rule worked as intended.
- **Q-K1 — Grok's reading points.** A 2×2 cage is both a rank cage and a file cage, so
  the targets are ambiguous. Phase zero applies first in the positions found, so play
  never has to choose. FR3 can apply and name no move, but only under an imposed memory.
  R5, which is unstarred, is the only rule offering several moves in fresh connected cages.
- Neither reviewer found a DEEP RED mismatch on the reached tree.

## Incidents

- The xAI API failed (HTTP 500) at the start of Grok's stage one; Grok retried itself.
- Gemini's comparison waited until Grok's measurement was frozen. Gemini works in `/tmp`,
  which Grok's sandbox can read.
- Grok's stage three lost its sign-in token, because the sandbox blocked the refresh. The
  coordinator refreshed the token outside the sandbox and resumed the session with
  "Your previous run was interrupted by a sign-in failure. Continue the task in
  03-compare.md from where you stopped." The `review` profile now allows writes in
  `~/.grok`.
- Access audit: neither reviewer touched the other's files, and no `/tmp` path was used
  by both.
