# Verification of the limited B corner check

**Historical B-only report.** Daniel has since adopted the same Q1 check first
in C as well, and split startup Quick into Q1/Q2/Q3. See
[the current static review](quarter-q123-alignment.md). The C+B proposal measured
below now describes the adopted rules; no new run of the edited code has occurred.

Daniel added a first check to B: Black's king is in a corner, and our king is
two squares from it along either bordering edge. At a1, our king is a3 or c1;
rotations and reflections cover the other corners. The check starts Q1's
complete shortest mating task, in at most three White moves. It does not
repeat Q1's full entry check or apply before C, R, P or F.

The code and [playing instructions](../docs/krk-quarter-board-method.md) now
include this limited check. There are 24 legal entry boards for B. If one is a
starting board, Q1 already owns it; B's check matters when it is reached later.
Every equally shortest White move and every Black reply is retained. Once the
task starts, its continuation is remembered even outside the entry shape.

## Current measurement

| Result | Value |
| --- | ---: |
| Legal starting positions | 175,168 |
| Q1 starts, all branches mate in at most three White moves | 1,824 |
| Starts mating under every allowed White choice and Black reply | 174,976 |
| Starts admitting a permitted stalemating line | 192 |
| Mating percentage | 99.8904% |
| Mean among mating starts | 23.827839247 White moves |
| Longest among mating starts | 33 White moves |
| Failures removed by the B check | 1,200 |

The mean and maximum exclude failing starts, which have no finite longest
mating line under every permitted choice. Production's fixpoint solver and
the independent queue solver agree. The latter finds 173,152 mating ordinary
starts; adding Q1's 1,824 gives 174,976. Exact histograms, source hashes and
explicitly labelled proposals are in
[quarter-corner-check-results.json](quarter-corner-check-results.json).

## What remains

All 192 selected failing witnesses end with C1, before B can execute. All have
Black in a corner and our king two squares along an edge before the deciding
White move: the same simple king shape as B's check. These witness counts do
not enumerate every possible failing continuation.

For example, White king c1, rook e3, Black king a2 permits
**1. Re2+ Ka1 2. Rb2**, stalemate. After Ka1 the pieces are still unconnected,
so C1 applies before B. The check in B cannot intercept Rb2.

The current replayed [C1 PGN](quarter-corner-check-stalemate-examples.pgn) and
all [192 failing lines](quarter-corner-check-failing-lines.txt) are preserved.
The three earlier B1/B3/C1 PGNs remain a historical record of the method before
this change, rather than being overwritten with different games.

A reviewer-only proposal puts the **same limited king-position check first in
C as well**. It mates from all 175,168 starts, mean 23.828027950 White moves,
maximum 33. Its geometry remains just the two edge posts at each corner. This
is a measured proposal; no check has been added to C without Daniel's decision.
The earlier broader Q1 proposals were not adopted.

## Verification

- All 25 Rust tests pass. The new checks cover all symmetries, exclusions from
  C and F, and a legal complete game whose mating task leaves B's entry shape.
- The 19 Python unit tests pass.
- The independent coordinate interpretation matches all 175,168 legal boards,
  including all 24 B corner entries and every first choice of their mate task.
  Its 12 deliberately corrupted allowed-set controls are rejected.
- Q1's exhaustive all-choice/all-reply verification still covers all 1,824
  starts, including the 24 B entry boards. Each complete task mates within three.
- All 192 failing witnesses replay legally in python-chess and end in stalemate.
  Every White move belongs to the current permitted set.
- All 5,196 selected mating games replay independently: all 2,976 longest
  ordinary starts, another 396 spread ordinary starts, and all 1,824 Q1 starts.
  Task ownership is followed for Q1 and for B. Lengths match the independent
  solver, every White choice is permitted, and all end in checkmate.
- The negative control allowing every legal White move still makes every
  ordinary start fail. B's task shortcut is disabled for this control, so it
  cannot hide a bad permitted branch behind a successful task.

One complete [33-move PGN](quarter-corner-check-longest-example.pgn) retains P
and F in its finish. The half-board and KQK playing code was not changed.
The previous legacy harness result, 63/105 passing with obsolete quarter
fixtures and publication inventory, is recorded in the
[earlier report](quarter-verification.md). It was not rerun or declared clean
for this change; its pinned quarter fixtures have not been rewritten.

## Reproduce

After building in the repository's established Linux Rust/Python environment:

```bash
cargo test --release --bins --tests
cargo build --release --lib --bins
rustc --edition=2024 -O review/quarter_instruction_audit.rs \
  --extern krk_and_kqk=target/release/libkrk_and_kqk.rlib \
  -L dependency=target/release/deps -o target/release/quarter_instruction_audit
./target/release/krk_multi quarter-free
.venv/bin/python review/quarter_results.py
.venv/bin/python review/quarter_instruction_check.py \
  --failures review/quarter-corner-check-failing-lines.txt --expected-failures 192
.venv/bin/python review/quarter_line_replay.py
QFREEALL=1 ./target/release/krk_multi quarter-free
```

`--edge-corner-before-c` in the independent Rust audit is the limited C
proposal only. Default measurement uses just the adopted B check. Complete
task values are resolved before ordinary parents count their longest branch;
ordinary play is never resumed inside a corner-mating task.
