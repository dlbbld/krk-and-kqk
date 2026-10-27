# KRK quarter-board R2: identify the corner from the current board

Approved by Daniel on 2026-10-26. R2's second step now reads:

> After Black's reply, identify the corner on Black's side of both the
> rook's rank and file. Move the rook to a square guarded by our king
> that restores the rook quarter cage at that corner.

The player identifies the corner after Black replies, rather than remembering
it from before the king step. R2 remains a committed two-move manoeuvre;
complete its rook step before returning to the reduction rules. Its
after-rook continuation is unchanged. No explanation section was edited.

The controller likewise computes the corner from the current rook and Black
king, then explicitly restricts the restoring move to that corner. It retains
the pending-step flag and stores no corner. On constructed pending-step
states, it no longer accepts guarded cages in a different corner. This makes
the adopted instruction explicit in code even outside reached play.

## Source and verification

| Build | Git commit | Runtime source identity |
| --- | --- | --- |
| Before | `973e1c110f64ee88a11c9c0609b7f77bb06981df` | `9f2c6a5c3a80d42f` |
| Adopted source and tests | `562ad514f553e9289238081a0b0ffb262a31b79c` | `c7cc960afb6ddd3e` |

The adopted source and tests were committed before permanent results were
recorded. The checker reconstructed both runtime identities from committed
source blobs and required the adopted identity to equal the checkout identity.
Preserve both commits and do not squash or rebase them away.

The [exhaustive test](../tests/quarter_instructions.rs) enumerates all legal
White-to-move boards, selects every ordinary R2 position, and follows every
king choice and legal Black reply. In all **1,440 applicable positions and
5,280 replies**, the current rook and Black king identify the original corner.
Each reply has exactly one guarded restoring move, which retains that corner.
The [captured test output](evidence/krk-quarter-r2-corner-2026-10-26/corner-check.log)
records the count for the adopted source.

A separate regression test uses a real pending R2 step with a hand-set later
board. It excludes restoring moves to a different corner in all eight board
symmetries, even though those moves would create guarded cages. It tests
instruction compliance independently of reached-game equivalence.

The complete graph payloads agree byte for byte, except for their source
headers: **175,168 legal starts, 180,056 states, 2,647,184 reply/terminal
edges, maximum 36 White moves**. Nodes, memory, choices, rules, Black replies,
successors, failures and all root bounds are unchanged. This preserves the
previous reached play; it is not a new independent review or repetition audit.

The [retained comparison](evidence/krk-quarter-r2-corner-2026-10-26/results.json)
was produced by [the reusable streaming checker](../tools/checks/graph_payload_equivalence.py).
Its SHA-256 over LF-normalized checker bytes is
`c9b0454e10a39e45c68769eead48aaf38f1a0a54ff670ed2f38d4ebc4d9f1992`.
The exported graphs use LF line endings; their identical payload SHA-256 is
recorded separately from both runtime identities and Git commits.

All 19 quarter-board instruction tests and four mating-task tests pass under
Linux/WSL. This is not native Windows execution validation. Formatting,
whitespace and document gates pass. No player instruction, priority, move
choice or continuation beyond the approved corner wording was added.

## Reproduction

Build each named source commit with `cargo build --release --bin krk_daniel`
in separate build directories. Export `krk_daniel --quarter graph` for each
to `before.tsv` and `after.tsv`. From the adopted source checkout, run:

```text
python tools/checks/graph_payload_equivalence.py target/krk-quarter-r2-corner-2026-10-26/before.tsv target/krk-quarter-r2-corner-2026-10-26/after.tsv --before-commit 973e1c110f64ee88a11c9c0609b7f77bb06981df --after-commit 562ad514f553e9289238081a0b0ffb262a31b79c --output target/krk-quarter-r2-corner-reproduced.json
```

Run `cargo test --release --test quarter_instructions --test quarter_quick`
with the adopted source to repeat the instruction and mating-task checks.
