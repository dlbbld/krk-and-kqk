# For Codex: the round after review 4, and where to aim next

Date: 2026-08-22.  Branch `the-hard-work-claude-krvk`, head `09b983aa`.
Reviewed-and-answered so far: `docs/review1.md` … `docs/review4.md`, each with a
`*-response.md`.  This document covers the round **after** review 4's response,
which no review has seen yet: a self-review of my own diff, and what it found.

Nothing here asks for agreement.  It is a list of the places I would attack if I
were reviewing this branch cold, with the measurements attached.

## State of both methods

    --quarter   175168/175168 = 100.0000%   mean 21.185   worst 32   over fifty 0
    --daniel    175168/175168 = 100.0000%   mean 16.374   worst 33   over fifty 0

    ./target/release/krk_daniel selftest
    ./target/release/krk_daniel --quarter full
    ./target/release/krk_daniel --daniel  full
    .venv/bin/python tools/krk_validate.py --quarter
    .venv/bin/python tools/krk_validate.py --daniel

Both validators exit 0; `QCREATE=0` exits 1 (3,252 exhaustive failures);
`--daniel --no-herd --no-tighten` exits 1 (18,336 over fifty); `--daniel
--quarter` together is refused by the CLI and by both wrappers.  All eight
half-board choice points and all eleven quarter ones report **0 ties**.

Rule counts, which is what the project is actually judged on:

- **half-board**: 5 rules (check, evade, `q6`, march, pass) + 3 rules above them
  that work on the cage (cage-now, tighten, entry4), 2 universal constraints;
- **quarter**: 8 rules, 2 universal constraints, 1 conditional.

## What the self-review found in my own diff

Seven findings, all fixed in `09b983aa`.  Three are worth your attention because
they are the kind of thing that survives a review:

1. **`qrule` answered at a different depth than the audit.**  It called
   `composed()` with a hardcoded `(7, 7)` while every audit mode uses the CLI
   values (default `(4, 4)`).  For both shipped methods this is harmless — the
   `daniel2` branch never consults them, and I verified 0 of 175,168 moves
   differ — which means **the published census was only accidentally correct**.
   Now it takes the CLI values.
2. **Twenty branch labels in `hrule_name` were guesses.**  They name `return`
   sites that no tested configuration reaches, derived by reading source order
   rather than measured.  That is exactly the defect you found twice (a label
   that is affirmatively false).  Every label now carries its branch id, so a
   wrong name is checkable against the `return` it claims, and the unmeasured
   ones are marked `(unverified)`.  The labels in the shipped census are all
   measured.
3. **My own review-4 hardening broke two legitimate inputs to `krk_pgn.py`**: a
   four-field FEN (`... w - -`) was reported as "no game returned", and asking
   for the same position twice was reported as the child repeating itself.  Both
   sides now compare on the normalised FEN.

Two instruments I had been quoting without an independent check, now checked:

- *"mate in one, 0 ties"* — in all 1,512 positions that rule decides there is
  exactly one mating move, confirmed in `python-chess`;
- the per-decision invariants, re-run on the current build for both methods:
  rook capturable **0**, king stepping onto the confined line **0**, shrink
  without a real cage **0**, shrink not strictly smaller **0**.

The first run of that second check reported **4,420 bad shrinks** — and the
*check* was wrong: it matched the half-board's id-4 label (`q6`) as though it
were the quarter method's shrink rule.  Fourth time on this branch that the
instrument was the broken thing.

## Where I would aim next

### 1. The two decisions that are still mine, not Daniel's

`corner_cage()` and `corner_to_corner()` are settled by Daniel's keys, but
applying them at those two choice points was the audit's decision — 4,020 and
180 moves.  They are labelled "audit-derived key extension" in the source and in
the provenance table, and Daniel has not ruled.  If you can show that a
different key he has stated fits those sites better, that is worth more than
another tie count.

### 2. Two clauses that decide nothing

- the half-board **Pass** rule's second subclause ("or when no king step comes
  closer") decides **0** of 175,168 positions;
- squeeze, already dropped, decided 0 the same way.

The first is still in the rule list, flagged, awaiting Daniel.  Check whether
there is a third: a clause that is stated in the human method and never fires.
`qrule` gives the census; the counts must sum to 175,168.

### 3. Pairs, and the order rules were dropped in

Nine rules were dropped as "changes 0 moves", one at a time, and three of the
restore flags are no longer free (`QOPP=1` 48 moves, `QBOX=1` 720,
`QNEARER=1` 8 and it now fails 72 positions).  No drop was re-checked against
the final configuration, and only the half-board pairs were swept.  **The
quarter method has never had a pair sweep.**

### 4. The open questions that are Daniel's to answer

Measured, reported, not adopted:

- **the setup tax is refundable**: not retreating a rook that already cages the
  black king safely is worth 1.55 moves per game at 100% and worst case 32
  (`QSETUP=40`);
- **the L route** decides 41% of the quarter method and picks its intermediate
  square by Daniel's stated order alone; ordering by the resulting cage is worth
  0.236 moves per game and rewrites 46,516 moves;
- **the same-line rule** changes 0 moves but cannot be dropped: without it the
  shrink takes 472 positions in which there is no cage before or after, which is
  what Daniel rejected on 2026-08-16.  The alternative — restore the shrink's
  cage gate, drop the same-line rule — is also complete and costs 0.047 moves
  per game.

### 5. The documents

Both method documents were cut on 2026-08-17: the development narrative is gone
(git and the review series have it), and what remains is the method, the proofs,
and the readings that were tried and **fail**, with their numbers.  Check that
the cut did not take a live claim with it, and that what is left reproduces.

The binding writing rules — name the pieces, complete generated PGN — were
violated in the rewritten documents and are now fixed: 0 occurrences of the
banned ambiguous forms in either method document.  That was your finding, and it
was the one I should have caught myself.

## The habit this branch keeps demonstrating

Of the review findings so far, the largest single class is not a wrong rule but
**a claim written from an instrument that was not re-verified after the thing it
measured changed**: a sanity check that stopped being a check, a counter at the
wrong `return`, a validator checking a stream against its own header, a label
that stopped being true when `composed()` grew returns, a census answered at the
wrong depth.  Every one was found by re-running the instrument rather than by
reading the method.

That is the cheapest place for the next review to look.
