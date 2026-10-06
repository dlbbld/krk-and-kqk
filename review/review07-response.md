# Review07 response and KQK verification

**Historical verification:** superseded by
[kqk-smallest-shrink-verification.md](kqk-smallest-shrink-verification.md).
The results below describe runtime source identity `468bdfef82c6653f`.

Checked on 2026-10-06. Complete runtime source identity: `468bdfef82c6653f`.

## Result

**144,508 / 144,508 legal starting positions mate under every permitted
White choice and every legal Black reply. There are zero failing starts.**

The maximum is **32 White moves**. The mean longest line is
**14.952556260 White moves**. The graph contains **173,476** reachable
position-and-method states and **553,208** distinct White choices.

Longest starting position:

```text
8/8/8/8/8/7Q/2k5/K7 w - - 0 1
```

These exhaustive measurements concern KQK only. Move-clock draw rules are
excluded from the theoretical method lengths.

## Findings addressed

### R7-1: remove L3 and L4

L3 and L4 never supplied a move in the reviewed graph. Both rules and their
king-move branches have been removed from the instructions, implementation,
rule labels and implementation guide. Phase two consists only of queen
moves: L1 makes an L cage; otherwise L2 shrinks the cage. The new exhaustive
graph has no rule gaps, cycles or failing continuations.

### R7-2: Q1 plays mate in one

Q1 now says “play the mate in one.” All **376** legal starting positions
matching its corner geometry have a mate in one. The implementation retains
all **784** mating choices across those starts and permits no preparatory
move. The two-move search and remaining-move counter have been removed.

The practical explanation distinguishes the king orientations. Against
Black a1, White Kc1 can mate with the queen on b2 or the a-file; White Ka3
can mate on b2 or the first rank. An independent chess-library check confirms
an available move of the described pattern in every Q1 start, at every corner.
Ordinary phases do not gain a general early-mate shortcut.

### R7-3: verification records

All five preceding KQK measurement reports are explicitly marked historical
and indexed in [README.md](README.md). This response is the current report.
The original results and logs remain available at their recorded identities.

Three entries in review07's table were misassigned. The actual identities,
read from each report's header, are:

| Report | Runtime source identity |
| --- | --- |
| [kqk-q1-verification.md](kqk-q1-verification.md) | `58c9b6dc80cdd96a` |
| [kqk-five-phase-verification.md](kqk-five-phase-verification.md) | `065fcd1b73b1a5a0` |
| [kqk-phase-verification.md](kqk-phase-verification.md) | `f72804aa13240bfd` |
| [kqk-cage-size-verification.md](kqk-cage-size-verification.md) | `9c6dea06582f61fa` |
| [kqk-no-shortcut-verification.md](kqk-no-shortcut-verification.md) | `c6bca63ecd91d6b0` |

### R7-4: describe Q1 directly

The title remains “Q1 Corner opposition.” The instruction describes the
position directly: Black in a corner, our king on a bordering edge, with
one square between the kings. No separate definition of opposition is needed.

The explanation's stale reference to L4 has also been removed.

## Validation

- All **46 Rust tests** and **11 Python tests** pass. Q1 tests check the exact
  corner geometry, every selected move's immediate mate and complete move
  sets in the review's example and a position with several mates.
- Formatting, Clippy with warnings denied and release builds pass.
- [review07_check.py](review07_check.py), an independent python-chess
  instruction evaluator, agrees with every complete White move set and
  every next-phase value in all **173,476** reachable states and **553,208**
  distinct White choices.
- The independent graph checker replays every White choice and Black reply,
  verifies reply completeness and failure flags, and recomputes every
  all-successor longest-line value.
- A further **400** complete longest-line KQK games replay legally to mate.
- All **9,224** permitted H1 moves strictly shrink the cage. Phase one builds
  a cage within **three White moves**. Both documented sequences follow the
  instructions; the complete example game mates in 13 White moves. Q1
  examples on b2, the a-file and the first rank replay to immediate mate.

The execution log is [review07-response.log](review07-response.log).
The KRK implementations are unchanged.
