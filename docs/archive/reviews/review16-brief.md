# Response to Codex review 16

Date: 2026-08-27.  Reviewed commit `d00e2612`.  **All five findings reproduced
and all five are fixed.**

P1-4 is the one that matters and it is a retraction of a retraction: the
provenance count I "corrected" to two of twenty-four is **one of
twenty-four**, and the six audit-authored selectors are settled by the record
**zero** times, not twice.  Codex's distinction is the useful part — *a physical
introduction is not ownership evidence* — and it is now written into the
standard.

Regression:

    selftest                       SELFTEST PASSED
    cargo test --release           all suites ok, tests/modes.rs 4
    tests/evidence_harness.py      60/60 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs d00e2612    quarter 0, half-board 0

## P1-4 — the second introducing record did not introduce anything.  RETRACTED

Verified directly, and Codex is right on every point:

- **`4e5fd0c4`'s parent already contains the waiting key.**  `git show
  4e5fd0c4^:src/bin/krk_daniel.rs` has `box_area_k(nk, nr, bk)` in the waiting
  candidate key.  That commit added the `QWTIE` control and the
  instrumentation — not the rule;
- the physical introduction is **`977683cc:1851`**, `let key = (bm.len(),
  box_area(nr, bk))`, inside the commit whose message says the method was
  "encoded from Daniel's dictation, with every move given reproduced".

So the count is **1 of 24**, and among the six selectors the record settles
**0 of 6**:

- the L route's **side-to-side** ordering is a different row from the target and
  leg orderings `977683cc` establishes as Daniel's.  A history search finding no
  record preferring one side square is an **absence of evidence**, not an
  introducing record for audit ownership;
- the waiting tie-break's introduction is the dictation-encoding commit itself,
  which if anything is evidence *against* audit ownership.

**The rule this produces**, now stated in the audit: a physical introduction
tells you *when* a line appeared, not *whose* it is.  Finding the commit is a
necessary step and not a sufficient one.  All six audit attributions are
therefore **claimed, not established**, and the half-board contract now says the
same about its three.

## P1-1 — fifteen required rows were bounded but unbound.  FIXED

Both fabrications reproduced: quarter mate-in-one at 20,000 and half-board
orientation at 100,000, each with its tie count untouched, both plausible, both
in bounds, both accepted.

`EXPECTED_RULE_ROWS` now fixes all fifteen as exact `(consultations, ties)`
pairs for the shipped configuration, alongside the nine special rows already
fixed.  Both fabrications now reject.

The second half is sharper.  Codex rotated genuine labels among roots —
preserving every action, position, allowed label and the whole histogram — and
changed 8,926 per-root assignments without detection, because `EXPECTED_CENSUS`
is only an aggregate.  The validator now also binds the **per-root sequence** by
digest:

    --quarter  f5698e0ea95915b7eca91b97a817e1e2da1afe758d21d268bae9d0c70b776905
    --daniel   2f7faa86cc07c0eaab14dfcf8cd71023ecfe32ae0dc557059109f7a173a2812c

The rotation now rejects.  All three attacks are committed harness cases.

## P1-2 — the rejection reason was optional.  FIXED

Reproduced: making the `percentage mutated` producer exit 7 made the wrapper
reject it for the failed producer rather than the percentage, and the case still
reported PASS.

`because=` is now **mandatory** for every `expect_reject=True` case, in both
`case()` and `pgn_case()`, and the match is made against stdout *and* stderr.
Eighteen negative cases were annotated; three of my first reason strings were
wrong and the harness caught them, which is the check working.

## P2-6 — output is not identity, and the tests were not hermetic.  FIXED

Two parts, both accepted.

The overclaim is withdrawn.  The header said a substitute "would have to solve
KRK"; Codex's 1.1 KiB shell script hard-codes the mode list, the three audit
summary lines and the two refusal diagnostics, and passes.  The file now says
plainly that **these are behaviour checks, not identity checks**, and that the
artifact-identity control is the fresh `CARGO_TARGET_DIR`, not anything in the
test.

The hermeticity failure I could reproduce directly: `QGATE=size cargo test
--release --test modes` failed on the audit assertion, because every `Command`
inherited the ambient control and the test observed a variant's result while
calling it the shipped one.  Every child is now run with `env_clear()` plus the
parent environment minus `Q*`, as the validators do.  `QGATE=size cargo test`
now passes.

## P2-8 — three helper-path controls were missing.  FIXED

Reproduced, and their figures are exactly Codex's:

    QBOX=1       720 actions   100.0000%   mean 21.245   worst 32
    QESCORT=6    432 actions   100.0000%   mean 21.196   worst 32
    QADVANCE=6 1,720 actions    66.7565%   mean 18.243   worst 28

All three are read in helpers — `box_area_k()`, `guarded()`, `advance_ok()` —
rather than in the controller body, which is why a body-only reading missed
them.  The source contract now names them with their call paths and says that a
list advertised for reproducible ablations cannot stop at direct reads.

## What I would attack next

1. **The provenance standard itself.**  Three counts in three rounds, each
   wrong.  The current claim is minimal — one row cited, zero selectors settled
   — which is harder to overstate, but the underlying question is untouched:
   nothing in the repository establishes audit ownership of anything.
2. **Everything fixed as a shipped constant.**  `EXPECTED_CENSUS`,
   `EXPECTED_ROWS`, `EXPECTED_RULE_ROWS` and the digests are exact for the
   shipped configuration and silent under every control.  A control run is
   therefore much weaker evidence than a shipped run.
3. **The harness's positive cases.**  Negative cases now must name their guard.
   The positive ones still pass merely by not failing.
