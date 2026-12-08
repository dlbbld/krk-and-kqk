# Independent audit of the B2 repair, 1 December 2026

Audited source `784165da426c0dd77900958defd32e8441b4afa5`, run at head
`82486b33` on `codex/post-0.8.0`, runtime source identity
`443117dacc17f82e`. Audit by Claude Code under Daniel's reciprocal-review
decision; Codex wrote the repair. No AI review was launched.

**Verdict: ready to start the separate Gemini review of KRK quarter-board.**
B2 is repaired. Whatever a selector function returns or raises is now taken
in at the state where it happens: both programs record a finding there,
keep every other start and every usable option, write their result files
and exit 1. I found no remaining blocker. Four observations below do not
block.

| File | SHA-256, LF checkout | Equals the repair record |
| --- | --- | --- |
| `tools/review_checker.py` | `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c` | yes |
| `tools/review_paired_compare.py` | `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7` | yes |

Both hashes were taken from the blobs of `784165da` and from the working
tree at `82486b33`. These are the versions the Gemini review must use; the
staged packet's manifest names them.

## What was checked

My own cases are in
[audit.py](evidence/selector-return-repair-audit-2026-12-01/audit.py), with
their [output](evidence/selector-return-repair-audit-2026-12-01/observations.json).
Every case runs both programs from the command line. The base of the new
cases is Grok's frozen quarter-board program, with one fault added at one
place, on two real starts:

- `8/8/8/8/8/1R6/8/k1K5 w - - 0 1`, mate in one with `b3a3`;
- `8/8/8/8/8/8/4R3/3K2k1 w - - 0 1`, where `d1d2` allows `g1h1` and `g1f1`
  and the longest line is six moves.

**The fixtures of my earlier audits.**

- B2, memory as an ordinary dataclass: both starts fail with `start_memory
  returned unusable memory of type Memory`; result files written; exit 1; no
  traceback.
- B1, `decide` raises at one state: unchanged, the first start keeps its
  mate in one.

**One fault at one place.** In every row the mate-in-one start keeps
`b3a3` and length 1, the other start has length `-`, the blind check exits 1
with its files written, and the paired comparison completes with exit 1.

| Fault | Blind check: finding | Paired comparison |
| --- | --- | --- |
| `start_memory` returns a list, for the second start only | Selector exception at that start, naming `start_memory` and the type | One selector exception; the other start is compared |
| `after_reply` returns a list after `g1h1` only | Selector exception at the board after `1. d1d2 g1h1`, naming the token | One selector exception; the reply `g1f1` has its row with `d2e3:4.R4` on both sides; all eight states paired |
| `decide` adds an unreadable option to its good one, last or first | Bad selector result at that board, naming the option; the good move is still played and all eight boards are reached | One unreadable result; the same row lists the good move; all eight states paired |
| `decide` returns a number after `g1h1` | Bad selector result at that board | One unreadable result; the sibling reply is compared |
| `notes` is a number after `g1h1` | Bad selector result at that board; the options are still played | One unreadable result |
| A list as `step` after `g1h1` | Bad selector result at that board | One unreadable result |
| The file has no `after_reply` | Selector exception at both boards after the first move | Two selector exceptions |

Written over the files of an earlier complete and equivalent comparison,
each of the first six leaves a completed result without equivalence.

**Regression.**

- My audit scripts for A1 to A4 and for B1, unchanged, give their recorded
  observations in every section. The only changes are the cases that used to
  abort; they now give findings.
- All 154 Python tests pass, 54 of them checker controls.
- All six full runs give the earlier figures, and their tables and state
  traces are byte-identical to the runs at `f5a9062d`: maxima 37, 37, 37, 36,
  36 and 31; 1,880 step-number differences for the archived quarter-board
  adapter and none with the recorded step patch; every author node paired;
  no finding.
  [Figures and hashes](evidence/selector-return-repair-audit-2026-12-01/results.json)
- The staged quarter-board packet still has the initial archive
  `b00a44d3…58c5`.

## Observations that do not block

1. **`one_move` must now be exactly `True` or `False`.** `None` or the number
   1 is a bad selector result; leaving the field out is accepted. The form
   of the selector says only when the value is `True`. A selector that
   writes `None` for an unmarked rule would fail at every such state and
   need a corrected run. Reading `None` as unmarked would avoid that; so
   would the words "otherwise `False`" in the form, which changes the bytes
   of the initial packet.
2. **Memory that Python hashes by identity passes the new test.** An
   instance of an ordinary class is hashable, but two equal memories never
   meet, so the states multiply. On `8/8/5k2/8/8/2R5/8/K7 w - - 0 1` the
   adapter's own memory gives 2,139 states and a longest line of 34; the
   same play with such a memory stops at a state limit of 20,000 as an
   incomplete run. The outcome is defined and no false result arises, but
   the result does not name the cause. The form asks for "any hashable
   value", which such an object satisfies.
3. The message for a rule given as the number 3.2 reads "rule must be text
   or a number, got float". Whole numbers are accepted and others are not.
4. Carried over from the B1 audit: where two continuations of one move are
   matched, one failing selector state can be counted twice in the
   comparison. The verdict is right.

Accepted limits, as stated in the B1 audit: a selector that ends the
process, a selector that does not return, and a file that does not load.

## For the run itself

- Use fresh output folders, the blind summary in the pairing command and the
  two program hashes above.
- Time each stage and count its tokens; the saving is still an estimate.
- I did not check the reviewer workspace or any AI client. Its isolation is
  the coordinator's to establish and record at launch.

## Not checked

The Rust tests, the Lean builds, the live checks, the companions and the
paper build were not rerun; the repair record reports them.

## Reproduce

```sh
python -m unittest discover -s tests
python decisions/evidence/selector-return-repair-audit-2026-12-01/audit.py .
python decisions/evidence/selector-exception-repair-audit-2026-12-01/audit.py .
python decisions/evidence/quarter-review-preflight-audit-2026-12-01/audit.py .
```

Python 3.13.18 and python-chess 1.11.1. The full runs follow the
[pilot procedure](shared-review-checker-2026-12-01.md#reproduce) with
`--blind-summary` and freshly exported graphs.
