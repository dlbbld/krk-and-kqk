# Quarter-board: R5 needs no target-distance comparison

Checked on 2026-10-13, source **`2fc49d89230d477f`**, after Daniel relayed
Claude Code's equal-distance finding. The finding is correct in **all 1,600
legal positions where current R5 is selected**: both shrink targets are at
king distance **two** from our king.

Every such position permits exactly two R5 king moves. Their move set is
also exactly the set of legal **orthogonal king steps that keep the rook
guarded**. Thus R5 could be expressed without any distance comparison:

> Move our king orthogonally to a square that guards the rook.

This equivalence applies after R1–R4 fail, in R5's scope. It is not a general
king instruction for every phase-three position. R3's target arrival and
R4's blocked-target detour remain distinct higher-priority rules.

The [checker](../tools/checks/krk_quarter_r5_equal_targets_check.py) independently enumerates
all legal guarded cages larger than one line, selects R5 from the current
coordinate model and compares the exact move sets, retaining both choices.
[Results](evidence/krk-quarter-r5-equal-targets-results.json) record the counts and
identities. Reproduce with:

```text
python ../tools/checks/krk_quarter_r5_equal_targets_check.py
```

This local finding preserves the already verified method's every move. It
does not compare human learning or blitz performance. The separate
[minimum-Manhattan research](krk-quarter-minimum-manhattan.md) also preserves
the same moves, replacing all three king rules with one minimum instruction.
The choice between the two presentations remains Daniel's decision.
Production instructions and implementation remain unchanged by this check.
