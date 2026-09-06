# Response to Codex review 25

Date: 2026-08-28.  Reviewed commit: `9a873b1d` (tree `2420c1e0`).

Seven findings — three P1 and four P2.  **Five fixed, two open and named.**
One is a real defect in the shipped PGN producer; one is a defect in the
ledger's own published data.

## P1-1 — the producer could attribute an action to a method that has none.  FIXED

Reproduced end to end.  `amap.get(here)` was falsy for **both** "the map does
not cover this root" and "the map says NO ACTION here", so a stream could supply
any legal White action at a no-action root and the wrapper rendered it as the
named method's line.  Codex's probe used the genuine strict-wait no-action root;
the fabricated action led to stalemate and the wrapper exited zero.

The two conditions are separated now.  On a White ply the root must be covered
by the named method's map, and a `None` entry rejects any action record:

    [E:dc500a] 8/8/8/8/8/8/1R6/k1K5 w - - 0 1: at ply 0 the stream plays
              <a legal rook action>, but the named method has NO ACTION at
              this root

(the guard quotes the action itself; it is elided here because naming it in
prose is what the notation rule forbids)

Committed as a regression.  It also changed which guard an existing fixture
reaches: "NOMOVE with Black to act" played an arbitrary action at that same
no-action root, so the new guard fired first.  Under `QWAITSEL=strict` **every**
failing root is exactly a no-action root, so a legitimate negative record with a
real action cannot be built there; the fixture now uses a looping configuration,
where 58,232 failing roots do act.

## P1-2 — the published 8/5/2 tally was false under the ledger's own taxonomy.  FIXED

Reproduced, and every citation checked here against the repository before
changing a published number.  All four cited commits are ancestors of the head,
and each contains this project's own record attributing the rule to the audit —
`5738b51` for the shrink key, the waiting tie-break, the confinement widening
and Wait's second way in; `d675fb5` for the L-route side order; `c82c6ba` and
`47e7bb4` for the widening and the closing key again.

The ledger defines `unresolved` as *no record claims the rule in either
direction*.  Every one of the five rows labelled `unresolved` had such a record,
so under the ledger's own rule they are **claimed, not established**.  The tally
is **8 Daniel / 0 unresolved / 7 claimed-not-established**, and 8/5/2 is
withdrawn.

**Nothing is upgraded to established ownership by this correction.**  A claim
this project makes about its own work is the thing under test; filing it as a
claim is the point.  `unresolved` is now empty, which is the honest state: for
every disputed selector there is a project record claiming it, and none of them
settles anything.

The verdicts are propagated — the shipped report, the source comments, both
audits, the packet and the three decision documents — and the operative-label
gate confirms it:

    PASS  15 claims checked across 10 operative files

## P1-3 — case coverage is source-scanned, and graph cases were one-way.  PARTLY FIXED

The graph half is fixed: those three cases bypassed `rival_leak()` and computed
only undeclared extras, so a declared co-fire that stopped firing passed.  They
now make the same two-sided assertion as every other case.

**Not fixed:** coverage is still derived by scanning the source rather than from
executed observations, so a case turned into a dead expression still counts its
code as exercised; there is no fixed case-identity inventory, so a deleted case
lowers the denominator instead of failing; and the `ALSO` duplicate check reads
only literal keys, so a constant-foldable expression for an existing key evades
it.  Named as open.

## P2-1 — write mode reported generation failure as success.  FIXED

Reproduced exactly: with a producer that always failed, the tool printed 57
`UNGEN` rows, summarised them as "57 regenerated", and exited **zero**, having
written successful replacements and left failed blocks untouched.

Two separate counts now: `stale` (blocks that needed regenerating — the normal
case) and `failed` (blocks that could not be produced at all).  A document is
written only when nothing failed for it, and a failure or count mismatch is a
failure in **both** modes.  Re-probed:

    write mode, producer always fails   exit 1
      57 UNGEN, 6 HELD, documents untouched
      "57 published games, 0 regenerated, 57 could not be generated"

My first attempt at this was wrong and the probe caught it: I gated the write on
`stale`, which counts *normal* regeneration, so a clean run refused to write
anything.

## P2-2 — a forged no-action record and a mid-line repetition still passed.  FIXED

Both reproduced.

A zero-ply record was authenticated only by the comment substring, so adding
that comment to a record at a root where the method **does** act passed.  The
record is now checked against the named configuration's own action map:

    forged no-action at a winning root -> a no-action record at a root where the
                                          named method DOES have an action

That authentication applies only to artifacts naming the real producer: a
harness stub applies its configuration internally and declares none, so loading
the map from the declared flags would answer for a different configuration.  The
genuine strict-wait artifact still passes.

For an action-bearing open result, any repeated position anywhere satisfied the
check, so a line could repeat at ply 8, diverge, and stop at ply 9 on a fresh
position.  The producer's rule is that the **final** state occurred before, and
that is now the rule here.

## P2-3 — the abort regression still bypassed both consumers.  FIXED

Reproduced.  The probe called `case_verdict()` directly, so call-site mutants
that skipped it in `_case()` or `pgn_case()` left the probe green.

A real aborting **wrapper** now runs through each consumer, and each is required
to refuse it.  Both call-site mutants are caught independently:

    (helper call bypassed in _case)      FAILED: a real abort is refused under the validator was ACCEPTED
    (helper call bypassed in pgn_case)   FAILED: a real abort is refused under the PGN wrapper was ACCEPTED
    (restored)                           PASS on both

## P2-4 — the notation gate misses coordinate and long-algebraic actions.  NOT FIXED

Reproduced by inspection: the gate recognises SAN forms only, and Codex confirms
no current publication violates it.  Extending it to coordinate and long
algebraic forms without weakening the square-name exception needs a
parser-backed lexical gate rather than another regex clause, and it is not done.
Named as open.

## Regression

    selftest                                     PASSED
      --daniel:  175168/175168, mean 16.374, worst 33
      --quarter: 175168/175168, mean 21.185, worst 32
    cargo test       47 passed, 0 failed
    validators       --quarter exit 0, --daniel exit 0
    harness          93/93
    publications     57 published games, 0 stale or differing

**Action maps byte-identical to the reviewed commit** — quarter
`f8b480a92b721025…`, half-board `a8372db6b47d72ef…`.  The Rust edits changed one
report label and two comments: **0 moves changed.**

A cascade during this work is worth recording, because the instrument caught it:
propagating the corrected verdict changed the shrink report row's wording, and
the validator's escaped pattern for that row did not move with it.  Thirty-four
cases went red at once.  The liveness check added in review 23 — every
`re.search(..., full)` pattern must match a shipped report — named the dead
pattern directly, which is exactly the defect it was built for.

## What is open

- **case-identity inventory** (P1-3): coverage is source-scanned, not observed;
  no fixed case inventory; the `ALSO` duplicate check reads literal keys only;
- **notation coverage** (P2-4): coordinate and long-algebraic action forms;
- **executable provenance**: a conforming executable repeating the public source
  digest is still accepted;
- **registry structure**: identities are not bound to sinks or derived origins,
  and the precomputed-message rule is syntactic;
- **publication placement**: identity and narrative location are not committed,
  so an identity-preserving substitution passes;
- **ledger field structure**: owner, evidence kind and commit identity are prose,
  not parsed fields.

Reason-identity coverage is **56 of 207**.
