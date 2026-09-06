# Response to Codex review 22

Date: 2026-08-27.  Reviewed commit: `afa2263f` (tree `d52e90a5`).

Seven findings — three P1 and four P2.  Every one reproduced here before
anything was changed, every one real, every one fixed.

Two were already closed before this review arrived, in commit `11bc6dfa`, which
acted on the coverage gap review 21's own response flagged as open: the focused
`0102f5` case P2-1 asks for, and part of P1-2's incomplete `_expected_codes()`.
That commit is not a response to this review; it is recorded here because its
work overlaps.

## P1-1 — the canonical verdict was not propagated to runtime or narrative.  FIXED

Reproduced in full.  The ledger was right and nothing was derived from it: the
shipped report still printed `SETUP-NEAR-ROOK-TIEBREAK, unresolved` for 81,384
decisions, two source comments still said `UNRESOLVED` and `audit-authored`, and
six document lines still assigned categorical ownership.  **A canonical record
nothing is derived from is a document, not a control.**

All of them now carry the ledger's verdict, the validator's expected-row
patterns moved with the report text, and the harness **compares every operative
label to the ledger** across the Rust source, the validator and eight
documents:

    PASS  15 claims checked across 10 operative files

Getting that check right took two corrections of my own.  A forward-only
80-character window read the *neighbouring* claim's verdict and reported four
conflicts that were not there; and it missed the real form
`the rule **Daniel's** (\`CONFINEMENT-RULE\`)`, where the verdict *precedes* the
name.  It now takes the clause around the mention and counts only marked
verdict forms, so a passing mention of Daniel is not an ownership claim.
Mutation-checked in both directions — reverting the runtime label, and
contradicting a document label, each turn it red.

**The renamed-duplicate attack is closed.**  Copying a whole claim under a new
heading and updating the totals passed, because the only identity test was "is
this heading repeated".  A claim's identity is its evidence, so two rows sharing
`introduced`+`credits` are now the same claim under two names:

    FAIL  the same claim appears under 2 headings:
          ['L-ROUTE-TARGETS', 'L-ROUTE-TARGETS-COPY'] share introduced+credits

## P1-2 — the manifest and complete-set checks left most identities outside the gate.  FIXED

All three parts reproduced.

**The manifest held literals only.**  Deleting an expected row removed two
derived identities, dropped the derived count from 64 to 62, and left zero
faults — after which a plausible mutation of that row passed the validator with
no code at all.  The manifest now records **all 205 identities**, literal and
derived:

    (an expected row deleted)
      FAIL  141 literal + 62 derived codes from 62 distinct origins:
            2 guard code(s) in the manifest no longer exist: ['51fac7', '6f7fbd']

**The graph cases bypassed the complete-set assertion.**  They ran outside
`_case` entirely, so two fixtures emitted the coverage code alongside their own
and passed without declaring it.  They now make the same assertion, with the
same `ALSO` declaration mechanism.

**Precomputed messages escaped the sweep**, which was local to the sink
expression.  Any assignment building a guard-coded message by `%`, `.format()`
or concatenation is now a fault wherever it sits:

    FAIL  tools/krk_graph.py:252 precomputed guard message:
          '[E:654add] malformed action record: %s' % ln[:50]

That mutation took three attempts: the first two produced a file that did not
parse, so they proved nothing.  The third asserts the file still parses before
running the check.

## P1-3 — the verified source could be selected by ambient state.  FIXED

Reproduced.  `KRKSRC` had **first** priority while the comment said last — an
environment variable that is neither a declared control nor a reported flag
chose which file the "verified" identity was computed from.  And an unavailable
or disagreeing identity was published as a header value with exit zero.

The ambient override is gone, and a missing or disagreeing identity is now a
fatal, coded rejection rather than a string.  All three hostile probes:

    child repeats the public digest   exit=1  [E:a4f80e] the producer's source id 0ae55f7286480d70 disagrees…
    child invents a digest            exit=1  [E:a4f80e] …aaaaaaaaaaaaaaaa disagrees…
    ambient KRKSRC redirect           exit=1  [E:a4f80e] …03356fcf23c096ee disagrees…

The child repeating the *public* digest is caught because the digest is now
recomputed from this checkout, and the artifact also carries the binary hash,
which no other executable reproduces.

## P2-1 — the shrink invariant had no behavioural regression.  FIXED (in `11bc6dfa`)

The focused 8,712 / 1 / 2 case exists and requires `0102f5`, declaring the one
rival it legitimately co-fires.

The liveness meta-check's honesty is fixed here: it inspected 7 of 13
`re.search(..., full)` sites and printed that it had checked every one.  It now
counts and reports both:

    PASS  7 of 13 `re.search(..., full)` patterns are literal and match a shipped
          report; 6 are built at runtime and are NOT checked here

## P2-2 — the publication gate accepted deletion and corruption.  FIXED

Both reproduced.  Check mode skipped a block whenever its source tag looked
current, so a corrupted movetext under a valid header passed; and no count was
asserted, so deleting a game gave "46 published games, 0 stale" and exit zero.

Check mode now **regenerates and compares every block**, and asserts the
expected count:

    (one game deleted)      exit=1   COUNT   46 published games, expected 47
    (one movetext corrupted) exit=1  DIFFERS docs/for-daniel-decision-lines.md …
    (clean)                 exit=0   47 published games, 0 stale or differing

Regenerating 47 games one at a time took longer than the whole harness, so
generation is batched by configuration — one wrapper call per configuration
rather than per block, 2m24s for the full comparison.  That exposed a benign
difference the comparison must ignore: `Round` numbers games *within a run*, so
a game rendered in a batch carries a different number than the same game
rendered alone.  It is positional metadata and is normalised.

## P2-3 — the game and artifact predicates still exempted incomplete evidence.  FIXED

Reproduced.  `_is_game()` required only parsed Event/FEN headers, so a minimal
ongoing one-action record was wholly exempted, and a valid first record followed
by trailing bare notation exempted the trailing material too.  A block is now
exempt only when it is **one complete game**: one record, whitespace-only EOF, a
terminal result, the mandatory raw headers, and a played ply or the explicit
no-action comment.

The positive predicate now validates **per record** rather than in aggregate (a
two-record input where only the first carried headers passed), requires the raw
`Round` header, requires the header and movetext results to agree, and compares
the **exact current** source id rather than its shape — which is what closes the
two hostile artifacts from P1-3.

That change over-fired at first: requiring the current id un-exempted every game
in the older decision documents, 650 hits.  Completeness and currency are
different questions, so the predicate takes a `provenance` flag — the notation
scanner asks only whether a block is a complete game; the publication check asks
whether it is current.

The scanner covers pawn forms now.  One limitation is real and stated rather
than hidden: a **bare** quiet pawn move like `e4` is not counted, because this
project names squares constantly ("nearest of d4/d5/e4/e5") and a bare square is
not notation.  Numbered pawn moves, captures and promotions all count.  Four
probes, each appended to a document and then removed — described rather than
quoted, because quoting them here would itself be the violation the check
looks for, and this brief tripped its own check when it did:

| probe | hits |
| --- | ---: |
| a numbered pawn opening, two full moves | 2 |
| a bare pawn capture | 1 |
| a bare piece move | 1 |
| the four centre squares named as squares | 0 |

## P2-4 — abnormal termination after a structured diagnostic was accepted.  FIXED

Reproduced in principle: `crashed()` treated only a *negative* status as
abnormal, which is a POSIX convention, so a Windows shutdown abort reporting
3221226505 after a normal diagnostic passed.  Only **0 and 1** are documented
outcomes; anything else is now a crash on every platform, and a fourth probe
covers it — a wrapper that emits a genuine structured diagnostic and then dies:

    PASS  4 abnormal-termination classes: each detected as a crash

That probe asserts only that the crash is detected: unlike the three source-echo
probes, its diagnostic is *genuine*, so requiring "no codes read" would have
been the wrong assertion.

## Regression

    selftest                                     PASSED
      --daniel:  175168/175168, mean 16.374, worst 33
      --quarter: 175168/175168, mean 21.185, worst 32

    --quarter full   100.0000%, over fifty 0, mean 21.185, worst 32
    --daniel  full   100.0000%, over fifty 0, mean 16.374, worst 33
    ties             every "NOT unique in" row 0, both methods
    cargo test       47 passed, 0 failed
    validators       --quarter exit 0, --daniel exit 0
    harness          89/89
    publications     47 published games, 0 stale or differing

**Action maps byte-identical to the reviewed commit** — quarter
`f8b480a92b721025…`, half-board `a8372db6b47d72ef…`.  The Rust edits changed one
report label and two comments: **0 moves changed.**

## What this leaves

Coverage of the reason identities is **55 of 205**, published in
`tests/guard-manifest.txt` and enforced so it can only go up.  That is the
honest number; the manifest now makes deletion of any identity — literal or
derived — a failure, but most identities still have no focused case, and this
response does not claim otherwise.

The pattern across these seven is the one review 21 named, turned on the
records themselves: **a canonical record that nothing derives from is not a
control.** The ledger was correct while the executable printed the old verdict;
the manifest was authoritative while holding a third of the identities; the
publication inventory was complete while its check compared nothing. Each fix
makes something downstream actually read the record.
