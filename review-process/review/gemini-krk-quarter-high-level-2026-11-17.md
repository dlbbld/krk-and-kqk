# Gemini KRK quarter-board high-level review: complete

Candidate: `d27452c`; runtime source identity: `f22ca3c8c77ccf8d`.
Independent selector and final verifier retained at `9719634` before execution.
Reviewer: Gemini 4 Argon High, continued on approved Gemini 3.8 Flash High
after quota exhaustion. This is one review with a model change.

## Result

All 175,168 legal starts mate under every permitted White choice and Black
reply. Maximum: 36 White moves; mean per-start longest line: 24.908864633.
No failed start, instruction gap, one-move violation, continuation violation
or threefold repetition was found. Twofold repetition is possible.

The author comparison agrees for all starting move sets and lengths, all
508,056 board/move pairs and all rule numbers. The 36-move witness replays.
The ten companion games pass; the reviewer examined 47 SVG diagrams.

The corrected verifier passed 13 coordinator controls before the full run.
Actual full-run time was about 46 minutes; peak worker RSS about 2.03 GiB.
Final written assessment is complete. Frozen outputs, initial and final
reports, source identities, verifier corrections and coordinator qualifications
are in the [permanent record](../../decisions/gemini-high-level-krk-quarter-2026-11-17.md).

## Supported proposals

- **GQH-1:** Correct alternative-move notation to `Rd3+` (Game 2 move 1)
  and `Ra2+` (longest game's move-2 annotation).
- **GQH-2:** At Phase 4 entry, explicitly name and retain f2/g3 in Game 1
  move 12, and b6/c7 in Game 2 move 10. The instructions already fix them;
  the companion can make that remembered information visible.
- **GQH-3:** Optionally add a focused example of rule 2.3's different
  continuations after Black's reply. The initial report supplies candidates.

Daniel approved GQH-1 and GQH-2 on 2026-11-17; both are implemented in the
annotated games and rebuilt Markdown/PDF companions in `509f416` (runtime
source identity remains `f22ca3c8c77ccf8d`). He requested keeping
all discussion points unchanged and adding no examples, so GQH-3 is not
implemented. No method correction is needed. All 48 existing illustrated
games and 389 White choices with their rule labels pass controller replay
under Ubuntu/WSL; the false-rule control is rejected. Changed PDF pages
were rendered and visually checked. No playing instructions or moves changed.

## Discussion and qualifications

Keep invalid-cage shading and the position-specific guarded-rook caption.
Green-ring explanation is optional editorial work; Gemini's proposed text
incorrectly excludes 4.R1/4.F1 rings on arrow destinations. The shared
`1.1(1)` labels and first-step shorthand are adopted conventions, not a
verified numbering error. Extra definitions and exhaustive example coverage
are not required by the findings.

The final companion report incorrectly calls both alternatives in its
Example 2 33-move continuations: `Ra2` permits 33, `Rb2` 32. It also gives
wrong locations for the 3.3 captions; use Game 1 move 7 and Game 2 move 5.
These prose errors do not affect the passing result-table comparison.

This high-level review included explanations and examples, so it does not
establish instruction-only sufficiency. The companion disclosed the maximum
under Daniel's allowance; that particular comparison is not blind. No
human-usability or scientific-publication-readiness claim follows.
