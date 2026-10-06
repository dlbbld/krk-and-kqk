# KQK five-phase verification

**Historical verification:** superseded by [review07-response.md](review07-response.md).
The results below describe runtime source identity `065fcd1b73b1a5a0`.

Checked on 2026-10-05. Complete runtime source identity: `065fcd1b73b1a5a0`.

## Instruction alignment

The implementation follows the five phases in
[the playing instructions](../docs/kqk-cage-knight-method.md).

H5 keeps king distance unchanged, as L4 does. An exhaustive comparison
against the knight-post formulation finds **no changed White move sets**
in any of the 234,564 reachable position-and-phase states.

Phase four keeps the queen fixed: F1 steps onto any reachable target-band
square; otherwise F2 reduces king distance to the band, or F3 keeps it
unchanged. An exhaustive scan of the **848 non-mating final-cage starts**
finds **16** with no reducing step. Each has an unchanged-distance step;
none needs an increasing step. White Ke8/Qd7, Black Ka8 is one such case:
Ke7 keeps distance two to a6/b6/c6. Every legal final-cage start with our
king already on its target band has a mate in one.

Phase five retains **every available mate in one**, including king moves
if they mate. A mate in one may finish the game from any earlier phase.
Arrival on the target band records the transition to phase five before
Black replies.

An independent python-chess instruction evaluator checks complete White
move sets and next phases in all **234,564** reachable states, covering
**696,808** White choices. Its separate phase-one computation confirms
completion within three White moves, including Black replies. Both
documented move sequences are legal and follow the instructions.

## Validation

All **44 Rust tests** and **11 Python tests** pass in WSL. The complete
KQK graph is independently replayed, including every White choice and
every legal Black reply; reply completeness and all longest-line values
are recomputed. A further 400 complete longest-line games are replayed.

The all-choice measurements give:

| Method | Legal starts mating under every choice and reply | Failing starts | Maximum White moves |
| --- | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 0 | 47 |
| KRK quarter-board | 175,168 / 175,168 | 0 | 33 |
| KQK cage | 144,508 / 144,508 | 0 | 32 |

The KRK controllers and shared measurement code are unchanged. Their
[complete independent graph checks](kqk-phase-verification.md) remain
applicable; current-source all-choice measurements are included in this log.

KQK's mean longest line is **14.873308052 White moves**. Values ignore
move-clock draw rules. Its longest starting position is
`8/8/8/8/8/7Q/2k5/K7 w - - 0 1`.

Native Windows formatting, Clippy with warnings denied, and release builds
pass. Execution checks run in the WSL filesystem because Windows Application
Control blocked native test executable launch. Security settings are unchanged.

[Validation log](kqk-five-phase-verification.log).
