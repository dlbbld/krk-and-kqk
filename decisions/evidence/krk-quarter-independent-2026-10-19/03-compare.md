# Compare only after the independent stages are frozen: KRK quarter-board

Do not open the author's source until the first reading, independent selector,
access record, measurement harness, results and games have been copied to a
retained snapshot with SHA-256 hashes. If a stage is incomplete, preserve that
fact; do not replace it with the author's measurements.

Now extract 03-author-source.zip into a separate comparison workspace. It is
the current committed project source, including the other modules required to
build it. The method to compare is src/krk/quarter.rs; the CLI is
krk_daniel --quarter. Keep the independent selector unchanged.

Build with cargo build --release --bins. Use krk_daniel --quarter for this
method. Compare every allowed White choice and legal Black reply, including
rule labels, priorities, phase/rule continuations, remembered targets and
mating-task interpretations. Compare equivalent states rather than requiring
identical memory layouts. Add comparison harnesses separately and record them.

Write comparison.md with agreements, concrete differences, FENs, rule reasons
and any proposed clarification. Preserve the original interpretation and result
even if they differ. Separate ambiguity in the written instructions from a
coding error, a measurement error or a difference in representation. Do not
silently repair either implementation. Update access.md with all new files,
tools and explanations received. Record source identities and hashes.

This comparison is a code-aware stage. Do not describe it as another fresh
instruction-only reading or as evidence from human learners.
