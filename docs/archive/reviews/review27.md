# Codex review 27 — independent re-review of the Review 26 response

Date: 2026-08-28

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `edfa8f961cae668ed1cd5dd4608fa5e489ef0db1`

Reviewed tree: `5e0319b49a68604cd7a98e9f056cc9ce98347979`

Parent commit: `ae5ad1d100d19a69c927e96c8dde3a4c1df8177c`

Fresh exact-head WSL release executable:

- size: 1,340,744 bytes
- SHA-256: `5fe8a87a2a4891e5aafbc1cb6392d3bf4a9b7dda3e5bce93f7ad08474110e560`
- controller-source id: `588f9c8158280a6a`

## Verdict

The two shipped controllers remain intact.  A fresh release build, the complete
release test suite, self-test, both complete action maps, both independent
400-game validators, publication regeneration, and independent semantic replay
of all 57 published games found no policy, legality, conversion,
longest-defence, or fifty-move regression.  **No finding remains against either
shipped action map at the reviewed commit.**

Several claimed repairs are independently real.  The direct graph cases now
enforce missing as well as extra co-fires.  Unknown no-action producers are
rejected before any test-stub registration.  A genuine generation failure now
holds all buffered publication documents.  Fifteen of the prior sixteen stale
literal provenance verdicts, the false closing-packet “only record” claim, and
the two Rust comments were corrected.  The ledger itself remains internally
consistent at 15 atomic rows and 8/0/7 verdicts.

The response is still incomplete.  Seven live provenance contradictions remain
while the replacement gate reports zero faults.  The fixed case inventory can
be made green after deleting a case, and its advertised regeneration path can
launder that deletion.  Test-stub producer authority remains global and leaks
into the later document classifier.  Finally, an invalid 56-record publication
inventory is written before the tool reports its count failure.  There are
**four actionable findings: two P1 and two P2**.

## Findings

### P1-1 — seven contradictory provenance statements remain, while the new zero-class gate reports clean

The response says every site was corrected and that a verdict class with zero
ledger rows cannot be published anywhere as a marked or tabulated verdict at
`docs/review26-brief.md:20-30`.  The ledger is correct: it has 15 unique claim
headings, all 90 required fields, and a row-derived tally of **8 `Daniel's`, 0
`unresolved`, 7 `claimed, not established`**.  All six historical commits
checked for the reclassified rows are ancestors of the reviewed head.

Seven contradictory sites nevertheless remain in
`docs/krk-quarter-method-audit.md`:

- lines 830-832, 1214-1215, and 1234-1237 make three absolute “no record”
  statements about `L-ROUTE-SIDE-ORDER`.  Commit `977683cc` does not prescribe
  the side preference, but ancestor `d675fb5` records the exact distance-based
  preference and calls that key audit-authored.  That project claim does not
  settle ownership, but it is a record; the operative prose must say that no
  Daniel-attributed or otherwise settling record exists;
- lines 861-863, 1162-1164, and 1271-1273 still call the side-order or Manhattan
  key categorically the audit's, contradicting the ledger's
  `claimed, not established` verdict; and
- lines 1383-1390 still publish “five `unresolved`, one `claimed, not
  established`” although the ledger has zero unresolved rows and all six named
  selectors are classified `claimed, not established`.

A faithful in-memory execution of the committed gate at
`tests/evidence_harness.py:1493-1559` over its exact ten operative files found
15 claims, the empty class `unresolved`, and **zero faults on this baseline**.
Focused mutants explain the false green:

- an exact claim identifier carrying only the rival canonical verdict is
  detected;
- the same identifier carrying both desired and rival verdicts is accepted,
  because lines 1531-1533 reject a rival only when the desired label is absent;
- a semantic alias without the identifier is accepted;
- the response's own example, `**One key inside it is unresolved**`, is
  accepted; and
- exact `**unresolved**` is detected, but backtick `` `unresolved` `` is
  accepted.  The shipped contradiction at audit line 1388 uses that last form.

The empty-class expressions at lines 1545 and 1552 recognize only the exact
lowercase bold label or one narrow table-cell form.  Propagate the seven actual
verdicts, then bind the gate to a fixed inventory of the operative
verdict-bearing statements rather than treating a few lexical shapes as proof
that every consumer agrees.

### P1-2 — the case/coverage inventories can lose evidence and regenerate that loss into a green baseline

The response says `tests/case-inventory.txt` pins 93 case names, duplicated
names fail, coverage comes from executed observations, and `KRKDUMP=1`
regenerates both inventories so neither is hand-maintained or able to drift at
`docs/review26-brief.md:75-92`.

The inventory check at `tests/evidence_harness.py:2297-2318` compares membership
in `expected_cases` and `ran`, but line 2309 computes duplicates only over
`ran`.  It never rejects duplicate physical rows in `expected_cases`, and it
does not validate the published `# 93 cases` header.  In an exact focused
execution of those expressions:

- appending a duplicate expected row remained green;
- changing the header to `# 999 cases` remained green; and
- deleting the executed case `illegal count nonzero`, removing its expected
  row, and replacing that row with a duplicate of another expected name
  preserved 93 physical rows but only 92 unique names.  The tail still reported
  **93/93**, exited 0, and returned `missing=0, added=0, dupes=0`.

The advertised generator makes the loss easier to bless.  Lines 2325-2348
rewrite both committed files before lines 2350-2355 compute the failing cases
and exit.  In a faithful two-pass probe with one case removed, the first
`KRKDUMP=1` pass reported **91/93** and correctly exited 1 but had already
reduced the inventory to 92 entries and changed guard `5ef6e5` from covered to
uncovered.  A second pass over the unchanged defective case set exited 0 at
**93/93**.  The failing run had rewritten the evidence boundary that made it
fail.

The pristine **74/207** coverage number is not the set of identities the cases
actually observe either.  `case_verdict()` records declared primary and `ALSO`
codes at `tests/evidence_harness.py:500-506`, but the direct wrapper cases at
lines 1457-1487 inspect real returned codes without adding them to
`OBSERVED_CASE_CODES`.  The clean baseline visibly exercised ten identities
that the manifest still calls uncovered: `0c046b`, `223cf0`, `22ff4e`,
`2bbd05`, `464ce6`, `941fd4`, `c69f74`, `cb185e`, `ec77c3`, and `f73184`.
Thus at least **84/207**, not exactly 74/207, were observed.  This undercounts
rather than overclaims coverage, but it makes the response's measurement and
the regenerated per-identity status false.

The same block does not truly regenerate the guard-identity inventory either:
lines 2336-2347 derive `rows_all` from the existing manifest rather than the
source-derived current identity set.  A synthetic added identity remained
“added” after the dump, and a deleted identity remained “gone.”  This is a
maintenance false negative rather than another false green, but it directly
contradicts the claim that neither inventory is hand-maintained.

Reject duplicate physical expected rows and validate the header.  More
importantly, never rewrite either golden file until the run is otherwise clean;
then derive case names from the executed set and guard identities from the
current source-derived registry, record codes from every executed case path,
write both atomically, and require a subsequent ordinary run to pass before
accepting the regeneration.

### P2-1 — test-stub no-action authority still leaks into the document-facing artifact classifier

The repair replaced the blanket unknown-producer exemption with
`STUB_PRODUCERS` at `tests/evidence_harness.py:137-160`.  That set is global.
`pgn_case()` adds every selected stub basename at line 761 and never removes it,
despite the comment at lines 152-153 saying the registration lasts only for the
case's own duration.  The notation gate later calls
`positive_artifact_fault(..., provenance=False)` through `_is_game()` at lines
1615-1629, after those names have accumulated.

An exact focused artifact probe at a root where the named method has a real
action reproduced the boundary.  A forged zero-ply record with Annotator
`p_ok.py` was initially rejected as an unrecognised producer.  Adding only that
basename to `STUB_PRODUCERS` made `positive_artifact_fault()` return `None`
under both `provenance=True` and `provenance=False`.  The latter is the real
document-classification path, so a publication block can borrow the basename of
an earlier unrelated harness fixture and regain the no-action and notation
exemption from Review 26.

Scope stub authority with `try/finally` around the one case that owns it, or
pass an explicit per-call producer capability that the document-facing caller
can never receive.  A mutable process-global name set is not artifact
authentication.

### P2-2 — a bad publication-record count is checked only after all buffered documents are written

The all-document buffer at `tools/regen_published_games.py:187-239` genuinely
fixes the reproduced late `UNGEN` path.  The commit point at lines 241-247,
however, is guarded only by `failed`.  The fixed inventory check
`total != EXPECT_GAMES` is computed afterward at lines 249-261, despite the
comment there correctly classifying a count mismatch as a failure in both
modes.

In an isolated exact-head copy, I removed one complete publication record
(57 to 56) and made one surviving source tag stale.  Write mode used the real
fresh exact-head executable, printed one `REGEN`, then
`COUNT 56 published games, expected 57`, summarized **56 published games, 1
regenerated, 0 could not be generated**, and exited 1.  It had nevertheless
restored the stale tag, and physical SHA-256 changed for **five of the six**
publication documents.  The sixth was the document normalized while constructing
the deleted-record fixture.  Thus the reported failure still leaves a broad
filesystem rewrite.

The commit loop is also not failure-atomic.  An isolated injected `OSError` on
the third document made write mode raise at line 247 after the first record had
been made stale.  The first two publication documents had already changed and
the stale tag had been repaired; the failing document and the remaining three
stayed unchanged.  Generation buffering therefore fixes `UNGEN`, but neither a
failed inventory precondition nor an ordinary mid-commit I/O failure is a
transaction.

Compute the complete record inventory and every other precondition before the
commit point.  Only after `failed == 0` and `total == EXPECT_GAMES` should write
mode replace any publication document; atomic temporary-file replacement would
also prevent an I/O failure in one document from leaving earlier replacements
behind.

## Independently verified repairs and regression evidence

- Full pristine `tests/evidence_harness.py`: **94/94, exit 0**, including 57
  clean publication records, both real-abort consumers, 143 literal plus 64
  derived guard identities, and the 93-case inventory check.
- `cargo test --release`: **47 passed, 0 failed** across the complete current
  test suite; the unrelated stateful experiment remains explicitly ignored.
- `krk_daniel selftest`: **PASSED** over 175,168 legal roots; optimal-table
  unsolved positions 0 and longest optimal mate 16 white moves.
- Quarter controller: **175,168/175,168**, mean 21.185, worst 32; independent
  validator **400/400** sampled and **175,168/175,168** exhaustive, 0 over the
  fifty-move budget, worst 32, maximum clock 63.
- Half-board controller: **175,168/175,168**, mean 16.374, worst 33; independent
  validator **400/400** sampled and **175,168/175,168** exhaustive, 0 over the
  fifty-move budget, worst 33, maximum clock 65.
- Complete action-map SHA-256 values are unchanged: quarter
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`;
  half-board
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
- `tools/regen_published_games.py --check`: **57 published games, 0 stale or
  differing**, source id `588f9c8158280a6a`.
- Exact write-mode generation-failure probes are now held correctly: one stale
  early record plus one unsupported final configuration returned 1 with one
  `REGEN`, one `UNGEN`, and `HELD nothing written`; all six document hashes were
  unchanged.  An all-producer failure likewise returned 1 with 57 `UNGEN`, 0
  regenerated, and all six hashes unchanged.
- Independent publication parsing and replay found 18/9/20/4/4/2 records in the
  six configured documents, **57 total**: 53 mates, 1 stalemate, 2 final-state
  repetition records, and 1 genuine no-action record, with 0 parser, legality,
  result, or semantic mismatches.
- The exact 175,168-row graph missing-co-fire mutant from Review 26 now reports
  `-d8719c` and fails.  The current graph repair is real.
- The corrected L-route packet, closing packet, Rust comments, canonical
  quarter-method tables, and open-decisions summary all agree with the ledger.
  P1-1 is the seven-site residual in the quarter audit, not a rejection of
  those successful edits.

## Open boundaries acknowledged by the response, not re-filed as findings

The response accurately leaves coordinate and long-algebraic notation,
executable provenance, registry origin/sink and dataflow-aware message binding,
publication placement and stable identity, and immutable ledger field identity
open.  Those boundaries remain open and were not counted again.  P1-1 concerns
current contradictory content that the response explicitly says was corrected;
P1-2 concerns the newly claimed fixed and generated inventories; P2-1 is the
remaining concrete lifetime leak in the attempted authentication repair; and
P2-2 is a deterministic failure path outside the acknowledged publication
placement boundary.

## Evidence boundary

This review changed no controller, wrapper, evidence harness, method document,
publication, or experiment result.  It distinguishes verified executable
behavior from documentation provenance and from the integrity of the tests
that report that behavior.  Clean action maps and valid published games do not
make a contradictory provenance statement true, and a current clean harness
does not validate a gate against the mutants that still defeat it.

No illustrative game is introduced here, so there is no hand-written game line
to validate or publish.
