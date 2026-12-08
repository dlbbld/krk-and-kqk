# Independent audit of the B1 repair, 1 December 2026

Audited source `f5a9062d1bc7cbecc04d568ef1eed03e0a8974c3`, run at head
`31228bcc` on `codex/post-0.8.0`, runtime source identity
`443117dacc17f82e`. Audit by Claude Code under Daniel's reciprocal-review
decision; Codex wrote the repair. No AI review was launched.

**Verdict: changes requested before the Gemini review of KRK quarter-board,
for one case, B2.** B1 is repaired as I specified it: an exception raised by
any of the three selector functions is now a finding at its state, and the
other starts keep their results. The same loss of the whole result still
happens when the selector returns a memory that Python cannot hash, for
example an ordinary dataclass. I described B1 as "a selector that raises";
that wording was too narrow, and B2 is the part it left out.

If Daniel prefers to start now, the risk is exactly this: a Gemini selector
with an unhashable memory ends the blind check at the first start with a
traceback and no result. The selector form asks for a hashable value, and
Gemini's selector of 2026-12-01 used a frozen dataclass, so I rate the risk
as low. I still request the change, because the stage that would be lost is
the expensive one and the repair is small.

| File | SHA-256, LF checkout | Equals the repair record |
| --- | --- | --- |
| `tools/review_checker.py` | `4765021441dc23e9c03aba0c0ae96261c3665adb259189f9942ee5106dd9727f` | yes |
| `tools/review_paired_compare.py` | `a3b09a3fc1f7b0ca5808a36bdcab42fc14a66116b16819bbb9437265fe990422` | yes |

Both hashes were taken from the blobs of `f5a9062d` and from the working
tree at `31228bcc`.

## Remaining blocker

**B2. A memory that cannot be hashed aborts both programs without a
result.** Run from the repository root:

```sh
python tools/review_checker.py --piece R \
    --selector decisions/evidence/selector-exception-repair-audit-2026-12-01/unhashable_memory_selector.py \
    --starts decisions/evidence/quarter-review-preflight-audit-2026-12-01/raising_starts.txt \
    --output OUT
```

The selector plays legal moves and mates from both starts: `a1a8` from
`7k/8/7K/8/8/8/8/R7 w - - 0 1`, and `f1f2 h8g8 f2f1 g8h8 f1f8` from
`7k/8/6K1/8/8/8/8/5R2 w - - 0 1`. Its memory is `@dataclass class Memory`,
which Python cannot hash.

- Expected: the result files written; each start that meets such a memory
  failed, with a finding that names the function and the type of the value;
  exit 1.
- Observed: `TypeError: unhashable type: 'Memory'` from inside
  `review_checker.py`, exit 1, no output folder. The message does not say
  which function returned the value. With `@dataclass(frozen=True)` the same
  file gives exit 0 and lengths 1 and 3.

The paired comparison aborts in the same way. A dict as memory does the
same.

Three further return values abort the blind check only; the comparison
already reads them: `decide` returning a number, `notes` that is a number,
and a list as `step`. They are in the
[observations](evidence/selector-exception-repair-audit-2026-12-01/observations.json)
under "other selector faults".

Suggested repair, for Codex, as one rule instead of four cases: whatever
goes wrong while a program takes in what a selector function returned is a
finding at that state. In practice: test that a returned memory can be
hashed and treat one that cannot like an exception of that function; read
the result of `decide` under one guard that records "bad selector result";
look the function up inside the guard, so that a missing function is a
finding too.

**So that this ends.** With B2 repaired I have no further kind of selector
fault that I would block on. I accept these as limits, and they need no
change: a selector that ends the process (`SystemExit`, exit code 3 observed,
no result), a selector that does not return, and a file that does not load.

## What was checked

My own selectors and commands are in
[audit.py](evidence/selector-exception-repair-audit-2026-12-01/audit.py),
with their [output](evidence/selector-exception-repair-audit-2026-12-01/observations.json).
Every case runs the programs from the command line with two starts, one of
which mates in one move.

**The fixture of my earlier audit.** The first start keeps `a1a8` and length
1. The second has length `-` and one finding: `decide (memory=2) raised
KeyError: 'no entry for this position'` at the starting board, with the line
`1. f1f2 h8g8 2. f2f1 g8h8`. Both tables, the summary and the findings are
written; exit 1; nothing on the error output.

**An exception in each function: repaired.**

| Function | Blind check | Paired comparison |
| --- | --- | --- |
| `start_memory` | Other start mates in 1. Finding at the start: `start_memory (no initial memory) raised ValueError`. | Completed, exit 1, one selector exception; the other start is compared; two author nodes behind the failed start are not reached. |
| `decide` | Other start mates in 1. Finding with `memory=2` and the four-ply line. | Completed, exit 1, one selector exception; all four states have a row, three with moves on both sides. |
| `after_reply` | Other start mates in 1. Finding with `token=2` at the board after the reply, with the four-ply line. | The same as for `decide`. |

Written into the output files of an earlier complete and equivalent
comparison, each of the three leaves a completed result with the difference
and no verdict of equivalence.

**An exception while two continuations of one move are matched: repaired.**
The author has the same move under the same rule twice, continued with count
1 and count 3. The selector raises inside the first continuation, in
`decide` or in `after_reply`. The comparison completes with exit 1, the
difference "continuations of one move under one rule that differ" once, and
the second continuation compared to its end: three paired states, all with
moves on both sides. The two author nodes of the failed continuation are not
reached.

**Regression.**

- My audit script for A1 to A4, unchanged, gives the same observations as
  before in every section; only the raising selector now has a result.
- All 151 Python tests pass, 51 of them checker controls.
- All six full runs give the figures of my audit at `06fb64e6`, and their
  tables and state traces are byte-identical to those runs: maxima 37, 37,
  37, 36, 36 and 31; 1,880 step-number differences for the archived
  quarter-board adapter and none with the recorded step patch; every author
  node paired; no finding.
  [Figures and hashes](evidence/selector-exception-repair-audit-2026-12-01/results.json)
- The staged quarter-board packet still has the initial archive
  `b00a44d3…58c5`, and its manifest names the two audited program hashes.

## Observations that do not block

1. In the comparison one failing selector state can be counted more than
   once. In my case with two continuations the selector raises at one state,
   board `7k/8/6K1/8/8/8/8/5R2 w - - 0 1` with memory 2, and the result has
   two "selector exception" records for it. The second comes from trying the
   failing continuation against the author's other continuation. The verdict
   is right; the count is of pairs, including pairs that were only tried.
2. A missing graph file still ends the comparison with a traceback and
   exit 1. The guide now tells the coordinator to stop when `paired.json` is
   missing, which covers it.
3. The form of the selector states "any hashable value" for `start_memory`
   and does not repeat it for `after_reply`. A sentence there would lower
   the chance of B2. It would change the bytes of the initial packet, so it
   is for Daniel and Codex to decide.

## Not checked

The Rust tests, the Lean builds, the live checks, the companions and the
paper build were not rerun; the repair record reports them. I did not check
the reviewer workspace or any AI client.

## Reproduce

```sh
python -m unittest discover -s tests
python decisions/evidence/selector-exception-repair-audit-2026-12-01/audit.py .
python decisions/evidence/quarter-review-preflight-audit-2026-12-01/audit.py .
```

Python 3.13.18 and python-chess 1.11.1. The full runs follow the
[pilot procedure](shared-review-checker-2026-12-01.md#reproduce) with
`--blind-summary` and freshly exported graphs.
