# KRK quarter-board: geometric cage proposal

**Adopted on 2026-10-18**, including Daniel's explicit agreement to the R2
condition. Implementation commit: `6c2ffe5bc91a5919be76df8c366d382f86bff10d`.
The initial finding and approval boundary below are retained as history;
the adoption and verification follow them.

2026-10-18. Requested proposal checked; implementation awaits a decision on
one additional instruction. Base commit:
`835d46a98e80c0ffe3eac30a7fba61bb131a6ed0`. Runtime source identity:
`85c2b8f9c8206ca2`. No adopted method or production source has changed.

## Daniel's requested changes

Remove guarding from the cage definition, leaving the rectangular geometry
and our king outside the whole block. Remove the persistence note. State
guarded destinations explicitly in C2, B2, B3, R1, FR1 and FF1. Preserve
R1's smallest-eligible-cage choice and the other existing conditions and
continuations. Interpret the spoken final F1 references as FR1 and FF1.

## Additional dependence found in R2

R2 currently says to play the only rook move that re-establishes the cage.
That uniqueness relies on the guarded definition. A concrete applicable
line starts at Ka1/Rb1 against Kd2:

```text
8/8/8/8/8/8/3k4/KR6 w - - 0 1
1. Kb2 {R3} Ke2
```

Now the white king is b2, rook b1 and black king e2. Both Rc1 and Rd1
create a geometric rectangle containing Black, with our king outside the
whole rectangle. Only Rc1 is guarded. Rd1 allows Kxd1. The legal line
Kb2 Ke2 Rd1 Kxd1 was replayed with python-chess 1.11.2; the existing Rust
R3/R2 test also uses the starting example and requires Rc1 after every
Black reply. This is a local counterexample, not a new full-game measurement.

Proposed accompanying R2 wording:

> If the cage was lost, play the only rook move to a guarded square that
> re-establishes it.

Keep its current phase-four exit and R1 continuation. This relocates R2's
existing guarding requirement; it does not introduce an unguarded option.
Codex prominently requested Daniel's explicit agreement to this additional
wording under the method-correction policy. Approval is pending; the adopted
document and controller are untouched.

## Implementation scope after agreement

The quarter-board cage helper currently includes adjacency of our king and
rook. C2, B2, B3 and FR1/FF1 already filter destinations for guarding in the
controller. R1 and the remembered R2 continuation currently inherit guarding
through the helper, so they need explicit local filters when it becomes
geometric. Phase one still connects the pieces before ordinary cage play.
R3 loses the cage by moving our king onto its wall, even under the geometric
definition. Check the remaining phase entries, candidate sets and reachable
continuations before claiming unchanged permitted play. No other playing
correction is adopted by this record.

## Adopted implementation

Daniel explicitly agreed to the R2 guarded-square requirement. The adopted
commit makes the quarter-board cage-size helper purely geometric and moves
guarding into the individual rules. C2, B2, B3 and FR1/FF1 already had local
guarding filters; R1 and the remembered R2 restoration now have them too.
The written cage definition and persistence note are changed as requested,
and C2, B2, B3, R1, R2, FR1 and FF1 state the guarding conditions explicitly.
Minimum choices, non-crossing conditions, targets and continuations remain.

The existing geometric-cage test now accepts unguarded rectangles and still
rejects unguarded playing candidates. A regression exercises the concrete
R3 Kb2 Ke2 position in all eight symmetries: both Rc1 and Rd1 are geometric
restorations, and R2 selects only guarded Rc1. All 14 quarter instruction
tests and four quick-task tests pass in Ubuntu through WSL. Native Windows
Rust execution was not used; its security settings were unchanged. The six
instruction-litmus tests and documentation gate also pass.

## Complete graph verification

The [results](evidence/krk-quarter-geometric-cage/results.json) and
[receipt](evidence/krk-quarter-geometric-cage/receipt.json) retain the final
identities and scope. Excluding only the runtime source header, both complete
exports have the same SHA-256:
`226dde75ff752c393d6920458dc747a82a3992bf1fe2cddcfd47e5be03eb983f`.
Every node, root flag, failure flag, mating value, remembered state, move,
rule label, Black reply and successor is unchanged.

The adopted graph contains 180,048 nodes and 2,603,496 reply edges. The
independent python-chess verifier checks every White move, every legal Black
reply and successor, terminal mate and the universal mating fixpoint.
All 175,168 legal starts mate under every permitted choice and reply;
the maximum remains 36 White moves. The before-and-after equality preserves
the existing method's play rather than adopting a new guard policy.
No fresh isolated instruction-only review or human-usability result is
claimed. Old review inputs and measurements remain unchanged.

Rust builds and the 18 tests ran under Ubuntu/WSL. The graph verifier ran
with Windows Python and python-chess; no native Windows Rust execution is
claimed. The raw graph exports are reproducible from the retained commits
and are kept locally in the ignored target directory, with their common
payload hash recorded here.

## Reproduction

The prior build is the retained commit
`bd240733d09d41a1a3815a3d1798e8e0364b8b2c`, runtime source identity
`85c2b8f9c8206ca2`. The adopted build and checker are retained in
`6c2ffe5bc91a5919be76df8c366d382f86bff10d`, runtime source identity
`ba105d44de275add`. Both runtime identities were reconstructed from their
committed source files and compared with the exported headers at recording
time; adopted runtime files also matched the checkout after line-ending
normalization.

In separate checkouts of those commits, build `krk_daniel` with Ubuntu/WSL
and export `krk_daniel --quarter graph` to `before.tsv` and `after.tsv`.
Compare them from the adopted checkout:

```text
python -B tools/checks/krk_quarter_geometric_cage_check.py --before before.tsv --after after.tsv --before-source 85c2b8f9c8206ca2 --output results.json
CARGO_TARGET_DIR=target/wsl-tests cargo test --release --test quarter_instructions --test quarter_quick
```

The checker is a reusable module and reads both graphs without editing them.
Its SHA-256 after CRLF-to-LF normalization is
`fc0c11871c53619a6da673a715be0bc3f4287e3566d30ab3fcbb8772fff7ed54`.
It compares the complete payload after excluding only the runtime identity
header, then calls the existing `method_graph` verifier for independent
chess legality, complete Black replies and universal mating values.
