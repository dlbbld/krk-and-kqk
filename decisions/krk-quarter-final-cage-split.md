# KRK quarter-board: split the phase-four king rule

2026-10-15. Daniel's design. This is development work and does not pass the
publication gate.

## Change

Phase four had one king rule, FR2/FF2 "Position the king": move to the square
nearest the final king target among the squares that guard the rook and lie
outside the cage. Its continuation needed a condition: proceed to phase five if
the final cage now stands, otherwise continue with FR1/FF1. "Nearest the final
king target" also read naturally as "next to it", although the target itself,
at king distance zero, is the nearest square.

The rule is now two:

- **FR2/FF2 Build the final cage.** If the rook is on the final rook target and
  our king can move onto the final king target, do so. Then after any Black
  move, proceed to phase five.
- **FR3/FF3 Approach.** The former rule, unchanged. Then after any Black move,
  continue with FR1/FF1.

Neither continuation needs a condition any more. Reaching the target is its own
rule.

## Why FR2 names the rook

Without the rook condition, FR2 would be wrong in 8 of the 576 states where the
former king rule applied (4 per axis). Example: White Kc3, Rd2, Black Kc1, with
target corner a1, final rook target c2 and final king target b3.

- The rook cannot reach c2: Black stands on the c-file, so Rc2 leaves no cage,
  and FR1 does not apply.
- Kb3 is legal, but from b3 our king no longer guards the rook on d2. There is
  no final cage.
- FR3 plays Kd3, a step away from b3 that keeps the rook guarded.

Daniel noted that this backward king step is an unnatural move, which even the
method's creator had overlooked. The explanations now show it.

## Result

The move sets are unchanged: only the labels of the former FR2/FF2 moves
differ.

- **FR2/FF2** supply the step onto the target in exactly the 16 states where
  the former rule already played it. That is 8 edges per axis.
- **FR3/FF3** make the former rule's move everywhere else: 400 edges per axis.
- Mapping both new labels back to the old one gives exactly the graph payload
  recorded before the change, `89208037…b334be88`.
- The other three methods' graphs are byte-identical.

The bounds are unchanged: 175,168 of 175,168 starts mate, the maximum is 36
White moves, and the mean of per-start longest lines is 24.956658750.

The continuation checker passes for all four methods. It now also verifies the
claim this split relies on: all 16 FR2/FF2 moves leave the final cage, and none
of the 800 FR3/FF3 moves does.

## Reproduction

- Source: commit `a98d7c9`. Runtime source identity `f5accd12f6d7093e`; it was
  `0fa00e1aa6006342` before.
- Equivalence checker: committed at `2646fd2`.
- Executed natively on macOS: `krk_daniel` SHA-256 `af26c787…3d5e8a6`,
  `kqk_daniel` SHA-256 `f114e92b…2c82a42`.

```
cargo build --release --bins
python3 tools/checks/krk_quarter_final_cage_split_check.py --output decisions/evidence/krk-quarter-final-cage-split-results.json
python3 tools/checks/explicit_continuations_check.py --output decisions/evidence/krk-quarter-final-cage-split-continuations.json
```

Checker SHA-256 values, UTF-8 with LF line endings:

- `krk_quarter_final_cage_split_check.py`: `4063885f39947574ac0172c49714287a8c4f10b3e08b8a7aed3161ef02aaae2a`
- `explicit_continuations_check.py`: `f28b9484d2768b2a79a2355f476233d8e8d39e4ca682b30330b3f7f7b209a250`

The equivalence checker compares against the payloads recorded in
[explicit-continuations-results.json](evidence/explicit-continuations-results.json),
which stays the evidence for the build before the split. The results are in
[the equivalence result](evidence/krk-quarter-final-cage-split-results.json)
and [the continuation result](evidence/krk-quarter-final-cage-split-continuations.json).
All 67 Rust tests and 60 Python tests pass, and formatting and Clippy are
clean.
