# KQK half-board: queen move to knight distance — 2026-11-02

**Adopted.** Step three of rebuilding the KQK half-board method around the
check push experiment, which Daniel approved on 2026-11-02 after
[step two](kqk-half-knight-tightening-2026-11-02.md). It adopts the
experiment switches W and G from `src/kqk/half_check.rs`.

## Rule

New **2.R6/2.F6 Queen to knight distance**, checked after the check push and
before king approach: if Black's king is on the rank next to the queen's rank
and the queen is not at knight distance from Black, move the queen along its
rank to a square two files from Black's file, if either

- Black's king is on the a-file or h-file, not on rank 1 or rank 8, or
- our king is on the rank next to the queen's rank on the side away from
  Black, one or two files from Black's file on the other side of Black's file
  from that square.

The 1.1 corner exclusion applies. The move never gives check; after Black's
reply play continues with 2.R1. King approach becomes 2.R7/2.F7 and the wait
2.R8/2.F8. In the graph the rule supplies 8,284 moves per direction and never
offers two squares.

With Kd3/Qa4 against Ke5, the method text's former wait example (Qd4+), 2.R6
now plays Qg4. The text uses Kd2/Qc3 against Ke4 (2.R8 Qd3+, the queen already
at knight distance) as the new wait example and adds 2.R6 examples for both
pattern cases.

## Results

| Variant | All starts mate | Maximum | Mean per-start longest | Shorter / same / longer |
| --- | --- | ---: | ---: | --- |
| Step two, knight-distance tightening (`778c452eb488f06d`) | yes | 31 | 13.754671022 | — |
| **With queen move to knight distance, adopted** | **yes** | **26** | **11.771251419** | **113,064 / 31,180 / 264** |

264 starts get one White move longer, none more; for example
`8/8/8/8/k7/3Q4/8/K7 w - - 0 1`. The
[longest game](evidence/kqk-half-knight-queen-move-2026-11-02/longest.pgn)
still starts from `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`, now 26 moves.

## Verification

Measured on commit `b21cce76fdca09299a5ce159fcff645f2c956b92` (runtime
identity `7706cccc20219c2b`) with `KQK_CHECK=PKWG kqk_daniel --half-check audit`.
The adopted controller (`5478aae98d31a3ac`) exports a graph equal line for
line to the measured graph after mapping the experiment labels to the current
rule numbers; only the source and method header lines differ
([results](evidence/kqk-half-knight-queen-move-2026-11-02/results.json)).

Checkers updated for the new numbering: `tools/rule_labels.py` (rules up to
2.R8/2.F8), `explicit_continuations_check.py` (2.R6 and 2.R7 continue with 2.R1;
the 2.R8 wait keeps its mate ending; the former B2 continuation control now
shows 64/48/16 gaps into 2.R6/2.R7/2.R8 per direction instead of 104/24 into
2.R6/2.R7, 128 either way), `skipped_condition_check.py` (2.R6 states its own
move; king approach is 2.R7) and `kqk_terminal_choices_check.py` (wait mates
under 2.R8/2.F8).

Run on the adopted tree: `cargo test --release --all-targets`, `cargo clippy
--all-targets -- -D warnings`, `cargo fmt --check`, `rule_form_check.py`,
`glossary_gate.py`, `doc_gates.py` and `tools/live_checks.py`.

These are computational checks, not evidence of human usability or an
independent instruction-only review.
