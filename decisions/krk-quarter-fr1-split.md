# KRK quarter-board: split FR1/FF1 into reach and approach

Decided by Daniel on 2026-10-24, after the round-two reviews. Both reviewers had
listed "without passing the final rook target" in FR1/FF1 among their three main
wording points, asking whether the rook may land on the target.

## Change

The single shrink rule becomes two rules, and the later rules are renumbered:

| Before | After |
| --- | --- |
| FR1 Shrink along the rank, "as far as possible without passing the final rook target" | FR1 Reach the final rook target; FR2 Approach the final rook target (nearest guarded square before it) |
| FR2 Build the final cage | FR3 |
| FR3 King opposition | FR4 |
| FR4 Approach | FR5 |

The FF rules change the same way. At Daniel's request, the condition "and
making it smaller" is dropped. A rook move along its line towards Black that
keeps a one-line cage with the same corner always makes the cage smaller.

## Verification

The controller `src/krk/quarter.rs` implements the new rules exactly as written.
FR1 is any move onto the final rook target. FR2 is the guarded squares strictly
before the target, towards Black, keeping the cage and its corner, nearest the
target. Neither rule has a size comparison. The before and after graphs were
exported with `krk_daniel --quarter graph`:

- before: build `6eb2a791663519e1` (`src/` as at `5601f5c`), SHA-256
  `78d8f2ce514a69a051027712420f6cc26ee191309c6fdcba9cade056fa3832b7`;
- after: build `fbd1dae45193e4f2` (this commit), SHA-256
  `8c85d04d386b43903a7b350da0c0ca905e350ddce85f8fece4fe099c670a8ba3`.

[`tools/checks/graph_relabel_check.py`](../tools/checks/graph_relabel_check.py)
found all 180,056 positions and all 2,647,184 moves, replies and successors
identical. Only the labels changed: old FR1 became FR1 on 24 moves and FR2 on
200; old FR2–FR4 became FR3–FR5; the same for FF. A run that does not declare the
split fails, as a negative control. The result is in
[`evidence/krk-quarter-fr1-split/relabel.json`](evidence/krk-quarter-fr1-split/relabel.json).

The continuation checker passes with the updated rule table: 2,602,992 edges, 0
gaps now, 336 expected gaps for the earlier wording. The choice-count checker
reports that all ten FR/FF rules allow exactly one move in every reachable
position, matching their `(*)` markers. All Rust and Python tests pass.

The document-only model `tools/checks/krk_quarter_instruction_model.py` still
encoded the old FR1–FR4 when the split was committed, so
`krk_quarter_continuation_check.py` was not rerun then. Commit `b462e64`
brought the model to the new text (FR1 reach, FR2 approach without a size
condition, FR3–FR5). The pairing check at that commit found 0 discrepancies
over 290,824 paired states and 3,434,968 transition checks (maximum 36, sum
of per-start lengths 4,371,656).

To reproduce, export both graphs and run:

```text
python tools/checks/graph_relabel_check.py before.tsv after.tsv --expect "FR1=FR1|FR2" --expect "FF1=FF1|FF2" --expect FR2=FR3 --expect FR3=FR4 --expect FR4=FR5 --expect FF2=FF3 --expect FF3=FF4 --expect FF4=FF5
```

The continuation checker now reports that after FR1 the next rule is never
before FR3. This is the continuation question recorded as today's first task in
[`TASKS.md`](../TASKS.md); it is not decided here.
