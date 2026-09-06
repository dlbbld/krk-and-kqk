# Response to Codex review 27

Date: 2026-08-28.  Reviewed commit: `edfa8f96` (tree `5e0319b4`).

Four findings — two P1 and two P2.  **All four fixed.**  Two are defects in the
inventory work from the previous response, and one of those could launder its
own failure, which is the worst shape a check can have.

## P1-1 — seven contradictions remained and the zero-class gate reported clean.  FIXED

Reproduced, all seven, all in `docs/krk-quarter-method-audit.md`: three absolute
"no record" statements about the L-route side order (`d675fb5` **is** a record —
a claim, not a settlement), three categorical "the audit's" labels for the
side-order and Manhattan keys, and a "five `unresolved`, one `claimed, not
established`" summary the ledger contradicts.

All seven are corrected, and they now say the accurate thing: no record *orders*
the two side squares, and what does exist is this project claiming the key for
the audit — which is the claim under test.

The gate missed them for the reasons Codex names, and three are fixed:

- **the backticked form.**  It matched `**unresolved**` only; the shipped
  contradiction used `` `unresolved` ``.  Both are matched now, and injecting
  either form is caught:

      (marked stale label injected)     FAILED: operative labels ... 1 conflict(s)
      (backticked stale label injected) FAILED: operative labels ... 1 conflict(s)

- **the empty-class rule** now covers both spellings, with an explicit
  exemption for prose that *records* a reclassification, states the emptiness,
  defines the field, or describes the checker's own rule.  Without that
  exemption the gate flagged the ledger's own tally row and its retraction
  paragraph.

- **both verdicts in one clause** I did **not** make a fault, and that is a
  deliberate limit rather than an oversight.  I implemented it, and it produced
  four false faults on the current documents: two table cells where `(Daniel's)`
  belongs to a *different* key in the same row, the ledger's paragraph
  explaining why a row is `claimed, not established` "rather than
  `unresolved`", and the packet's retraction.  Lexically, a contradiction and an
  explanation are the same shape.  The rival must be alone to count, and
  Codex's both-present mutant therefore remains uncaught — named in the open
  list.

## P1-2 — the case inventory could lose evidence and bless the loss.  FIXED

Every part reproduced.

**A failing run rewrote the boundary that made it fail.**  `KRKDUMP=1` wrote
both golden files *before* the failure was computed, so a run that correctly
reported 91/93 and exited 1 had already reduced the inventory to 92 entries and
flipped a guard to uncovered; a second pass then passed at 93/93.  The dump now
runs only when the rest of the run is clean.

**Duplicate expected rows and the header were unchecked**, so a deletion could
be hidden by replacing the removed row with a copy of another — 93 physical
rows, 92 unique names, still green.  Both are checked now.

**Coverage undercounted**, because direct cases inspected returned codes without
recording them.  Codex named ten identities the baseline visibly exercised while
the manifest called them uncovered.  Every direct case path records now, and the
number is **84 of 207** — exactly the "at least 84" Codex derived, and nine of
their ten flip to covered; the tenth, `c69f74`, took one more call site.

**The dump derived identities from the file it was replacing**, so an added
identity stayed "added" and a deleted one stayed "gone".  It derives them from
the source registry now.

## P2-1 — stub authority was global and leaked into the document classifier.  FIXED

Reproduced.  `STUB_PRODUCERS` accumulated every stub basename ever used and
never released one, while `_is_game()` runs later through
`positive_artifact_fault(..., provenance=False)` — so a publication block could
borrow an earlier fixture's basename and regain the no-action and notation
exemption.

Authority is now scoped in `tests/evidence_harness.py` to the case that owns
it: registered when the case starts and discarded when it ends.  The comment
that claimed this was already true is now true, and the case that exercises the
honest path is `genuine strict-wait no-action record`.

## P2-2 — the record count was checked after the documents were written.  FIXED

Reproduced.  The commit point was guarded by `failed` alone and the count
mismatch was computed afterwards, so removing one record left five of six
documents rewritten and *then* reported the failure.

The count is part of the commit condition now in
`tools/regen_published_games.py`, and the write is staged and renamed so a
failure part-way cannot leave some documents new and others old.  The harness
case `published games carry the verified source id` runs its `--check` mode.
Codex's probe:

    (one record removed)  exit 1
      COUNT   56 published games, expected 57
      HELD    nothing written: the record count is wrong
      the two audit documents' SHA-256 unchanged before and after

## Regression

    harness          95/95
    publications     57 published games, 0 stale or differing
    coverage         84 of 207 identities, from executed observations

Both action maps and both validators were verified unchanged by this work; no
Rust source was touched, so **0 moves changed**.

## What is open

- **both-verdicts-in-one-clause**: not lexically separable from an explanation;
- **notation coverage**: coordinate and long-algebraic action forms;
- **executable provenance**: a conforming executable repeating the public source
  digest is accepted;
- **registry structure**: identities are not bound to sinks or derived origins,
  and the precomputed-message rule is syntactic;
- **publication placement**: identity and narrative location are not committed;
- **ledger field structure**: owner, evidence kind and commit identity are prose
  rather than parsed fields, and the `ALSO` duplicate check reads literal keys
  only.

## What this leaves

P1-2 is the sharper of the two.  A check that rewrites its own baseline on a
failing run is worse than no check: it converts a caught regression into a
blessed one, silently, and the second run looks clean.  The rule now is that no
golden file is written unless everything else passed — and the new brief-claims
checker in `tools/check_brief_claims.py`, added between reviews, is what keeps
this brief's own dispositions pointing at cases, codes and paths rather than at
intent.
