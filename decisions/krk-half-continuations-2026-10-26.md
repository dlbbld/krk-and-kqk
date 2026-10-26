# KRK half-board: implement the written continuations

2026-10-26. Implementation correction requested by Daniel. The playing
instructions are unchanged by this correction.

## Problem and correction

The reviewed controller remembered the held direction and startup sequence,
but inferred phase one or phase two anew from the board. Consequently it
would enter phase two after a direct B1 continuation on a hand-set caged
board, and return to phase one from a hand-set phase-two board without a cage.
Claude's comparison reported these as D1 and D2. Neither situation was reached
from legal starts, but that does not authorize different control flow.

The controller now remembers phase one or phase two explicitly:

- Initial phase entry is selected once by `Play::new`.
- B2–B4 continue directly at B1, without rechecking phase entry.
- B1 proceeds to phase two after Black replies, leaving direction selection
  open until that turn.
- Phase two retains its direction and cannot fall back to phase one.

The ordinary inspection helpers and `half-moves none|rank|file` now mean
resume at B1, FR1 or FF1 respectively. Use `Play::new` or the ordinary `moves`
command to inspect a legal starting position with phase entry and direction
selection. A missing phase-two cage produces no candidate, rather than an
unwritten return to phase one.

This change does not adopt the closed guarded-destination proposal. B2,
FR1/FF1 and the other attack conditions retain their earlier wording and moves.
The separately approved B1 per-direction minimum clarification is retained.

## Exact measured source

| Build | Git commit | Runtime source identity |
| --- | --- | --- |
| Before correction | `f15502a88c71eb3253a2ed3c031453b96910d742` | `e4e7d81c5b593e36` |
| Corrected production source | `d9d744173b0407024908eb900680e82dd3b731f8` | `9f2c6a5c3a80d42f` |

The corrected source, tests and checker were committed before permanent
results were recorded. At recording time, the checker reconstructed both
runtime identities from committed source blobs and required the corrected
identity to equal the checkout identity. It also required its own LF-normalized
bytes to match the checker in the corrected-source commit. Keep both commits
reachable; do not squash or rebase them away.

## Verification

The [retained results](evidence/krk-half-continuations-2026-10-26/results.json)
come from [the committed checker](../tools/checks/krk_half_continuations_check.py).
Its SHA-256 over LF-normalized bytes is
`9fab120afd9ca433de33152df0bcff036094d6041602fbe9b90ff1b130c9a844`.

Only the graph's runtime source header and the newly explicit phase field
were allowed to differ. All other records agree exactly: roots, position
and prior memory fields, values, candidates, selecting rules, Black replies,
successors and terminal edges. The checker separately confirms the reached
phase invariants with python-chess geometry; these are evidence checks,
not extra playing instructions or controller filters.

| Variant | Legal starts | States | Reply/terminal edges | Maximum White moves |
| --- | ---: | ---: | ---: | ---: |
| Core | 175,168 | 241,840 | 1,097,816 | 47 |
| Optional switches | 175,168 | 241,040 | 1,078,360 | 31 |

These are complete reached-graph equivalence results. They preserve the
previous play and bounds; they are not a new independent method derivation
or a fresh repetition-history audit.

The two added [regression tests](../tests/half_instructions.rs) cover the
unreachable distinctions directly. The B1 test advances actual B2, B3 and
B4 actions, then supplies Claude's hand-set caged witness in all eight board
symmetries. It requires B1's full candidate set with no held direction and
checks the ordinary helpers as well. The other test prevents backward
phase dispatch both after B1 and with either held phase-two direction.

As a negative control, the new tests were copied into an isolated source
snapshot of the before commit. Both new tests fail there, while the other
five half-board tests pass. The [original failure log](evidence/krk-half-continuations-2026-10-26/negative-controls.log)
is retained; this failure was required and is not a failing corrected build.

The corrected Linux/WSL build passes four library tests, all seven half-board
instruction tests and the exhaustive five-method phase-zero entry test.
Six instruction-packet tests, formatting, whitespace and document gates pass.
Rust execution validation here is Linux/WSL, not native Windows.

## Reproduction

Build `krk_daniel` from each named source commit under Linux/WSL using separate
target directories. Export `--half graph` and `--half-optimized graph` to
`before.tsv`, `before-optimized.tsv`, `after.tsv`, `after-optimized.tsv` in
one scratch directory. With the corrected source and checker checked out:

```text
python tools/checks/krk_half_continuations_check.py --directory target/krk-half-continuations-2026-10-26 --before-commit f15502a88c71eb3253a2ed3c031453b96910d742 --after-commit d9d744173b0407024908eb900680e82dd3b731f8 --output target/krk-half-continuations-reproduced.json
```

For the negative controls, copy the corrected commit's `tests/half_instructions.rs`
into a before-commit source snapshot, and run `cargo test --release --test
half_instructions` there. Expect exactly the two named continuation tests to
fail. Build and run that snapshot separately from the corrected production build.
