# KQK half-board: valid closer quarter cages — 2026-10-31

**Successful isolated experiment; not adopted into the production method.**
All 144,508 legal White-to-move starts mate under every permitted White choice
and Black reply, with **maximum 29 White moves** and **mean per-start longest
game 12.061920447310875 White moves**.

Daniel authorized excluding two-times-three / three-times-two cages when
establishing the quarter cage. This follows the
[priority edge-mate experiment](kqk-half-close-queen-edge-mate-2026-10-31.md),
whose remaining failure was repetition. His earlier rejection of an exclusion
is superseded for this new experimental candidate; the older measurements and
their exact sources remain unchanged.

## Exact change and retained rules

For the **two new closer-relocation rules only**, 2.R2/2.F2 and the closer
branch of 2.R6/2.F6, remove destinations creating a two-by-three or three-by-two
quarter rectangle **before** selecting the closest square to our king and
applying the smallest-quarter-area tie-break. Quarter rectangles include the
queen's boundary lines, so these are exactly the six-square rectangles here.
There is no fallback added: choose the closest destination among the remaining
eligible moves, retaining all ties after the existing area comparison.

Keep all other experimental instructions:

- Held rank/file play, phase-one construction, existing priorities and
  continuations remain unchanged.
- Tightening first minimizes the held half-cage depth, then king distance
  from the queen destination to Black, retaining all ties.
- The blocked-tightening relocation uses the closer queen selection.
- Ordinary waiting uses it only when our king is strictly between queen and
  Black along the relocation line; otherwise use the original waiting move.
- Keep the earlier opposite-side, two-square checking pattern before ordinary
  waiting and the priority protected edge-mating patterns.
- Checking close moves remain allowed. No general mate search, capture filter
  or stalemate search has been added to the closer-relocation selection.

The held half-board direction is retained. The quarter rectangle is used for
this local selection; it is not a remembered corner or a new phase invariant.
This result does not claim that every position throughout play has a valid
quarter cage. The production controller and instruction document are untouched.

## Results

| Check | Result |
| --- | ---: |
| Legal starts / starts mating under every choice and reply | 144,508 / 144,508 |
| Failing starts | 0 |
| Maximum White moves | **29** |
| Mean per-start longest game | **12.061920447310875** |
| Reachable position-and-method states | 203,540 |
| Closer-relocation source/axis states | 3,408 |
| Tightening source/axis states | 83,328 |
| Priority edge-mating states | 960 |
| Opposite-side checking states | 240 |
| Retained original-wait states | 256 |
| Local capture/stalemate/missing-move failures | 0 |
| Paths with a third board visit, White or Black turn | 0 |

The mean gives each legal start equal weight and uses its **longest permitted
game**, not the length of a random game or human play. Assuming a zero starting
half-move clock, 29 White moves also stays below the fifty-move threshold.

Both Daniel's original start, `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`, and the
reported worst start, `8/8/8/8/8/5k2/8/K5Q1 w - - 0 1`, have 29-move longest
games. They are retained together in the [example PGN](evidence/kqk-half-close-queen-2026-10-31/valid-quarter-results.pgn).

At the decisive position Ke2/Qf4 against Kg1, Qf2 is now excluded because it
would create a three-by-two corner rectangle. The experiment selects **Qf3**.
The former repetition start, Kd1/Qa1 against Kf1, now has an **11-move** longest
game; the [resolved-case PGN](evidence/kqk-half-close-queen-2026-10-31/valid-quarter-former-loop.pgn)
records it with the observed runtime identity.

The supplied-position checks continue to permit twelve of the thirteen earlier
illustrative moves. At the remaining position, the priority mating rule plays
**Qg6#** instead of Qg5+, as intended. The three explicit edge-mating examples
also pass. These checks supplement the complete graph and do not replace it.

## Verification and reproducible identity

- Retained base: `22e6600de7c0a6dff458cc07ef083b5ad7878328`.
- Exact checker/input commit: `84a5b8874690934a9aa7ac1902885ddfda4f5556`.
- Retained experimental patch: `valid-quarter.patch`.
- Reconstructed and measured runtime source identity: `3abab6c8f4825d55`.

At recording time the driver reconstructs the base plus patch into a second,
fresh directory and checks every runtime file against the measured tree.
The source identity must equal both the executable and exported graph identity;
all main-checkout runtime files must still equal the base. Checker inputs must
match the exact committed snapshot. The receipt retains LF-normalized input
SHA-256 values, graph SHA-256 and observed binary SHA-256 separately from Git
commit identifiers and the FNV runtime identity. No historical pin is relaxed.

The independent Python-chess graph verifier replays every White choice and the
complete set of Black replies, including captures, mates, stalemates and every
successor board, then recomputes every all-successor longest-line value. The
separate geometric model checks all reached changed-rule move sets, the new
exclusion before both distance/area selections, the king-between condition,
retained original waits and the completeness/priority of the prescribed mates.

The path-local board-history check passes on both turns, ignoring method memory,
with 250 toy-DAG control cases. It finds no third visit on any permitted path.
Validation used Ubuntu/WSL with separate ignored builds; native Windows execution
and tested practical usability are not claimed. This is computational evidence
for an experimental candidate, not adoption or publication-readiness approval.

- [Results and identities](evidence/kqk-half-close-queen-2026-10-31/valid-quarter-results.json)
- [Permanent patch](evidence/kqk-half-close-queen-2026-10-31/valid-quarter.patch)
- [Driver and independent move model](../tools/checks/kqk_half_close_queen_experiment.py)

From the repository root in Ubuntu/WSL with Python-chess installed, using the
recorded checker/input snapshot and base runtime files:

```sh
python3 tools/checks/kqk_half_close_queen_experiment.py --variant valid-quarter --prepare
cargo build --release --bin kqk_daniel --manifest-path target/kqk-half-close-queen-2026-10-31/valid-quarter/source/Cargo.toml --target-dir target/kqk-half-close-queen-2026-10-31/valid-quarter/build
python3 tools/checks/kqk_half_close_queen_experiment.py --variant valid-quarter --output target/kqk-half-close-queen-2026-10-31/valid-quarter/reproduced.json
```

Preparation refuses to overwrite a reconstruction; `--reuse` reuses a graph but
still independently replays it. Working graphs and binaries are regenerable,
ignored artifacts, not claimed retained snapshots.
