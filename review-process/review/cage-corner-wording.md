# Cage-corner wording assessment

Reviewed commit: `062e2045ef0eca78448760e811e420bfa2c56842`.
Runtime source identity: `3ec6f006d06486a0`.
Codex, 2026-10-22. Initial assessment at `4027fdb`, followed by the
decisions and equivalent wording adoption below; production play is unchanged.

## CC1 — KRK quarter FR1 and FF1

Recommend replacing their Black-line crossing phrase with "retaining the
one-line cage with the same corner". Existing smaller-cage, guarded-square,
towards-Black, farthest-move and final-rook-target conditions remain.
Corner equality expresses the current strict same-side geometry. This
does not remove "without passing the final rook target".

## CC2 — Other occurrences

KRK quarter R1, KQK quarter phase-two entry/A1 and R2, and cage-knight
K1/K2/F3 also contain crossing conditions. The same-corner formulation
fits those conditions, but their cages need not be one-line. Keep "valid"
for cage-knight; F3 need not shrink. Keep all other filters and priorities.
Neither half-board method has a corresponding instruction-level condition.
KQK quarter L1/L2 already use the approved same-corner wording.

## CC3 — Basis and limits

This is a definition-and-source review, not a new exhaustive measurement.
For two cages, matching corners is equivalent to matching the signs of
both Black-minus-piece coordinates; reaching a Black line destroys the
cage and crossing changes its corner. The comparison is before/after
White's move and adds no stored corner or changed continuation timing.
The lasting assessment is in `decisions/cage-corner-wording-assessment.md`,
and TASKS states the complete pending adoption scope. No current A1
termination wording or production controller was changed.

## CC4 — Daniel's follow-up decision

Follow-up reviewed commit: `63a8de9`; runtime source identity remains
`56830c5f8fb69c2e`. On 2026-10-22 Daniel chose to retain the existing
Black-rank/file crossing wording in cage-knight K1/K2/F3, emphasizing the
queen's knight approach. The same-corner recommendation in CC2 is therefore
declined for those rules. Existing valid-cage conditions remain. The decision
is recorded in PROJECT_DNA and the permanent assessment, and TASKS excludes
these rules from the pending cage-based wording changes. No method text,
production controller or method name was changed.

## CC5 — Quarter-board adoption and reopened knight approach question

Daniel accepted the quarter-board recommendations. KRK quarter R1,
FR1/FF1, and KQK quarter phase-two entry/A1 and R2 now express their
boundary conditions through the retained cage corner, with the appropriate
one-line qualifier only in FR1/FF1. Related explanations are aligned.
Safety, exclusions, move selection, final-target limits and continuations
are preserved. The source identity is unchanged; the equivalence is the
geometric identity in CC3, not a new exhaustive play measurement.

All five methods' continuation-text checks, governing-document link and
exchange-dependency gates, and whitespace checks pass. The previously
requested method rename is separately committed as `e767c39`.

Daniel reopened alignment for the now-named KQK knight approach K1/K2/F3.
The recommendation is "keeping a valid cage with the same corner", because
the existing valid-cage check can express the boundary restriction while
knight distance or adjacency remains the main action. Their written rules
remain unchanged pending his decision. This supersedes CC4's implication
that the wording question is closed. A1's mating-ending wording is separate.

## CC6 — Knight approach alignment and filenames adopted

Daniel approved K1/K2/F3's same-corner wording and requested natural document
and source names. The instructions now keep a valid cage with the same corner,
preserving knight distance or adjacency, safety and all continuations. No
one-line restriction or shrink requirement is added. This resolves CC5's
pending knight approach question.

The files are `docs/methods/kqk-knight-approach-method.md` and
`src/kqk/knight_approach.rs`, with public module `kqk::knight_approach`.
Imports, source inventories, links and future packet builders are updated.
The displayed name and canonical selector use knight approach; `--cage-knight`
remains a CLI alias. Frozen independent artifacts and pinned historical
checker identities remain unchanged. The Rust controller body is identical
after excluding the changed opening documentation comment.

All six complete graph payloads match the pre-rename commit `2001a34`
exactly, excluding only verified source and displayed-method headers.
Runtime identities are respectively `56830c5f8fb69c2e` and
`a84dfd04a7870274`. Every node/edge byte, stored length and continuation
remains in the comparison. Exact committed checker/source identities and
raw CRLF snapshots are retained under
`decisions/evidence/kqk-knight-approach-alignment/`, with the explanation in
`decisions/cage-corner-wording-assessment.md`. The raw snapshots' Git blobs
were checked against their recorded hashes; local attributes preserve CRLF.

Validation: 98 native Windows Rust tests, 57 Python tests, release builds,
formatting, document gates, continuation text and renamed packet-builder
smoke test pass. New/default/old CLI selection agrees on identity, labels
and legal samples. No WSL fallback was needed. This verifies unchanged
implementation behavior, not a new blinded review of the revised wording.
A1's pending explicit mating ending is outside this adoption.

## CC7 — Remove the unrequested CLI alias

Daniel rejected the assistant-added compatibility alias. Only
`--knight-approach` is now an explicit selector for this method; the old
`--cage-knight` is rejected. Current README/help and live checkers use the
new name. PROJECT_DNA records that development renames should not acquire
compatibility aliases unless requested. This supersedes CC6's alias choice.

Native release builds, formatting, nine checker-library tests and document
gates pass. CLI checks verify default/new selection agrees on source identity,
labels and legal sample moves; the removed selector fails and is absent
from help. There is no playing-controller change or new full graph run.
The earlier retained snapshots continue to identify their exact historical
trees. The permanent assessment records this follow-up and its source identity.
