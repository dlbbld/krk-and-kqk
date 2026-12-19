# Quarter-board preparation for King-Pursuit

**Proposed experiment, 9 December 2026.** Daniel proposed connecting king and rook as in quarter-board, shrinking with the rook when possible and otherwise stepping into the cage with the king. The [earlier computed entry route](krk-king-pursuit-entry.md) used a table to choose each preparation move. This trial uses board rules.

## The proposed sequence

1. **Connect and make a cage.** Use the quarter-board connection and cage-building rules. Preserve their named rare corner manoeuvre and any already-started multi-move manoeuvre.
2. **Shrink first.** Once connected in a quarter cage, use the guarded rook shrink whenever quarter-board permits it. If several quarter-board moves are permitted and some leave a recognizable King-Pursuit formation after every Black reply, prefer those moves.
3. **Step into the cage.** When a guarded shrink is unavailable, try a king step into the cage, including onto its rook boundary. Keep Black in the rectangle and keep the rook safe. Use this step if every Black reply allows the formation in the same orientation. The special case of stepping directly into opposition can also launch the push with Black to move, while Black is still off the target edge. If no qualifying entry is available, continue with quarter-board.
4. **Push.** Once the formation qualifies, keep the chosen orientation and use the experimental King-Pursuit priorities. Finish on the pushing edge when our king covers all the inward exits and the rook can check along the edge. This is a specific finishing pattern. The experiment also retains quarter-board’s named finishes for games that stay in its phase.

In normalized coordinates, the rook lies strictly below and left of Black, with our king right of the rook and on or above its rank. With Black on ranks four through seven, the White-to-move handoff allows our king two or three ranks below Black and at most one file away. The opposition shape also works with Black on rank eight, except when the rook is on our king’s rank and one file to its left. Before Black replies, the direct opposition handoff uses ranks four through seven only. These restrictions are part of the trial.

For direction, consider the two ways of viewing the existing cage with Black above and to the right of the rook. Try the orientation with the nearer pushing edge, then the one whose opposition square is closer to our king by king distance and by the sum of rank and file distances. The executable uses board-symmetry order for any remaining tie. It tests a handoff on an ordinary turn before selecting another quarter-board move.

## What the exhaustive check found

The figures are for all **175,168** legal White-to-move starts without castling rights, following every permitted White choice and every legal Black reply. “Guaranteed push” counts starts where every continuation passes through the pushing phase before mate.

| Trial | Starts with a mating guarantee | Longest mate among covered starts | Guaranteed push |
| --- | ---: | ---: | ---: |
| Quarter-board preparation, require exact opposition and stop if preparation runs out | 4,736 | 31 | — |
| Switch at the first king step to a quarter-board shrink target and use the broader entry geometry | 30,220 | 32 | — |
| Quarter-board continuation with the broader geometric handoff | 175,168 | 35 | 14,792 |
| Also prefer quarter-board moves that force a handoff after the reply | 175,168 | 35 | 17,448 |
| Also allow the safe king step in rule 3 above | 175,168 | 35 | **17,896** |

The last trial enters King-Pursuit on at least one line from **168,276** starts. Even choosing the best White move from that trial's permitted moves at every turn, White can force the handoff from only **18,944** starts. The full mating coverage depends on quarter-board continuation in the other cases. From the original study position (White Kb4 and Rb1, Black Kd5), every line in this trial enters King-Pursuit and mates within **26** White moves.

An example of the earlier handoff gap is White Kb1 and Ra1 against Black Kb3, White to move. Our king has exact opposition and Black lies in the rook’s rectangle, but the active priorities fail from that placement. A separate Black-to-move test found another boundary case with White Kh6 and Rg1 against Black Kh8. That arrangement leaves Black stalemated, which explains why the direct king step needs the off-edge condition or a separate check. The proposed rules use the safe interior entry above while keeping the quarter-board finish available.

## Reproduce

The experiment is pinned at [`18b4bab3719ab81ba4cd60351ed3903f59b892fb`](https://github.com/dlbbld/krk-and-kqk/commit/18b4bab3719ab81ba4cd60351ed3903f59b892fb). The [checker](../evidence/krk-king-pursuit-entry/quarter_prep.rs) shares the released quarter-board move selector and KRK legality. The [WSL run](../evidence/krk-king-pursuit-entry/quarter-prep-results.txt) records all nine trials. The study’s normal move selector does not call this experiment.

```sh
rustc --edition 2024 -O decisions/evidence/krk-king-pursuit-entry/entry.rs -o /tmp/krk-king-pursuit-prep
/tmp/krk-king-pursuit-prep --quarter-prep
```
