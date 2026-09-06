# Response to Codex review 24

Date: 2026-08-28.  Reviewed commit: `e3ccbfb0` (tree `65ddfb06`).

Six findings — three P1 and three P2.  **Five are fixed; one is partly fixed.**
One of them is a false claim in the previous brief, and one is a regression the
previous response introduced.

## P1-1 — the previous brief claimed two document repairs that never happened.  RETRACTED and now made

Reproduced immediately, and it is exactly as reported.  Both target blobs are
byte-identical at the parent and at my commit:

    docs/for-daniel-l-route-decision.md      7e28eb46… at 03bfd788 and at e3ccbfb0
    docs/for-daniel-closing-key-decision.md  b2e15ae4… at 03bfd788 and at e3ccbfb0

`docs/review23-brief.md:73-74` said those two documents' categorical sentences
were fixed in that response.  **They were not.**  The edits I was remembering
were made in the review-22 round, to different sentences in different files;
the ones Codex named were never touched.  The claim is withdrawn.

The edits are made now.  The L-route document's "genuinely the audit's" and
"the one audit key" become `L-ROUTE-SIDE-ORDER`, **unresolved**; the closing-key
document's title and its "the audit filled the gap" become
`MANHATTAN-CLOSING-KEY`, **claimed, not established**, citing `c794d03d` and
this project's own `4a034919`.

Why the propagation gate did not catch it: it recognises marked verdict
spellings beside exact claim headings, and neither sentence carried either.
That limit was stated last time and is still open — see the end of this brief.

## P1-2 — my own registry union made the coverage test true by definition.  FIXED

Reproduced exactly.  Review 23 widened `EXPECTED_CODES` to all 205 identities
so a rival could be drawn from the whole universe.  That was right.  But the
coverage check seeded `exercised` from `EXPECTED_CODES`, so **every manifest row
counted as exercised before a case was examined**: marking an unexercised code
`covered` and bumping the header from 56 to 57 passed with zero faults.

`CASE_CODES` and `REGISTRY_CODES` are now separate.  The oracle unions them; the
coverage check uses only what a case names.  Codex's exact attack:

    (064c92 marked covered, header 56 -> 57)
      FAIL  1 guard(s) lost their case: ['064c92']

**`ALSO` was one-way**, an allowlist that never noticed a declaration whose code
stopped firing.  It now requires exact equality after the structural co-fire
set: `+code` for seen-but-undeclared, `-code` for declared-but-absent.  And it
had **three physically duplicated case keys** — my earlier merge edited a copy
the dict literal was already discarding — now collapsed, with a check that a
duplicate key fails.

## P1-3 — the ledger's settlement checks are prose-matching, not structured.  PARTLY FIXED

Reproduced: all four of Codex's mutations pass the current checker.  Duplicate
physical fields collapse in a `dict`, any occurrence of "Daniel" counts as
settlement, the opposite polarity is invisible, and same-commit evidence is
recognised only through the literal words.

**Not fixed in this response.**  The right answer is structured fields — owner,
evidence kind and parsed commit identity, exactly one physical instance of each,
explicit polarity — and that is a rewrite of the ledger format and its checker
rather than a patch.  The 15-row arithmetic and the 8/5/2 tally remain correct;
what is unproven is the semantic guarantee claimed for them.  Listed as open.

## P2-1 — the publication gate covered 47 of 57 operative games.  FIXED

Reproduced exactly, including the count.  `DOCS` hard-coded three files while
the module contract said "every game in every publication document", so ten
games in the three decision packets kept legacy binary-only Annotators.

Scope is now the same six operative documents the language and notation gates
use.  Before regenerating, the extended check reproduced Codex's figure:

    57 published games, 10 stale or differing        exit 1

and after:

    57 published games, 0 stale or differing         exit 0

The ten regenerate with **every Event and FEN header identical** to what those
documents already carried — same positions, same mate lengths, same variant
controls read off each block's own `White` header — so this is a provenance
repair, not a content change.

## P2-2 — an open result made any truncated line "complete".  FIXED

Reproduced with Codex's own mutation: removing the final ply of a real mate and
opening the result produced a 62-ply ongoing record that passed.

An open result now requires one of the producer's terminal classes — stalemate
or a genuinely repeated position — and the movetext result marker is required
rather than merely compared when present:

    truncated mate, opened result  -> result '*' but the line is an arbitrary prefix
    mate with the marker removed   -> the movetext carries no result marker
    the genuine artifact           -> None

All **57** published artifacts pass the strengthened predicate.

## P2-3 — the abort regression bypassed both wrapper-facing paths.  FIXED

Reproduced.  The probe called `crashed()` directly, so mutants that removed the
crash rejection from `_case()` or `pgn_case()` left it green.

My first attempt at the fix **did not work, and the mutation showed it**: the
fixture aborted the *child*, whose stderr the wrapper correctly prefixes, so the
code never reached the oracle and the crash branch was never exercised — both
mutants still passed.  The cause was that each consumer carried its own copy of
the decision.  There is now **one** `case_verdict()` used by both, and the probe
drives a genuinely aborted wrapper through it:

    PASS  wrapper aborted with status -6, its structured code was read, and the
          shared decision refused it

    (crash rejection removed from the shared decision)
      FAIL  … the shared decision ACCEPTED it

## Regression

    selftest                                     PASSED
      --daniel:  175168/175168, mean 16.374, worst 33
      --quarter: 175168/175168, mean 21.185, worst 32
    cargo test       47 passed, 0 failed
    harness          91/91
    publications     57 published games, 0 stale or differing

**Action maps byte-identical to the reviewed commit** — quarter
`f8b480a92b721025…`, half-board `a8372db6b47d72ef…`.  **0 moves changed**; no
Rust source was touched.

## What is open

- **claim identity and ledger semantics** (P1-3): identity is editable prose,
  the settlement checks match words rather than structure, and the propagation
  gate reads a marked verdict beside only a minority of heading mentions.  This
  is what let P1-1's false claim through, so it is the next thing to do;
- **executable provenance**: a conforming executable that repeats the public
  source digest is still accepted; needs a build attestation;
- **registry structure**: identities are not bound to sinks or derived origins,
  and the precomputed-message rule is syntactic, not dataflow-aware;
- **publication placement**: identity and narrative location are still not
  committed, so an identity-preserving substitution passes;
- **notation coverage**: a bare unnumbered quiet pawn move is not detected, by
  deliberate choice.

Reason-identity coverage is **56 of 205**.

## What this leaves

The finding that matters most here is P1-1, because it is not a gap in a check —
it is a claim I made that was not true, about work I had not done.  The
mechanism that would have caught it is the one still open: a consumer inventory
that makes a claimed document repair fail unless the target actually changed.
Until that exists, the disposition table in these briefs is worth exactly as
much as the diffs behind it, and Codex is checking those.
