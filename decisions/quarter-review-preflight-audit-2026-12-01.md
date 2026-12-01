# Independent audit of the preflight repairs A1–A4, 1 December 2026

Audited source `06fb64e61e4243581ad2c33a35c58ea5a4bfd1c0`, run at head
`176a859099` on `codex/post-0.8.0`, runtime source identity
`443117dacc17f82e`. Audit by Claude Code under Daniel's reciprocal-review
decision; Codex wrote the repairs. No AI review was launched.

**Verdict: changes requested before the Gemini review of KRK quarter-board.**
A1 to A4 are repaired as described and I found no fault in them. One case
outside A1 to A4 remains, B1 below: a selector that raises an exception at
one state aborts the blind check without any result. It produces no false
result, but a live run would then have no blind result to hand to the
reviewer and no step of the procedure to follow.

| File | SHA-256, LF checkout | Equals the repair record |
| --- | --- | --- |
| `tools/review_checker.py` | `5c6e07c5270f2fbb1bc87a86b0732871baefc72366ccc4ecb22a54ee5cad82bf` | yes |
| `tools/review_paired_compare.py` | `01b9266973b3249a2813d8e5aace91f6739c992e64b6624380c7a1f3b91e09d0` | yes |

Both hashes were taken from the blobs of `06fb64e6` and from the working
tree at `176a8590`.

## Remaining blocker

**B1. A selector that raises aborts the blind check, and the comparison,
without a result.** Run from the repository root:

```sh
python tools/review_checker.py --piece R \
    --selector decisions/evidence/quarter-review-preflight-audit-2026-12-01/raising_selector.py \
    --starts decisions/evidence/quarter-review-preflight-audit-2026-12-01/raising_starts.txt \
    --output OUT
```

The file has two starts. From `7k/8/7K/8/8/8/8/R7 w - - 0 1` the selector
mates with `a1a8`. From `7k/8/6K1/8/8/8/8/5R2 w - - 0 1` it plays `f1f2 h8g8
f2f1 g8h8` and then raises `KeyError` where it should move.

- Expected: one mating start with length 1; one failed start with a recorded
  finding that names the board, the memory and the exception; `summary.json`,
  both tables and `findings.jsonl` written; exit 1.
- Observed: a Python traceback, exit 1, and no output folder. The result of
  the first start is lost with it. The traceback names the selector's line
  and not the position. The first start alone gives exit 0 and length 1.

`start_memory` and `after_reply` are called without protection in the same
way. The paired comparison behaves alike: traceback, exit 1, no result file.
Exit 1 is also its code for a completed comparison with a difference, and
the generated coordinator guide continues to the board comparison after
every exit other than 2.

Why this blocks a first live run: a reviewer's selector is new code, and an
assertion or a missing table entry at one unusual position is an ordinary
coding mistake. The stage-two request has a place for coding mistakes, but
it needs the blind result to exist. With the present programs the
coordinator would have to change an audited program during the round or
give the reviewer an input the procedure does not define.

Suggested repair, for Codex: treat an exception from any of the three
selector functions as a failure of the state where it occurs, record the
exception text with board and memory, and go on. In the comparison, record
it as a difference of its own kind at that pair. Give a program error an
exit code other than 1, or state in the guide that a missing result file
means the comparison did not complete.

## What was checked

My own selectors and commands are in
[audit.py](evidence/quarter-review-preflight-audit-2026-12-01/audit.py); its
[output](evidence/quarter-review-preflight-audit-2026-12-01/observations.json)
is recorded. Every case runs the programs from the command line.

**A1, a selector that changes the board it was given: repaired.**

- Lookahead `a1a2 h8g8 a2a3 g8h8` without taking the moves back, then the
  move from the changed board, `a3a8`: illegal move, failed start, no
  maximum, exit 1.
- The same lookahead, then the move found before it, `a1a8`: length 1, no
  finding, exit 0.
- All three selector functions empty their board after use: the blind
  result is identical to that of the same selector without the damage, and
  the paired comparison reports equivalence on all three states. The
  comparison gives every call a new board as well.

**A2, resource limits: repaired.**

- A blind run stopped at its state limit gives `exploration complete: false`.
  Pairing with that summary exits 2 with the reason
  `blind exploration incomplete`, also when the graph file does not exist:
  it stops before it reads the graph.
- A summary of another selector, or for the other piece, exits 2 with
  `blind summary does not match the selector and piece`. The complete
  summary of the same selector lets the comparison run to exit 0.
- Forward pairing: a comparison of three pairs exits 2 with `--max-work 2`
  and exits 0 with 3.
- Alternative pairing: with two continuations on each side the comparison
  needs 17 units. Every limit from 1 to 16 exits 2 and never reports a
  difference or equivalence; 17 exits 0.
- An inconclusive run that writes into the files of an earlier complete run
  leaves `comparison complete: false` and no verdict of equivalence.
- Codex's history-keeping selector from the preflight, one start: the blind
  run with `--max-states 1000` stops at 1,001 states with 889 unexamined, as
  recorded. Without a blind summary and over all starts of the quarter-board
  graph, the comparison stops at its default limit of 1,000,000 units after
  104 seconds and 2.4 GB, exit 2.

**A3, one-move marks: repaired.** Two moves under one rule and step, from
`7k/8/6K1/8/8/8/8/5R2 w - - 0 1`:

| Marks | Findings | Length |
| --- | --- | --- |
| On the mate only | inconsistent declaration; one-move rule with several moves | 3 |
| On the other move only | the same two | 3 |
| On both | one-move rule with several moves | 3 |
| On neither | none | 3 |
| Marked, but the two moves have different steps | none | 3 |
| Marked, but the two moves have different rules | none | 3 |
| One move twice, marked once | inconsistent declaration | 3 |

The start table lists both moves in every case.

**A4, boards without a move: repaired.** A gap at the start writes the row
`7k/8/7K/8/8/8/8/R7 w - - 0 1<TAB>` with an empty second field. A gap after
one move writes the start with `f1f2:T` and the gap board
`6k1/8/6K1/8/8/8/5R2/8 w - - 0 1` with an empty field. A selector that
returns no move and no gap gives the same kind of row.
`tools/high_level_review_compare.py` reads such a row as a board with no
move, and against an author graph that plays on from that board it fails
with the differences listed.

**Earlier controls, rerun with my own cases.**

- F2, findings behind a cycle: six starts on one cycle of boards, a gap
  behind one of them, in ten orders of the starts. Each order reports all
  six starts affected by the gap, by the cycle and by repetition.
- F3: an empty start file gives exit 1, no maximum and incomplete coverage.
- F1: a mate stated where the move stalemates is the difference
  `selector states mate at stalemate`; the same graph with a real mate gives
  equivalence.
- C1: a third occurrence fails the start, with a dash in the table and
  exit 1. C4: a graph without starts certifies nothing.
- F4: I had written that a start cannot fail by a third occurrence with
  Black to move alone. That was wrong; Codex's position shows it, with two
  occurrences for White and three for Black, and its control passes.

**Full runs.** All 149 Python tests pass, 49 of them checker controls, and
the document gate passes. Fresh graphs from a release build carry source
identity `443117dacc17f82e`.

| Frozen program | Starts, all mating | Maximum | Mean | Paired states | Author nodes paired | Differences |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| Gemini, half-board, instruction-first | 175,168 | 37 | 18.143610705 | 313,984 | 242,840 of 242,840 | 0 |
| Gemini, half-board, high-level | 175,168 | 37 | 18.143610705 | 313,984 | 242,840 of 242,840 | 0 |
| Grok, half-board | 175,168 | 37 | 18.143610705 | 313,984 | 242,840 of 242,840 | 0 |
| Grok, quarter-board, adapter as archived | 175,168 | 36 | 24.908864633 | 176,672 | 176,672 of 176,672 | 1,880 step numbers |
| Grok, quarter-board, adapter with the recorded step patch | 175,168 | 36 | 24.908864633 | 176,672 | 176,672 of 176,672 | 0 |
| Grok, Knight Follow | 144,508 | 31 | 14.381792012 | 288,336 | 195,148 of 195,148 | 0 |

No start fails and no finding is recorded in any run. The per-start and
reached tables of the five archived adapters are byte-identical to my runs
of the earlier program version at `0f87506e`, and the two quarter-board
adapters give identical blind tables. The board comparison passes for all
six. Each state trace has one row per paired state.
[Figures and hashes](evidence/quarter-review-preflight-audit-2026-12-01/results.json)

**The label change.** The new quarter-board graph differs from the graph of
`aea0023ce999e372` in 5,280 rows labelled `3.2(1)`, four `5.F2(1)` and four
`5.R2(1)`, and in nothing else but the header. The half-board and Knight
Follow graphs are identical apart from the header.

**The packet.** The staged quarter-board packet built at this head has the
initial archive `b00a44d3…58c5` with exactly `instructions.md`, `prompt.md`
and `selector-interface.md`; the instruction excerpt is `55b00c59…9c9d`; the
manifest names the two audited program hashes.

## Observations that do not block

1. `--blind-summary` is optional. The generated coordinator command supplies
   it, and without it the work limit still ends the comparison.
2. The comparison's default work limit is 1,000,000 units; the blind check's
   default state limit is 5,000,000. A selector that remembers much more
   than the author's program could complete the blind check and then be
   inconclusive in the comparison. The guide says to stop there. It could
   say that a comparison stopped by the work limit after a complete blind
   run may be repeated with a larger `--max-work`, and that this is recorded.
   The three real graphs need 176,672 to 313,984 units.
3. Since A4, states left unexamined at the state limit and states cut at
   fifty moves also appear in `reached.tsv` as boards with no move. In that
   table they look like a gap. Such a run fails or is inconclusive anyway,
   and `findings.jsonl` tells them apart.
4. The one-move grouping compares the step as the selector gives it, so step
   `1` and step `'1'` form two groups.
5. At the default state limit the blind check of the history-keeping
   selector would need about 4 GB, by extrapolation from 309 MB at 400,000
   states.

## Not checked

The Rust tests, the Lean builds, the 20 live checks, the paper build and the
companions were not rerun; the repair records report them. I did not check
the reviewer workspace or any AI client.

## Reproduce

```sh
cargo build --release
python -m unittest discover -s tests
python decisions/evidence/quarter-review-preflight-audit-2026-12-01/audit.py .
```

Python 3.13.18 and python-chess 1.11.1. For the full runs, export the three
graphs and follow the [pilot procedure](shared-review-checker-2026-12-01.md#reproduce)
with `--blind-summary`; for the patched quarter-board adapter apply the
[recorded patch](evidence/shared-checker-repairs-2026-12-01/grok-quarter-steps.patch)
to a copy.
