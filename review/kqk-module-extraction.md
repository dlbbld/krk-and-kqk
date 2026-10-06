# KQK module extraction

The current KQK playing code is in `src/kqk.rs`, linked to its authoritative
instructions in `docs/kqk-cage-knight-method.md`.

| File | Responsibility |
| --- | --- |
| `src/kqk.rs` | Current permitted-move selector, deterministic game selector and method helpers |
| `src/kqk/position.rs` | Queen attacks, legality, legal moves and FEN conversion |
| `src/kqk/instrumentation.rs` | Rule observations, diagnostic controls and counters |
| `src/bin/kqk_daniel.rs` | Executable entry point and source identity |
| `src/bin/kqk_daniel/cli.rs` | Command-line parsing and dispatch |
| `src/bin/kqk_daniel/commands.rs` | Work performed by individual commands |
| `src/bin/kqk_daniel/measurements.rs` | Exact solvers, measurements and game output |
| `src/bin/kqk_daniel/variants.rs` | Alternative policies for diagnostic commands |
| `src/bin/kqk_daniel/tests.rs` | Existing unit tests |

The KQK implementation depends only on material-neutral board operations;
it does not depend on either rook method or the KRK core. Existing command
names, diagnostic control defaults and selectors are retained.

Development-history comments have been removed from the extracted KQK files,
`src/half.rs`, `src/quarter.rs` and the library header. Comments describe file
responsibilities, API contracts or technical details. The instruction documents
remain the method descriptions. Method revisions and measurements belong in
review records, not source comments.

The fixed KQK source-identity list now covers all nine runtime source files,
including command support modules, in the same order in Rust and the two
Python consumers. Test-only source is excluded. Dependency and language guards
have been updated for the new paths; those guards have not been executed.

Validation is limited to static source comparison and compilation:

- All 107 moved items and all 58 command bodies match the original source after
  accounting for visibility, the crate-relative path to the same FEN helper,
  comments and standard formatting. Both existing test bodies are preserved.
- The executable tokens in the half-board and quarter-board comment cleanup
  are unchanged, apart from removing a date/author suffix from one diagnostic
  label. The ordinary quarter instruction logic is unchanged.
- `cargo check --all-targets` succeeds. It compiles the test targets without
  executing them. Existing unused-code warnings remain.
- The edited Python files parse, and source-list paths/order agree by static
  inspection. The Git whitespace check passes.

No tests, harnesses, chess commands, replay validators or measurements were
run. Published PGNs retain their previous source identities and have not been
regenerated or restamped. Existing exhaustive figures are prior evidence;
this extraction does not claim a new exhaustive result.
