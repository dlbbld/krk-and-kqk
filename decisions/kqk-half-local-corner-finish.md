# KQK half-board: local restrictions and an explicit corner finish

2026-10-15. Development implementation of Daniel's requested phase zero and
checking-rule change. This supersedes the general restrictions in the
[earlier corner-condition adoption](kqk-half-corner-condition.md). It is not
an isolated publication review or evidence of human usability.

## Playing change

The [playing instructions](../docs/methods/kqk-half-board-method.md) now have
phase-zero Z1–Z6. Corner opposition takes priority and mates immediately.
Otherwise a queen at knight distance from a cornered Black king shifts one
square to the finishing post, then stays fixed while our king approaches its
finishing target outside the corner rectangle. The queen then mates on the
square diagonally next to the original corner.

For Ka8, Qc7 shifts to d7, our king reaches b6, and Qb7 mates. Qb6 instead
shifts to b5, our king reaches c7, and Qb7 mates. These positions and their
reflections have concrete posts and targets in the instruction table.

Daniel asked whether an occupied shift destination should lead to the same
finish or return to phase two. The implementation chooses his first route:
with Kd7/Qc7 against Ka8, play Qc6+, then Qb5, Kc7 and Qb7 mate. Every Black
reply is covered in four White moves. The alternative Qc1 followed by phase
two and the current ordinary instructions has a longest line of ten White
moves. This compares these two specified continuations, not optimal play
after Qc1 or a general efficiency claim about every position.

Daniel subsequently confirmed Qc6+ followed by Qb5 explicitly: every applicable
phase-zero condition should lead through to mate within that phase. Returning
to phase two would break that structure. This confirms the measured
implementation without changing its moves or continuations.

B1, FR1 and FF1 exclude queen destinations at knight distance from Black
when Black is already in a corner, before minimizing cage depth. B1 explicitly
returns to phase zero if Black's reply creates a corner-knight position.
There are 368 such reply edges in the complete graph. The other ordinary
rules retain their stated continuations; there is no general phase-result
check or general prohibition on king moves.

FR4/FF4 replace an ordinary checking destination at knight distance from any
board corner with the diagonal check one square farther from Black on the
same checking line. Thus Kd8/Qc6 against Kb8 uses Qb5+ instead of Qb6+ in file
play. The full-method result below includes all changed Black replies.

## Retained implementation and evidence

Exact measured source, model and adoption checker commit:
**c7b50e66e910952e9e7524cb69c98c638b649adc**.
Runtime source identity: **728a1a4437cf3515**.

The [adoption checker](../tools/checks/kqk_half_corner_adoption_check.py) and
[document model](../tools/checks/kqk_half_corner_model.py) compare every White
choice, rule label, startup state and nonterminal continuation. The model
uses python-chess and retained geometric candidate helpers without calling
the production controller or applying a general stalemate filter. Immediate
mate enumeration is confined to the expressly instructed Z1.

The [recorded results](evidence/kqk-half-local-corner-results.json) retain
the graph hashes, exact LF-normalized checker/dependency SHA-256 values,
execution environment and measured commit. At recording time the source
identity was reconstructed from that commit and every recorded dependency
hash was checked against its retained snapshot.

| Check | Result |
| --- | --- |
| Legal starts / starts mating under every choice and reply | 144,508 / 144,508 |
| Reachable position-and-method states | 202,964 |
| Choice, rule or continuation mismatches | 0 |
| Maximum White moves | 47 |
| Mean longest line over legal starts | 19.263957705 White moves |
| Initial Z1 entries / maximum White moves | 376 / 1 |
| Initial Z2 entries / maximum White moves | 448 / 9 |
| Initial blocked Z3 entries / maximum White moves | 8 / 4 |

Every remaining rule is used. Independent python-chess graph replay checks
every White move, complete Black replies, captures, stalemates and the
all-successor termination values. All reachable states have finite bounds.

Corner-opposition geometry was extracted to `board`; immediate KQK mate
enumeration was extracted to `kqk::position`. Both queen controllers use the
mechanics directly. The complete graph payloads and audits of KRK half-board,
KRK quarter-board and KQK cage-knight are exactly unchanged from the
[retained baseline](evidence/kqk-half-corner-condition-results.json).

Rust validation used Ubuntu/WSL, preserving Windows security settings:
71 Rust tests, formatting and Clippy with warnings denied passed. The existing
60 Python tests and the additional continuation-counting regression passed.
This does not claim execution of native Windows Rust binaries.

## Explicit continuations

The standing [continuation checker](../tools/checks/explicit_continuations_check.py)
was updated for B1's corner condition and Z2–Z5. Z5's exit is evaluated from
the actual king destination; B1's condition is evaluated after Black replies.
The previous B2 continuation remains an isolated negative control, with its
known 256 failures. New corner continuations remain current in that control.

The first negative-control run exposed a diagnostic counting defect: one B1
reply edge can lead to both FR and FF labels through free S3 selection.
Inverting the condition then reports two rule gaps for that one edge. The
checker now compares failed edges, counted once, against conditional edges,
and retains the separate per-rule gap counts. A regression test covers this
case. This changes the checker's counting, not the playing method.

The corrected checker and equivalent Z2 wording clarification are retained
at **18d3a65078d49b6a37acbeda2c8781c744b56d8c**. Runtime source is unchanged.
The [continuation evidence](evidence/kqk-half-local-corner-continuations.json)
records zero current-wording gaps across all four methods. Inverting the
conditions flags every one of 698,600 conditional edges, including 507,360
in the queen half-board graph. Its LF-normalized checker SHA-256 is
`0b9617212c5950a6c7e6f3009661ed7167052c1cb7cf824e1ef30a133f5094fe`.
This run is separate from the c7b50e6 adoption run; the latter accurately
keeps the earlier checker snapshot in its hash list. No cited source or
checker snapshot has been rewritten.

## Reproduce

Build the retained source with all release binaries. Then run:

```
python tools/checks/kqk_half_corner_adoption_check.py --binary-dir target/wsl-tests/release
python tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release
```

The adoption checker requires its measured source and dependencies to be
committed. It defaults to ignored `target/` output. The supplied evidence
names the exact snapshots that produced it; rerunning a later edited checker
produces a new checker identity.

Closest available king steps can take one more move than a shortest legal
route, as established in the [fixed-target investigation](kqk-corner-single-target.md).
The finish preserves all tied closest steps and keeps our king outside the
rectangle. Human practice and independent instruction-only review remain
outstanding.
