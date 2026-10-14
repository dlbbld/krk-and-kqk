# Quarter-board: always choose the smallest R1 cage

Research requested by Daniel on 2026-10-12, against production source
**`ed05c9b06ff01c97`**. Only R1 changes: among guarded rook moves creating a
strictly smaller cage, choose the smallest resulting cage, whether or not the
move crosses Black's rank or file. Retain every tie. All other rules, phase
transitions, mating allowances and R2 restoration remain unchanged.

The exact intermediate baseline above is not retained as a Git commit. Its
cached graph is not permanent evidence, so the historical experiment cannot
currently be reconstructed from Git alone. The driver now gives a scoped
refusal instead of failing on a missing cache. Keep the recorded results;
`3a06eab` is a later combined adoption, not the measured baseline.

## Results

| R1 policy | Starts guaranteed to mate | Longest line | Mean longest line | Phase-three maximum |
| --- | ---: | ---: | ---: | ---: |
| Current: any smaller cage | 175,168 / 175,168 | 33 | 24.262331019 | 27 |
| Smallest cage, crossing allowed | **175,168 / 175,168** | **33** | **24.074168798** | **27** |
| Smallest cage without crossing, previous research | 175,168 / 175,168 | 36 | 24.956658750 | 30 |

The minimum selection improves the longest-line bound for **27,012 starts**,
leaves **148,156 unchanged**, and worsens none. It reduces the mean longest
line by **0.188162221 White moves** without reducing the overall maximum.
This is the average of starting positions' worst permitted continuations,
not an observed average game length. Theoretical lengths ignore move-clock
draw rules.

All **180,048 reachable states** resolve to mate. The graph has **528,616
permitted White choices** and **2,603,736 Black-reply or terminal edges**.
No move gaps, stalemates, rook captures or cycles are admitted. R2's
restoration is still unique in all **1,392** remembered restoration states.

The [33-move longest game](evidence/krk-quarter-smallest-longest.pgn) starts with
**White Kb2/Rd4, Black Ke1**, White to move:

```text
8/8/8/8/3R4/8/1K6/4k3 w - - 0 1
```

Every White move is labelled by its rule. The game was independently replayed
with python-chess and its last move verified as checkmate.

## Verification and reproduction

The [checker](../tools/checks/krk_quarter_smallest_shrink_check.py) first verifies the complete
baseline against the independent coordinate rules used for the
[non-crossing research](krk-quarter-noncrossing-shrink.md). It then derives
the minimum-selection graph afresh from all legal starts and recomputes the
universal longest-line values over every permitted choice and Black reply.

It also copies production source into an ignored directory, changes only
R1's selection to `smallest_cages`, and builds a separate Ubuntu/WSL executable.
Experimental source **`370da11d3712f76c`** agrees with the independent graph
on every state, root, White choice, Black reply, remembered successor, failure
flag and measured value. Production source and instructions remain unchanged.
The [results](evidence/krk-quarter-smallest-shrink-results.json) preserve the source,
checker dependencies and experimental executable identities.

Recorded working-tree command after exporting baseline `ed05c9b06ff01c97`
as described in the non-crossing report. This is not a current reproduction
instruction: that intermediate source snapshot is missing, so Git alone
cannot reproduce the experiment:

```text
python review/krk_quarter_smallest_shrink_check.py
```

On Windows the script uses the approved Ubuntu/WSL build fallback; on Linux
it uses the local Rust toolchain. Build artifacts stay below the ignored
`target/quarter-smallest-shrink` directory. No native Windows execution or
observed human playability is claimed. This is research, not adoption or a
completed publication-gate review.
