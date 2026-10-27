# Harness versions (stage two, measurement preparation)

The frozen selector (`src/`, commit `dc10c35`) is identical in every version.
Every version is kept as written, with its own control results. **v4 is the
harness proposed for the full measurement.**

| Version | Change from previous | Control result | Kept files |
| --- | --- | --- | --- |
| v1 | first version | **FAILED** 1 control (see below) | `harness_v1/`, `harness_v1/controls_result.txt` |
| v2 | adapter: recompute the informational "K1 with queen already at knight distance" flag at nodes where the frozen selector raises a gap | all controls passed; the smoke run then showed a labelling defect (see below) | `harness_v2/`, `harness_v2/controls_result.txt`, `smoke_v2/` |
| v3 | runner: label a strict-star (*) gap by the node's rule; new control that runs the runner itself and checks its labels | all controls passed; `v2_runner_check.txt` shows the new control fails on v2 and passes on v3 | `harness_v3/`, `harness_v3/controls_result.txt`, `harness_v3/v2_runner_check.txt`, `smoke_v3/` |
| v4 | engine: repetition maps track only boards with at least two memory nodes (exact; less memory). Runner: listing cap of 2000 positions for memory-cycle and repetition categories (counts stay complete) | all 71 controls passed; extra and replay controls passed (one extra case skipped, see below) | `harness_v4/`, `controls_result.txt`, `controls_extra_result.txt`, `controls_replay_result.txt`, `smoke_v4/` |

## Defects found and how they were handled

1. **v1 control failure.** Case P7 (`8/8/8/4Q3/5K2/3k4/8/8 w`, memory "phase two,
   continue with K1"): the informational flag was missing. When the frozen
   selector raises an instruction gap it returns no trace, so the adapter could
   not see the note. Fixed in v2 by recomputing the flag from the position.
   This affects an informational flag only, not candidates or outcomes.
2. **v2 labelling defect** (found in the v2 smoke run). Under strict-star, a (*)
   gap node was counted under the rule name "applies", parsed from the gap
   message, instead of its rule "F1". Fixed in v3 and covered by a new control.
   Counts by flag were not affected, only the per-rule label.
3. **v4 change (no defect).** This is a pre-emptive change for scale. It is
   exact, because a board with only one memory node can never repeat on a
   line. The v3 and v4 smoke summaries are identical.

## Disclosures

- The first v2 smoke attempt ran on five plain starts under strict-star only.
  The default run never started because my shell loop created the output
  directory after the redirect. I deleted those first v2 smoke outputs when I
  reran the v2 smoke with the extended start list now in `smoke_v2/`. They
  passed and showed nothing new; they are no longer available.
- `controls_extra.py` and `controls_replay.py` were added to `harness_v4/`
  after `controls.py` passed. They change no harness source. In
  `controls_extra.py` the memory-cycle case (P3, default reading) was
  **skipped**: the naive oracle exceeded its call budget, because enumerating
  every line to 100 plies is exponential. `controls_replay.py` covers that
  cycle by replaying the engine's witness with the frozen selector, and the
  third occurrence of the board is confirmed.
- Smoke outputs (`smoke_v*`) come from starts and hand-set memories chosen for
  the controls. They are pipeline tests, not measurements.
