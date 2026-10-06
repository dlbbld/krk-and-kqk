# KQK verification with the initial Q1 check

**Historical verification:** superseded by [review07-response.md](review07-response.md).
The results below describe runtime source identity `58c9b6dc80cdd96a`.

Checked on 2026-10-05. Complete runtime source identity: `58c9b6dc80cdd96a`.

## Result

**144,508 / 144,508 legal starting positions mate under every permitted
White choice and every legal Black reply. There are zero failing starts.**

The maximum is **32 White moves**. The mean longest line is
**14.955158192 White moves**. The graph contains **173,916** reachable
position-and-method states and **556,760** distinct White choices.

Longest starting position:

```text
8/8/8/8/8/7Q/2k5/K7 w - - 0 1
```

These measurements are exclusively for KQK. Move-clock draw rules are
excluded, as in the method's other theoretical measurements.

## Instruction alignment

Q1 is checked only at startup: Black in a corner, our king in opposition.
Its two-move task retains every White choice forcing mate within the
remaining limit, including two-move choices when a one-move mate exists.
It remembers the remaining move after Black leaves the corner.
There are exactly **376** legal Q1 starting positions.

The ordinary five phases do not search for earlier mates. Phase five
starts when the final cage is present and our king is on its target band.
Phase three retains every permitted L-cage or final-cage queen move,
without a separate final-cage priority.

An independent python-chess instruction evaluator agrees with every
complete White move set and every next-phase value in all **173,916**
states. Its separate geometric check confirms the diagonal-check/Qb2
mating pattern for every Q1 start. It also verifies strict shrink for
all **9,224** permitted H1 edge moves and cage building within at most
**three White moves**.

Both documented move sequences are legal and follow the instructions;
the complete example game mates in 13 White moves. Both king orientations
of the Q1 mating pattern are separately replayed to mate.

## Validation

- All **46 Rust tests** pass, including both exhaustive Q1 geometry and
  continuation checks and the absence of the general early-mate shortcut.
- All **11 Python tests** pass.
- Formatting and Clippy with warnings denied pass; release binaries build.
- The independent KQK graph checker replays every White choice and Black
  reply, verifies reply completeness and failure flags, and recomputes
  every all-successor longest-line value. It confirms 144,508 / 144,508
  mating roots and maximum 32.
- A further **400** complete longest-line KQK games replay legally to mate.

The execution log is [kqk-q1-verification.log](kqk-q1-verification.log).
