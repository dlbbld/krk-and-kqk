# KQK phase verification

**Historical verification:** superseded by [review07-response.md](review07-response.md).
The results below describe runtime source identity `f72804aa13240bfd`.

Checked on 2026-10-05. Complete runtime source identity: `f72804aa13240bfd`.

## Instruction alignment

The implementation follows the three cage phases in
[the playing instructions](../docs/kqk-cage-knight-method.md), with M1 and
F1 checked before each move. The graph remembers the current phase.

Validity is checked immediately after a queen move. Ordinary phase-one
completion is checked after Black replies; if no valid cage remains,
C1 remains available within phase one. Reaching an L cage is recorded
before Black replies, so phase three restores knight distance without
returning to phase two. Phase three retains the existing final-cage rule,
Manhattan king march and knight-post step.

An independent python-chess evaluator checks the complete instructed
White move sets and their next phases in all **234,564** reachable KQK
states, covering **695,304** White choices. No choices are dropped for
being slower. Its separate phase-one computation confirms completion in
at most **three White moves**, including Black's replies. Both documented
move sequences follow the instructions; the complete example ends in mate.

## Complete verification

All **43 Rust tests** and **11 Python tests** pass in WSL. For each method,
the independent harness replays every exported White choice and legal
Black reply, checks reply completeness, and recomputes every longest-line
value. It also replays 400 complete longest-line games per method.

| Method | Legal starts mating under every choice and reply | Failing starts | Maximum White moves |
| --- | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 0 | 47 |
| KRK quarter-board | 175,168 / 175,168 | 0 | 33 |
| KQK cage | 144,508 / 144,508 | 0 | 32 |

KQK's mean longest line is **14.873308052 White moves**. Values ignore
move-clock draw rules. The longest KQK starting position is
`8/8/8/8/8/7Q/2k5/K7 w - - 0 1`.

Native Windows formatting, Clippy with warnings denied, and release builds
pass. Windows Application Control blocked native test executable launch
(error 4551); the complete execution checks therefore ran in the WSL
filesystem. No Windows security settings were changed.

[Harness and measurement log](kqk-phase-verification.log).
