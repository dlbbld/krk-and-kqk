# KQK fixed support and mating squares

Adopted at Daniel's request, 2026-10-15. Development work; publication review
and human practice remain pending.

## Decision

The half-board document uses **cage lock square**, **support mating square**
and **mating square** consistently for its corner finish. Its ordinary phase-three
king target is now the **king approach square**. Review K1's explanation now
starts with Ka1/Qc7 v Ka8 and Z2 Qd7. K2's FR2 example explicitly follows
Ka1/Qa5 v Kb8, FR1 Qb6+ Ka8 during rank play. These corrections do not change
half-board play.

In cage-knight, replace the three-square target band and its distance with one
support mating square. T1 chooses every available king destination outside the
inclusive cage with minimum king distance to that square. Repeat until it is
reached. M1 then moves the queen to the mating square, the diagonal neighbour
of the corner, without searching for mate. T2/T3 are removed. With Qd7 at the
a8 corner, our king reaches b6 and the queen moves to b7. Daniel accepts the
extra move in exchange for the simpler finishing task.

Z1's separate startup mate-in-one shortcut remains unchanged. The unfinished
quarter-board draft retains its own existing finish. Only pure corner-relative
coordinates are newly shared between the half-board and cage-knight finishes;
their priorities and remembered state stay independent.

## Reproducible source and checks

Exact measured code and checker commit:
`05ba8cc672d36f637909f935819735159e9ed42a`.
Runtime source identity: `736926252dc46237`.
The evidence includes LF-normalized SHA-256 hashes of source and dependencies.
Later documentation wrapping does not change the measured runtime.

At that retained commit, build the release binaries, then run:

```text
python tools/checks/kqk_fixed_finish_check.py
python tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release
```

The first checker layers the new finish over the retained Python preparation
model. Every state's rule, complete move set, startup memory and successor
phase must agree with the controller. It then independently replays the graph
with python-chess, verifies all Black replies and recomputes the universal
longest-line values. It is an implementation check with code access, not a blind
publication review.

Results: [full check](evidence/kqk-fixed-finish-results.json),
[continuations](evidence/kqk-fixed-finish-continuations.json),
[graph comparisons](evidence/kqk-fixed-finish-regressions.json).

| Check | Result |
| --- | ---: |
| Controller states compared | 193,772 |
| Rule, move-set or continuation mismatches | 0 |
| Legal starts universally mating | 144,508 / 144,508 |
| Maximum White moves | 33 |
| Mean of per-start longest lines | 15.516843358 |
| Final-cage finish, including M1 | at most 8 White moves |
| M1 | 1 White move |

The preceding band finish had maximum 32 White moves. The new phase four
uses at most seven king moves, followed by M1. Every one of the thirteen
remaining playing rules occurs. Every explicit continuation check passes for
the four complete methods; inverted conditions still fail as negative controls.

The rook graph payload hashes equal the retained baselines in
[the earlier verification](evidence/kqk-half-local-corner-results.json).
For half-board, export `kqk_daniel --half graph`, remove its first source-header
line, and replace only `Z5 Reach the support mating square` with
`Z5 Approach the corner target` before SHA-256 hashing. The result is the exact
previous payload hash
`75d828e43ff9a9c25d2ec3b73c5b62ff40497d9e8735890105123b7a1594174a`.
Thus choices, continuations and all values are unchanged.

The quarter-board draft payload is unchanged at
`1d5e1b47365a5af5fbb10032678dd2722310e33012be60aab2abc6a77a94ce85`,
compared with the local export from retained commit
`824ce9a10ac493c6ea11d8e881db8e6e3a809010`. Reconstructing that commit's
runtime digest confirms `620f59a8fc39ef3c`. Reproduce this comparison by
exporting `kqk_daniel --quarter graph` from each build and hashing everything
after the first header line, using LF bytes. This equality preserves the draft's
known failures; it does not certify that draft as complete.

Validation: 74 Rust tests, formatting and Clippy pass under Ubuntu/WSL;
66 Python tests pass there with the example generator pointed at the WSL
release binary. Both updated document games follow the phase-aware model and
end in legal mate. Native Windows execution was not validated.

## Still open

Half-board review K4 remains: state the domain where the king approach square
exists, resolve the undefined “queen boundary” wording and the limited use of
“final cage”, and remove development history from the learner explanations.
These remain in TASKS.md. No additional playing-rule correction was needed or
introduced for this adoption.
