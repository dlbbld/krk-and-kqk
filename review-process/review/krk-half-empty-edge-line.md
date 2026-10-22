# KRK half-board: empty edge line and B2

Adopted instruction/controller/checker commit:
`466fd36503f66a364489a86a2e990cea4c30c8b0`.
Runtime source identity: `fab13dcd5023f317`.
Before source: `7446596`, runtime `cb118d80c3a47924`.
Codex, 2026-10-22. Requested adaptation; no additional playing correction.

## EL1 — One defined term, explicit move availability

The words now define an empty edge line as rank 1, rank 8, the a-file or the
h-file with neither king standing on it. The non-edge examples are removed;
no extra corner-inclusion sentence is added. B2 uses this same term in its
title, premise and destination. It asks for an available unattacked rook move
and keeps the existing continuation with B1 after Black's reply.

The controller selects B2 only when such a move is available and drops its
separate corner exclusion. The displayed B2 title is aligned. Other methods
remain unchanged for the subsequent wording discussion.

## EL2 — Complete before/after play agrees

Every core and optional-switch graph record agrees after normalizing only
the runtime header and B2 title. This preserves roots, states, failures,
choices, replies, child memories and values. Both have 175,168 starts; maxima
remain 47 and 31 White moves respectively. Independent legality/geometry
checks reproduce all 8,224 White choices in 2,864 B2 states in each graph.
Every rook-in-corner state is already on an empty edge line, so the removed
corner condition did not distinguish legal play.

The committed source and checker identities were reconstructed before the
permanent evidence was recorded. All nine relevant Rust tests, nine Python
instruction/continuation checks, formatting, document/dependency and whitespace
checks pass. Native Windows execution succeeded with security settings intact.
The refreshed six-graph marker snapshot preserves every rule distribution
and marker at the new source identity. Original evidence remains frozen.

## EL3 — Genuine instruction gaps must fail explicitly

Daniel's strengthened requirement is in the future initial-review template,
publication policy and PROJECT_DNA. A genuine gap must be reported with the
affected rule and position; disclosing an invented repair does not make it
part of the method. Preserve partial code rather than filling the missing
instruction or turning the failure into ordinary rule inapplicability.
No original input packet or received reviewer artifact is changed.

Full evidence, identities, scope and reproduction are permanent in
`decisions/krk-half-empty-edge-line.md`; open wording work remains in TASKS.
No fresh blind review, human usability claim or separate draw-history audit
is implied by this graph-equivalence check.
