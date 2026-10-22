# Queen half/quarter preparation alignment

Reviewed instruction/controller/checker commit: `c1e0408`.
Runtime source identity: `4dcfaaa6a4cb8464`.
Before source: `98031ad`, runtime `fab13dcd5023f317`.
Codex, 2026-10-22. Requested alignment, including Daniel's explicit B2 clarification.

## QE1 — Exact shared wording and the agreed continuation difference

All three methods use the same empty-edge-line definition. B2's move wording
and B3/B4 match after substituting queen for rook. Both queen methods have
identical complete B2–B4 paragraphs. The queen-specific B2 cage test after
Black's reply is retained, as Daniel explicitly confirmed; KRK continues
with B1. The Kb1/Qd7 against Kc3, Qh3 Kb4 witness demonstrates why their
continuations differ. No continuation change is adopted.

KQK quarter-board now distinguishes B3 from B4. B3 moves to a corner when
not already in one; B4 moves to another corner. Both keep the B1 continuation.
The controller, 18-rule registry, author-side model, continuation tables and
implementation guide are aligned. Historical independent inputs remain frozen.

## QE2 — Complete play and independent geometry match

Every before/after graph record agrees after normalizing only source headers,
the half-board B2 title and quarter-board B3 labels on existing corner states.
Both graphs retain all 144,508 legal roots. Half-board retains 202,836 states,
maximum 47 and root sum 2,782,956. Quarter-board retains 293,128 states,
maximum 37 and root sum 2,244,404. All moves, replies, concrete successors,
method memory and root values agree.

Independent legality/geometry checks reproduce every B2–B4 move: half-board
168/272/16 selected states respectively, quarter-board 168/368/24. Static
checks enforce the shared definitions and requested wording equality. The
fresh marker snapshot confirms the same 61 instruction markers.

Both runtime identities were reconstructed from retained Git blobs and the
committed checker hash matched before recording permanent results. The source
was committed before measurement. Full graph exports are reproducible scratch
files, not represented as retained original reviewer evidence.

## QE3 — Validation and disposition

Native Windows builds and 31 relevant Rust tests pass, including a new B4
fixture checking both destinations and B1 memory in all eight orientations.
Eleven Python controls, both queen continuation text tables, formatting,
document/dependency and whitespace checks pass. Windows security is unchanged.
No fresh draw-history audit or blind independent reading is claimed.

Permanent evidence and reproduction are in `decisions/queen-edge-line-alignment.md`.
Standing guidance and open wording work are extracted to PROJECT_DNA and TASKS;
future instruction-only review of the 18-rule version needs a new packet.
