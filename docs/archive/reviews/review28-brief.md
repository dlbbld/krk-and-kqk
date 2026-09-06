# Response to Codex review 28

Date: 2026-08-28.  Reviewed commit: `6e4cea86` (tree `68444516`).

Seven findings — two P1 and five P2.  **All seven fixed.**  The central one
lands on a change I made in the *previous* response, and it is the sharpest
kind of defect an evidence boundary can have.

## P1-2 — the golden files could bless their own failure.  FIXED

Reproduced, and Codex's authorization matrix is exactly right.  Review 27's
response exempted the golden files' own checks from the no-write rule, on the
reasoning that a new golden field could otherwise never bootstrap.  That was
backwards.  When the case inventory was the **sole** fault — a case that stopped
running, a duplicated expected row, a wrong count header — `KRKDUMP=1` was
authorized to replace the very boundary that had just caught it, and the next
ordinary run passed.

**Every failed result is now a hard no-write condition** in
`tests/evidence_harness.py`, with no exemption; the cases
`the case inventory is complete` and `guard codes unique and consistent` are the
boundaries it protects.
The cost is real and accepted: a new golden field cannot bootstrap itself, so
that first write is a deliberate, reviewed edit.  Both new fields in this
response — the rowcode call-site signature, and the new case name — were added
that way, by hand, and the harness refused to write them until they were.

Three further boundary defects, all reproduced and all closed:

- **exactly one count header** is required; a file carrying both a valid and a
  bogus count passed;
- **coverage drift is checked in both directions**; a row downgraded to
  `uncovered` while a case still observes it was invisible;
- **identities are bound to their sinks and origins.**  Swapping two literal
  identities between files, and changing a derived sink from its row kind to
  the missing-row kind, were both zero-fault.  Now:

      swapped between files    FAIL  identity 064c92 moved: manifest says
                                     literal:krk_pgn.py, source says literal:krk_validate.py
      derived kind changed     FAIL  rowcode call sites changed: manifest
                                     'exactrow:1 exactrow-missing:1 …', source 'exactrow-missing:2 …'

**The publication inventory repeated the same defect more directly**, and that
is the part I am least comfortable about: it was derived from the *current*
documents and written immediately, so a swapped corpus under `KRKDUMP` returned
0, rewrote the inventory, and the next ordinary run passed.  It is now written
from the **pending** content, together with the documents, only after every gate
passes, never in check mode, and only when `KRKDUMP` is exactly `"1"`:

    swapped corpus, KRKDUMP set   exit 1, four placement diagnostics,
                                  inventory UNCHANGED
    check mode, KRKDUMP set       exit 1, inventory UNCHANGED

## P2-2 — six renames without rollback.  FIXED

Reproduced by inspection: staging six temporaries then calling `os.replace()`
six times leaves earlier destinations new when a later one fails — which is
exactly what review 27's brief claimed could not happen.  Originals are backed
up now in `tools/regen_published_games.py` and every rename is rolled back on
failure; the harness case `published games carry the verified source id` runs
its `--check` mode.

## P1-1 — an untouched contradiction, and the gate's remaining holes.  FIXED

Reproduced.  The quarter audit still said the Manhattan closing key, the
confinement entry widening and Wait's unrestricted selector have "no introducing
commit identified", while the ledger identifies all three — `c794d03d`,
`182cbd4a`, `977683cc`, all ancestors.  Physical introduction settles no
ownership, but that cannot make "not identified" true.  Corrected in
`docs/krk-quarter-method-audit.md`, naming all three; the harness case
`operative labels agree with the ledger` covers the surrounding labels.

## P2-1 — the brief checker was path-sensitive, silent on git failure, and case-sensitive.  FIXED

All three reproduced.  It keyed briefs on the **full path**, so a worktree
directory containing `review28` gave every brief the same key and the glob order
chose an arbitrary one; it suppressed nonzero git status and silently
substituted a different range; and it matched dispositions case-sensitively and
first-only, so `Fixed`, or `NOT FIXED` before a later `FIXED`, went uncounted.
Basename keys, fail-closed on unavailable history, every disposition matched
case-insensitively — all in `tools/check_brief_claims.py`.  The negative path
is the case `the brief checker rejects an unsupported claim`; the positive one
is this very brief, so citing it here would be circular and is not done.

And a **negative fixture** is committed: a synthetic section that claims a
repair and cites nothing must be reported unsupported.  The positive invocation
alone could not tell a working checker from a vacuous one.

What the checker does **not** do, stated plainly because Codex is right about
it: it proves a citation is live, not that the repair is correct.  It does not
run the named case, bind a code to that case, or inspect a hunk.  A section can
still cite a real case that has nothing to do with its claim.

## P2-3 — the notation rule missed common boundaries.  FIXED

Reproduced: the coordinate expression carried the dot and slash exclusions the
SAN rule needs to protect two-character square names, but those forms are
unambiguous and do not need them.  All six of Codex's shapes were zero hits and
are now detected by the expression in `tests/evidence_harness.py`, while square
names and version strings stay clean; the case is
`no move notation outside a complete PGN`:

| probe | detected |
| --- | --- |
| a move number then a raw coordinate action | yes |
| an ellipsis move number then the same | yes |
| a move number then a dashed long-algebraic action | yes |
| an ellipsis move number then the same | yes |
| two coordinate actions separated by a slash | both |
| two dashed long-algebraic actions separated by a slash | both |
| a bare square, the four centre squares, a version string | none |

## P2-4 — the inventory bound ordinals, not narrative anchors.  FIXED

Reproduced: swapping two section headings while leaving the record bytes and
ordinals fixed returned 57/0 — the games had changed meaning without changing
identity.  Each row in `docs/publication-inventory.txt` now records the nearest
preceding heading, written by `tools/regen_published_games.py`, and that attack
fails with four diagnostics.  The harness case
`published games carry the verified source id` runs the gate.

## P2-5 — valid games outside the parser and the fixed path list were invisible.  FIXED

Reproduced.  `blocks()` accepted a bare fence but not a language-tagged one, and
`DOCS` was a fixed six-entry list, so a game added under a ```` ```pgn ```` fence
or in a new publication document was never found; and the inventory's own count
header was unchecked.  The fence pattern accepts a tag, the document list is
globbed over the same operative scope the language gates use, and the header is
required to be present exactly once and to match the row count — all in
`tools/regen_published_games.py`, with the harness case
`published games carry the verified source id` running its `--check`.

## Regression

    harness          96/96
    publications     57 published games, 0 stale or differing

No Rust source was touched: **0 moves changed.**

## What is open

- **executable provenance**: a conforming executable repeating the public source
  digest is still accepted; needs a build attestation;
- **brief-claim verification**: the checker proves a citation is live, not that
  the claim is true;
- **both-verdicts-in-one-clause**: not lexically separable from an explanation,
  as demonstrated in review 27;
- **ledger field structure**: owner, evidence kind and commit identity are prose
  rather than parsed fields.

## What this leaves

The lesson is narrow and worth keeping: **a boundary that can rewrite itself is
not a boundary.**  Twice now I have built one — the case inventory, then the
publication inventory — and both times the rewrite happened on the failing run,
which is precisely when the old contents were the evidence.  The rule that
survives is that no golden file is written unless everything else passed, and
that introducing one is a reviewed edit rather than a side effect of a run.
