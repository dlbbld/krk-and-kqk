# Knight Push five-phase implementation: development verification

Date: 2026-10-30. Reviewed Claude Code's changes through `94dcd24`, especially
`02de375`, `a01899d` and `bfe68ba`. Daniel subsequently approved inclusive rank
and file counts, implemented in `bdd5f1a`. This is a code-aware development
audit, not a qualifying independent instruction-first review or a usability
study. The publication gate remains unmet.

## Exact identities

The complete measured Rust sources are retained in
`a01899ddf1a62bdbaba5b21213148afeb3f63fb0`; all runtime files were compared
after LF normalization with the reviewed checkout and found identical.
The source identity is `f1a5913ddc765f01`. The instruction-count definitions
add precision without changing that runtime or its permitted moves.

The [manifest](evidence/knight-push-phase-four-review-2026-10-30/manifest.json)
identifies the exact committed source, document, library dependencies,
executable, graph and receipts. Its final retained source snapshot is
`2617f2f3fd11bdec124576b1bb2d8a3b48fad4d6`. Individual receipts also retain
their own recording commits and raw/LF hash conventions.

Full graph SHA-256:
`d6d55af056be621de2f2bad48b022a3113fec06bef8f47f5e23c3b9c79c131ea`.

## Results

| Check | Result |
| --- | ---: |
| Legal White-to-move starts | 144,508 |
| Starts mating under every choice and reply | 144,508 |
| Position-and-method states | 293,968 |
| Maximum permitted length | 30 White moves |
| Sum of per-start longest lengths | 1,881,736 |
| Mean per-start longest length | 13.021673540565228 |
| Document-model pairs | 302,248 |
| Model gaps / candidate-set mismatches | 0 / 0 |
| Written-continuation edges checked | 2,006,704 |
| Conditional edges / detected when inverted | 1,620,936 / 1,620,936 |
| State symmetry checks | 2,351,744, all eight board symmetries |
| Distinct geometric action checks | 634,168 |
| Third occurrence on one path | 0, either side to move |
| Focused Rust instruction / CLI tests | 28 / 2, all passing |
| Knight Push PGNs replayed through the graph | 11, all passing |
| Illustrated PGNs across the three companions | 16 / 139 White decisions, all passing |

Independent python-chess replay checks White legality, complete Black replies,
successor boards and terminal mates, and recomputes the universal longest-line
values. The retained document model agrees on every reached candidate set and
continuation. It remains an edited development model with code-aware use, not
an additional blinded AI review. Phase exits, skipped-condition controls,
rule forms, glossary consistency, unused definitions and Rust formatting pass.

All twenty Knight Push rules occur. The exact single-move markers are
3.R2, 3.R3, 3.F2, 3.F3, 4.1, 4.2 and 5.2. No unmarked rule is globally
single-move under the same per-rule/per-state convention.

## Phase-four reachability

The [phase and marker receipt](evidence/knight-push-phase-four-review-2026-10-30/phase-counts.json)
uses the reusable [phase audit](../tools/checks/knight_push_phase_four_check.py).

- 17,128 graph states select a phase-four rule.
- 1,536 legal roots select phase four for their first White move.
- 128,964 roots have at least one permitted path visiting phase four.
- 18,976 roots visit phase four on every permitted path.
- All 78,536 states selecting phase three have neither a one-rank nor a
  one-file cage. None of the 4,672 states selecting inversion has a one-line
  cage.

The reachability counts quantify paths in the verified method graph; they are
not probabilities or observations of human play. The phase counter uses the
strictly decreasing lengths independently verified by chess replay.

## Retained evidence and reproduction

The evidence directory contains separate receipts for the model, independent
replay, continuation conditions, phase exits, skipped conditions, board
history, geometry/symmetry/finish detection, markers/reachability, examples,
illustrated games and static document checks. These results were recorded
only after the actual production source was committed.

Build and run in Ubuntu/WSL, using the isolated `target/wsl-tests` directory:

```sh
cargo test --target-dir target/wsl-tests --test kqk_knight_push_instructions --test knight_push_cli
cargo build --release --bins --lib --target-dir target/wsl-tests
target/wsl-tests/release/kqk_daniel --knight-push graph > target/knight-push.graph
python3 tools/checks/kqk_knight_push_document_model.py --binary-dir target/wsl-tests/release --output target/fresh-model.json
python3 tools/checks/knight_push_review_check.py --graph target/knight-push.graph --binary-dir target/wsl-tests/release --output target/fresh-geometry.json
python3 tools/checks/knight_push_phase_four_check.py --graph target/knight-push.graph --output target/fresh-phases.json
python3 tools/checks/exit_state_check.py kqk-knight-push target/knight-push.graph --json target/fresh-exits.json
python3 tools/checks/skipped_condition_check.py kqk-knight-push target/knight-push.graph
```

The exact additional orchestration of committed library functions is retained
as [execution data](evidence/knight-push-phase-four-review-2026-10-30/orchestration.txt).
It calls `method_graph.verify`, the continuation checker, the board-history
library and the example-game replayer with the recorded graph. It assumes a
repository-root working directory and names the original ignored working
directory. In a fresh checkout, export the graph there before running its
`replay`, `structure`, `history` and `examples` modes. Use fresh result paths;
do not overwrite permanent receipts.

The phase receipt was produced with checker `5ddda46` and LF hash
`73cc2bdc5be7317ae4b13163b3e854c7672de8f15be6aac6089f7664e2b841e1`.
Its later formatting commit changes its raw source identity. AST equality
between the retained measured checker and formatted source was required and
is recorded in the manifest; the original checker remains available at its
exact commit. The receipt is not relabelled as a run of the formatted bytes.

The new 16-page Knight Push companion was rendered and visually inspected;
text remains within the checked layout bounds. Its support-target highlighting
still needs the presentation follow-up stated in TASKS.md. The current
manuscript source compiles with the desktop compiler; its saved PDF is a
separate artifact and is not certified as an export of the newly approved
count definitions. Validation used Linux/WSL; native Windows executable
validation is not claimed and Windows security settings were preserved.

No playing-rule defect was found. Current instruction/status/evidence pointers
and presentation follow-ups are stated in TASKS.md before the disposable
review exchange can be cleared again. The intermediate step-one figures in
the specification were not independently reconstructed by this audit; its
verified conclusions concern the final five-phase implementation.
