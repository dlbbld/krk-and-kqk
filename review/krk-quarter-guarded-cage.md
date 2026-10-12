# Quarter-board: guarded cages and explicit continuations

Development refinement, 2026-10-12. Source **`92b2038ed60f41d3`**.

This records the revision before the [five-rule split](krk-quarter-five-reduction-rules.md).
Daniel subsequently approved R2's explicit phase-four exit. The old R2
manoeuvre is now R3 followed by R2; the evidence below retains its original
labels and source identity.

Daniel's final definition requires the rook to be guarded by our king for
the rectangle to be called a cage. A merely safe but unguarded rook does
not form a cage. This differs from KQK's "not attacked or guarded" condition.
Guarding is therefore implicit in C2, B2, B3 and R1; their shorter move
tests keep the pieces connected without repeating that restriction.

B2/B3 proceed to phase three. B4 restarts B1. R1 checks for a rank or file
cage after White's shrink and proceeds to phase four after Black replies;
otherwise it restarts R1. R2 retains its complete king-and-rook manoeuvre:
the continuation follows the required rook move, not the first king move.
FR1/FR2 restart FR1; FF1/FF2 restart FF1. The existing completed-Result check
takes priority over a restart. MR2/MF2 explicitly play MR1/MF1 after Black's reply.

The [checker](krk_quarter_guarded_cage_check.py) compares the entire current
graph with the independently validated open-C2/mating-task baseline. Every
node, root, failure flag, White move, Black reply, remembered successor and
longest-line value is identical. Only the source identity changes. It also
derives the shortened C2/B2/B3/R1 move sets from the guarded-cage definition,
checks their exact equality and enumerates all legal placements.

The definition accepts 11,172 guarded cages and excludes 76,636 unguarded
rectangles. The latter were never used as cages by the complete controller,
so the changed definition does not alter play. All **175,168 starts** still
mate, maximum **33 White moves**, mean longest line **24.262331019**.
The graph retains **180,048 states and 531,016 White choices**.
See the [retained results](krk-quarter-guarded-cage-results.json).

All **60 Rust tests** pass under Ubuntu/WSL in `target/wsl-tests`.
The new definition test distinguishes a guarded rook attacked by Black
from both safe and attacked unguarded rooks, in all eight symmetries.
Native Windows release compilation and graph execution passed, as did
formatting and Clippy. Windows security settings remain unchanged.

## Completion checks still matter

R2's rook follow-up can itself create a rank or file cage: **88 reply edges**
finish the reduction this way. For example:

```text
White Kd1/Rc1, Black Ka2
1. Kc2 Ka3 2. Rb1 Ka2
```

Both White moves belong to the same R2 manoeuvre. Rb1 creates the one-file
cage, so play enters phase four. The current general phase-Result check
handles this; putting the same exit as R1 directly in R2's follow-up is a
pending wording decision.

Likewise, **320 B4 reply edges** create a cage after Black moves, so phase
two is complete before its B1 restart. FR2/FF2 can complete the final cage
before their restart. Keep the phase-Result check until these exits are
explicitly covered. Neither a direct restart nor a phase entry may silently
discard a completed result.

Reproduce after a release build, with the preserved source-79daf9b7af4e5813
baseline graph at `target/quarter-open-cage-task/graph.tsv`:

```text
python review/krk_quarter_guarded_cage_check.py
```

This is technical development evidence, not a completed publication-gate review.
