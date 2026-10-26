# Full pre-release verification

Tested candidate: `36b4601264273dcb6d6576968004cbd03e3ba61c`.
Runtime source identity: `228c59ff10688b16`.
Requested by Daniel on 2026-10-26; no release is requested or created.

All 103 Rust tests and 71 Python tests pass, as do the full evidence
harness, all six audits, complete graph replays and 2,400 complete games.
Every legal start mates under every permitted choice/reply. All six full
graphs match the pre-naming baseline after only declared title substitutions.
All-method board-history checks find zero third-occurrence paths on either
turn. The current quarter-board document comparisons, continuations and
their controls, phase exits, skipped conditions, move-choice markers,
finishing tables and corner/terminal-choice checks pass.

Three tooling failures remain, so the overall result is not green:

- Rust formatting fails in two controller files and `tests/quarter_quick.rs`,
  reproduced under both Ubuntu/WSL and native Windows.
- The dedicated quarter-board L1 checker calls an old repetition-context
  helper and raises `KeyError: 'ZB1'`.
- The tool advertised as the current knight rule checker still uses the
  retired band finish and fails its initial-phase comparison (`Mate` versus
  `ReachBand`). Its first failing FEN and raw assertion log are retained.

No checker logic or playing rule was changed to make these failures pass.
The skipped-condition checker was copied unchanged to permanent tools and
rerun successfully, avoiding a lasting dependency on correspondence.

The [permanent verification record](../../decisions/pre-release-verification-2026-10-26.md)
contains the complete results, exact identities, environment and raw logs.
The three repairs are stated in TASKS.md.
