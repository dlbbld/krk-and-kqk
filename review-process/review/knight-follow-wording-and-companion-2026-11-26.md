# Knight Follow wording and illustrated companion review

Reviewed commit `24f5013192f29f692e783d6070c8424aa837f39b`, changes since `7a52c716`.
Rust runtime source identity `c2ae5cb5aed561e8`. Review date 2026-11-26.

## Findings

**KF-1 (minor). Four legal replies are described as two.** The changelog says “both replies to one 1.2 move”. The post-review summary of Grok’s findings uses the same wording. With White Kb1/Qd7 and Black Kc3, after 1.Qh3+ Black can play 1...Kb4, 1...Kc4, 1...Kd4 or 1...Kd2. Each of the first three makes a valid cage towards a8. Only 1...Kd2 leaves no cage. Say “both outcomes after 1.Qh3+”, with one example of each. The companion plays the two example lines correctly. [Changelog](../../CHANGELOG.md) · [Post-review summary](grok-kqk-knight-follow-high-level-review-2026-11-25.md)

**KF-2 (minor). The companion index tells readers that every entry diagram shows the first decision.** Two new boards show White’s second decision. In the no-cage example the board follows 1.Qh3+ Kd2 and asks for 2.Qc8. In the corner-finish example it follows 1.Qf4 Kh1 and asks for 2.Qg4. The individual captions identify the positions correctly. The index should say that each diagram shows the decision named in its caption. [Companion index](../../docs/methods/illustrated/README.md) · [Knight Follow examples](../../docs/methods/illustrated/kqk-knight-follow.md#short-entry-cases)

## Verification

- The revised document model matched the controller’s rule and move set at all 288,744 reachable pairs from 144,508 legal starts, with zero gaps. The count of 2,112 in the adoption record refers to controller states using 4.1. Checking their board geometry gave 480 aligned steps, 1,592 direct diagonal steps and 40 detours. Every aligned step stayed outside the cage, and every detour offered exactly one straight step outside it.
- All 62 games in the illustrated collection replayed through the stateful controllers. All 546 White choices and their labels matched, every game ended in mate, and the deliberately false annotation was rejected. The 15-move Knight Follow teaching-game check also passed.
- A clean native Windows build with Lean 4.36.0 completed all 63 jobs for the mating theorem, threefold-repetition theorem, 31-move witness and graph export. The mating and repetition theorems use their native decision certificates. The Lean export and Rust graph agreed over 288,744 pairs and 2,086,912 transitions, and all four deliberately introduced discrepancies were detected.
- The instruction-only packet and the regenerated paper appendix give the same excerpt SHA-256, `0348b3252e395c003f20e20c2711f47d8d7652415f76bcec24d640c10a79e77b`. Checked the rendered entry cases and longest-defence page in the companion and the changed definition and rule on paper pages 24 and 27. The glossary and document gates and the 22 high-level review tooling tests passed.

This development review found no change to any permitted move. The two findings concern the description of the examples. The independent instruction-first review of the revised excerpt is still pending.
