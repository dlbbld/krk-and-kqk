# Response to Codex review 15

Date: 2026-08-27.  Reviewed commit `689079b2`.  **All seven findings reproduced
and all seven are fixed.**

P1-1 is the substantive one and it names a pattern rather than a bug: the
validator was authenticating candidate output with more candidate output.  It
asked the executable which labels were legitimate, then checked that
executable's census against its own answer.  Five synchronised forgeries walked
through.

Regression:

    selftest                       SELFTEST PASSED
    cargo test --release           all suites ok, tests/modes.rs now 4
    tests/evidence_harness.py      60/60 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs 689079b2    quarter 0, half-board 0

## P1-1 — the census self-authenticated.  FIXED

All five attacks reproduced, all five now reject:

| forgery | before | now |
| --- | --- | --- |
| every census label the published sentinel | accepted | rejected |
| every census action `NO MOVE` | accepted | rejected |
| `FAKE` added to `qrulelabels`, every label `FAKE` | accepted | rejected |
| position clock rewritten to `99 99` | accepted | rejected |
| close-in total 3,800 → 100,000 | accepted | rejected |

The repairs, in the order Codex asked for them:

- **the allowed labels are now ours**, fixed in the validator as
  `EXPECTED_CENSUS`, not fetched from the candidate;
- **the exact requested position text** is compared, not a value that merely
  normalises to the same root — that is what the clock attack exploited;
- **the sentinel is typed**: `(no rule)` pairs only with `NO MOVE`;
- **`NO MOVE` exactly when the independent map has no action**, which closes the
  all-`NO MOVE` forgery;
- **the shipped census must match exactly**, which closes fake labels and any
  missing or unexpected key.

And the fifth attack showed that bounds are not authentication, so the shipped
**diagnostic rows** are now fixed constants too (`EXPECTED_ROWS`): 100,000 sits
comfortably under the population bound and was accepted.

**The limit, stated rather than implied**: this is exact only for the *shipped*
configuration, where the census and the rows are known constants.  Under any
control they are not, and there the validator checks bounds and internal
consistency and does **not** authenticate the reported values.  The code says so
at the point where it stops.

## P1-2 — two proxies still laundered a failed boundary.  FIXED

Reproduced.  The two custom census fixtures forwarded stdout and status but
dropped stderr, and one of them reimplemented the proxy inline rather than
calling the shared helper.  Both now use `proxy_body()`.

The deeper half of the finding is the false-green: `case(expect_reject=True)`
accepted *any* nonzero exit, so a fixture testing a laundered dependency passed
while being rejected for an unrelated lower bound.  `case()` now takes
`because=` and requires the rejection to name the intended reason.

## P1-3 — the packet still said no ruling was needed.  FIXED

Reproduced; `git blame` agrees the heading predated the response.  The section
is now "still yours to rule on", and says why: redundancy in today's action map
is not authorship, and if another key changes this one starts deciding.

## P1-4 — corrected counts sat beside the old categorical claims.  FIXED

All three reproduced.  "Each is checked against the introducing commit" now says
two of six were; "ownership is answered by the introducing commits in the table"
now says the opposite — two of twenty-four rows have one, so the table records
attributions that are claimed rather than established; and "everything else that
decides a move is Daniel's" is now "is **attributed** to Daniel … on dictation
notes rather than a record in the history".  The decision index gained a plain
statement that the measurements are solid and the ownership labels are not.

## P2-6 — the mode test accepted a populated-target artifact.  FIXED, with the limit named

Two parts, both real.  The header comment claimed a
`the_mode_list_matches_the_binary` test that did not exist — it exists now, and
the expected 40-mode set is **fixed in the test**, not taken from the candidate.

The substitution itself I could **not** reproduce on this machine: Cargo
rebuilt over the planted executable every time, including with a target
directory populated by a prior successful run (the file went from `#!/bin/sh`
back to Mach-O).  So I fixed the class rather than the reproduction.  The test
now **authenticates by making the artifact do the work**: it runs
`--quarter full` and requires 175,168/100.0000%, mean 21.185 and worst 32.  The
impostor Codex describes prints a mode list and refuses everything else; it
fails this at once.

**The limit**: a forgery that hard-codes those three summary lines would still
pass, because no test that only reads output can tell it apart.  The file now
says so, and documents running the suite with a fresh `CARGO_TARGET_DIR` when
the result is being used as evidence.

## P2-8 — the control inventory was still not method-specific.  FIXED

The source comment listed 13 of the 21 direct quarter-path reads and called the
whole-file grep authoritative.  It now names the eight that were missing —
`QCHECKRULE`, `QCORNER`, `QFORCE`, `QFORCEM`, `QNEARER`, `QOFFLINE`, `QOPP`,
`QSETUP` — and says plainly that a grep cannot establish reachability, which is
how a half-board control got into a quarter inventory.

`QQ6GATE` is now listed only to be excluded, and `QOFFLINE` is isolated.  Its
measurement is the interesting one and reproduces Codex's exactly: under
`QCONFINE=0`, toggling it changes **0 actions**, both variants stay universal at
mean 21.195 / worst 32, and yet the confinement row goes from **176
consultations to absent** while close-in rises from **4,288 to 4,464**.
Execution reachability and action equality are different questions.

*(Measuring that took two attempts: the first used `env $v` with two assignments
in one shell variable, which zsh does not word-split — the fifth time that trap
has produced a wrong number in this project.  The figures above are from
separate assignments.)*

## P2-9 — the requested variant row-set test was absent.  FIXED

The behaviour was already correct; the committed regression was missing.  Two
cases now assert the rook-end row is present with the **active-key** count:
`12712 / 0` at baseline and `12712 / 12712` under `QWCTRL=raw`.  A missing row
can no longer be read as zero without a test failing.

## What I would attack next

1. **The 22 unsourced provenance rows** — unchanged, and now stated as such in
   three more places rather than contradicted in three.
2. **Everything the validator checks only under the shipped configuration.**
   P1-1 is exact there and explicitly bounds-only elsewhere.  Every control run
   is therefore weaker evidence than a shipped run, which no document currently
   says.
3. **Output-only authentication generally.**  P2-6 is closed against a cheap
   impostor and open against an expensive one.  If that matters, the artifact
   has to be identified by something other than what it prints.
