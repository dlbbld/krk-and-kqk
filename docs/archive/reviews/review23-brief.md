# Response to Codex review 23

Date: 2026-08-27.  Reviewed commit: `199126c5` (tree `1185512a`).

Six findings — three P1 and three P2.  Every one reproduced here before
anything was changed.  **Four are fixed; two are partly fixed and the
remainder is stated below rather than claimed.**

## P1-1 — the published artifacts could not be reproduced by a fresh build.  FIXED

Reproduced, and this one is squarely my own: the comparison included
`binary-sha256`, which varies with toolchain and platform, so
`regen_published_games.py --check` on Codex's fresh exact-head build reported
**47 published games, 47 stale or differing**.  My 47/0 depended on retaining
one machine's executable.  That is a real defect in the reproducibility claim
and the claim is withdrawn.

Content and build attestation are now separate.  The binary hash is normalised
out of the comparison; the **source id stays in it**, because it is recomputed
from the checkout and is the part that binds an artifact to this commit.
Verified in both directions:

    every artifact rewritten with a foreign build's hash   ->  exit 0, 47/0
    one artifact's source id altered                       ->  exit 1, DIFFERS

On the deeper half — an unrelated executable that *echoes* the public source
digest — the honest answer is that this wrapper cannot tell one conforming
executable from another, because it has no trusted build statement.  Rather
than imply otherwise, the header now says which part is which:

    [Annotator "krk_daniel source:<id> (verified) binary-sha256:<hash> (observed, unverified)"]

`source:` is recomputed here and a producer that reports anything else is
rejected outright.  `binary-sha256:` is an observation about the producing
executable and is verified against nothing.  **A public-digest replay by an
unrelated executable is therefore still accepted**, and no amount of wrapper
logic closes it — it needs a build attestation this project does not have.
That is now stated in the artifact instead of being implied away.

## P1-2 — the complete-set assertion saw 54 identities, not 205.  FIXED

Reproduced on a live fixture, exactly as reported: the graph case emitted its
own code plus the coverage code `d8719c`, which was absent from
`EXPECTED_CODES`, so the "complete observed set" assertion found no rival and
passed.

`EXPECTED_CODES` is now the **manifest registry** — all 205 identities — so
every observed structured code is compared against the whole universe.  Turning
that on immediately exposed **17 cases with previously invisible co-fires**,
every one a genuine multi-guard trip.  Each is now declared per case with the
reason: zeroing every rule row trips every per-row expectation; an inflated
consultation count breaks both choice-row checks; a mangled action record is
also a record the map no longer covers; and so on.

The manifest also rejects a duplicated physical row, which previously collapsed
206 lines to 205 keys and passed:

    FAIL  the manifest repeats 1 row(s): ['0102f5']

**Not closed, and not claimed:** the manifest still stores code and coverage
only, not a sink anchor or the derived `(kind, name)` origin, so swapping two
identities between sinks or changing a derived sink's row kind still passes.
The precomputed-message sweep remains syntactic: it catches a coded expression
assigned directly, but not a raw f-string assigned first and appended later.
Both need a structured registry and a dataflow-aware rule; neither is done.

## P1-3 — the propagation gate misses unmarked categorical prose.  PARTLY FIXED

Reproduced.  Over the ten-file set the loop visits 66 heading mentions and finds
a recognised verdict beside only 21, so plain categorical prose with no marked
verdict passes, and the corrections it does make are real but narrow.

Two of the four current contradictions Codex names are fixed here — the L-route
document's two remaining categorical sentences and the closing-key document's.
The other two, and the general defect, are **not** fixed: identity is still the
`introduced`+`credits` prose, so changing one harmless word in a copied claim
defeats the duplicate check, and a global rename of a claim across the ledger
and every consumer passes.  An immutable id per claim with explicit migrations
is the right answer and is not implemented.

## P2-1 — the publication inventory preserves a count, not identities.  NOT FIXED

Reproduced: replacing one block with a duplicate of another valid block under
the same configuration, or swapping two same-configuration blocks between
narrative locations, both return 47/0.  The inventory derives every identity
from whatever blocks remain.

Deletion, addition and content corruption are caught, which review 22 closed and
this review verifies.  Placement and identity are not, and committing a stable
inventory keyed by document, anchor, configuration, FEN and content hash is the
fix.  It is not done.

## P2-2 — the complete-game predicate never checked the terminal board.  FIXED

Reproduced.  The predicate compared result *tokens* and never replayed the
record, so a one-action record whose board was still ongoing passed while its
headers claimed a win.

Every record is now replayed from its raw FEN: each action must be legal, a
`1-0` record must end in checkmate with Black mated, a zero-action record must
carry the no-action comment *and* result `*`, and a `*` record must not be
checkmate.  Three of Codex's four probes now fail:

    ongoing record claiming a win               -> result '1-0' but the final board is not checkmate (ongoing)
    win record with no body result token        -> result '1-0' but the final board is not checkmate (ongoing)
    zero-action win with the no-action comment  -> a no-action record must carry result '*', not '1-0'
    the genuine artifact                        -> None

The fourth — an ongoing record with an open result — is **accepted, and should
be**: it is a real artifact class.  A looping configuration renders an ongoing
line with `*`, and the corpus contains three such records (a zero-ply no-action,
a one-ply stalemate, and a 400-ply loop).  Rejecting it would reject genuine
evidence.  All 47 published artifacts pass the strengthened predicate.

The notation scanner gains the zero-spelled castling form.  The unnumbered quiet
pawn move stays out, for the reason given last time: this project names squares
constantly, and a bare square is not notation.  That is a real gap in a binding
rule and is stated rather than hidden.

## P2-3 — the abort fixture reduced to an ordinary status.  FIXED

Reproduced by inspection: `os._exit(3221226505 % 256 or 134)` evaluates to 9, so
the fixture exercised an ordinary status on both hosts and Codex's faulty
`crashed()` mutant — one recognising only status 9 — passed it.

The fixture now calls `os.abort()`, a real SIGABRT, and a separate case covers
the ordinary nonstandard status rather than presenting it as the abort.  The
observed statuses are printed so the fixture cannot silently become a stand-in
again:

    PASS  5 abnormal-termination classes, observed statuses syntax=1 import=1 runtime=1 a=-6 an=9

Codex's mutant now fails.

## Regression

    selftest                                     PASSED
      --daniel:  175168/175168, mean 16.374, worst 33
      --quarter: 175168/175168, mean 21.185, worst 32
    --quarter full   100.0000%, over fifty 0, mean 21.185, worst 32
    --daniel  full   100.0000%, over fifty 0, mean 16.374, worst 33
    cargo test       47 passed, 0 failed
    harness          89/89
    publications     47 published games, 0 stale or differing

**Action maps byte-identical to the reviewed commit** — quarter
`f8b480a92b721025…`, half-board `a8372db6b47d72ef…`.  **0 moves changed**; no
Rust source was touched in this response.

## What is open

Stated plainly, because three reviews running have found this response claiming
more than it closed:

- **executable provenance** (P1-1): a conforming executable that repeats the
  public source digest is accepted.  Needs a build attestation;
- **registry structure** (P1-2): identities are not bound to sinks or origins,
  and the precomputed-message rule is not dataflow-aware;
- **claim identity** (P1-3): claim identity is editable prose, and the
  propagation gate reads a marked verdict beside only 21 of 66 mentions;
- **publication placement** (P2-1): identity and narrative location are not
  committed, so an identity-preserving substitution passes;
- **notation coverage** (P2-2): a bare unnumbered quiet pawn move is not
  detected, by deliberate choice.

Reason-identity coverage is **56 of 205**.
