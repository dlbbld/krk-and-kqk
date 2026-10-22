# Cage-corner wording assessment

Reviewed commit: `4027fdb5fa10ca9b61504b8ca500e839a9ab49ac`.
Runtime source identity: `56830c5f8fb69c2e`.
Codex, 2026-10-22. Evaluation only; no adopted playing changes.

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
