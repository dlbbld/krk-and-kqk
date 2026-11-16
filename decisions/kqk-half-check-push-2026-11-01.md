# KQK half-board: check push — 2026-11-01

**Adopted.** Daniel decided on 2026-11-01 to build the half-board check push
experiment into the KQK half-board method itself, replacing the earlier
method rather than keeping it alongside, one rule at a time. This record covers
the first step: the check push. The other experiment switches (knight-distance
tightening and the queen move to knight distance) remain experiments in
`src/kqk/half_check.rs` until adopted in later steps.

## Rule

- **2.R5 Check push.** If Black's king is on the rank immediately next to the
  queen's rank, the queen moves onto Black's rank, two files from Black's file,
  when each square of the queen's present rank at king distance one from
  Black's king is then attacked by the queen or guarded by our king. It does
  not use a square a knight's move from a corner when Black's king is at king
  distance one from that corner (the 1.1 exclusion; without it the experiment
  found 8 stalemates). If the move mates, play ends; otherwise continue with 2.R1.
- **2.F5** is the same with ranks and files exchanged.
- It is checked after the straight check and before the king approach.
  King approach becomes **2.R6/2.F6** and the wait **2.R7/2.F7**.

With Kc3/Qf4 against Kd5 it plays **Qf5+**; with Kb6/Qe7 against Kc8 it plays
**Qe8#**. With Kd3/Qa4 against Kc5 it now plays **Qa5+** before the wait Qd4+.

In reached states the rule never offers two squares (1,008 states, one move
each); 160 of its moves mate.

## Results

| Variant | All starts mate | Maximum | Mean per-start longest | Shorter / same / longer |
| --- | --- | ---: | ---: | --- |
| Previous method (`7706cccc20219c2b`, `--half`) | yes | 37 | 16.448833283 | — |
| **With check push, adopted** | **yes** | **31** | **13.937581310** | **106,264 / 38,244 / 0** |

The [longest game](evidence/kqk-half-check-push-2026-11-01/longest.pgn) starts
from `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`. The queen's first moves and the long
king walk still cost the most.

## Verification

Measured on commit `b21cce76fdca09299a5ce159fcff645f2c956b92` (runtime
identity `7706cccc20219c2b`) with `KQK_CHECK=P kqk_daniel --half-check audit`.
The adopted controller (`49effc383565bc0f`) exports a graph equal line for
line to the measured graph after mapping the experiment labels to the new
rule numbers; only the source header differs
([results](evidence/kqk-half-check-push-2026-11-01/results.json)).

Run on the adopted tree: `cargo test --release --all-targets`, `cargo clippy
--all-targets -- -D warnings`, `cargo fmt --check`, `rule_form_check.py`,
`explicit_continuations_check.py`, `glossary_gate.py` and `doc_gates.py`. The
continuation check's negative control finds the same 104 and 24 gaps as before,
now under 2.R6/2.F6 and 2.R7/2.F7. `tools/rule_labels.py` maps KQK half-board
rules up to 2.R7/2.F7.

All 33 checks of `tools/live_checks.py` pass, including the independent
python-chess graph replay, exit states and third-occurrence board history.
Two checkers were updated for the new numbering only:
`skipped_condition_check.py` (check push states its own move; the king
approach condition is now 2.R6, still undefined in the same 128 waits per
direction as before) and `kqk_terminal_choices_check.py` (mates by 2.R5/2.F5,
80 each, and by the 2.R7/2.F7 wait, 32 each, both under their written ending).

These are computational checks, not evidence of human usability or an
independent instruction-only review.
