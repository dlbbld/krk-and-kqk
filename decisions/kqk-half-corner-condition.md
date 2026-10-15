# KQK half-board: the corner condition replaces the stalemate test

2026-10-15. Adopted at Daniel's request as development work. Publication review
and human practice remain pending.

Superseded later that day by the [local corner finish](kqk-half-local-corner-finish.md).
The instructions and measurements below describe this retained earlier build.

## Playing instruction

- **If Black's king is in a corner, never move our queen to a square at
  knight distance from it.**
- **If Black's king is in a corner and our queen is already at knight
  distance from it, do not play a king move prescribed by the rules.**

Apply these restrictions before minimizing cage depth or selecting the first
rule with candidates. If no candidates remain for a rule, try the next existing
rule. There is no general search for stalemate in the half-board controller.

Daniel asked for these two situations to be written separately after the
initial adoption. They express the same resulting-position restriction that
the measured implementation uses. This wording change leaves the runtime
and its evidence unchanged. He explicitly retains both playing instructions
in "How to perform the instructions" for now.

Daniel explicitly permitted this one geometric condition in the reading
guidance, replacing the earlier plan to express the replacement exclusively
through local rules. It governs the corner pattern directly; the player need
not enumerate Black's replies to decide whether a move would stalemate.

## Why both pieces

With White Ka1/Qc5 against Ka8, a queen move to c7 leaves the forbidden pattern.
It is excluded before selecting a smallest cage, so FR1 chooses Qe7.

With White Ka1/Qc7 against Ka8, the queen already covers all three escapes:
a7, b7 and b8. White has the move, so this is a legal starting position, not
yet a stalemate. **Kb2** would hand the turn to Black without changing those
attacks and would stalemate. The condition excludes that king move as well;
FR6 instead plays **Qh7**, allowing ...Kb8. A prohibition applying only to
queen destinations would miss this case.

Only corners trigger the condition. With White Ka1/Qc7 against Ke8, FR5's
Kb2 is permitted and Black has Kf8. The broader edge-wide alternative and the
queen quarter-board proposal are not adopted by this change.

## Implementation and evidence

Exact measured source and checker commit:
**d31b6ae40b31439137260413d141a382397d4783**.
Runtime source identity: **97db85163ea3b397**.

The controller replaces its general stalemate calculation with the corner and
knight-distance predicate. Its rule order, allowed axis choices and remembered
state are unchanged. The existing pure knight-distance helper was extracted
from the cage-knight controller into `board`; both queen controllers now use it
directly. No method calls another method's controller.

The permanent checker compares the new build with the complete graph payloads
recorded before this adoption, at source `5bf96762309afaca` (retained at
`f07f3bf`). The baseline record is
[the King-opposition result](evidence/krk-quarter-king-opposition-results.json),
which includes all four implemented methods.

For KQK half-board, all **194,492 states**, **144,508 legal starting positions**,
permitted moves, Black replies, labels, remembered axes and per-start longest
lines are identical. The payload SHA-256 remains
`113c6a4fc49d6eec8c28380870f607d20348af0503025f8499fdab5f69f81070`.
The other three methods' payloads and audit results are also unchanged,
including the cage-knight controller using the extracted helper.

The checker additionally compares every half-board move and continuation with
the retained, independently written stalemate-filtered Python model. It then
replays every move and every Black reply with python-chess and independently
recomputes the universal longest-line values. There are no gaps, stalemates,
queen captures or nonterminating permitted continuations: **144,508/144,508
starts mate, maximum 47 White moves**. This verifies this particular method's
rules, not a universal characterization of chess stalemate.

All **68 Rust tests** and **60 Python tests** pass. The regression tests retain
corner queen minimization and king-approach exclusion, and add the safe
noncorner-edge approach, each through all eight board symmetries. Formatting,
Clippy and the document dependency gate pass. Runtime validation uses Ubuntu/WSL
with its separate build directory; no native Windows execution is claimed.

## Reproduction

Use the measured source/checker commit above or a later documentation-only
descendant with those exact runtime and checker contents. The checker verifies
that the measured files are committed and the executable identities match.
It records normalized-LF hashes for itself and its dependencies.

```
wsl -d Ubuntu -- sh -lc 'cargo build --release --bins --target-dir target/wsl-tests'
python tools/checks/kqk_half_corner_condition_check.py --output target/kqk-half-corner-adoption.json
python tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release --output target/kqk-half-corner-continuations.json
```

Retained results:

- [Corner-condition equivalence and independent replay](evidence/kqk-half-corner-condition-results.json).
- [Explicit continuations](evidence/kqk-half-corner-condition-continuations.json).

The latter checker also passes for all four methods, including its conditional
branch negative controls and final-cage checks. These records do not rely on
the throwaway review exchange and do not satisfy the instruction-only
publication review or establish observed human usability.
