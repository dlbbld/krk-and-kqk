# KQK forbidden cages and nearest-target king distance

Reviewed commit: `6219c9fd8f8fa62a4c43354794a1ece93eca425b`.
Runtime source identity: `320ea51b7eb3f581`.
Codex, 2026-10-23. Requested wording changes with unchanged allowed play.

## WD1 — Knight approach forbidden cages

Replace the valid-cage term with explicit forbidden cages of four or six
squares throughout the definitions, phase one, C1, K1/K2/F3 and explanations.
Quarter-board still forbids only six squares. This preserves the former >6
test, because both inclusive cage dimensions are at least two; the geometry
check confirms all 49 dimension pairs. Copying quarter-board's exclusion
unchanged would have altered knight approach play and was not done.

The helper is now `cage_excluding_forbidden`, with its predicate unchanged;
C1's displayed title is "Build a cage". Safety, priorities, corner retention
and continuations remain. The existing growth example now uses inclusive
14-to-18-square sizes instead of the old interior counts, as the definition
already requires. No compatibility aliases were added.

## WD2 — Quarter-board R3 uses ordinary king distance

R3 explicitly reduces king distance to the nearest shrink target; the special
route definition is removed, and R4 explicitly names king distance too. The
controller and document model use Chebyshev distance directly. Actual king
moves remain legal and outside the cage; R4 guards the same target.

Phase three has two shrink targets. The geometry checker compares the old
outside-cage route metric with the nearest ordinary distance for all 144
rectangles and 4,860 outside king placements, finding zero differences.
This concerns the nearest target, not a fixed target's route, and does not
promise a legal route onto a currently attacked target with Black fixed.

## WD3 — Complete regression and limits

All six complete graphs agree with baseline commit `0df1ead`, runtime
`3ec6f006d06486a0`. Apart from verified source/displayed-name headers, the only
normalization is the exact C1 title spelling change. Moves, replies, memory,
rule identifiers and stored values are unchanged. The source/checkers were
committed and verified before recording results; exact receipts and LF/raw
hash conventions are in `decisions/kqk-forbidden-cages-and-target-distance.md`
and `decisions/evidence/kqk-forbidden-cages-and-target-distance/`.

Native Windows release builds, 98 Rust tests, 57 Python tests, continuation
text checks, document gates and formatting pass. This is geometric and
implementation verification, not another blinded AI or human practice round.
The frozen independent inputs and prior measurements were not changed.
