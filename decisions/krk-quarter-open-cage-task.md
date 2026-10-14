# Quarter-board: any connecting cage and a complete mating task

Development adoption, 2026-10-12, following Daniel's decisions on review12.
Runtime source identity: **`79daf9b7af4e5813`**.

## Adopted instructions

C2 retains every rook move to a guarded square creating a cage. The player
does not compare areas to select the smallest cage. R1 still requires a
strictly smaller cage; its rule is unchanged.

Phase zero defines the mating task once: find a forced mate within three
White moves and complete it through checkmate. Q1–Q3 refer to that task.
C1 and B1 are named Corner opposition and say "If Q1 applies, follow Q1".
Calling Q1 completes its mating task; it does not continue through Q2/Q3 or
return to ordinary phases.

Every ordinary phase now states its Result. Phase Information is in the
explanations, in phase order. The connection/building bounds and piece
descriptions explicitly exclude their separate C1/B1 mating tasks. Detailed
continuations for the remaining ordinary rules are still a later task.

## Faithful implementation

The mating task permits every forced sequence within its original allowance,
including slower sequences than the shortest mate. `Play` records the
remaining White moves and reduces the allowance on each White turn. The
allowance never resets after Black replies. The whole task, including any
change to a different valid mating continuation, finishes within three White
moves. This resolves review12's reset-budget loop and its mismatch between
the written task and the former shortest-only implementation.

The [checker](../tools/checks/krk_quarter_open_cage_task_check.py) loads review12's independent
coordinate rules and replaces only C2's minimum filter and the mating task's
allowance. It compares every White move, complete Black reply set and remembered
successor with the native Rust graph, then independently recomputes all-successor
mating bounds. The [results](evidence/krk-quarter-open-cage-task-results.json) record
the exact source, executable, instruction and checker identities.

| Measurement | Result |
| --- | ---: |
| Mating / legal starts | 175,168 / 175,168 |
| Position-and-memory states | 180,048 |
| Permitted White choices | 531,016 |
| Reply edges | 2,617,336 |
| Maximum White moves | 33 |
| Mean longest permitted line per start | 24.262331019 |
| Complete mating task maximum | 3 |
| Ordinary connection / building maxima | 2 / 2 |
| Reduction / final-cage / finishing maxima | 27 / 12 / 2 |

All states resolve to finite mating bounds. No missing move, stalemate,
rook capture or repetition is allowed. The mean longest line increases from
23.828210632 by about 0.434 White moves for the combined changes. This is
an average of each start's longest permitted line, not measured human game length.

The removal of C2's filter matters in 22,600 states: 12,552 now permit two
different cage sizes, and 10,048 permit three. The player may choose any.

All **59 Rust tests** pass in Ubuntu/WSL using `target/wsl-tests`. The
mating-task tests independently compare every permitted choice and Black reply
with a retrograde tablebase for all 1,824 task-entry positions, carrying the
remaining allowance through the task. They also check an explicit slower
continuation and the controller's decreasing allowance. C2 fixtures cover
different cage sizes in all eight board symmetries. Native Windows release
compilation, formatting and Clippy with warnings denied pass. Windows security
settings were preserved; Rust test execution was validated under WSL.

This is historical evidence for source `79daf9b7af4e5813`, an intermediate
working tree not retained as an exact Git commit. The nearest combined adoption
is `3a06eab`, whose different source identity is not a reproduction of this
measurement. The evidence is retained, but its exact source cannot currently be
recovered from Git history. The relocated checker refuses other runtime sources;
its pin records scope and does not supply the missing snapshot.
For today's rules use `tests/evidence_harness.py` and
`krk_daniel --quarter audit`.

Commands recorded for the original working tree (not a currently available
historical checkout; the checkers were then under `review/`):

```text
cargo build --release --bins --offline
python review/krk_quarter_open_cage_task_check.py
cargo fmt --all --check
cargo clippy --all-targets --offline -- -D warnings
```

Run `cargo test --all-targets --offline --target-dir target/wsl-tests` under
Ubuntu/WSL if native Windows trust checks block local tests. This is technical
development verification, not completion of the publication gate.
