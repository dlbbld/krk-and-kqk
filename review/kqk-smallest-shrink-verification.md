# KQK verification: smallest available L2 shrink

Checked on 2026-10-06. Complete runtime source identity: `846b6a64774e8692`.

## Result

**144,508 / 144,508 legal starting positions mate under every permitted
White choice and every legal Black reply. There are zero failing starts.**

The maximum is **32 White moves**. The mean longest line is
**14.235170371 White moves**. The graph contains **173,468** reachable
position-and-method states and **475,296** distinct White choices.

Longest starting position:

```text
8/8/8/8/8/7Q/2k5/K7 w - - 0 1
```

These exhaustive measurements concern KQK only. Move-clock draw rules are
excluded from theoretical method lengths.

## L2 and ties

L1 still takes priority: make any permitted L cage immediately.
Otherwise L2 now chooses the smallest resulting cage among all valid,
strictly shrinking queen moves that do not cross Black's rank or file
and leave the queen unattacked by Black or guarded by our king.
Every choice tied for that smallest cage size is retained.

Ties occur. With White Ka1/Qc1 and Black Kf6, **Qe3** and **Qc5** both
give the smallest available cage, of **24 squares**. Both are permitted.
With White Ka1/Qb1 and Black Kg4, the unique smallest shrink is **Qf1**,
also giving 24 squares.

The current graph has **1,480** L2 instruction states with a tie; each
offers exactly two equally smallest moves.

The instructions, practical explanation, examples, implementation guide
and Rust move-set fixtures use this rule. There is no preference among
L1 choices and no additional restriction on phase one's cage size.

## Validation

- All **46 Rust tests** and **11 Python tests** pass. The L2 fixtures check
  unique minima, tied minima and exclusion of larger shrinking moves.
- Formatting, Clippy with warnings denied and release builds pass.
- The independent python-chess instruction evaluator
  [review07_check.py](review07_check.py) compares every reachable state's
  complete instructed move set and next phase with the implementation.
  All **475,296** White choices agree. Its L2 selection independently
  computes the smallest eligible cage size.
- Its all-successor phase-duration check confirms phase two completes
  within **two White moves**, including every tied choice and Black reply.
- The independent graph checker replays every White choice and Black
  reply, verifies reply completeness and failure flags, and recomputes
  every all-successor longest-line value.
- A further **400** complete longest-line KQK games replay legally to mate.
- Q1 still covers **376** legal starts and retains **784** immediate mates.
  All **9,224** permitted H1 moves strictly shrink the cage. Phase one
  completes within **three White moves**. Both documented sequences follow
  the instructions, and the complete example game mates in 13 White moves.

The execution log is
[kqk-smallest-shrink-verification.log](kqk-smallest-shrink-verification.log).
The KRK implementations are unchanged.
