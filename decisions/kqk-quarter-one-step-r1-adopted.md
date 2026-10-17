# KQK quarter-board: adopted one-square R1

2026-10-17. Daniel adopted the previously isolated one-square R1 proposal.
The queen creates the smallest eligible one-line cage with one square along
its rank, file or diagonal. Forbidden cages remain excluded; ties, rule
priority and continuations are unchanged. No additional playing correction
was needed.

## Retained source and evidence

Exact instructions, implementation and current checkers:
`51457fe4656e56fcef46d27b9a8fc071ccafe156`.
Runtime source identity: `1c5cf604a50dbbf1`, identical to the earlier
[isolated experiment](kqk-quarter-b2-and-one-step-r1.md).

The [results](evidence/kqk-quarter-one-step-r1-adopted.json) retain the
controller audit, document-model comparison, explicit-continuation check,
full written-method replay and environment versions. Each recorded input
hash was checked against its exact committed snapshot before recording.
Raw checker hashes use LF-normalized bytes. Earlier records retain their
original source identities, measurements and experimental status.

## Results

All 144,508 legal White-to-move starts mate under every permitted candidate
and Black reply, with initial half-move clock zero. The maximum is
**37 White moves**, with half-move clock at most 73 at mate. The controller's
mean per-start longest line is 15.531347745 White moves.

All 293,128 controller states agree with the separate document model's rule
and complete candidate set. The continuation check reports no gaps or
incorrect edges. The full written-method checker uses 182,444 states with
its more compact continuation representation; it finds no move gaps,
stalemates, queen captures, non-mating endings or non-terminating branches.
Its separate history audit finds no path permitting threefold repetition
on either turn. A [longest replay](evidence/kqk-quarter-one-step-r1-longest.pgn)
is retained.

The focused regression rejects the former R1 Qg5 from Ka1/Qd2 against Kh3,
which crossed Black's third rank. The new selector supplies R2 Qe2 instead.
Existing tests retain the diagonal one-step finish in all eight orientations.
All Rust tests and Clippy pass under Ubuntu/WSL. Native Windows Rust execution
was not used. These are implementation and mathematical checks, not evidence
of human usability or an isolated publication review.

## Reproduction

Check out the exact retained commit. Build release binaries and examples
under Ubuntu/WSL with `CARGO_TARGET_DIR=target/wsl-tests`. Run
`target/wsl-tests/release/kqk_daniel --quarter audit` and export its `--quarter
graph`. Export `examples/kqk_quarter_reduction` and `examples/kqk_quarter_finish`
to the filenames specified by `tools/checks/kqk_quarter_full_check.py`, then
run that checker with UTF-8 Python and python-chess.

For the independent controller comparison, load the finishing table from the
retained method document with `kqk_quarter_document_model.finish_table`, assign
it to that module's `TABLE`, and call `compare` on the exported graph. Check
the same graph with `explicit_continuations_check.read_graph` and `gaps`, and
check the document's continuations with `text_problems`. All these functions
and measured input hashes belong to the retained commit above.
