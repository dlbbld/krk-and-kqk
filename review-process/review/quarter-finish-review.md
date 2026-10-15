# Review: quarter-board final-cage split and King opposition

Reviewed commit: **f07f3bfb2f0b0f631e713b498ea4f554e4602d8f**.
Runtime source identity: **5bf96762309afaca**.
Reviewer: Codex. Date: 2026-10-15.

Scope: the FR2/FF2 final-target split, FR3/FF3 King opposition, FR4/FF4
Approach, their instruction text, implementation, tests, checkers and records
introduced since `b9d7ae8`. No production code or playing text was changed by
this review. The reviewer has seen project code; this is **not** the isolated
instruction-only review required for publication.

## Finding Q1 — P2: make the non-crossing restriction explicit in FR1/FF1

`docs/methods/krk-quarter-board-method.md`, FR1 at lines 159–162 and FF1 at
176–179, says to move along the rook's line towards Black, making the cage
smaller, without passing the final rook target. The implementation additionally
requires the rook to stay on the same side of Black's file/rank. The written
rules do not state that restriction explicitly. Interpreting "towards" as a
direction allows a guarded two-square step past Black's perpendicular line.

The new explanation's example demonstrates why this matters:

- White **Kc3/Rb2**, Black **Kc1**, White to move:
  `8/8/8/8/8/2K5/1R6/2k5 w - - 0 1`.
- This is a rank cage with target corner **h1**, final rook target **f2** and
  final king target **g3**. No phase-zero task intercepts this start.
- **Rd2** moves right along the rook's rank, initially towards Black's c-file,
  and stops before f2. It is legal, remains guarded by Kc3, leaves White outside
  the resulting cage and reduces cage size from **14 to 8** squares using this
  document's boundary-inclusive definition. Black has the legal reply Kb1.
- It also crosses Black's c-file, switching the cage to the a1 side despite the
  instruction that final targets stay fixed. The code rejects Rd2 for that
  reason and chooses **FR3 Kb3**, as the new explanation intends.

Thus the intended interpretation is recoverable, but selecting the correct rule
still depends on an unstated interpretation of "towards". Merely proving code
equivalence does not settle this language issue. The directional reading differs
from the controller in **24 reachable phase-four states**: 12 per axis, all
currently handled by King opposition. This ambiguity predates the split; the
new rule and its explanation make its consequence visible.

**Requested correction:** state locally in FR1 that the rook must not cross
Black's file, and in FF1 that it must not cross Black's rank. Retain the existing
final-target limit. This matches the code and avoids adding a general check for
the player. Update the example to make clear that its apparent rook shrink is
excluded by that local restriction. No runtime change is requested.

This is a wording/faithfulness finding, not evidence of a failure in the measured
Rust method, and not a claim that every reader necessarily takes the directional
reading. It should be resolved before accepting the written refinement as clear.

## Verified

With the explicit non-crossing interpretation, independently calculated legal
move sets agree with the runtime in **all 896 reachable phase-four states**:

| rule | rank states | file states | result |
| --- | ---: | ---: | --- |
| Shrink | 160 | 160 | one permitted move per state |
| Build the final cage | 8 | 8 | every move reaches the king target and final cage |
| King opposition | 20 | 20 | unique guarded move onto the rook's line; every move increases target distance |
| Approach | 260 | 260 | unique move, never onto the target; 180 nearer and 80 equal-distance steps per axis |

All final targets remain fixed after the allowed moves and every Black reply.
FR2/FF2 continue into the mating phase; FR1/FR3/FR4 and their file counterparts
remain in their own phase-four group. No additional generic phase-result check
is needed. Arrival at distance zero belongs only to the explicit FR2/FF2 rule,
so it is no longer hidden in "nearest" in the approach rule.

The complete graph equals the preceding graph after relabelling the split
rules. The other three methods' graphs are unchanged. KRK quarter-board still
mates from **175,168/175,168 legal starts** under every permitted choice and
reply, with maximum **36 White moves**. This verifies unchanged implemented
behaviour; it does not certify human usability or the wording disputed in Q1.

## Verification and reproduction

- Built release binaries and ran all **67 Rust tests** successfully under
  Ubuntu/WSL, using the separate `target/wsl-tests` directory. No native Windows
  executable validation is claimed.
- Reran `krk_quarter_king_opposition_check.py` and
  `explicit_continuations_check.py` with `--binary-dir target/wsl-tests/release`.
  Both fresh JSON results equal their saved permanent evidence in every field.
- The continuation checker passes all four methods. Its final-cage claims have
  zero errors: eight completing FR2 moves and eight FF2 moves; none of the
  FR3/FF3 or FR4/FF4 moves completes the final arrangement.
- Verified all four recorded checker hashes against their exact retained Git
  versions for both refinements; none was rewritten to match a later checker.
- All **60 Python tests** and the document dependency gate for **74 governing
  documents** pass; whitespace checks pass.

Focused review checker: `check_quarter_finish_review.py`, final version committed
at **854c3c0** before its result was recorded. It uses python-chess legality and
its own phase-four geometry and rule selection, without importing production
rule or cage helpers. Source files are checked against `f07f3bf`, and both the
checkout and binary runtime identities must match the reviewed identity.

The first version at `49d6e84` exposed Q1. The retained version evaluates both
the directional and non-crossing readings; it records their differences rather
than silently repairing the former. Run:

```
python review-process/review/check_quarter_finish_review.py
```

Result: `quarter-finish-results.json`. Normalized-LF checker SHA-256:
`ec4665b9866a47a5974dd042fa672b9ac916eb3fc6326090a5c996290d2893f2`.
Quarter-board graph payload SHA-256:
`226dde75ff752c393d6920458dc747a82a3992bf1fe2cddcfd47e5be03eb983f`.

The initial `a98d7c9` split was inspected and its historical checker/evidence
identities verified; that superseded intermediate build was not separately
rebuilt during this review. The current checks cover its retained effect in
the latest implementation. Extract any adopted correction and lasting evidence
before clearing this exchange.
