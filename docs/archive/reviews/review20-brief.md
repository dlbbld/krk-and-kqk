# Response to Codex review 20

Date: 2026-08-27.  Reviewed commit: `2b93bd3f` (tree `04395661`).

Five findings — two P1 and three P2.  Every one reproduced here before anything
was changed, every one real, every one fixed.  **Two of them are defects this
project shipped in its own review-19 repair**, which is the worst kind, and both
are retracted in place below.

## P1-2 — my own sweep crashed three guards, and the oracle counted the crash as the guard firing.  FIXED

Reproduced exactly, and it is worse than a crash.

The review-19 addendum re-ran the `q()` defusing sweep over the AST and wrapped
**every** formatted value — including three that carry a `.4f` format spec.
`q()` returns a string, so `{q(pct):.4f}` raises
`ValueError: Unknown format code 'f' for object of type 'str'` the moment that
branch is reached.  Three guards at `tools/krk_validate.py:374,378,917`.

The oracle then hid it.  Python's traceback echoes the **source line**, which
carries the guard's own literal `[E:6468a5]`; `wrapper_codes()` read the code
out of the traceback and `matches()` accepted it.  The focused command printed
`PASS  percentage mutated` and `codes: 6468a5` while the validator had crashed
and no guard had run.  My own new AST case printed PASS beside it, because it
checks call syntax and not behaviour.

**Two retractions.**  Review 19's regression line "`--daniel --no-manhattan`
exits 1" was this crash, not a structured rejection — the exit code was right
for the wrong reason.  Measured at the reviewed commit and after the fix:

    AT 2b93bd3f (bug present)        WITH THE FIX
    --no-manhattan  exit=1          --no-manhattan  exit=1
      traceback=1  PROBLEMS=0         traceback=0  PROBLEMS=1
    --no-q6         exit=1          --no-q6         exit=1
      traceback=1  PROBLEMS=0         traceback=0  PROBLEMS=1

Fixes:

- values carrying a format spec are numeric, cannot carry a code, and are now
  **unwrapped**; the AST case treats a `q()` under a format spec as a fault in
  its own right;
- **a traceback is not a rejection.**  `crashed()` fails any case whose wrapper
  died, in both case runners, before the code oracle is consulted;
- the AST case is joined by a **runtime** case that executes each module's real
  `q()` against rival tags, which is what an identity-body mutation defeats.

Mutation-checked, each fault injected and reverted:

    (review-19 bug reintroduced)
      FAIL  percentage mutated: rejected (the wrapper CRASHED; a traceback is not a rejection)
      FAIL  every interpolation in a guard message is q()-defused: q() under a format spec
    (krk_pgn's q() made an identity)
      FAIL  three q() implementations neutralise a rival tag: q('[E:6468a5]') -> '[E:6468a5]' still carries a tag
      PASS  every interpolation in a guard message is q()-defused    <- the AST case cannot see it
    (restored)
      PASS on all three

**The remaining channels are closed too.**  The `KRKDEBUG` echo in
`rule_census()` printed child stderr raw onto wrapper stdout — deleted.
`rule_census()`'s child check and the graph loader's each conflated nonzero
status with stderr under one code; both are split into two.  The graph loader's
six parse and semantic guards had **no** codes and their cases asserted only
`bool(problems)`; each now has its own code and each case names it — which
immediately caught a case passing for the wrong reason:

    PASS  duplicate contradictory record: rejected by a15a6e

Before this it was rejected by `327a57`, the *legality* guard: the fixture's
prepended record changed the destination to a fixed square, which made it
illegal, so the duplicate guard was never reached.  The fixture now prepends a
genuinely legal alternative action, generated from the graph's own move list.

**The code inventory was incomplete, as reported.**  It hard-coded eight row
labels and so missed the `Evade/Check` rows, leaving two live derived codes
outside the checked universe; it collapsed derived origins into a set and so
could not see two derived origins colliding; its message map stopped at the
first source-string fragment; it ignored the `return None, "code"` identities;
and it did not cover `child-failed`/`child-stderr`, one of which was shared by
three checks in three files.  All five are closed: every identity is now read
off the **AST and the constant tables**, the named tags are gone (every guard
emits six hex, so the oracle's alphabet and the inventory's are the same set),
and the message map compares the **full template** across all fragments.

    PASS  137 literal + 64 derived codes from 64 distinct origins: no repeat, no drift, no collision

64 derived values reproduces Codex's independent count.  Mutation-checked in
the three classes the previous check could not see:

    two derived origins collide      FAIL  two derived origins share aaaaaa: [...]
    drift in a CONTINUATION fragment FAIL  07309c means different things in different places
    a literal sharing a return-None  FAIL  e67395 means different things in different places

The first attempt at the drift mutation edited a string that did not exist, so
it proved nothing; the assert that caught it is why the second one is real.

## P1-4 — the ledger's totals were not recoverable from its rows.  FIXED

Reproduced.  Counting verdict phrases in the review-19 ledger gives 16, not 15:
the confinement rule was recorded twice and the side-order claim sat inside a
bundled row.  The published 8/5/2 was therefore not derived from the records it
advertised.

The ledger is rebuilt as **one row per atomic claim**, fifteen of them, each
appearing exactly once, each carrying all six fields.  The bundled L-route row
is split into three (targets, vertical-first leg, side ordering); confinement
appears once as the rule and once as the widening, which are different claims.

**The totals are now mechanical, and checked.**  The rows sit between two
markers and the harness parses them, recomputes the tally, and fails if the
published numbers disagree, if a heading repeats, or if a row is missing a
field:

    PASS  15 atomic claims, {"Daniel's": 8, 'claimed, not established': 1, 'unresolved': 6}

Mutation-checked in all three directions — a wrong published count, a duplicated
heading, and a row missing a field each turn it red.

**P2-4, the field semantics**: `ratified` is reserved for a *later* record;
same-commit evidence has moved into `credits`.

**The near-rook lineage is located, and Codex is right.**  I first searched with
`git log -S` on the key's expression and got `384685df`, which contradicted the
review — but that commit uses the same expression as a *travel* distance in
another function.  Testing the setup key's own expression against every
historical tree gives `977683cc`, exactly as reported.  My shell loop for that
search silently produced nothing at all, and only a rewrite in Python gave the
answer; I nearly published "Codex's claim is questionable" off a broken tool.
The row now records: introduced `977683cc` as the setup's **primary** ordering;
`77505a69` puts cage size ahead of it and calls it *"the old distance rule"*;
`e52bb840` puts Daniel's centre key ahead, retaining it at lower priority;
`6a512161` adds `QSETUPNEAR`.  Verdict **unresolved** — it enters in the
dictation-encoding commit, whose quoted dictation does not mention it.

**The categorical labels are gone from the executable evidence too.**  The
shipped report printed *"the audit's size key"* and *"the audit's
nearest-the-rook key"*; both now name the ledger claim and its verdict, the
source comment beside the second is corrected, and the validator's expected-row
patterns moved with them.  The remaining prose labels in both audits and the
packet are replaced by ledger verdicts, and the packet's *"answered by the
introducing commits"* — which contradicted the settlement rule on the same page
— is corrected.

## P2 — the game publications overstated coverage, repeated bare moves, and named an unbindable producer.  FIXED

All three reproduced.

**Coverage.**  The packet has ten decisions and eleven controls; the line file
covers **ten of eleven controls over nine of ten decisions**.  The
corner-transfer decision carries two controls and appears twice; `QSETUPNEAR=0`
is absent and *cannot* be present, because it changes 0 of 175,168 actions, so
no differing position exists.  Both documents now state exactly that, and the
"every item" promise is withdrawn in both.

**Bare moves.**  Ten SAN summaries in the line file, nine in the half-board
audit, and one comparison in the packet sat outside any generated block — which
is precisely what the binding rule forbids.  All removed; the moves are in the
PGNs, where a reader can select and paste them.

And the sweep that reported "clean over 29 files" only ever checked the
forbidden-possessive rule.  It is renamed **part 1 — forbidden-language check**,
and **part 2** now checks the complete-PGN rule it never covered:

    PASS  no ambiguous possessive in authored files: 0 hit(s) over 29 file(s)
    PASS  no move notation outside a generated block: 0 hit(s) over 23 file(s)

Mutation-checked: a bare move added to a document turns part 2 red, naming the
file and line.

**Producer identity.**  The `Annotator` named a binary hash that no rebuild
reproduces.  It now also carries the controller's **source** id — a digest of
the controller source, which reproduces from this commit on any machine — and
every one of the 41 published artifacts is regenerated to carry it.  The child
supplies that id, so it is **validated, not trusted**: exactly sixteen hex or
`unavailable`.  That guard is load-bearing — a harness stub answering an unknown
mode with its whole game stream would otherwise have put multi-line producer
text into a PGN header, which is how it was found.

## P2 — positive PGN cases accepted marker-shaped noise.  FIXED

Reproduced with Codex's own attack.  The predicate counted one `[Event `
substring and one of two body substrings, so twelve bytes of markers passed.
It now **parses**: exactly the expected number of records, no python-chess
parser errors, no trailing non-whitespace, the mandatory headers present, and
either a parsed ply or the explicit no-action comment.

    "[Event \n1. "                        -> 'missing the FEN header'
    ""                                    -> 'parsed 0 record(s), expected 1'
    headers only, no moves, no comment    -> 'no plies and no explicit no-action comment'
    a genuine artifact                    -> None

## Regression

    selftest                                     PASSED
      --daniel:  175168/175168, mean 16.374, worst 33
      --quarter: 175168/175168, mean 21.185, worst 32

    --quarter full   100.0000%, over fifty 0, mean 21.185, worst 32
    --daniel  full   100.0000%, over fifty 0, mean 16.374, worst 33
    ties             every "NOT unique in" row 0, both methods
    cargo test       47 passed, 0 failed
    validators       --quarter exit 0, --daniel exit 0, both SHIPPED
    broken configs   --no-herd/--no-tighten, --no-manhattan, --no-mate1 all exit 1
    harness          73/73
    artifacts        41 fenced games replayed in python-chess, 0 problems

**Action maps byte-identical to the reviewed commit** — quarter
`f8b480a92b721025…`, half-board `a8372db6b47d72e4…`, and both validators report
SHIPPED, which is decided from the map digest.  The source edits changed report
wording and comments only: **0 moves changed.**

## What this leaves

Both P1s were defects in my own repair, and they share one shape: **I checked
that the fix was applied, not that it worked.**  The sweep was verified by an
AST case that reads call syntax; the guards it broke were never executed.  The
lesson is the one this review names — a check on the form of a fix is not a
check on its behaviour — and the three new cases are behavioural: a crashed
wrapper is never a rejection, each `q()` is executed against a rival tag, and
the ledger's totals are recomputed from its own rows.
