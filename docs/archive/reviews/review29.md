# Codex review 29 — independent re-review of the Review 28 response

Date: 2026-08-28

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `71a4c553aec9c3e5f6198871e5c880e4cd56240d`

Reviewed tree: `96b10ead2e6f5e5d921c9130d3484e01f8dced7c`

Response range: `2204ea40746a74b758bf0d8c91a6ec9a2d85352f..71a4c553aec9c3e5f6198871e5c880e4cd56240d`

Fresh exact-head WSL release executable:

- size: 1,333,064 bytes
- SHA-256: `7adf50ca51e3aa1b9756d338852b6aebcb228b49e084c2a4ca642cdef7ff1dff`
- controller-source id: `588f9c8158280a6a`

## Verdict

The two shipped controllers remain intact.  No Rust source changed in the
response range.  A fresh release build, the complete release test suite,
self-test, both exhaustive reports, both complete action maps, both independent
400-game validators, publication regeneration, and independent semantic replay
of all 57 published games found no policy, legality, conversion,
longest-defence, or fifty-move regression.  **No finding remains against either
shipped action map at the reviewed commit.**

Several claimed repairs are independently real.  The quarter-audit
contradiction is corrected.  The case inventory can no longer authorize its own
failed dump.  Brief selection is basename-based, Git failures are fatal, and
mixed-case dispositions are recognized.  The coordinate expression detects
all six punctuation forms requested by Review 28.  Ordinary heading swaps,
whole-block substitutions, inventory-header corruption, and a new-document
publication mutant now fail.  The publication rollback restores all
destinations when any one forward rename fails.

The response nevertheless overstates those closures.  The operative-label gate
still accepts the same longer, title-case, and history-neighbourhood stale
labels.  Ordinary publication regeneration can return success after writing
documents without their matching inventory.  The brief checker still skips
dispositions in common layouts.  Case and guard golden publication is
nontransactional and its guard schema remains weakenable.  Publication rollback
can itself fail and then deletes every recovery copy.  The notation repair has
no executable lexical fixture.  Publication identity still discards the
  document-owned Event prefix and truncates headings.  Finally, the publication
  parser still ignores valid alternate fence forms, and the committed corpus
  contains no tagged game that exercises the claimed parser repair.  There are
**eight actionable findings: two P1 and six P2**.

## Findings

### P1-1 — the factual contradiction is fixed, but the claimed operative-label gate repair is not

The edit at `docs/krk-quarter-method-audit.md:1227-1232` is correct.  It now
identifies the introducing commits for the Manhattan closing key, confinement
entry widening, and unrestricted Wait selector while preserving the distinction
between physical introduction and settled ownership.  The three claims agree
with `docs/provenance-ledger.md`, and all three commits are ancestors of the
reviewed head.  **No finding remains against that prose repair.**

The response also calls “the gate's remaining holes” fixed and says the existing
case covers the surrounding labels at `docs/review28-brief.md:61-69`.  No such
gate repair landed.  `tests/evidence_harness.py:1547-1653` retains the broad
five-line `_historical()` exemption, whole-lower-case marked-token parsing, and
case-sensitive exact empty-class expressions reviewed last time.

Faithful isolated execution of that exact gate over 15 ledger claims and 10
operative files produced:

| injected live consumer | reported conflicts |
| --- | ---: |
| no mutation | 0 |
| exact lower-case bold empty verdict | 2 |
| exact lower-case backticked empty verdict | 2 |
| the same verdict inside a longer bold phrase | 0 |
| the same verdict inside a longer backticked phrase | 0 |
| standalone title-case marked empty verdict | 0 |
| exact live stale verdict within two lines of unrelated `used to` prose | 0 |

Thus the exact-token control is real, but the longer marked, title-case, and
history-neighbourhood attacks from Review 28 remain false-green.  Parse the
verdict token independently of emphasis and case, and scope historical status
to the parsed clause or record rather than a five-line substring.  The response
explicitly leaves the both-verdicts-in-one-clause shape open; that disclosed
shape is not counted here.

### P1-2 — ordinary publication regeneration still succeeds with an inconsistent golden set

The new `KRKDUMP=1` path is a meaningful repair.  It derives the inventory from
pending document contents, excludes check mode, and stages the inventory with
the documents only after all current gates pass.  A swapped-corpus dump and a
check-plus-dump probe both returned nonzero and changed no destination.  A valid
dump changed the documents and inventory together and reran cleanly.  **No
finding remains against that narrow dump path under a single forward failure.**

Ordinary write mode still has the exact one-pass consistency defect Review 28
reported.  `tools/regen_published_games.py:296-359` validates the committed
inventory against the current, pre-regeneration documents.  Lines 375-379 stage
pending documents, but lines 380-386 stage the pending-derived inventory only
when `KRKDUMP` is exactly `1`.  Lines 395-398 then replace the documents alone,
and line 419 returns zero because placement was valid before those replacements.

A focused execution of the exact commit path, with controlled generated
outputs, changed two targeted publication documents:

| run | exit | documents | inventory |
| --- | ---: | ---: | --- |
| first ordinary write | 0 | two targeted contents changed | unchanged |
| immediate identical rerun | 1 | held | reported `publication inventory does not match` |

The first successful run therefore leaves a state that the same tool rejects
immediately.  This is not an injected I/O failure; it is the normal source-change
path.  Ordinary mode must either include the pending inventory in the same
explicitly authorized transaction or hold the changed publications and return
nonzero until golden promotion is requested.  A successful publication command
must not manufacture a known-inconsistent set.  The categorical header claim at
`docs/publication-inventory.txt:5-7`, generated by
`tools/regen_published_games.py:198-200`, says the inventory is written only with
the documents; ordinary mode directly contradicts it.

### P2-1 — the brief checker still skips dispositions despite claiming to match every one

The basename selection, fail-closed Git boundary, case-insensitive expression,
and committed no-citation negative case are real repairs.  The direct current
brief check selected `docs/review28-brief.md`, checked seven claimed repairs,
reported zero unsupported, and returned zero.  An invalid range now produces a
`FAULT` and nonzero exit, and a mixed-case unsupported disposition is rejected.

The remaining parser at `tools/check_brief_claims.py:101-118` computes

    dispositions(head) or dispositions(body[:400])

It therefore never combines heading and body dispositions and never inspects a
body disposition after 400 characters.  Actual-tool in-memory controls gave:

| synthetic section | result |
| --- | --- |
| heading `NOT FIXED`, later body `FIXED`, no evidence | 0 repairs, 0 unsupported, exit 0 |
| no heading disposition, `FIXED` after 420 body characters | 0 repairs, 0 unsupported, exit 0 |
| both dispositions within the first 400 body characters | 1 repair, 1 unsupported, nonzero |

This contradicts the “every disposition matched” claim at
`docs/review28-brief.md:73-79`.  The new fixture at
`tests/evidence_harness.py:1531-1545` covers only a heading-level `FIXED` with no
citation and cannot catch either bypass.  Scan the complete section and combine
all heading and body occurrences before deciding whether the section asserts a
repair.

The broader limitation that a live citation need not prove its accompanying
claim is accurately disclosed at `docs/review28-brief.md:85-88,139-140` and is
not re-filed.  I independently confirmed the boundary: a fabricated repair that
only names an unrelated changed path still reports supported and exits zero.

### P2-2 — case and guard golden publication is still nontransactional and structurally weakenable

The central authorization repair is real.  `_bad_now` at
`tests/evidence_harness.py:2498-2509` now includes every failed result.  Four
case-inventory mutants — missing case, duplicate row, wrong count header, and
duplicate count header — all failed and changed zero golden files.  The current
case inventory has 95 unique rows and exactly one `# 95 cases.` header; the
current guard manifest has 207 unique identities, 84 covered.  **No finding
remains against the former
failed-result exemption.**

The promotion itself still has three holes:

1. line 2509 accepts any nonempty `KRKDUMP`, not the documented exact value;
   `KRKDUMP=0` changed both golden files in a focused extracted-tail execution
   of the exact current logic;
2. lines 2510-2519 write the case inventory in place, then lines 2532-2538 write
   the guard manifest in place.  A partial second write left the case
   inventory fully new and the guard manifest partially new, with no rollback;
3. manifest validation accepts weakened structure.  Lines 2333-2339 make the
   origin column optional, so removing the origin for uncovered identity
   `064c92` produced zero faults and disabled that row's origin binding.  Lines
   2377-2383 use one `re.search` for the coverage header; one correct plus one
   bogus coverage header also produced zero faults, and dump preserved both
   headers.

Require `KRKDUMP == "1"`, exactly three fields per guard row, and exactly one
coverage/site header.  Stage both golden candidates before opening either
destination, then publish them with backups or a journal as one recoverable
transaction.

### P2-3 — the new publication rollback can leave a mixed set and delete its recovery copies

The forward-failure repair is independently real.  With seven discovered
documents plus the inventory staged, injected failures at forward replacements
1 through 8 each restored all eight original destinations and left no temporary or backup
residue.

The recovery protocol at `tools/regen_published_games.py:372-409` remains
incomplete:

- temporary and backup paths are appended only after their writes complete;
  an injected partial staging write left one `.regen-tmp`, and an injected
  partial backup write left one `.regen-bak`;
- rollback is a fail-fast loop at lines 399-402.  When forward replacement 2
  failed and the first rollback replacement then failed, rollback aborted,
  `finally` deleted every remaining backup at lines 403-409, and the first
  destination remained new.  In that focused three-artifact fixture, the final
  state had 1/3 changed destinations and zero recovery artifacts.

Register artifacts before opening them, make rollback best-effort across all
entries, and never delete a backup that did not restore successfully.  A small
journal is preferable if recovery must survive process interruption.

### P2-4 — the notation expression is repaired, but no executable lexical regression was added

The production change at `tests/evidence_harness.py:1735-1737` is correct.  In a
focused old/new matrix, the six Review 28 positives changed from zero detections
to `1, 1, 1, 1, 2, 2`; a bare square, the four-centre-square list, and a version
string remained `0, 0, 0`.  **No current operative document violates the
notation rule.**

The claimed case at lines 1747-1784 still scans only the current documents.
Across all 32 operative documents, the coordinate expression has zero raw hits.
The response added no positive or negative lexical fixture and no new notation
case; the only new case-inventory row is the brief-checker negative.  Removing
`coord` from `for pat in (san, coord)` therefore leaves the committed notation
case green.

Commit the six positive punctuation forms and the three negatives as data fed
through the production gate.  This is a missing-regression finding, not a
current documentation violation.

### P2-5 — publication identity still discards the descriptive Event prefix and part of the heading

The new nearest-heading column closes the exact whole-heading swap from Review
28: swapping two distinct headings now gives four missing and four unknown
rows.  Ordinary heading-text replacement also fails.  **No finding remains
against that narrow repair.**

The identity is still lossy in two ways:

- `_norm()` at `tools/regen_published_games.py:108-119` deliberately removes
  every descriptive Event prefix through the first ` - ` before hashing;
- `_anchor()` at lines 162-172 omits the heading level and truncates normalized
  heading text to 70 characters.

Faithful in-memory execution of the actual main/check path, with generated
outputs held at the committed baseline, returned zero and printed `57 published
games, 0 stale or differing` after each independent mutation:

1. replacing the Event prefix at
   `docs/for-daniel-closing-key-decision.md:32` with an entirely different
   descriptive label;
2. changing the owning heading at line 27 from level two to level three; and
3. changing only the suffix after character 70 of the 77-character heading at
   `docs/krk-daniel-method-audit.md:343`.

The live truncation is visible at `docs/publication-inventory.txt:48`, whose
anchor ends in `half-boa`.  Review 28 explicitly required retention of the
document-owned Event label.  Bind the document-owned prefix, or the full Event,
verbatim and use an untruncated heading identity that includes level or
hierarchy, then add mutants for each field.

The schema declaration is stale as well: `docs/publication-inventory.txt:1-3`
and `_inventory_text()` at `tools/regen_published_games.py:193-197` describe
document, ordinal, configuration, FEN, and hash, omitting the new heading-anchor
column present in every six-field row.

### P2-6 — alternate valid fence forms remain invisible to publication and have no committed parser regression

Dynamic path discovery and inventory-header validation are real repairs.  The
glob now finds seven matching documents, including the previously unlisted
zero-game `docs/for-daniel-open-decisions.md`; adding a recognized game there,
or in a new matching document, fails at count 58.  Missing, wrong, and duplicate
inventory headers also fail.  **No finding remains against those two subclaims.**

The parser at `tools/regen_published_games.py:55-68` accepts only a triple-
backtick fence whose optional tag is lower-case alphabetic and whose next line
starts immediately with `[Event`.  Valid Markdown/PGN layouts such as an
upper-case `PGN` tag, a `pgn` fence with additional info text, a tilde fence, or
a blank line before the first header remain invisible to the publication
parser.

Actual main-path mutants distinguish the gap:

| added complete generated record | publication result |
| --- | --- |
| lower-case `pgn` fence | count 58, nonzero |
| upper-case `PGN` fence | 57/0, exit 0 |
| lower-case `pgn linenums` info string | 57/0, exit 0 |

The current corpus contains 51 bare-fenced games, 6 indented games, and 0 tagged
games, so the pristine harness invocation cannot exercise even the newly
claimed tagged branch.  Copying the valid zero-ply generated record at
`docs/for-daniel-decision-lines.md:300-313` under either ignored tag remained
invisible to publication.  The notation gate is not a substitute: its fence
parser at `tests/evidence_harness.py:1752-1756` recognizes a different subset,
and its loose-action fallback reports ordinary move-bearing records under an
unrecognized tag as prose violations rather than as publication records.  Parse
fenced blocks according to Markdown fence structure, share that parser between
the publication and complete-game gates, and commit
tagged/new-file/header/substitution/swap mutants rather than only a clean
invocation.

## Independently verified repairs and regression evidence

- The response changes no Rust source.  A fresh exact-head WSL release build
  completed successfully with the existing eight warnings.
- `cargo test --release`: **47 passed, 0 failed** across the complete release
  suite; one unrelated stateful experiment remains explicitly ignored.
- `krk_daniel selftest`: **PASSED** over 175,168 legal roots; optimal-table
  unsolved positions 0 and longest optimal mate 16 white moves.
- Quarter controller: **175,168/175,168**, mean 21.185, worst 32; independent
  validator **400/400** sampled and **175,168/175,168** exhaustive, 0 over the
  fifty-move budget, worst 32, maximum clock 63.
- Half-board controller: **175,168/175,168**, mean 16.374, worst 33; independent
  validator **400/400** sampled and **175,168/175,168** exhaustive, 0 over the
  fifty-move budget, worst 33, maximum clock 65.
- Complete action-map SHA-256 values remain quarter
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`
  and half-board
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
- Direct `tools/check_brief_claims.py docs/review28-brief.md`: seven claimed
  repairs, zero unsupported.  P2-1 explains why that green result is not a
  complete disposition check.
- `tools/regen_published_games.py --check`: **57 published games, 0 stale or
  differing**, source id `588f9c8158280a6a`.
- The current publication inventory contains 57 unique six-field rows and
  exactly one correct count header.  Independent parsing and `python-chess`
  replay found **57/57** records complete and legal: 53 `1-0` records end in
  mate, four open-result records do not, all carry the current source id, and
  there are zero result or legality faults.
- Full exact-head evidence harness: **96/96**; all 95 inventoried cases ran,
  `docs/review28-brief.md` was selected, the direct brief checker reported 7/7
  supported, the operative-label baseline checked 15 claims across 10 files,
  and the publication baseline reported 57/0.  The adversarial findings above
  were reproduced separately and do not infer mutant resistance from a clean
  baseline.

## Open boundaries acknowledged by the response, not re-filed

The response accurately leaves executable provenance, citation-to-claim truth,
the both-verdicts-in-one-clause lexical shape, and structured ledger fields open
at `docs/review28-brief.md:135-144`.  Those boundaries remain open and are not
counted again.  The fabricated unrelated-path control above only confirms the
declared citation boundary.

Native-Windows inventory recomputation currently renders backslash paths and
therefore disagrees with all 57 committed forward-slash rows.  The repository's
binding build and audit contract uses WSL, so this portability issue is recorded
as residual risk rather than promoted to another finding.

## Evidence boundary

This review changed no controller, wrapper, evidence harness, method document,
publication, or experiment result.  It distinguishes verified executable
behavior from documentation provenance and from the integrity of the tests
that report that behavior.  Clean action maps and valid published games do not
prove that adversarial golden-file and parser boundaries are closed.

No illustrative game is introduced here, so there is no hand-written game line
to validate or publish.
