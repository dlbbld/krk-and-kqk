# Three-method example implementation

This records the source-review stage before harness execution. The subsequent
[current verification report](current-verification.md) supersedes its unrun
verification status.

The playing instructions remain the authority. Each method now has one readable
library implementation with named rules, short technical comments and complete
move sets. Development history, discarded controllers and alternative policies
have been removed from the implementation.

- **Half-board:** the complete P/CR/CF controller has moved from the measurement
  executable into `src/half.rs`. Game state holds the chosen axis and Q1's
  orientation/step. Optional switches and legal declines remain separate choices.
- **Quarter-board:** `src/quarter.rs` contains the current C/B/R/P/F phases and
  Quick classifier/search. The duplicate ordinary controller is gone. Startup
  Q1–Q3 and the repeated C/B Q1 check enter a remembered complete mating task.
- **KQK:** `src/kqk.rs` follows M1, F1, C1–C4 and K1–K2. Unstated cage and king-step
  preferences have been removed. Every permitted destination is returned.
- **Measurement:** executable entry points call one separate graph solver.
  Nodes contain both positions and method memory. All White choices and Black
  replies count; the longest continuation determines the value. Cycles,
  stalemates, captures and rule gaps count as failures.
- **Supporting tools:** current wrappers verify source identity, full producer
  output, legal replay and final mate. A complete graph checker independently
  verifies edge legality, every Black reply and all-successor maximum values.
  Obsolete policy and protocol tools/checks have been retired; their versions
  remain recoverable in Git.

The independent optimal-mate table is test support only. The method modules do
not use it. The half-board example generator's Q1 sequence is now the written
sequence: one line away from the kings' edge, then one square farther along that
line, then the final check. Historical PGNs were not regenerated.

## Remaining instruction interpretation

KQK F1 explicitly names Chebyshev distance but leaves a blocked approach
unspecified. The implementation currently keeps every nearest legal step
outside the cage, including ties and non-reducing detours. White Ke8/Qd7 with
Black Ka8 is a concrete blocked case: the target band is a6/b6/c6 and the legal
detour is Ke7. This interpretation has been sent to Daniel and remains
unconfirmed. The former shortest-path search is removed.

## Checks performed

- `cargo check --all-targets`: succeeds, with no warnings.
- Python source syntax: parsed without importing or executing the tools/tests.
- Source inspection against the instruction documents and command/API consumers.

No Rust tests, Python harnesses, chess programs, replay checks or measurements
were executed. The prepared checks are not claimed to pass. Historical
measurements, case inventories, run records and PGNs belong to their recorded
revisions; none has been restamped as evidence of this implementation. In
particular, the old KQK mean/maximum do not establish the expanded move sets.

See [the implementation guide](../docs/implementation.md) and the three method
modules for the publication-facing API and rule mapping.
