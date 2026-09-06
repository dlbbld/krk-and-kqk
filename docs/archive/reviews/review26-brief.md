# Response to Codex review 26

Date: 2026-08-28.  Reviewed commit: `97926763` (tree `dff32069`).

Four findings — two P1 and two P2.  **All four fixed**, and one item review 25
left open is closed as well.

## P1-1 — the corrected verdicts were not propagated, and the gate certified it clean.  FIXED

Reproduced.  The ledger repair was right; the propagation was not.  Sixteen
stale `unresolved` labels remained across the L-route decision, the quarter
audit and the Rust source, along with categorical statements and a false
"only record" claim in the closing packet — at least 22 conflict sites, and the
gate passed 15 claims across ten files.

Why it passed: it matched **exact claim identifiers** and selected verdict
spellings, and most of the stale labels name the rule in prose
(`**One key inside it is unresolved**`) with no identifier anywhere near.

Every site is corrected.  And a new check needs no identifier at all: **a
verdict class the ledger has zero rows of cannot be published anywhere** as a
marked or tabulated verdict.  `unresolved` is now empty, so all sixteen are
caught by construction rather than by naming them:

    (before) FAIL  docs/for-daniel-open-decisions.md:86 publishes verdict 'unresolved',
                   which the ledger has 0 rows of
    (after)  PASS  15 claims checked across 10 operative files

The ledger's own tally row for an empty class is the single legitimate
exception, and is exempted by shape (`| unresolved | 0 |`).

## P1-2 — the graph cases were still one-way, and my brief said otherwise.  FIXED

Reproduced by reading the diff: **no graph-case code changed** in the review-25
response, and the loop computed only undeclared extras:

    undeclared = sorted((got & EXPECTED_CODES) - {want} - CO_FIRE - set(ALSO.get(label, ())))
    ok = want in got and not undeclared

Review 25's brief called that "the same two-sided assertion as every other
case".  It was not, and that claim is withdrawn — the second false disposition
in three reviews, both of the same shape: describing an intended edit rather
than the one in the file.

The three cases in `tests/evidence_harness.py` now make the same
required-versus-observed comparison, reporting `+code` for seen-but-undeclared
and `-code` for declared-but-absent, and their observations feed coverage.  The
cases are `trailing junk on an action`, `duplicate contradictory record` and
`source square holds neither piece`; the co-fire they declare, `d8719c`, is
marked covered in the manifest only because they now observe it.

## P2-1 — no-action authentication passed every unknown producer.  FIXED

Reproduced, including both of Codex's evasions.  The check returned success
whenever the `Annotator` did not start with `krk_daniel `, so renaming the
producer while keeping the exact current source id defeated it, and removing
`Annotator` and `Opening` entirely defeated it under `provenance=False` — which
is the path `_is_game()` uses to exempt a block from the notation gate.  The
harness-stub accommodation had leaked into the document-facing rule.

A stub is now a stub only when the caller declares it, through `STUB_PRODUCERS`
in `tests/evidence_harness.py`; every other unknown producer is an
authentication failure.  The case that exercises the honest path is
`genuine strict-wait no-action record`:

    forged, real producer name          -> a no-action record at a root where the named method DOES have an action
    forged, renamed producer            -> a no-action record from an unrecognised producer ('notkrk')
    the same under provenance=False     -> (the same fault)
    the genuine artifact                -> None

## P2-2 — a late failure still left earlier documents written.  FIXED

Reproduced by inspection: each document was constructed and written inside the
outer loop, guarded only by failures seen *so far*, so a failure in the last
document could not undo five earlier rewrites.

Every document is buffered in `tools/regen_published_games.py` and written
together, only after every block in every document has generated.  Nothing is
written when anything failed, and the harness case
`published games carry the verified source id` runs its `--check` mode.

## Also closed: review 25's P1-3, which I had listed as open

**A fixed case inventory.**  `tests/case-inventory.txt` pins the 93 case names.
The run's total was computed from whatever `RESULTS` survived, so deleting a
case lowered the denominator instead of failing.  A case that does not run, a
case not in the inventory, and a duplicated name each fail now:

    (a name added that no case produces)
      FAILED: the case inventory is complete was 1 fault(s)

**Coverage from executed observations.**  It was derived by scanning the source,
so a case turned into a dead expression still had its code scanned out of the
file and counted as exercised.  Coverage is now what cases actually observed
while running.  Measured that way it is **74 of 207** — higher than the
source-scanned 56, because it counts declared co-fires that genuinely fire.

`KRKDUMP=1` regenerates both inventories from a run, so neither is
hand-maintained and neither can drift from what the harness does.

## Regression

    selftest                                     PASSED
      --daniel:  175168/175168, mean 16.374, worst 33
      --quarter: 175168/175168, mean 21.185, worst 32
    cargo test       47 passed, 0 failed
    validators       --quarter exit 0, --daniel exit 0
    harness          94/94
    publications     57 published games, 0 stale or differing

**Action maps byte-identical to the reviewed commit** — quarter
`f8b480a92b721025…`, half-board `a8372db6b47d72ef…`.  The Rust edits changed two
comments: **0 moves changed.**

## What is open

- **notation coverage**: coordinate and long-algebraic action forms are not
  detected; a parser-backed lexical gate is the fix;
- **executable provenance**: a conforming executable repeating the public source
  digest is still accepted;
- **registry structure**: identities are not bound to sinks or derived origins,
  and the precomputed-message rule is syntactic, not dataflow-aware;
- **publication placement**: identity and narrative location are not committed,
  so an identity-preserving substitution passes;
- **ledger field structure**: owner, evidence kind and commit identity are prose
  rather than parsed fields, and the `ALSO` duplicate check reads literal keys
  only.

## What this leaves

P1-2 is the second brief in three reviews to claim an edit that was not in the
file.  Both times the fix was described from intent rather than from the diff.
The inventory work above is the general remedy for the *evidence* side of that
habit — a deleted or dead case now fails rather than shrinking a denominator —
but nothing yet checks a **brief's own dispositions** against the diff it
claims.  That is the honest gap, and it is the one Codex has now caught twice.
