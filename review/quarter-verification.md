# Quarter-board verification — 3 October 2026

> Historical result before Daniel added the Q1 opposition check first in B,
> then C. The [B-only report](quarter-corner-check-verification.md) records the
> intermediate 174,976 mating starts and 192 C1 failures. See the
> [current static review](quarter-q123-alignment.md) for the adopted C+B check
> and Q1/Q2/Q3 split. No fresh runs of the latest edited source have occurred.
> The figures and PGNs below remain evidence for the earlier revision.

The aligned changes were published as **008afca** on `kqk-method` before these
runs. The production playing rules have not been changed to suppress a failing
choice. Exhaustive independent comparison confirms correspondence with the
instructions, but those instructions do not always mate.

## Current method

| Result | Measured value |
| --- | ---: |
| Legal starting positions | 175,168 |
| Q1 starting positions, all branches mate within three White moves | 1,824 |
| Ordinary starting positions | 173,344 |
| Starts where every allowed White move and every Black reply lead to mate | 173,776 |
| Starts admitting a permitted stalemating line | 1,392 |
| Mating percentage | 99.2053% |
| Mean among mating starts | 23.819008379 White moves |
| Longest line among mating starts | 33 White moves |
| Ordinary starts with multiple permitted White moves | 85,320 |
| Largest permitted set at an ordinary start | 6 moves |

The mean and maximum exclude failing starts, which have no finite longest
mating line under every permitted choice. Q1's verified histogram is 952 starts
in one White move, 684 in two and 188 in three. Q1 is applied only at startup in
the current instructions; its boards remain ordinary internal states thereafter.

The independent queue solver finds 171,952 mating ordinary starts. Adding the
1,824 independently verified Q1 starts gives the reported 173,776. It agrees with
the production fixpoint measurement. Complete numerical evidence, histograms,
source hashes and labelled counterfactuals are in [quarter-results.json](quarter-results.json).
One complete 33-move line, with the instruction at each White turn, is in
[quarter-longest-example.pgn](quarter-longest-example.pgn). Its moves and length
passed the independent replay below.

## The remaining instruction problem

Every recorded failure reaches Q1 geometry during ordinary play before its
last White move. The allowed ordinary move then stalemates. The selected
counterexample lines end with B1 in 1,100 cases, B3 in 172, and C1 in 120.
These are witness classifications, not a claim to have counted every failing
continuation or every possible cause of a draw.

A small example starts with White king c1, rook d1, Black king a2. It is outside
Q1. B3 permits the rook step to d2; Black may enter a1. Q1 geometry has now been
reached, but Q1 cannot be reapplied. B1 permits the protected rook move to b2,
which stalemates. The complete engine-generated and independently replayed
games are in [quarter-stalemate-examples.pgn](quarter-stalemate-examples.pgn).
All 1,392 reproducible failing lines are in [quarter-failing-lines.txt](quarter-failing-lines.txt).

Deleting stalemating moves from the selected rule's set, without adding new
fallback instructions, does not repair the method: the same 1,392 starts then
reach a position with no prescribed move. An explicit
counterfactual completing Q1 whenever its geometry is reached during play
mates from all 175,168 starts, with mean 23.826018451 White moves and maximum 33.
This is a measured proposal, **not a change to the current method**. It uses
Q1's independently verified complete shortest-mate task as a resolved subtask
at each such board. Daniel must decide whether to adopt that extension or
write ordinary corner-continuation instructions.

A narrower counterfactual adds the same complete corner-mating task only
before a C or B instruction. It also mates from all 175,168 starts, with mean
23.827205882 and maximum 33, while retaining R, P and F. The broad Q1 extension
would take over the standard finishing positions, which also have Q1 geometry.
Both exact proposed wordings are in
[quarter-proposed-q1-continuation.md](quarter-proposed-q1-continuation.md).

## Checks completed

- **23 Rust regression tests pass.** Two initially incorrect hand-constructed
  test fixtures were corrected after execution: the supposed short mate
  allowed rook capture, and the supposed B1 cages contained our king. The
  production rules were not altered to accommodate those fixtures. A new
  regression preserves the ordinary-play stalemate example above.
- **Independent instruction comparison passes at all 175,168 legal positions.**
  The Python interpretation uses direct coordinates and independent legal moves,
  rather than Rust's phase or cage helpers. Twelve deliberately corrupted
  allowed sets are rejected by the same checker.
- **Every failing witness is replayed in python-chess.** Every move is legal,
  every White move is allowed by the instructions, every initial board is
  outside Q1, and all 1,392 endings are genuine stalemates.
- **5,196 complete mating lines pass independent replay:** all 2,976
  maximum-length ordinary starts, another 396 spread ordinary starts, and all
  1,824 Q1 starts. Their lengths agree with the independent solver; Q1 choices
  also agree with an independent bounded mate search. All mate within the
  fresh-clock fifty-move limit.
- **C2's local guarantee passes:** 72,704 starts, 345,248 allowed first moves,
  and 1,806,848 Black replies; every original protected target remains reachable.
- **R2's local guarantees pass:** 3,040 positions, 240 blocked-diagonal detours,
  720 detour replies, 1,200 target entries and 4,272 target-entry replies.
- **The one-square-cage boundary passes:** all 20 connected starting boards
  belong to Q1; no allowed ordinary transition after Black enters one. The four
  empty PR2 action sets in the full board graph are Q1-owned starts and are not
  ordinary failures.
- **Negative measurement control behaves correctly:** allowing every legal
  White move makes all 173,344 ordinary starts fail; only Q1's 1,824 tasks remain
  successful. The measurement does not choose a successful White branch and
  discard the other permitted choices.
- **KRK and KQK self-checks pass.** The unchanged half-board representative
  still mates from all 175,168 starts, mean 16.322, maximum 33. The Python unit
  suite passes 19 tests after correcting two pre-existing half-board Q1 example
  sentences to agree with their already published games and generator. No
  half-board or KQK playing code was changed.

Windows application control prevented execution of the native test binaries.
The executed checks above used the repository's established Ubuntu/WSL Rust
and Python environment. Compilation alone was never counted as a passed test.

The older adversarial evidence harness also ran. Its quarter-board fixtures
still assume an earlier fully mating deterministic selector, old rule labels
and old environmental controls. They cannot authenticate this revised
all-choice/startup-task method. Its actual status is recorded below; it is not
being presented as a clean run or used to regenerate golden evidence.

An initial legacy run crashed while unpacking a no-action record as a move.
Its predecessor scan now treats missing moves and rook capture as terminal.
The downstream-stalemate mutation check also attributes only newly introduced
failures, rather than blaming failures already in the baseline. These are
harness corrections; the production playing rules were not changed. The
full harness was rerun after the corrections.

**Legacy harness status: 63/105 pass, 42 fail, exit 1.** All 104 inventory
cases ran; the inventory gate itself is the 105th result. The full output is
in [quarter-evidence-harness.log](quarter-evidence-harness.log). It includes
obsolete quarter-board baseline/label/control assumptions and a publication
inventory of 55 records against the old expected 65. Golden evidence was not
rewritten. All eight KQK validator rejection probes passed.
`tests/last-run.txt` records this failed full run; it is a run record, not a
golden acceptance baseline.

The brief-fixture failure had a separate environmental cause: Linux Git cannot
resolve this Windows worktree's absolute Windows `.git` reference. All five
focused brief scenarios pass with native Python and Windows Git, recorded in
[brief-fixture-check.log](brief-fixture-check.log). Their repeatable checker is
`review/brief_fixture_check.py`, using the full harness's passing-case record.
The harness's accepted-case oracle was also tightened to require exit zero;
a checker failure is no longer mistaken for acceptance. These focused results
do not turn the full legacy run into a clean result.

## Reproduce

From the repository root in its Linux environment:

```bash
cargo test --release --bins --tests
cargo build --release --lib
rustc --edition=2024 -O review/quarter_instruction_audit.rs \
  --extern krk_and_kqk=target/release/libkrk_and_kqk.rlib \
  -L dependency=target/release/deps -o target/release/quarter_instruction_audit
./target/release/krk_multi quarter-free
./target/release/krk_multi rule-ties
.venv/bin/python review/quarter_results.py
.venv/bin/python review/quarter_instruction_check.py --failures review/quarter-failing-lines.txt
.venv/bin/python review/quarter_line_replay.py
.venv/bin/python tests/evidence_harness.py
```

For this Windows worktree, replay the brief scenarios with native Windows
Python/Git after the full run: `python review/brief_fixture_check.py`.

`quarter_instruction_audit --exclude-stalemate`, `--quick-during-play` and
`--corner-before-cb` are
explicit reviewer counterfactuals. None edits the production method.
The older deterministic `krk_daniel full`/`game` modes remain ordinary
representative diagnostics, not measurements of the complete current method.
