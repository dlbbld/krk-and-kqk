# Shared uniqueness marker: requested adoption

Reviewed commit: `aba7344` on `kqk-half-and-quarter`.
Runtime source identity: `cb118d80c3a47924`, unchanged.
Codex, 2026-10-21. Presentation-only adaptation; no new graph measurement.

## UM1 — Markers replace the repeated notes

Each method now explains the asterisk once under How to perform the
instructions: "* When this instruction applies, it allows exactly one move."
The shared paragraph retains the reached-position scope and adds no player
check. Ordinary eligible rules have an escaped literal asterisk after their
bold title. No rule with tied choices or nonmoving phase/axis selection is
marked. The prior 56 repeated uniqueness paragraphs are removed.

## UM2 — Numbered steps are marked individually

As Daniel explicitly requested, KRK half-board Q1 and Q2 each have markers on
all three numbered steps. KRK quarter-board R3 has markers on both the king
step and the compulsory restoring rook step. Their rule titles have no extra
marker. This includes directly specified destinations whose uniqueness is
already evident; the earlier suggestion to omit such markers was not adopted.

There are 61 instruction markers: 20 in KRK half-board including the optional
switches, 16 in KRK quarter-board, four in cage-knight, 14 in KQK half-board
and seven in KQK quarter-board. The five shared explanations have one asterisk
each in addition to these instruction markers.

## UM3 — Checks and evidence scope

The updated checker verifies every marker against the retained complete graph
counts and unchanged runtime identity, including all eight numbered-step
placements. The original counts and their checker identity remain frozen;
the new formatting checker has LF SHA-256
`35aeeef8691297606433527225d03a5efb8e81f5c3cf545815f2bcbcfdb92c54`.
Its verification-only mode does not regenerate graphs or alter old evidence.

The continuation-text reader ignores escaped asterisks. Without that formatting
normalization, step-end markers would join sentences incorrectly during the
text audit; no playing continuation was changed to satisfy the checker.
All five current continuation tables agree. Removing the new legend/markers
and the old uniqueness notes restores every prior nonblank instruction line.
The three continuation-condition checks, six instruction-litmus checks,
document/dependency gate and whitespace check pass.

The final presentation and reproduction command are permanent in
`decisions/move-uniqueness-notes-2026-10-21.md` and PROJECT_DNA. Original
independent-review inputs, controllers and measurements remain unchanged.
This review adds no method correction or human-usability claim.
