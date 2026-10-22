# Forbidden cages and ordinary nearest-target king distance

Adopted wording, 2026-10-23, requested by Daniel. The allowed play is unchanged.
Source commit: `6219c9fd8f8fa62a4c43354794a1ece93eca425b`.
Runtime source identity: `320ea51b7eb3f581`.

## Knight approach: forbidden cages replace valid cages

The knight approach method now defines forbidden cages as cages of four or
six squares, replacing the former requirement that a valid cage have more
than six squares. This differs deliberately from quarter-board, which forbids
only six-square cages. Copying that narrower exclusion would change the
knight approach method; no such change was requested or adopted.

For geometric cages each inclusive dimension is between two and eight.
The only possible sizes at most six are four and six. Consequently, excluding
those two sizes is exactly equivalent to the former greater-than-six test.
The checker verifies all 49 dimension pairs.

The definition, phase-one title/entry/result, C1, K1/K2/F3, final-cage wording
and related explanations use the forbidden-cage term. Safety, corner retention,
priorities and continuations are unchanged. The controller helper is named
`cage_excluding_forbidden`; its size predicate is unchanged. The displayed C1
title is now "C1 Build a cage", retaining the selecting rule C1. An enlargement
example's old interior counts were corrected to the already-defined inclusive
cage sizes: K a1/Q b2 against K d1, followed by Qc3, grows from 14 to 18 squares.

## Quarter-board R3: use ordinary king distance

R3 now explicitly reduces ordinary king distance to the nearest queen shrink
target. The special imagined-route definition is removed; R4 also explicitly
says king distance. Actual king destinations must still be legal and outside
the cage, and R4 continues guarding the same target. The controller and the
document model use ordinary Chebyshev distance directly.

Phase three has more than one interior rank and more than one interior file,
so both shrink targets exist. For an outside king, the minimum ordinary king
distance to these targets equals the minimum route distance with intermediate
squares outside the inclusive cage. The independent geometric calculation
checks all 144 such rectangles and all 4,860 outside king placements, finding
zero differences. Equality at every outside square preserves R3's entry and
every distance-reducing candidate, after the unchanged legality filter.

This concerns the **nearest** target, not an arbitrarily fixed target's route.
Nor does it promise a legal route onto a target with Black held fixed. For
Kc3/Qd5 against Kf6, e5 is the nearest target at king distance two but Black
attacks it. Distance is a criterion for the next legal outside king move;
the method does not require a current legal route all the way onto e5.

## Exact regression and retained identities

The baseline source is `0df1eaddfed3ea5ab9f13c2d2025a95a70fb3297`, runtime
`3ec6f006d06486a0`. The adopted source above was committed before recording its
results. Every source and checker dependency was checked against its commit;
both source commits remain reachable. No experiment patch is involved.

The complete graphs of all six variants agree: every node, move, reply,
continuation and stored value is identical. The only normalization beyond
verified source/displayed-method headers is the explicitly requested C1 title:
"C1 Build a valid cage" becomes "C1 Build a cage". The rule identifier remains
C1. No other label or graph field is normalized.

The reusable [graph fingerprint checker](../tools/checks/method_graph_fingerprint.py)
is recorded at each source commit. The baseline LF SHA-256 is
`6fb7c078994e26b9784d002e4cb60d78be6b49a946f7cff10a5ff7a053b20dec`;
the adopted version is `79764375d829aa5987ccdb1a838b56f3ab9b93158b77aa6232d0c475514eaf2a`.
Those versions differ only in the explanatory module docstring. Both expose
the exact title mapping in their output. Run each committed release build and
the checker with `--rename-label "C1 Build a valid cage" "C1 Build a cage"`,
writing new `--output` paths; use `--compare` with the baseline receipt for
the adopted run.

The [geometry checker](../tools/checks/kqk_wording_geometry_check.py) is committed
with the adopted source. Its LF SHA-256 is
`9eaf138d1122cdf8a0c493289363492024a51fec8303aa237be63967cf7a7410`.
Run it with `--output` to a new path. Its geometry functions call neither
playing controller; its wrapper verifies the source/checker commit identity.

Retained exact files and raw hashes:

| Receipt | Raw SHA-256 |
| --- | --- |
| [Before, CRLF](evidence/kqk-forbidden-cages-and-target-distance/before.json) | `dfcd42d4383fad60a30e423254ddd13a7611e7e2a242b3a001920a8b76d25d81` |
| [After, CRLF](evidence/kqk-forbidden-cages-and-target-distance/after.json) | `9d614a2fee2900b12a83427f93d32507f662aae2459a5606e293d753b045b9d3` |
| [Geometry, LF](evidence/kqk-forbidden-cages-and-target-distance/geometry.json) | `e824aff343bbe6a342b3ca7fe5b4bea1282cc29bddd225b1ef51081c871afd25` |

Local Git attributes preserve the exact receipt bytes. Dependency/checker
hashes inside the receipts explicitly use LF-normalized content. Native Windows
release builds, all 98 Rust tests, all 57 Python tests, continuation-text
checks, document gates and formatting pass. These are implementation and
geometric regression checks, not a new blinded AI or human usability review.
Frozen independent review inputs and measurements remain unmodified.
