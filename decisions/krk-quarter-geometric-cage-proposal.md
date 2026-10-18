# KRK quarter-board: geometric cage proposal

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
