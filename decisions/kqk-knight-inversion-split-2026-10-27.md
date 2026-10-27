# Knight approach: separate rank and file inversion instructions

Requested by Daniel on 2026-10-27. Development instruction and implementation
change, checked specifically without running the full method-check suite.

## Adopted instructions

- **F2 Invert from edge rank.** If the queen stands on an edge rank and
  Black's king is at knight distance, move the queen along its file to knight
  distance from Black's king. After any Black move, continue with F1.
- **F3 Invert from edge file.** If the queen stands on an edge file and
  Black's king is at knight distance, move the queen along its rank to knight
  distance from Black's king. After any Black move, continue with F1.

Both retain the unique-move marker. F1 keeps priority. Former F3 Follow is
now F4; former F4 King march is now F5. Their candidates and continuations are
unchanged. Current examples, controller labels, document-model rules and
continuation/condition tables use the new numbering. Historical records and
pinned experimental checkers retain their original numbering.

## Exact source

| Version | Git commit | Runtime source identity |
| --- | --- | --- |
| Before | `52ecec27a0be57af79c2c10ae4657770f0ea6ae3` | `e5e1c7a8734a6ce2` |
| Adopted implementation and tests | `34954ed806558311fb56ea91695701f6a25d3ba5` | `e79b392082d95dae` |

The adopted source was committed before permanent results were recorded.
At recording time both runtime identities were reconstructed from committed
source blobs and the adopted identity was required to match the checkout.
See [source-identity.json](evidence/kqk-knight-inversion-split-2026-10-27/source-identity.json).
Preserve these commits; do not squash or rebase them away.

## Focused verification

The committed test
`split_inversion_keeps_every_former_candidate_on_both_edge_axes` in
[kqk_instructions.rs](../tests/kqk_instructions.rs) enumerates legal
White-to-move boards. It checks every cage position satisfying the former
inversion condition after F1's corner priority. The test independently
reconstructs the former combined F2's candidate filters, then compares the
new literal rank/file rules with that complete candidate set.

All **1,152 edge-rank positions and 1,152 edge-file positions** agree. Each
supplies exactly one inversion move, uses the specified file/rank, and keeps
the continuation in phase three. No applicable position has the queen on
both an edge rank and an edge file. This verifies the split and its unique
move markers without recomputing whole-game graphs or mating bounds.

All 35 knight-approach instruction tests pass under Linux/WSL; the captured
[test log](evidence/kqk-knight-inversion-split-2026-10-27/instruction-tests.log)
contains the counts. The test file's SHA-256 over LF-normalized bytes is
`2a93ee931f6ea73e75d38e4d587432102af3d9ca8aad1b25024c4ef36c56969e`.
The three continuation-condition unit tests, static rule-form check, document
gate, Rust formatting and whitespace checks also pass. The rebuilt CLI lists
the five current F rules. This is Linux/WSL execution, not native Windows.

No new independent review, full live-check run, whole-game graph comparison,
draw-history audit or remeasurement of the mating bound is claimed.

## Reproduction

With the adopted source and test version, run under Linux/WSL:

```text
cargo test --release --test kqk_instructions --target-dir target/wsl-tests -- --nocapture
```

To run only the exhaustive split comparison, add its test name before
`--target-dir`. The other source files and ordinary rule candidates are
retained in the named commits for inspection.
