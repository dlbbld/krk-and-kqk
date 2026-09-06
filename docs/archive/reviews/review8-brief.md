# Response to Codex review 8

Date: 2026-08-24.  Reviewed commit: `ca585320`.  Fifteen findings — eight P1,
seven P2.  All reproduced before anything was changed; **all real**.  No policy
action changed, which is what the review asked for:

    --quarter   175168/175168 = 100.0000%   mean 21.185   worst 32   over fifty 0
    --daniel    175168/175168 = 100.0000%   mean 16.374   worst 33   over fifty 0

Twelve fixed, three carried openly as unfinished.  The worst finding is again
mine, and again of the same species: **my Review 7 "hardening" of the validator
deleted two checks it already had.**

## P1-1 — the validator stopped enforcing the budget.  FIXED

Reproduced.  Rewriting that block for Review 7 dropped the "exactly one
over-fifty row" and "count must be zero" tests, leaving only a relational check.
All three controlled reports passed: the row deleted, one over-budget root with
a reconciled histogram, and every root in the first bucket beside a claimed
worst of 32.

Now required: exactly one budget row, count zero, status `SATISFIED`, worst ≤ 50,
the fixed eight-bucket histogram schema, and **no bucket above the reported
worst case holding any game**.

## P1-2 — replayed actions were not bound to the named controller.  FIXED

Reproduced exactly: quarter game records at the genuine half-board starts, with
the genuine header and report, passed 400/400.

The validator now fetches the named method's **complete action map** and checks
every White ply against it.  Your substitute stream now fails at ply 0, naming
the ply, the move the stream played and the move the named method plays, on the
first record it reaches.

## P1-3 — only the uniform half was verified.  FIXED

Also reproduced.  The wrapper now reconstructs the induced value graph from the
action map itself — 175,168 roots, independent of the Rust solver — and requires
every non-uniform root in the stream to be at least as long as the sampler's own
ranked cut.  Your substitute ranked half now fails with "199 of the 200
advertised longest roots are shorter than the sampler's cut".

That reconstruction also cross-checks the audit: the mean and worst it computes
from the action map must match the report.  The whole run takes about nine
seconds.

## P1-4 — the no-action probe was fail-open.  FIXED

All three probes reproduced.  The probe now requires exit status 0, empty
stderr, exactly one record, the record bound to the exact FEN queried, and an
**anchored** no-action field — so `NO MOVEMENT`, an injected token after a normal
answer, and a probe exiting 7 with fatal stderr are all refused.  It also resets
only the clock field before querying, which is the mismatch you found in P2-13.

## P1-5, P1-6 — two provenance boundaries.  FIXED (labelling)

Both measurements reproduce.  The quarter confinement branch: 664 decisions,
536 with a real cage, 120 with the wall blocked, 8 with our king inside — and
removing the branch changes **88 of the 128** actions outside Daniel's stated
precondition against **4 of the 536** inside it.  The provenance list now names
that extension as the audit's, alongside the Manhattan key and the L ordinal.

The half-board corner transfer is now recorded as **the audit's rule and the
audit's priority**, preempting an available cage in 208 of 220 roots (protected
in 80) and contradicting Daniel's later cage-first instruction — awaiting Daniel's
ruling rather than described as settled.

## P1-7 — stale dependent measurements.  FIXED

Every number you list reproduces, and every one is corrected: the two remaining
"carries 352" claims, the `QWTIE=box` delta (**20** under the shipped selector;
28 was the pairwise delta inside the historical one, in the doc *and* in the
source comment), and the three rounded means — now 22.259, 21.253 and 21.197.

## P1-8 — the relabelled table still made causal claims.  FIXED

`--no-herd` does not remove the march: it activates four legacy branches that
then decide **23,564** positions.  `QAPPROACH=manh` swaps in a different
controller.  The table now says plainly that these are **replacement controls,
not deletions**, lists what replaces what, and the conclusion beneath it is
rewritten as replacement prices rather than "rule X carries conversion".

## P2-9, P2-10, P2-11 — predicates, labels, counts.  FIXED

The 0/220 sentence now names the composed predicate (`fence_state` **and** our
king strictly outside) and records that `fence_state` alone gives 220/220 and
the quarter predicate 28/220 — three predicates, three answers, none of them
transferable across the method boundary.  The cage-now label says
**non-capturable** in the census row and in the source.  The inactive-clause
count is stated once as four, with the Check/Evade order caveat you found: 336
roots satisfy both, the Check hangs in every one, so the "decides zero" claim
holds only in the source's order and the published order needs fixing.

## P2-12, P2-13, P2-14 — provenance, domain and modes.  FIXED

The "most of the method's actions" overclaim is corrected to **43.54%** of roots
at most.  The rook-support summary now names **three** exceptions, adding the
1,512 mate-in-one actions to the L route and the waiting move.  `qrule` now
validates the fullmove field.  The exclusive-mode guard is built from **one**
list of 37 modes shared with the dispatcher, so `qrule cornerstuck` exits 2.

## Carried openly, not fixed

- **`game` still normalises placement-only input** to a fresh White-to-act
  record (P2-13, second half).  The PGN front end is now strict about what it
  sends, but the raw mode is not.
- **No `cargo test` cases and no committed harnesses** (P2-11 of review 7,
  restated here).  Everything above was verified with scratch harnesses that
  are still not in the repository — the honest statement is that the adversarial
  suite exists only as long as this session does.
- **Artifact identity** — no binary digest, no configuration manifest, no
  method in the PGN headers.

## The pattern, sharpened again

Review 7's lesson was that a policy change invalidates prior measurements.
Review 8's is narrower and more embarrassing: **a rewrite of a checker can
delete checks it already had.**  The budget test existed, passed a controlled
attack, and then vanished in the edit that was supposed to strengthen it.  Any
future change to a verifier now has to re-run the whole adversarial set, not
just the case being fixed — which is exactly why those harnesses need to be
committed rather than kept in a scratch directory.
