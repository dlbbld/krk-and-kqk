# Half-board waiting: edge or one square inward

Adopted by Daniel on 2026-10-13. Rank waiting is merged into CR7, leaving
seven rank rules. File waiting CF6 uses the same geometry after rotation.
Neither rule requires comparing our king's line with the rook's and Black's
lines. The explanation retains the target-square invariant.

The instructions are:

- CR7: move along the rook's rank to the edge file furthest from Black.
  If already there, move one square inward instead; after Black replies,
  continue with CR1.
- CF6: move along the rook's file to the edge rank furthest from Black.
  If already there, move one square inward instead; after Black replies,
  continue with CF1.

## Exact equivalence

The complete graph before the change has source identity `708513429aea3cd0`;
the adopted source has identity `259351db10fe0ae6`. Comparing their exports
finds **1,423,873 identical records**, apart from the source header and the
merged rank-waiting labels. Every move, Black reply, memory state, failure flag
and longest-line value is identical.

An independent coordinate check covers every unique waiting choice:

| Direction | Move to furthest edge | Already there: step inward | Total |
| --- | ---: | ---: | ---: |
| Rank, CR7 | 816 | 192 | 1,008 |
| File, CF6 | 816 | 192 | 1,008 |

The edge is selected by Black's half of the board. In rank play, Black on
files a–d makes h the furthest edge file; Black on e–h makes a the furthest.
In file play, Black on ranks 1–4 makes rank 8 furthest; Black on 5–8 makes
rank 1 furthest. The inward step is along the same rook line.

The earlier rule required keeping the rook on our king's side of Black's
line when our king was between them. At the waiting stage, our king's target
is one coordinate towards the centre from Black, so that side already contains
the furthest edge. When our king is not between the rook and Black, the rook
can still go to the same furthest edge. If the rook is already there, our
king is between it and Black, and the earlier restriction selects the adjacent
inward square. This explains why the shorter instruction gives the same moves.

The measurements remain:

- All **175,168** legal starts have universal mate under every allowed choice
  and reply; no failing starts.
- **242,784** reachable position-and-method states.
- Maximum **47 White moves**; mean longest line **21.982188528**.

Five relevant Rust tests pass under WSL, including the mandatory-switch
experiment's regression checks. Formatting and clippy pass. All 40 existing
instruction examples pass with the adopted executable.

## Reproduction

[krk_half_wait_edge_adoption_check.py](../tools/checks/krk_half_wait_edge_adoption_check.py)
rebuilds the legacy waiting algorithm in a throw-away source copy and compares
its complete graph with the adopted method. Production source is not changed.
Run inside Ubuntu/WSL with Rust, Python and python-chess available:

```bash
python3 ../tools/checks/krk_half_wait_edge_adoption_check.py
```

Existing graphs, including graphs with the former CR7/CR8 labels, can instead
be checked with `--before PATH --after PATH`. The
[saved results](evidence/krk-half-wait-edge-adoption-results.json) compare the actual
before-and-after snapshots. The reference algorithm keeps the merged labels,
so a fresh reference comparison differs only in its source header.

This is verification of equivalent playing choices. Seven labels are a
presentation preference, not a proven memory limit or human-usability finding.
Publication readiness remains unmet.
