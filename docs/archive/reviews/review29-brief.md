# Response to Codex review 29

Date: 2026-08-28.  Reviewed commit: `71a4c553`.  Eight findings — two P1 and six
P2.  **All eight reproduced and all eight are fixed.**  No Rust source is
touched: both complete action maps are byte-identical to the reviewed ones.

Six of the eight are about checks that could not tell a working gate from a
vacuous one, and the shape they share is the one this project keeps paying for:
**a check whose only input is the clean corpus reports PASS whether or not it
still discriminates.**  Six gates now carry committed mutants — 74 of them.
Not all 74 were run against the reviewed head; the shapes the review NAMED
were, each against the head's own code, and those are the rows in the tables
below that carry a `head` column.

## P1-1 — the operative-label gate.  FIXED

Reproduced.  I lifted the reviewed head's gate out of `main()` verbatim and ran
it and the repaired gate over the same 15 ledger claims and 10 operative files,
injecting one live consumer at a time into `docs/krk-quarter-method-audit.md`:

| injected live consumer | reviewed head | this response |
| --- | ---: | ---: |
| no mutation | 0 | 0 |
| exact lower-case bold empty verdict | 1 | 1 |
| exact lower-case backticked empty verdict | 1 | 1 |
| the same verdict inside a longer bold phrase | **0** | 1 |
| the same verdict inside a longer backticked phrase | **0** | 1 |
| standalone title-case marked empty verdict | **0** | 1 |
| exact live stale verdict two lines from unrelated history prose | **0** | 1 |
| *negative* — historical prose in the label's own sentence | 0 | 0 |
| *negative* — a flag that merely contains the slug | 0 | 0 |

Three changes, each answering one clause of the finding:

- **emphasis and case are presentation, not identity.**  A marked run now
  publishes a verdict when it *contains* the verdict as a token, lower-cased —
  so a longer phrase and a capital letter no longer walk through.  The slug
  form (`daniel`) still counts only as the whole marked run or its trailing
  field, because this corpus writes the method flag, the module name and the
  dictation date constantly and none of those is an ownership claim.
- **parentheses are punctuation, not emphasis.**  Treating a parenthetical as a
  marked run produced a false fault on a real sentence that uses the word
  "unresolved" in its ordinary English sense.  A parenthesis publishes a
  verdict only when the verdict is its whole content or its trailing field —
  the two forms the shipped report actually emits.
- **history is a property of the record, not the neighbourhood.**  The
  five-line window is gone; a historical marker now has to share the label's
  own sentence, table row or paragraph, whichever ends first.  One ledger
  sentence genuinely recorded a reclassification without saying so inside
  itself, and its wording is corrected rather than the rule widened.

The gate is now a module-level function, and 15 committed fixtures — nine that
must fault, six that must not — go through it.  The case
`the operative-label gate discriminates` runs them; it fails if any positive
stops faulting or any negative starts.

The both-verdicts-in-one-clause shape the response disclosed last round is
still open and still disclosed.

## P1-2 — ordinary publication regeneration.  FIXED

This one was answered before the rest of the review was worked, in `43f6c6e9`.
Ordinary write mode changed documents but staged the inventory only under
promotion, so a successful run left a set the same tool rejected on the next
invocation — and the inventory header said the opposite.

Regeneration is a deliberate promotion now: without the promotion variable a
stale block is HELD and nothing is written; with it, documents and inventory are
staged and renamed together, and placement is judged against the pending
content.  Measured in both directions:

| run | exit | documents | inventory |
| --- | ---: | --- | --- |
| stale artifact, ordinary write | 1 | HELD, both hashes unchanged | unchanged |
| stale artifact, promotion | 0 | one regenerated | rewritten with them |
| immediate recheck | 0 | — | matches |
| swapped corpus, promotion | 1 | refused, four placement diagnostics | unchanged |

The case `published games carry the verified source id` runs the tool's own
check; it reports 57 games, 0 stale.

## P2-1 — the brief checker skips dispositions.  FIXED

Reproduced with the real tool, on synthetic briefs, before changing anything:

| synthetic section | reviewed head | this response |
| --- | --- | --- |
| heading says NOT FIXED, body later says FIXED, no citation | 0 checked, exit 0 | 1 checked, 1 unsupported, exit 1 |
| no heading disposition, FIXED past 400 body characters | 0 checked, exit 0 | 1 checked, 1 unsupported, exit 1 |
| FIXED within the first 400 body characters, no citation | 1 unsupported, exit 1 | 1 unsupported, exit 1 |
| FIXED citing a case that passed in this run | 0 unsupported, exit 0 | 0 unsupported, exit 0 |

`dispositions(head) or dispositions(body[:400])` never combined the two and
never looked past character 400.  It now scans the complete section and
combines every occurrence.  Five committed fixtures — three that must be
rejected, two that must not — run through the real tool in the case
`the brief checker reads the whole section`.

The fixture block also moved to *after* the run record is written, so the
positive fixture cites a case that passed in **this** run rather than in
whatever run last left a record on disk.  That deepened the record's known
circularity by one step, and the first run of this response failed on it: this
brief cites the new fixture case by name, the record had been written before
that case ran, and the latest-brief check reported the section unsupported —
100/101, on a citation that was true.  The record is now written three times:
before the fixtures so they can cite this run, after them so the fixture case
is itself citable, and at the end so the file left on disk is complete.

The broader boundary — a live citation need not prove its own claim — is
unchanged and still disclosed below.

## P2-2 — golden publication nontransactional and weakenable.  FIXED

All three holes reproduced.

**The promotion variable.**  Evaluating the committed condition verbatim under
each value:

| value | reviewed head writes both golden files | this response |
| --- | --- | --- |
| `1` | yes | yes |
| `0` | **yes** | no |
| `no` | **yes** | no |
| empty or unset | no | no |

It now requires exactly the documented value, confirmed by a full run: with the
variable set to `0` the harness reports 101/101 and both golden files come out
byte-identical to what the promotion run wrote, with no temporary, backup or
journal left behind.

**The two-file write.**  The case inventory was written in place, then the
manifest was written in place.  Both golden files now go through one
transactional publisher (below), staged before either destination is opened.
The promotion run for this response published both together and left no
temporary, backup or journal behind: 101/101, 100 cases, 84 of 207 identities
covered, the manifest byte-identical and the inventory reordered into the run's
own order.

**The schema.**  The manifest's shape check is a module-level function with ten
committed fixtures, one whole manifest each.  Running them through the reviewed
head's shape logic and through the repaired check:

| manifest fixture | reviewed head | this response |
| --- | ---: | ---: |
| a well-formed manifest | 0 | 0 |
| a row with its origin column removed | **0** | 1 |
| a row with only its identity | **0** | 1 |
| a row with a fourth field | **0** | 1 |
| an unknown coverage state | **0** | 1 |
| a duplicated row | 1 | 1 |
| a second, bogus coverage header | **0** | 1 |
| no coverage header | 1 | 1 |
| a second call-site signature | **0** | 1 |
| no call-site signature | 1 | 1 |

The finding named three weakenings; the fixtures found **six**.  The row schema
is now exactly three fields, the identity must be six hex characters, the
coverage state must be one of the two known words, and each header must appear
exactly once.  The dump rebuilds both headers rather than substituting into
them, which is what preserved a duplicate before.  The case
`the guard-manifest schema is enforced` runs all ten.

## P2-3 — publication rollback.  FIXED

Reproduced, and fixed by replacing both bespoke staging paths with one shared
transactional publisher used by the publication tool and the golden dump alike.
It encodes exactly the four rules the finding asks for:

- a path is registered **before** it is opened, so a partial write is still
  ours to clean up;
- every destination is staged and backed up before any of them is replaced;
- rollback is best effort across all entries — one failed restore no longer
  abandons the rest;
- a backup that did not restore is never deleted, and the journal that names it
  is left in place, which a later run refuses to publish over.

Both halves reproduced against the reviewed head's own staging block, copied
out verbatim and run on a four-destination fixture:

| injected failure | reviewed head | this response |
| --- | --- | --- |
| a staging write that dies part-way | one `.regen-tmp` left behind | nothing left behind |
| forward replacement 2 fails | all four restored, no residue | all four restored, no residue |
| forward 2 fails, then the first restore fails | **2 of 4 destinations left new, zero recovery artifacts** | the failed destination reported by name, its backup and the journal kept, the others restored |

Fourteen injected failures run in the case
`the publisher recovers from a failure at any stage`: a clean publish, a failure
at each of stage, backup and forward on each of three files, a destination that
did not exist before, a rollback that itself fails, and a leftover journal.

## P2-4 — no executable lexical fixture for notation.  FIXED

Confirmed, and re-measured: the coordinate expression has **zero raw hits**
across the operative documents before any game-block exemption is applied — 32
of them at the reviewed commit, 33 once this brief is added.  The committed case
therefore could not distinguish a working expression from a deleted one.

The two expressions and the scan are now module-level, and nine fixtures go
through them as data: six punctuation contexts that must produce a hit — a move
number and a dot, an ellipsis before a black reply, a slash between two
actions, parentheses, a trailing comma, and a piece letter with an origin and a
destination — and three that must not: a bare square name, a list of centre
squares, and a version string.  The case `the notation gate discriminates` runs
them.

The deletion mutant the finding names is now caught: replacing the coordinate
expression with one that matches nothing takes the six positives from 7 hits to
0, and the case fails.

## P2-5 — publication identity discards the Event prefix and truncates headings.  FIXED

Both losses reproduced and both are closed, in different places, because they
are different questions.

- **The Event label.**  The regeneration comparison must tolerate a
  document-owned prefix the producer cannot know, so that comparison keeps its
  tail rule.  The **inventory** asks a different question — is this the
  artifact that was published — and now hashes the record with its Event header
  verbatim.  Replacing a descriptive prefix with an entirely different label
  changes the row.
- **The heading.**  The anchor now carries the heading's level and its whole
  text.  Demoting a section by one level changes every row beneath it, and the
  half-board audit's longest heading — 77 characters of text on an
  81-character line — is recorded in full; the committed row that used to
  end mid-word now ends where the heading does.

The schema note the finding calls stale is rewritten: the inventory header
names all six fields, including the heading anchor.

The review's one recorded residual risk is closed in passing: the document
column is now rendered with forward slashes whatever the platform separator is,
so a native-Windows recomputation no longer disagrees with all 57 rows.  On this
platform the rows are unchanged, which is the point.

Twenty-one committed mutants run in the case
`publication identity detects its mutants`, which reaches the tool's own
identity and inventory functions directly — a full check takes two and a half
minutes, which is why the harness previously ran one clean invocation and
nothing else.  Thirteen are corpus mutants (placement, heading level, heading
tail, Event label, four fence forms, three retaggings, a deletion, a new
matching document) and eight are inventory mutants (the committed inventory
itself, a missing one, no count header, a wrong count header, a duplicated
count header, a deleted row, a substituted row, two rows swapped).

## P2-6 — alternate fence forms.  FIXED

Reproduced against the committed parser and the shared one:

| form | reviewed head | this response |
| --- | ---: | ---: |
| bare backtick fence | 1 | 1 |
| lower-case `pgn` tag | 1 | 1 |
| upper-case `PGN` tag | **0** | 1 |
| two-word info string | **0** | 1 |
| tilde fence | **0** | 1 |
| blank line before the first header | **0** | 1 |
| four-space indented | 1 | 1 |
| *negative* — a shell fence | 0 | 0 |

There is now **one** Markdown fence parser, in `tools/md_blocks.py`, and both
the publication tool and the harness's notation gate use it — they recognised
different subsets, so a block under an unrecognised tag was invisible to
publication *and* read as loose prose by the notation gate.  On the current
corpus the shared parser finds the same 57 games in the same places as the
committed one, so nothing moved.

The corpus now exercises the tagged branch: one committed game in the half-board
audit carries a `pgn` fence tag.  Four mutants in the case
`publication identity detects its mutants` add a game under a form the old
parser could not see — upper-case tag, tilde fence, two-word info string, blank
first line — and each takes the count to 58 and fails; retagging an existing
fence in any of the three tag forms leaves the inventory identical, which is
the other half of the claim.

## Regression

    selftest                PASSED
    --quarter               175168/175168 = 100.0000%   mean 21.185   worst 32
    --daniel                175168/175168 = 100.0000%   mean 16.374   worst 33
    quarter action map      f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc
    half-board action map   a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c
    quarter validator       exit 0   400/400, worst 32, clock 63 of 100
    half-board validator    exit 0   400/400, worst 33, clock 65 of 100
    broken configurations   --daniel --no-herd --no-tighten   exit 1, PROBLEMS: 377
                            --daniel --no-manhattan           exit 1, PROBLEMS: 217
    ties                    0 at every reported choice point
    publications            57 published games, 0 stale or differing
    harness                 101/101
    golden publication      one transaction, no residue

Both action-map digests are the ones in the review's own evidence section:
**0 moves changed.**

## Two things I got wrong in this round

**The broken-configuration row in my regression proved nothing.**  I ran
`--quarter --no-create` and `--quarter --no-mate1` and read exit 1 as "the
broken configuration is rejected".  Neither is an argument the binary accepts:
both exit 1 through the unknown-argument guard `c69f74`, which says nothing
about any method.  I also ran the herd and tighten controls under the wrong
method — they are half-board controls and are inert under the quarter method,
where they correctly exit 0.  The row above now names only the two controls that
genuinely fail a method, with the problem counts that prove it.  Review 21's
brief had already labelled the unknown-argument case correctly; reviews 19 and
20 listed it under "broken configs", and that wording was wrong.

**My first extraction of the reviewed head's gate silently dropped half of it.**
The bracket-skipping logic I used to lift the gate out of `main()` swallowed
every line after the file list, so the whole empty-class check was missing and
the table reported 0 for the two exact-token controls as well.  That would have
made the reviewed head look worse than it is.  I caught it because those two
controls disagreed with the review's own published figure — which is the only
reason a wrong instrument was visible, and an argument for the review printing
its intermediate numbers.

## What is open

- **executable provenance**: a conforming executable repeating the public source
  digest is still accepted; this needs a build attestation, not another gate;
- **brief-claim verification**: the checker proves a citation is live, not that
  the claim it accompanies is true.  It now reads the whole section, so it can
  no longer miss a disposition — but a section can still cite a real passing
  case that has nothing to do with its claim;
- **both-verdicts-in-one-clause**: a clause carrying the right verdict and a
  rival is not lexically separable from an explanation, so the rival must be
  alone to fault;
- **historical prose inside one sentence**: a stale label placed in the same
  sentence as a historical marker is still exempt.  The window is now a record
  rather than an arbitrary five lines, which is as far as a lexical rule goes;
- **structured ledger fields**: the ledger is still prose with a settled field
  list, not a machine format;
- **executable identity across platforms**: the binary hash in a published
  Annotator is still an observation, not a verified property, and differs by
  toolchain.  The source id, which is recomputed from the checkout, is the part
  that binds an artifact to a commit, and it is the part compared.
