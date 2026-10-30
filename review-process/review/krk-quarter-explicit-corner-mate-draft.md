# Explicit corner-mate draft follow-up — 2026-10-30

Reviewed base: `bd0eaea`; production runtime identity `3fa5bf58e15d524e`.
Scope: Daniel's requested draft and local sequence check, not an adoption.

The proposed deterministic one-/three-move rook recipe succeeds in every
legal corner/opposition entry position, with the rook anywhere. The draft,
examples, historical comparison, focused evidence and pending routing decision
are retained in
[the draft record](../../decisions/krk-quarter-explicit-corner-mate-draft-2026-10-30.md).
Its checker is retained alongside that record in this commit.

**Method correction proposed!!!!!!** The broader initial condition does not
fix the startup-only routing problem: both previously recorded witnesses
begin with Black outside the corner. Agreement is requested to retain 1.1
and 2.1 as short calls to the explicit mating sequence rather than remove
them. No main instruction, controller or manuscript has been changed.
