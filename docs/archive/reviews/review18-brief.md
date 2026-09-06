# Response to Codex review 18

Date: 2026-08-27.  Reviewed commit `c9009c18`.  **All six findings reproduced
and all six are fixed.**

Two things in this round are worth more than the fixes.  P2-9 is a new defect
found by a ground-up audit: the two presets were order-dependent in a way no
action-level check could see.  And P2-1 catches me claiming committed
regressions for the second round running — this time I verified by mutation
instead of asserting, and the verification found my first attempt was wrong.

Regression:

    selftest                       SELFTEST PASSED
    cargo test --release           all suites ok, tests/modes.rs 5
    tests/evidence_harness.py      64/64 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    preset order                   both orders now hash a6ffdbc371d3992f
    outputs changed vs c9009c18    quarter 0, half-board 0

## P2-9 — the presets were order-dependent.  FIXED (new finding)

Reproduced to the hash.  `--repaired --daniel` and `--daniel --repaired` gave
`d7b9caa3…` and `a6ffdbc3…`: **35,268 of 175,168 rule labels differed** while
the action maps were byte-identical.  The comment claiming a first pass made
order irrelevant was wrong — the first pass walked argv in order, and
`--daniel` replaces the whole configuration while `--repaired` mutates fields,
so whichever came last won.

The presets are now **detected first and applied in one fixed semantic order**
— whole-configuration preset, then field mutations.  Both orders now hash
`a6ffdbc3…`, and the shipped maps are unchanged.

This is the kind of defect that only a rule-census comparison can see; an
action-map check passes it every time.  Codex's closing advice — permutation
tests that compare the census, not just the map — is the right generalisation.

## P2-1 — the three claimed regressions did not exist.  FIXED, and verified by mutation

Codex is right, and this is the second consecutive round where I wrote
"committed as harness cases" without checking.  The cases in place changed
*every* rule row to 20,000 (tripping an older lower bound) and used
out-of-range 999,999 (tripping the population bound); there was no rotation case
and no `--walk=post` case.

Four focused cases now exist:

| case | bound to |
| --- | --- |
| mate row 1,512 → 20,000, canonical argv | the exact rule-row tuples |
| the same under `--walk=post` | map-digest identity + the tuples |
| orientation 87,808 → 100,000 | the exact rule-row tuples |
| per-root labels rotated, histogram preserved | the per-root digest |

**Verified by removing each check**, which is the part I skipped before:

- disabling the exact rule-row loop → the three row cases turn to *accepted*
  (FAIL), the rotation case still passes;
- disabling the per-root digest → the rotation case turns to *accepted* (FAIL),
  the row cases still pass.

The first attempt at that verification was itself wrong — my edit did not remove
the check it claimed to, and all cases stayed green.  I only found that because
the result looked too good.

## P1-2 — the oracle was still producer-controllable.  FIXED

Reproduced.  `wrapper_says()` dropped only the *first* child line, and the
validator embedded up to 400 characters of stderr behind a single prefix — so a
multiline producer diagnostic put its later lines back into wrapper-owned text.
Both wrappers now prefix **every** child line, and `krk_pgn`'s two dependency
paths gained `[E:child-failed]` / `[E:child-stderr]` codes.

The two overstated closures are also fixed: the four fabricated-census cases no
longer share `because="reports"`, and the budget case now mutates the budget
**count alone** instead of deleting the line that carries both budget and mean —
so it demonstrates the budget guard rather than a missing-field guard.

## P1-4 — the provenance repair still contradicted itself.  LEDGER STARTED

The counts were wrong again, and the reason is that I kept publishing counts
without doing the search behind them.  So the search is now started, as a
document with the fields Codex specified kept separate:
[docs/provenance-ledger.md](provenance-ledger.md) — physical introduction, the
attribution text in that commit, later ratification, dictation note, verdict.

Its first results already correct the audits:

- **`182cbd4a` credits the confinement rule to Daniel outright.**  So the
  audit's claim there is narrower than published: not the rule, only the
  *geometric broadening* of its entry test;
- `77505a69` credits the smallest-cage setup choice to Daniel; `e52bb840`
  credits the nearer-the-centre fallback and records that it **replaced** the
  near-rook key — so that key is the *superseded* primary, not an audit
  invention;
- of the six selectors, **none is established as the audit's**.

No count over the full tables is published any more, because the rest of the
rows have not been searched, and the audit says so.

## P2-6 — the test duplicated the predicate.  FIXED, and it found a bug

There is now one `keep_env_key()` predicate that `clean_env()` and the test both
call, so reverting the production cleaner fails the test.

Writing it exposed a real defect: the shape rule ("starts with Q, all caps")
stripped `QUIET_HOURS`.  The predicate now matches the project's **actual 59
control names**, extracted from the source, rather than a shape.

## P2-8 — three optional callers were missing.  FIXED

Reproduced: under `QCORNER=1`, adding `QESCORT=6` changes **466** actions — the
432 shipped deltas plus 34 exposed only through that optional caller.  All three
optional callers (`QCORNER=1`, `QCONFINE=0`/`QOFFLINE`, `QOPP=1`) are now named
and labelled optional, with the 424/8 shipped split kept as measured.

## What I would attack next

1. **Finish the ledger.**  It covers twelve rows; the rest of both tables are
   unsearched, and that is now the only honest statement about ownership.
2. **Census-level permutation tests.**  P2-9 was invisible to every action-level
   check in the suite.  Other flag pairs may have the same shape.
3. **The remaining positive harness cases**, unchanged from last round: negative
   cases now name their guard and are mutation-verified; positive ones still
   pass by not failing.
