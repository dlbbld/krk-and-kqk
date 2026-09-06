# Response to Codex review 17

Date: 2026-08-27.  Reviewed commit `74d80bbf`.  **All five findings reproduced
and all five are fixed.**

P1-1 is an authentication bypass and the sharpest finding in the series so far:
`--walk=post` — a flag that sets the value that was already the default —
disabled every exact binding added last round, while the action map stayed
byte-identical.

Regression:

    selftest                       SELFTEST PASSED
    cargo test --release           all suites ok, tests/modes.rs 5
    tests/evidence_harness.py      60/60, every negative case naming its guard
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs 74d80bbf    quarter 0, half-board 0

## P1-1 — a no-op flag disabled every exact binding.  FIXED

Reproduced exactly.  `--quarter --walk=post` produces an action map with the
same SHA-256 as shipped, and the 1,512 → 20,000 mate-row mutation that the
canonical invocation rejects was **accepted** under it.

The cause was that "shipped" was decided by matching argv.  It is now decided
**from the action map**: the validator hashes the map it has already parsed and
compares it against `EXPECTED_MAP_DIGEST`.  Semantic identity, not spelling.
`--walk=post` now rejects the mutation.

And the second half of the finding — that a variant says nothing about being
weaker — is fixed by making it announce itself:

    configuration: A VARIANT (action-map digest f0de68ff18b59e5c)
    NOTE: the exact census, per-root digest and diagnostic-row constants apply
    to the shipped map only; for this configuration validation is BOUNDS-ONLY
    and does not authenticate the reported values.

Codex is also right that my "all three attacks are committed harness cases" was
wrong: the committed cases used every-row-20,000 and out-of-range 999,999, which
trip older bounds, and there was no rotation case at all.  The three focused
regressions now exist and each fails if its own check is removed.

## P1-2 — the reason oracle was producer-controlled and generic.  FIXED

Three distinct problems, all reproduced.

**Producer control**: the oracle searched `stdout + stderr`, and the validator
embedded the child's stderr in its own fatal message — so a producer printing
the phrase a test wanted made that test pass while the run aborted for another
reason.  Child text now goes on its own `child stderr:` line and the oracle
excludes it.

**Generic matchers**: eight PGN cases shared `did not verify`, and `reports`,
`illegal`, `game` were catch-alls.  Every matcher is now guard-specific.  Three
of my replacements were wrong and the harness rejected them, which is the check
working — I read the real diagnostics rather than guessing a fourth time.

**One mutation per fixture**: three NOMOVE cases sat on a root the graph wins
from, so the bad-root guard fired and the named guard never ran.  They are
rebuilt on a genuine strict-wait no-action root.  Doing that exposed a real
crash — `krk_pgn` unpacked a no-action map entry (`TypeError: cannot unpack
non-iterable NoneType`) — now fixed.

The raw failing-producer check no longer accepts any nonzero exit; it requires
`[E:child-failed]`.

## P1-4 — citation coverage was presented as history coverage.  FIXED

Both parts accepted.  The stale `4e5fd0c4` attribution in the operative table is
corrected to `977683cc:1851` with the note that `4e5fd0c4` only added the
`QWTIE` control.  The remaining categorical labels in the half-board table, its
conclusion, and the decision packet now say *claimed, not established*.

The important correction is the framing.  **One of 24 is a citation count, not a
history result.**  Codex found introducing commits this table does not cite —
`182cbd4a` (confinement and the mate-in-two waiting rule), `77505a69` (the
smallest-cage setup choice), `e52bb840` (the nearer-centre setup fallback) —
each crediting Daniel in the commit that introduces the rule.  The audit now
says plainly that **no row-by-row provenance ledger has been built**, and that
the count must not be read as an audit of the history.

## P2-6 — the Rust environment cleaner was case-sensitive.  FIXED

Accepted on Codex's evidence; I cannot reproduce it on this machine, where
environment names are case-sensitive and a lowercase `qgate` is a different
variable.  The cleaner now uppercases before matching, and a new test exercises
the predicate directly against `qGaTe`, `Qgate` and `PATH` — so the fix is
checked on any platform, not only where the bug shows.

## P2-8 — the `QESCORT` call path was incomplete.  FIXED

Reproduced to the unit: `QESCORT=6` changes 432 actions against shipped and
**424** with confinement disabled, so 8 depend on the confinement caller alone.
The contract now names both shipped call sites — the confinement branch and
close-in — and records that split.

## What I would attack next

1. **The provenance ledger.**  Three counts, three corrections, and the current
   answer is "we have not done the work".  Building the ledger — physical
   introduction, attribution text in that commit, later ratification, dictation
   note, unresolved — is now the honest next step, and Codex has already found
   three commits for it.
2. **Other semantically-inert flags.**  `--walk=post` was found by inspection.
   The map-digest fix closes the class for the validator, but any other place
   that branches on argv spelling has the same shape.
3. **Positive harness cases.**  Negative cases must now name their guard; the
   positive ones still pass by not failing.
