# Gemini independent review: KRK quarter-board

Reviewed commit: `c9922e39205d9abded8891f7731d46b849c5af11`.
Runtime source identity: `f22ca3c8c77ccf8d`.
Reviewer: Gemini `gemini-4-argon-high`, explicit high effort, AGY 1.5.10.

Independent instruction-first derivation, exhaustive checks and complete
code-aware comparison are finished. The permanent
[review record](../../decisions/gemini-krk-quarter-review-2026-11-18.md)
contains the evidence, source identities, reproducibility details and limitations.
Development evidence only; practical usability is untested and publication
readiness remains subject to its separate gate.

- All **175,168 legal starts** mate under every permitted White choice and
  every legal Black reply. Illegal moves, instruction gaps, rook capture,
  stalemate, draw failures, cycles and failed prescribed mates: **zero**.
- Maximum: **36 White moves**. Exact sum of per-start longest lines:
  **4,363,236**; mean **1,090,809 / 43,792 = 24.9088646328**.
- Complete comparison: **288,928 paired White states**, **671,760 White
  variants**, **671,208 Black states** and **3,407,248 Black-reply/successor
  pairs**, with **zero mismatches**. Every author node and starting position
  was covered, including all successor memories and permitted alternatives.
- The later, explicitly code-aware audit closes the original checker's
  diagnostic/cardinality reporting limitation. All **4,800** reached rule-3.4
  states offer both stated king moves; no step diagnostics or single-move
  violations were found.

The selector and independent assessment were committed before author exposure;
the selector remained unchanged. Controls, exhaustive programs, game replay
and comparison were executed from committed source in network-disabled WSL
sandboxes. Live Gemini retained provider networking; its isolated filesystem
excluded the repository and prior reviews. Safe access metadata and interrupted
reading artifacts are preserved without credentials or private reasoning.

R-F1, R-F3, R-F4 and R-F6 did not establish functional defects. R-F2 concerns
rule 2.3's “Otherwise” invariant phrasing; R-F5 concerns phase-four header
ordering. These remain optional editorial observations, with no reachable
failure. RA-F5's differing lengths under tied choices are legitimate method
behavior. **No method or instruction change is adopted by this review.**

See Gemini's [final assessment](../../decisions/evidence/gemini-krk-quarter-review-2026-11-18/final-assessment/work/final-review.md),
[comparison](../../decisions/evidence/gemini-krk-quarter-review-2026-11-18/final-assessment/work/comparison.md)
and [36-move PGN](../../decisions/evidence/gemini-krk-quarter-review-2026-11-18/final-assessment/work/longest-game.pgn).
All lasting evidence is outside the exchange folder; this file may be removed
when the review round is processed without losing the record.
