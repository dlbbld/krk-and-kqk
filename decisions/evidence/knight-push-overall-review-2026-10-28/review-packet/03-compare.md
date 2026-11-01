# Compare after freezing the independent stages: KQK knight push

Do not open the author's source until the initial reading, independent selector,
access record, measurement harness, results, logs and games are retained in
separate snapshots with SHA-256 hashes. Preserve any incompleteness or failure;
do not replace an independent result with the author's result.

Then extract 03-author-source.zip into a separate comparison workspace. It
contains the committed production source and modules required to build it.
The controller to compare is src/kqk/knight_push.rs; the CLI is kqk_daniel --knight-push.
Build with cargo build --release --bins. On Windows, if Smart App Control
blocks executable validation, preserve security settings and use Ubuntu/WSL
with a separate CARGO_TARGET_DIR, reporting that environment accurately.

Compare every allowed White candidate and legal Black reply, priorities,
phase/rule continuations, target/other memory and any delegated mating task.
Compare equivalent states rather than identical memory layouts. Keep the
independent selector unchanged; add comparison harnesses separately.

A complete-equivalence verdict needs coverage from every legal start through
every reachable paired state: each candidate set, each Black reply and each
successor memory. Compare per-start longest lines L(s) when both sides have
them. Equal aggregate counts, maxima or means do not establish equivalence.
A comparison of roots, samples or a subset keeps that stated scope and is
not a complete-equivalence verdict.

Also write two machine-readable files, and base any equivalence verdict on them:

- comparison-states.jsonl: one JSON record per paired state reached from any
  legal start, with the FEN, side to move, both implementations' memories,
  both sorted candidate sets (White) or the legal replies (Black), each
  successor's paired memory, and whether everything matched. If the full file
  would be impractically large, write every mismatching record and a
  reproducible command that regenerates the full file, and say so.
- comparison-summary.json: starts, paired states, compared White candidate
  sets, Black replies and successor memories, and the number of mismatches
  of each kind, with the harness's SHA-256 and the command that produced it.

Write comparison.md with agreements, concrete differences, FENs and rule reasons.
State which counts in comparison-summary.json support each verdict. Without
those files, or with any compared item missing, do not give a
complete-equivalence verdict.
Separate prose ambiguity from code errors, measurement errors and representation
differences. Preserve the original reading and results; do not silently repair
either implementation. Supply a dated access addendum listing every new input,
tool, explanation and source identity. This is a code-aware stage, not another
blind reading or evidence of human learners.
