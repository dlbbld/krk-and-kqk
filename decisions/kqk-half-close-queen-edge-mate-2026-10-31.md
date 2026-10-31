# Closer queen moves with priority edge mates — 2026-10-31

**Experiment only; not adopted. The supplied start improves to 29 White moves,
but the candidate still permits repetition from 2,696 legal starts. There is
no whole-method mating bound.**

This follows the [closer-queen diagnostic](kqk-half-close-queen-2026-10-31.md).
Daniel rejected excluding invalid quarter cages and instead requested priority
one-move mating patterns. The new rule removes that diagnostic's local
stalemate failures, but does not establish complete termination.

## Exact additional mating instruction

Before the ordinary phase-two tightening rules, try these prescribed targets
when Black stands on the finishing edge of the held playing direction:

- With our king two lines inward from that edge and on Black's line or a
  neighbouring line, move the queen to the square immediately inward from
  Black, if reachable. These are the opposition and knight-distance cases.
- With Black in a corner and our king diagonally two squares inward, move
  the queen to the square diagonally one square inward from that corner,
  if reachable.

The queen is adjacent to Black and guarded by our king. Rank/file play is
handled by board reflection. The targets are calculated directly; there is
no search through arbitrary mating moves, no multi-move mating task and no
new global startup instruction. If the prescribed move is unavailable, the
existing experimental phase-two rules continue. The controller labels the
new terminal instruction **2.M Experimental edge mate**.

Keep the earlier opposite-side two-square check, nearest-Black tie-break on
maximum half-cage tightening, both closer-relocation rules and the approved
smallest-quarter-area tie-break. Do **not** exclude invalid quarter cages.

## Restored king-between condition

The first implementation of closer ordinary waiting was too broad: it did
not restrict the new close wait to our king being between queen and Black.
That broader diagnostic is retained separately as `edge-mate.patch` and
`edge-mate-results.json`; it is not the final interpretation here.

The corrected **edge-between** candidate applies the ordinary closer wait
only when our king's coordinate lies strictly between the queen's and Black's
along the relocation line (files in rank play, ranks in file play). Otherwise
it uses the original far-edge/one-square-inward wait. The earlier special
checking pattern still takes priority. The blocked-tightening relocation
remains changed independently, as Daniel explicitly confirmed for Qb3/Qb6.
The main checkout's playing rules are unchanged.

## Independently verified result

| Check | Corrected candidate |
| --- | ---: |
| Legal starts | 144,508 |
| Starts with universal mate | 141,812 |
| Starts without universal mate | 2,696 |
| Reachable position-and-method states | 203,548 |
| Local failing states (captures, stalemates, missing moves) | 0 |
| Source states using the new priority mate | 960 |
| Supplied starting position's longest game | **29 White moves** |

The 29-move maximum and mean 12.020562435 apply only to the 141,812 starts
that retain guaranteed mate. They are **not** a bound or average for a complete
method. The supplied FEN, `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`, is one of those
successful starts and is included in the [example PGN](evidence/kqk-half-close-queen-2026-10-31/edge-between-results.pgn).

All new 2.M choices are independently replayed as checkmate. In particular,
Kc3/Qc2 against Ka1 now plays **Qb2#**, replacing the former stalemating Kb3.
The normal opposition and knight-distance edge examples also pass. Twelve of
the thirteen earlier supplied-position moves remain permitted; the thirteenth,
39.Qg5+, is superseded by the priority **39.Qg6#**, as intended by the new rule.

The broader unconditional-close-wait diagnostic also has 141,812 successful
starts and 2,696 failing starts. Its conditional mean is 12.019264942, slightly
different from the corrected candidate. Keep those two measurements distinct.

## Remaining repetition

A legal start is White Kd1/Qa1 against Kf1. The corrected candidate permits:

```pgn
[SetUp "1"]
[FEN "8/8/8/8/8/8/8/Q2K1k2 w - - 0 1"]
[Result "1/2-1/2"]

1. Qe5 Kg1 2. Qf4 Kg2 3. Ke2 Kg1 4. Qf2+ Kh1
5. Qf8 Kg1 6. Qf2+ Kh1 7. Qf8 Kg1 8. Qf2+ Kh1 1/2-1/2
```

The board with Ke2/Qf2 against Kh1 has occurred three times. Our king is too
far from the finishing edge for the new mating pattern. With Qf2 it is not
strictly between queen and Black along their ranks, so the original wait
plays Qf8. After ...Kg1 the king-between condition holds and the close wait
returns the queen to f2. Neither loop position has any legal mate in one.

The [rule-labelled repetition PGN](evidence/kqk-half-close-queen-2026-10-31/edge-between-repetition.pgn)
was checked both for chess legality/threefold repetition and for membership of
every White choice and Black reply in the experimental stateful graph.
The [broader diagnostic's witness](evidence/kqk-half-close-queen-2026-10-31/edge-mate-repetition.pgn)
cycles through f2/f3 instead; it was verified separately. No further playing
instruction or exclusion was added to repair either cycle.

## Evidence and identity

The base is `22e6600`, including Claude's wording/label corrections. Each
receipt supplies its full base and checker commit, LF-normalized input hashes,
binary/graph hashes and reconstructed runtime identity. Preserve these exact
commits; do not replace the former source identities with today's identity.

| Candidate | Patch | Runtime identity | Exact checker commit |
| --- | --- | --- | --- |
| Broader diagnostic | `edge-mate.patch` | `7a664f48e49f757b` | `5383283` |
| Corrected king-between candidate | `edge-mate-between.patch` | `1d4aebb5636f98f7` | `ac03a91` |

At recording time, the driver reconstructs base+patch again into a fresh
directory and compares every runtime file with the measured source. Its
computed identity must match the executable and graph. The main checkout's
runtime files must still match the base, and checker inputs must match their
committed snapshot. Existing historical pins were not relaxed.

For both candidates, the independent Python-chess verifier replays every
White choice, every Black reply, captures, terminal mate/stalemate outcomes
and successor boards, and recomputes the all-successor mating values. The
geometric model checks all reached modified-rule choices and the completeness
and priority of the new prescribed mate targets. It checks the restored
king-between condition and retained original waits separately.

No universal repetition/fifty-move clearance is claimed: the independently
verified repetition refutes it. Tests and builds used Ubuntu/WSL in ignored
directories, not native Windows executable validation. This is development
research, not evidence of practical usability or publication readiness.

- [Corrected patch](evidence/kqk-half-close-queen-2026-10-31/edge-mate-between.patch)
- [Corrected results](evidence/kqk-half-close-queen-2026-10-31/edge-between-results.json)
- [Broader diagnostic patch](evidence/kqk-half-close-queen-2026-10-31/edge-mate.patch)
- [Broader diagnostic results](evidence/kqk-half-close-queen-2026-10-31/edge-mate-results.json)
- [Mating-pattern examples](evidence/kqk-half-close-queen-2026-10-31/edge-mate-cases.json)
- [Reconstruction/model/replay driver](../tools/checks/kqk_half_close_queen_experiment.py)

Reproduce from the repository root in Ubuntu/WSL with Python-chess installed,
using the exact checker/input snapshot and retained base runtime files:

```sh
python3 tools/checks/kqk_half_close_queen_experiment.py --variant edge-between --prepare
cargo build --release --bin kqk_daniel --manifest-path target/kqk-half-close-queen-2026-10-31/edge-between/source/Cargo.toml --target-dir target/kqk-half-close-queen-2026-10-31/edge-between/build
python3 tools/checks/kqk_half_close_queen_experiment.py --variant edge-between --output target/kqk-half-close-queen-2026-10-31/edge-between/reproduced.json
```

Preparation refuses to overwrite a reconstruction. `--reuse` reuses the graph
but independently replays it again. For the broader diagnostic, use
`--variant edge-mate` and its directory. Graphs and binaries are regenerable
working files under `target/`, not claimed retained snapshots.
