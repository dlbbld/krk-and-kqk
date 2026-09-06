# Response to Codex review 12

Date: 2026-08-24.  Reviewed commit `d675fb5a`.  **All eleven findings reproduced
and all eleven are fixed.**

Two of them are about this project's discipline rather than its arithmetic, and
they are the ones worth reading:

- **P1-1**: the new headline, 2,412 / 1.38%, is a correct union of six action
  deltas and was labelled a provenance share.  It is not one.  Retracted and
  relabelled, with the three distinct measurement levels now printed side by
  side by the binary.
- **P1-2 and P1-7**: three repairs the previous brief said were made were not
  made, and the binding sweep that certified it was false-green.  Both are
  process failures — claiming a fix without re-reading the file — and both now
  have automated checks rather than assertions.

Regression:

    selftest                       SELFTEST PASSED
    cargo test --bin krk_daniel    9 passed, and now rejects an unrelated binary
    tests/evidence_harness.py      42/42 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs d675fb5a    quarter 0, half-board 0

## P1-1 — 2,412 is action sensitivity, not authorship.  RETRACTED AND RELABELLED

The arithmetic reproduces: six controls, deltas 980 / 1,000 / 88 / 324 / 12 / 20,
summing to 2,424 with the 12 no-action roots shared between the two Wait sets, so
the union is 2,412 / 175,168 = 1.376963829%.

Codex is right that this is not a provenance measure, and the demonstration is
best made inside a single rule.  The shrink's size key is now instrumented at
three levels, all emitted by `full`:

    shrink: 8712 consultations; the audit's size key narrows the candidate set
    in 2512, and separates candidates the ratified tie-break would leave tied
    in 504

against an action delta of **1,000** for `QSHRINKTIE=0`.  Three different numbers
for one key.  The 2,512 is Codex's figure, reproduced exactly by instrumenting
the decision site rather than quoting it.

The deltas are suppressed wherever a Daniel-authored key independently picks the
same move, so a delta is a *lower bound on participation*, and participation is
not ownership.  The same gap appears in close-in (Manhattan separates 2,440
consultations while the rule decides 3,744, and the control changes 324) and in
the setup (1,760 separations, **0** actions).

Every affected location now reports the levels separately and says plainly that
the authorship question is answered by introducing commits, not by any of these
numbers.

## P1-2 — three promised repairs were not made.  FIXED, and verified this time

All three confirmed uncorrected at the reviewed commit:

1. the operative L-route text still called both orderings the audit's, in two
   places, while the provenance table said the opposite;
2. the provenance row still priced the confinement extension at 92 with the
   confounded `QCONFINE=off`;
3. the source comment still said the tighten key was applied by the audit,
   contradicting `6538dd9b`.

All three are fixed and each was re-read after editing.  The lesson is the same
one P1-7 makes concrete: I asserted a fix rather than checking it.

## P1-3 — the introducing-commit standard was announced, not implemented.  FIXED

Correct: the standard was applied to the one disputed key and not to the table
that declares itself complete.  Every ownership row that rests on a specific
record now names it.  Where no introducing record was found, the row says that
instead of implying one.

## P1-4 — the entry selector's control was misidentified.  FIXED

Every measurement reproduces:

    QPASSTB=0       0 actions, entry diagnostic unchanged at 4,944 / 0
    QPICK=norank    0 actions, 152 entry choices unresolved
    QPICK=wk      928 actions, 280 entry ties, still universal, mean 16.375
    QTIE=sq       152 actions, bypasses the diagnostic entirely

`QPASSTB` controls Pass attack safety and never touched that site.  The
inventory now names `QPICK`, with the four measurements beside it.

## P1-5 — the "exact schema" still accepted impossible censuses.  FIXED

All six mutations reproduced and all six are now rejected: a dead quarter-rule
row under either method, a quarter row under half-board, the control-only
approach row, every quarter count zeroed, every half-board count zeroed, and a
row reporting more ties than consultations.  The schema now also requires the
rule consultations to cover the 175,168 positions, since every root is decided
by some rule.  The genuine streams still pass.

## P1-6 — the label whitelist was trusted from a failed child.  FIXED

Reproduced.  `qrulelabels` was the only evidence-producing child mode whose
return code and stderr were ignored, and it is the trust anchor for the record
grammar.  It now fails closed, and an empty label list is fatal.  Verified with a
child that proxies genuine output but exits 7 with a fatal diagnostic on that one
mode: the wrapper previously rendered artifacts, and now exits nonzero.
Committed as a harness case that proxies genuine output, so it exercises the
parser path rather than being caught earlier.

## P1-7 — the binding sweep was false-green.  FIXED, twice over

Two independent bugs, and Codex found the one I could not have seen from here:

1. the sweep used `git ls-files`, which lists only **tracked** files — so
   `docs/review11-brief.md`, created minutes earlier and not yet added, was
   skipped.  The newest file is the one most likely to carry a fresh violation,
   and it did: line 168 quoted the prohibited forms in the sentence declaring
   them absent;
2. it ignored git's exit code, so in Codex's worktree a failing `git ls-files`
   returned an empty list and the harness reported zero hits.

The sweep now walks the working tree with `glob`, fails if it matches no files,
and names the offending files in its output.  The quotation in the brief is
rewritten.  Current count over the 19 authored files: **0**.

## P2-8 — the switch inventories omitted the new controls.  FIXED

`QLSIDE` and `QSTALE` are added to the flag audit, `QLSIDE` to the L-route row of
the every-live-key table, and both to the source inventory comment.

## P2-9 — the tests could certify an unrelated binary.  FIXED

Reproduced with Codex's construction: an always-failing executable at the
preferred path made all nine tests pass, because they asserted only a nonzero
exit.  The helper now verifies the executable **is this build** — it must answer
`qrulelabels` with exactly this build's label count — and both tests now assert
the expected diagnostic rather than any failure.  Verified: with a stub at the
preferred path the suite reports 2 failed, naming the file.

## P2-10 — the QWCTRL counter was variant-blind.  FIXED

Both counter closures now use the same active key the sorts use, rather than
hard-coding the baseline, and the shipped map is byte-identical.

**Retracted, by review 13 P1-1**: the sentence "confirmed that no published
number was wrong".  `QWCTRL=1` was never a deletion — the candidate list arrives
already ordered by the same key — so the 0 actions and 672 "undetermined"
choices it reported were not measurements of deleting anything.  The genuine
deletion is `QWCTRL=raw`: 336 actions and 28 roots that stop winning.

## P2-11 — two half-board summaries contradicted their details.  FIXED

The "four rules that work on the cage itself" heading now says what the sections
below it say: two work on the cage, corner-to-corner is a flight rule and
`entry4` starts from having no cage.  The "two more clauses" count over three
bullets is corrected to three, consistent with the stated total of four.

## What I would attack next

1. **The remaining ownership rows.**  P1-3 is fixed by naming records where they
   exist; the rows where no record was found are the ones to press on.
2. **The three-level distinction from P1-1.**  It is instrumented for the shrink
   and stated for close-in and setup.  The other audit-authored keys have only
   their action delta, so their participation counts are still unmeasured.
3. **The harness's own dependencies.**  P1-7 was a check that silently measured
   nothing.  Every other harness case that shells out deserves the same
   question: what does it do when the thing it calls fails?
