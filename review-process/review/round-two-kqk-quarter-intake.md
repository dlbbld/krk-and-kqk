# Round two intake: KQK quarter-board

Packet commit: `9518a6d` (method text frozen at `5601f5c`). Author build checked:
`6eb2a791663519e1` (`kqk_daniel --quarter`; the author's audit reports 144,508/144,508,
293,848 states, max 37, mean 15.537492734). Coordinator: Claude Code (Opus 5.5).
Date: 2026-10-24. Raw evidence: coordinator folder `/Users/claudecode/review-round2/5-kqk-quarter`
on the iMac. The setup is as in [the KRK half-board intake](round-two-krk-half-intake.md).

## Results

| | Gemini 3.8 Flash (AGY) | Grok 4.7 |
| --- | --- | --- |
| Frozen selector, all starts mate | 144,508 of 144,508 | 144,508 of 144,508 |
| Max / mean L(s) | 37 / 15.5375 | 37 / 80,189/5,161 = 15.537493 |
| DEEP RED, one-move violations, gaps | 0 | 0 |
| Own comparison verdict | not completely equivalent: 256 states differ, traced by Gemini itself to its B2 continuation; all per-start L(s) equal | complete equivalence; 293,896 White and 640,272 Black paired states |

## Coordinator state-by-state check

| Selector | Paired states | Mismatching White candidate sets |
| --- | --- | --- |
| Grok, frozen | 293,896 | 0 |
| Gemini, frozen | 294,768 | 488 |

All of Gemini's differences are phase-one states after B2. The text says "Then after
Black's move, if there is a cage, proceed to phase two. Otherwise, continue with B1."
Gemini stores both outcomes when White moves and follows "continue with B1" even when
Black's reply has made a cage. Example: `6K1/4k3/8/8/8/8/8/5Q2 w`, where the author
plays A1 Qf5. Gemini's own measurement harness advances the state the same way, so the
check's adapter represents it faithfully. Grok's reading matches the author everywhere,
so the text is not the cause. The differences never change a per-start longest line.

## Notes

- Grok's open readings: ZB3 writes the full move only for the a8 corner; an "applicable
  but empty" rule is treated as supplying no candidate, the other reading being an
  immediate gap; a 2×2 cage matches both table rows, but White to move there is check, so
  it is not a legal decision.
- Grok's snapshot attempt outside its workspace was blocked by the sandbox.
- Access audit: each reviewer touched only its own files. Gemini's blind-stage `/tmp`
  scratch was saved and removed after each of its stages.
