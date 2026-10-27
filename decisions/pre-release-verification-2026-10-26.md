# Full pre-release verification, 2026-10-26

Requested by Daniel as a technical rehearsal, without cutting a release.
The tested candidate is `36b4601264273dcb6d6576968004cbd03e3ba61c`, runtime
source identity `228c59ff10688b16`, with package version 0.4.0 unchanged.
No release version, tag, release pull request or GitHub release is created.
This is implementation verification, not learner certification.

## Outcome

**Completed; not all checks are green.** All scheduled checks ran. The full
Rust and Python suites, complete chess verification and current
quarter-board document comparisons pass. Formatting and two outdated
comparison tools fail, as detailed below. No failure in permitted chess
play was found; this does not turn the two failed comparisons into passes.

Passed checks include:

- `cargo check --all-targets`, release builds and strict Clippy;
- `cargo test --all-targets`: **103 tests**;
- the complete Python suite: **71 tests**;
- the complete evidence harness, including six full graph replays and
  **400 full games per variant, 2,400 total**;
- all six exhaustive audits, with zero failing starts;
- continuation checks and their negative controls, move-choice markers,
  finishing-table checks, queen half-board corner alignment and queen
  terminal-choice checks;
- both quarter-board document comparisons: zero discrepancies;
- phase-exit and skipped-condition checks across all five methods;
- all six baseline graph comparisons, allowing only declared title changes;
- complete-graph third-occurrence checks for both turns in all six variants;
- document, glossary and instruction-export gates.

| Method | Mating / legal starts | Reachable states | Mean longest line | Maximum White moves |
| --- | --- | --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 241,840 | 21.982188528 | 47 |
| KRK half-board, optional optimization | 175,168 / 175,168 | 241,040 | 16.770574534 | 31 |
| KRK quarter-board | 175,168 / 175,168 | 180,056 | 24.956932773 | 36 |
| KQK knight approach | 144,508 / 144,508 | 193,772 | 15.516566557 | 33 |
| KQK half-board | 144,508 / 144,508 | 202,852 | 19.258089518 | 47 |
| KQK quarter-board | 144,508 / 144,508 | 293,848 | 15.537492734 | 37 |

Lengths include every allowed White choice and legal Black reply, with each
start weighted once in the mean. They assume an initial halfmove clock of
zero and do not provide a guarantee from an already accumulated move clock.
The board-history checks found zero paths with a third occurrence, counting
White-turn and Black-turn positions separately and ignoring method memory.

## Failures found

1. **Rust formatting:** `cargo fmt --all -- --check` fails in
   `src/kqk/knight_approach.rs`, `src/krk/quarter.rs` and
   `tests/quarter_quick.rs`. The same failure is reproduced by the native
   Windows formatter. Neither check rewrites a file.
2. **Outdated dedicated L1 history checker:**
   `tools/checks/kqk_quarter_l1_check.py` calls the older
   `kqk_quarter_full_check.repetition_check`, whose continuation-context map
   does not recognize current startup rule `ZB1`. It raises
   `KeyError: 'ZB1'` before completing its current-graph check. This is not
   evidence that play fails. A separate complete-graph board-history run
   using `acyclic_board_history.py` passes for all six variants, including
   both turns, without any rule-label/context approximation.
3. **Outdated knight-approach comparison:** the tool named
   `tools/checks/kqk_current_rule_check.py` still compares against the
   retired band finish in `kqk_model.py`. Its first differing root is
   `8/8/8/8/8/8/4Q3/K5k1 w - - 0 1`: the controller enters `Mate`, while
   the old model requires `ReachBand`. It stops at that phase assertion;
   no successful current rule-model comparison is claimed for this tool.
   Its later assertions also refer to retained band-era measurements.

The verification request is kept separate from repairs: no method,
controller, test or checker logic is modified to obtain a passing result.
Open repairs are stated in TASKS.md. The skipped-condition checker is copied
unchanged into `tools/checks/skipped_condition_check.py` in commit `06e306f`
so lasting evidence does not depend on disposable correspondence. The
retained copy is hash-identical after LF normalization and passes all five
graphs again.

## Environment and identities

The candidate is checked out unchanged in an isolated Ubuntu/WSL clone at
`/home/danie/codex-verification/pre-release-36b4601`. Its builds use that
clone's own `target/`, preserving the primary checkout's native Windows
artifacts and Windows security settings. Rust tests and compiled-method
execution are Linux/WSL validation, not native Windows validation.

Tools: Rust/cargo 1.96.0, rustfmt 1.9.0-stable, Python 3.14.4 and
python-chess 1.11.2. The additional native formatting observation uses
Windows cargo 1.96.1 and rustfmt 1.9.0-stable. The evidence records exact
version output, executable hashes and source build IDs separately.

Every tracked candidate file is compared with its retained Git blob before
the main run, using LF normalization; its SHA-256 is recorded. The isolated
checkout is checked again for tracked modifications when collecting results.
The binaries report the expected runtime source identity.

The main and supplementary runners are retained in commit `9886643`, and
the complete-graph history runner in `dacfcc1`. They invoke the candidate's
committed tools and retain fresh results under its ignored `target/`.
Runner snapshots are separate from the measured candidate and its identity.
The source files, package configuration and five method documents remain
identical to the candidate throughout verification.

## Evidence

The [evidence manifest](evidence/pre-release-2026-10-26/manifest.json) lists
LF SHA-256 values for all retained runner snapshots, command logs, receipts
and metadata. Its SHA-256, for UTF-8/LF bytes, is
`bd2a4b2d69748d9a9f8bb4132e0b2e3bb6d4b4b870af3c403d00df62ad9bf2a7`.
The [recording-time identity check](evidence/pre-release-2026-10-26/recording-identity.json)
confirms that all 239 measured runtime, test, tool, glossary and method files
still match the candidate. The [main status](evidence/pre-release-2026-10-26/status.json)
records every command, exit status, duration and all candidate file hashes;
the [supplementary status](evidence/pre-release-2026-10-26/extra-status.json)
records the additional commands. The
[environment record](evidence/pre-release-2026-10-26/environment.json)
keeps tool versions, binary hashes and build IDs distinct.

Failures are retained in
[the formatting log](evidence/pre-release-2026-10-26/rust-format.log),
[the native formatting log](evidence/pre-release-2026-10-26/native-format.log),
[the L1 checker log](evidence/pre-release-2026-10-26/kqk-quarter-l1-history.log)
and [the knight comparison log](evidence/pre-release-2026-10-26/knight-rule-alignment.log).
The [knight diagnostic](evidence/pre-release-2026-10-26/knight-alignment-diagnostic.json)
exposes the values at the unmodified failed assertion; it adopts no alias or
repair. The [board-history receipt](evidence/pre-release-2026-10-26/all-method-board-history.json)
and [baseline comparison](evidence/pre-release-2026-10-26/baseline-graph-comparisons.json)
retain their exact graph hashes. The graphs themselves can be regenerated
from the named commits and are not added as large permanent artifacts.

## Coverage

The scheduled checks include every verification command in README.md:
all-target compiler and Rust tests, release binaries, the evidence harness,
formatting, strict Clippy, document gates and all six exhaustive audits.
The entire Python test suite is run in addition to the harness's selected
tests. Harness graph replay independently checks every exported White
choice, complete legal Black replies, successor board, terminal mate and
longest-line value; it also replays 400 complete games for each variant.

Additional checks cover explicit continuations and their negative controls,
move-choice markers, finishing tables, knight rule alignment, both
quarter-board document models, queen half-board corner preparation, queen
terminal choices, phase exit states, skipped conditions and glossary/export
consistency. Historical experiments and pinned research revisions are not
reinterpreted as current release tests.

All six complete graphs are also compared with baseline `039ff2b`, allowing
only the display-title substitutions in the committed naming label map.
Every node and complete edge record must otherwise match. A separate
all-method board-history check uses the committed library's controls and
path checks to look for third occurrences on both turns. Board identity
excludes method memory; all positions have no castling or en-passant rights.
