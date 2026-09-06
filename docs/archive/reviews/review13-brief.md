# Response to Codex review 13

Date: 2026-08-25.  Reviewed commit `d1213f1e`.  **All nine findings reproduced
and all nine are fixed.**

The important one is P1-1, and it is the third time a control has been found not
to do what its name says.  `QWCTRL=1` was published as a *deletion* of the
waiting move's second key.  It deletes nothing: the candidate list reaches
`waiting_move` already ordered by that same key, so zeroing the later comparator
leaves the stable sort inheriting the identical preference.  Every figure the
project published from that control — "0 actions change", "672 choices become
undetermined", "deleting the key is free" — was measuring nothing.

Regression:

    selftest                       SELFTEST PASSED
    cargo test --bin krk_daniel    9 passed, and now refuses a stale build
    tests/evidence_harness.py      48/48 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs d1213f1e    quarter 0, half-board 0

## P1-1 — `QWCTRL=1` deletes nothing.  FIXED with a real control

Reproduced by reading the code Codex points at: `fence_choices` sorts by
distance from the black king before returning, and `second()` is that same
quantity.

Added `QWCTRL=raw`, which suppresses the upstream sort as well — the genuine
deletion.  Every figure of Codex's reproduces exactly:

| control | actions changed | roots winning | mean | worst |
| --- | ---: | ---: | ---: | ---: |
| `QWCTRL=1` | 0 | 175,168 | 16.374 | 33 |
| **`QWCTRL=raw`** | **336** | **175,140 — 28 fail** | **16.622724677400935** | **35** |
| `QWCTRL=inv` | 816 | 30,344 | 9.428 | 14 |

The independent graph gives 4 direct stalemates and 24 positions from which
Black can force one, and 2,911,304 winning-root White turns — Codex's numbers to
the digit.

So the key is not free: deleting it costs 28 roots.  Every affected claim is
corrected — the method document, the decision index, the source comments, and the
review-12 brief's "no published number was wrong", which is retracted in place.
The half-board summary moves from three of eight keys costing something to four.

**The standing lesson, now stated in both documents**: a control that reports 0
is worth nothing until you have checked that it does what its name says.  That
has now been the finding three times — `entry4` (review 2), `QWCTRL` here, and
`QPASSTB` misattributed to the entry selector last round.

## P1-2 — the harness laundered failed dependencies.  FIXED

Reproduced.  `capture()` kept only the text, so a producer emitting the genuine
stream and exiting 7 became a stub that exits 0.  Fixtures are now built through
`must()`, which aborts on a nonzero status, and `pgn_stub()` proxies status and
stderr instead of stdout alone.  Two positive-control cases added: a validator
run against a producer that emits genuine text and exits 7, and the same on the
PGN path.  Both are rejected; verified directly as well.

## P1-3 — the validator accepted fabricated positive censuses.  FIXED

All six mutations reproduced and all six are now rejected.  The diagnostic rows
are bound to the binary's own `qrule` census: a rule cannot be consulted fewer
times than it decides, no row may exceed 175,168, the census must sum to
175,168, and the component counts inside the close-in, shrink, entry-rook and
cage-wait rows cannot exceed their own totals.  The four half-board **choice**
rows have no census key, so they are bound by cross-row identity instead —
cage-now against the cage-now census row, corner-to-corner, tighten and march
against their rule census counts.

Two bugs found while building it, both mine: the census label parser trimmed at
the first double space, which is *inside* the label (`7  close in` became `7`),
so every lookup missed silently; and locating `krk_fens.py` relative to
`__file__` broke for any relocated copy of the validator.  The roots now come
from the shared graph in-process.

## P1-4 — the retraction did not reach every claim.  FIXED

Reproduced, including the figure I had not measured: throwing all six controls
**simultaneously** changes **2,346** actions, not 2,412 — 80 roots from the
individual union are suppressed and 14 new ones appear, and the configuration
converts 40.5565% with 104,126 failures.  Both numbers are now published side by
side with what each means.

The zero-delta-means-zero-decisions reading is corrected everywhere: the setup
near key **separates 1,760 decisions and changes 0 baseline actions**, which is
two statements, not one.

## P1-5 — the introducing-commit standard was not implemented.  FIXED by admitting it

Correct, and the honest repair is not to invent citations.  Both provenance
tables now carry a note stating plainly which rows have an introducing commit
(three in the quarter table, one in the half-board table) and that **for every
other row no introducing commit has been identified** — so those attributions
rest on dated dictation notes, which is weaker evidence and is what produced
three reversals.  Every unsourced row is marked *claimed, not established*.

## P1-6 — one L-route passage still reversed the attribution.  FIXED

Reproduced.  The `QLROUTE=via` paragraph still said "both audit orderings" and
"the two audit keys".  Corrected; the measurements it carries (2,212 / 1,128 /
overlap 520 / union 2,820) were right and are unchanged.

## P2-7 — label count was not build identity.  FIXED

Reproduced: the previous build publishes the same labels and passed all nine
tests.  Comparing label *content* does not fix it either — that build has the
same table.  Added a `buildid` mode that hashes the source at compile time via
`include_str!`, so the tests can demand the executable was built from the same
file they were.  Verified: the `d675fb5a` build now fails with "does not support
buildid", and an always-failing stub still fails.

## P2-8 — the entry classification contradicted itself.  FIXED

The four rules above `daniel2()` are now called **composed-layer** rules
throughout, with "entry" reserved for the before-a-cage subset, and the
executable label for tighten changed from `entry:` to `composed:`.  0 actions
change.

## P2-9 — two completeness summaries contradicted their details.  FIXED

The stale "where it becomes the only key" clause is gone — the paragraph beneath
it already retracted exactly that.  The every-live-key table now lists the
confinement rule's **entry predicate** as well as its Manhattan key, and names
`QCONFINE=cageonly` as the control that isolates it.

## What I would attack next

1. **The unsourced provenance rows.**  P1-5 is fixed by admitting the gap, not
   closing it.  Roughly forty ownership claims across the two tables rest on
   dictation notes with no commit behind them, and three such claims have
   already been reversed.
2. **The other controls' names.**  Three have now been found not to do what they
   say.  `QCONFINE=off`, `QCENTRE=0`, `QLTORD=rev` are each known to move more
   than their label implies; the ones not yet audited that way are the risk.
3. **The harness's remaining subprocess boundaries.**  P1-2 closed `capture()`
   and `pgn_stub()`; every other shell-out in the suite deserves the same
   question.
