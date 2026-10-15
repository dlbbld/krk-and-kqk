# KQK quarter-board: fixed support and mating squares

Daniel requested this change and its publication on 2026-10-15. Publication
here means commit and push of the development draft.

## Requested change

Phase five no longer uses a target band or band distance. Keep the queen on
the cage lock square. T1 takes our king to an available destination outside
the inclusive rectangle with minimum king distance to the **support mating
square**, retaining all ties. Repeat until that square is reached. M1 then
moves the queen to the **mating square**, without searching among mates.
T2 and T3 are removed.

For a8 with Qd7, the support mating square is b6 and the mating square is b7.
With Qb5, they are c7 and b7. The method document gives all eight orientations.
The king guide c6 remains a construction square in phase four; it does not
replace the support mating square.

The quarter-board controller uses shared pure finishing coordinates and
outside-rectangle geometry, while keeping its own rule priorities and state.
The unused target-band function is removed from production geometry. The
existing corner-opposition shortcut and approved king step off a wall are
unchanged. No additional correction to the incomplete method was introduced.

## Exact source and reproduction

Measured source and checker commit:
`28015bc4c2f56515e7de3b4d0f920bd3da9b906f`.
Runtime source identity: `e36959685059f44d`.

Build and test under Ubuntu/WSL:

```text
cargo test --target-dir target/wsl-tests
cargo build --release --bins --target-dir target/wsl-tests
python tools/checks/kqk_quarter_draft_check.py
python tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release
```

The draft diagnostic compares the four other complete method graphs with the
retained fixed-square baseline, then independently replays the quarter-board
graph with python-chess, verifies every Black reply and recomputes all partial
universal mating bounds. Its successful completion does not mean the draft is
a complete method. Historical checker snapshots and results remain retained
in their original commits.

Rust tests cover the fixed support-before-queen sequence against both Black
positions in all eight orientations, and every permitted continuation from
all 832 corner-start positions. Their maximum is nine White moves. All 75
Rust tests, formatting and Clippy pass under Ubuntu/WSL. All 66 Python tests
pass using the WSL binary for the generated rook examples. Native Windows
execution was not validated.

The connection, building and handover failures already documented in the
quarter-board draft remain open. No new fallback, stalemate filter or playing
instruction was added to repair them. This remains development work requiring
further method decisions and publication review.

## Recorded outcome

[Full diagnostic and graph replay](evidence/kqk-quarter-fixed-finish-results.json)
confirms 144,508 legal starts, of which 142,340 universally mate and 2,168
remain unresolved because of the existing draft failures. The maximum among
universally mating starts is now 30 White moves. This is a partial bound,
not a bound for all starts.

No failure is attributed to T1 or M1. The same local failures remain:
128 C4 stalemate choices, 32 Build gaps, 32 AfterConnect gaps, and 24 stalemate
choices each in FR3 and FF3. The other four complete methods have identical
move graphs and audits to the retained baseline. Their
[explicit continuation checks](evidence/kqk-quarter-fixed-finish-continuations.json)
also pass. The quarter-board draft still requires further decisions on its
known earlier-phase gaps; publication of this change does not resolve them.
