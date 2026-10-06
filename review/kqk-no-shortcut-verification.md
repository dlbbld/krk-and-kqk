# KQK verification without the early-mate shortcut

**Historical verification:** superseded by [review07-response.md](review07-response.md).
The results below describe runtime source identity `c6bca63ecd91d6b0`.

Checked on 2026-10-05. Runtime source identity: `c6bca63ecd91d6b0`.

## Result

The method at this source identity does **not** mate under every permitted continuation.
Of **144,508** legal starting positions, **144,500** mate under every
allowed White choice and legal Black reply. **Eight** starting positions
permit stalemate through C2. There are 173,412 reachable position-and-phase
states; exactly eight have a local failure. The longest line among the
successful starts is **32 White moves**, with mean 14.958256055.

The independent KQK graph checker replayed every exported White choice
and every Black reply, checked reply completeness and local failure flags,
and recomputed every all-successor longest-line value. It independently
confirmed 144,500 / 144,508 mating roots and rejected the 100% claim.

## Failure pattern

All eight starts are rotations or reflections of White **Kc1, Qc2**,
Black **Ka1**. The kings are in corner opposition; the queen stands
immediately inward from White's king. C1 cannot make a valid cage.
C2 allows an empty-edge move that stalemates Black:

```pgn
[Variant "From Position"]
[FEN "8/8/8/8/8/8/2Q5/k1K5 w - - 0 1"]

1. Qh2 {Stalemate.} 1/2-1
```

The queen attacks a2 and b2; White's king attacks b1. Black is not in check.
The removed shortcut would have allowed Qb1# or Qb2# immediately.

| Starting FEN | Stalemating C2 choice |
| --- | --- |
| `8/8/8/8/8/8/2Q5/k1K5 w - - 0 1` | Qh2 |
| `8/8/8/8/8/8/5Q2/5K1k w - - 0 1` | Qa2 |
| `8/8/8/8/8/KQ6/8/k7 w - - 0 1` | Qb8 |
| `8/8/8/8/8/6QK/8/7k w - - 0 1` | Qg8 |
| `k7/8/KQ6/8/8/8/8/8 w - - 0 1` | Qb1 |
| `7k/8/6QK/8/8/8/8/8 w - - 0 1` | Qg1 |
| `k1K5/2Q5/8/8/8/8/8/8 w - - 0 1` | Qh7 |
| `5K1k/5Q2/8/8/8/8/8/8 w - - 0 1` | Qa7 |

## Other checks

All **44 Rust tests** and **11 Python tests** pass. Formatting and Clippy
with warnings denied pass. The release executables build successfully.
One stale KQK fixture was corrected: Qb3 with White Kc2 and Black Ka2
leaves only one unattacked cage square and therefore cannot satisfy C1
under the current two-square definition.

These are KQK results. The KQK graph contains no KRK positions or rules.
No new playing condition has been added to suppress the failures.
The subsequent 400-game sample replay was not run because the exhaustive
KQK graph check had already established failure.
