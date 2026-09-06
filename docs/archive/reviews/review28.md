# Codex review 28 — independent re-review of the Review 27 response

Date: 2026-08-28

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `6e4cea86cc77afac31bb692e6b972e898e46815b`

Reviewed tree: `68444516fb6a7c3a81124e43d4efe6c590de7d24`

Parent commit: `a7a32b6e8415c1237a33e1c7c29bcee12884a09b`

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

Several claimed repairs are independently real.  All seven provenance sites
named by Review 27 were corrected.  The exact bold and backticked empty-verdict
mutants now fail.  Direct wrapper observations raise the current clean-run
guard-coverage record to 84/207.  Normal completed PGN cases release their stub
authority.
Publication count and generation failures are checked before any original is
written.  In ordinary mode, the new 57-row inventory also catches the exact
whole-block substitution and block-swap attacks from Review 23.

The response is nevertheless incomplete.  Current provenance prose still
contradicts the canonical ledger, and the operative-label gate still
false-greens live empty-class labels.  The new `KRKDUMP=1` guard deliberately
ignores the inventory failure that it must not rewrite.  The new brief checker
proves only that a section mentions an unrelated token, not that its claimed
repair exists.  The new publication golden can likewise bless its own failed
placement, cannot stay synchronized in the same regeneration pass, and binds
neither narrative anchors nor every valid publication form.  Publication
staging still performs six independent renames without rollback and therefore
remains partially updating.  The
reviewed head also adds a regex that catches the concrete KRK coordinate and
long-algebraic forms raised in Review 25, but it still misses those forms after
common move-number and slash punctuation and commits no lexical fixture;
removing the new regex leaves its harness verdict green.  There are **seven
actionable findings: two P1 and five P2**.

## Findings

### P1-1 — operative provenance remains contradictory while the replacement gate still reports clean

Commit `254172b0f54813dc75664d62da95fc901876145d` genuinely corrected the seven
sites named by Review 27.  In particular, the three L-route absence statements
now distinguish an authorship claim from a settlement, the three categorical
ownership labels are qualified, and the stale tally is gone.  This finding does
not reject those repairs.

A different, untouched contradiction remains at
`docs/krk-quarter-method-audit.md:1227-1229`.  It says the Manhattan closing
key, the confinement-entry widening, and the unrestricted Wait selector have
“no introducing commit identified.”  The canonical ledger identifies all
three literally:

- `docs/provenance-ledger.md:78-84`: `MANHATTAN-CLOSING-KEY`, introduced by
  `c794d03d`;
- `docs/provenance-ledger.md:94-100`: `CONFINEMENT-ENTRY-WIDENING`, introduced
  by `182cbd4a`; and
- `docs/provenance-ledger.md:110-116`: `WAIT-UNRESTRICTED-SELECTOR`, introduced
  by `977683cc`.

All three commits are ancestors of the reviewed head.  The quarter audit itself
already lists the same history discoveries at lines 1036-1040.  Physical
introduction does not settle ownership, but that distinction cannot make “no
introducing commit identified” true.  `git blame` attributes the contradictory
sentence to `689079b2`; none of the response's seven hunks touches it.

The replacement gate at `tests/evidence_harness.py:1523-1622` reports zero
faults on the current ten operative files.  Faithful isolated mutations of that
exact code produced:

| injected current consumer | reported conflicts |
| --- | ---: |
| whole bold phrase `One key inside the route is unresolved` | 0 |
| the same whole phrase backticked | 0 |
| exact bold `unresolved` beside a claim identifier | 2 |
| exact backticked `unresolved` beside a claim identifier | 2 |
| standalone title-case bold `Unresolved` | 0 |
| exact live stale label within two lines of `used to` | 0 |

Thus the promised exact bold/backtick repair is real, but it is not an
empty-class guarantee.  The marked-text branch at lines 1600-1611 recognizes
only a whole, lower-case marked token; the separate table-cell branch at lines
1612-1622 does not cover longer marked prose.  Lines 1531-1542 let any broad
history phrase anywhere in a five-line neighbourhood exempt the keyed and
unkeyed marked-text checks.  A current label inside a longer marked phrase, a
title-case marked label, or a live marked label near an unrelated historical
sentence stays green.

Parse the verdict token independently of surrounding emphasis and case, and
scope a historical exemption to a parsed clause or record rather than a
five-line substring.  The response explicitly discloses the both-verdicts-in-
one-clause limitation; that disclosed mutant is not re-filed here.

### P1-2 — `KRKDUMP=1` still rewrites failed golden boundaries and cannot publish a consistent regenerated set in one pass

The response marks the case-loss/blessing defect fixed and says the dump runs
when “the rest of the run is clean” at `docs/review27-brief.md:46-54`.  That
condition does not protect the boundary itself.  At
`tests/evidence_harness.py:2411-2426`, the inventory result is first appended to
`RESULTS`, then `_bad_now` explicitly removes every failure whose name is `the
case inventory is complete`.  When the inventory is the sole fault,
`KRKDUMP=1` is consequently authorized if that exact boundary is missing cases,
has duplicated expected rows, or has a wrong sole count header.

A faithful focused replay of the relevant end-of-run decision logic produced
this authorization matrix:

| current fault | inventory result | `KRKDUMP` authorized |
| --- | --- | --- |
| one expected case did not run, with no separate guard fault | failed | yes |
| duplicated expected row | failed | yes |
| wrong sole count header | failed | yes |
| both `# 94 cases.` and `# 999 cases.` present | passed | yes |
| source guard identity added or deleted | separate guard result failed | no |

Removing the unguarded `genuine baseline accepted` invocation at lines 635-636
leaves every other result green.  The only failure that detects that missing
case is the one failure line 2425 discards, and lines 2427-2436 then replace the
94-name inventory with the 93-name executed set.  The dump run still exits 1 at
lines 2453-2458, but the next ordinary run compares the unchanged defective
harness with the newly reduced inventory and therefore no longer has a missing
case to report.

The header check is also not exact.  Line 2399 uses the first matching count
line only; a file containing both the valid `# 94 cases.` line and a second
`# 999 cases.` line passes.  A coverage status can similarly be changed from
covered to uncovered and the header reduced from 84 to 83 without a fault,
because lines 2310-2324 check lost observations only for rows the manifest
already calls covered.

The other advertised half of the generator is blocked in the opposite
direction.  Guard identities are now correctly derived from source at lines
2201-2269, compared with the manifest at lines 2278-2309, and consumed by the
dump at lines 2439-2450.  But an added or deleted source identity makes `guard
codes unique and consistent` fail.  That failure remains in `_bad_now`, so the
dump is refused and cannot regenerate the source change.  The tool therefore
rewrites precisely the case-inventory failure it must preserve, yet refuses the
source-identity drift it says it regenerates.

The new publication inventory repeats the self-blessing defect more directly.
`tools/regen_published_games.py:253-264` derives `observed` from the current,
pre-regeneration documents.  With `KRKDUMP` set, lines 265-275 overwrite the
committed inventory immediately; only afterwards do lines 276-293 reread it
and compare expected with observed, and only lines 295-304 apply the generation,
count, placement, and hold decision.

The ordinary new gate genuinely rejects a same-count, same-configuration block
swap: it returned 1, printed four placement diagnostics plus `HELD`, and
changed neither publications nor inventory.  The identical swapped corpus
under `KRKDUMP` returned 0, rewrote the inventory, and made the next ordinary
run pass with zero placement diagnostics.  `--check` plus `KRKDUMP` does the
same even though the module contract at lines 16-17 says check mode writes
nothing; any nonempty value, including `KRKDUMP=0`, enables it.  The evidence
harness removes only `Q*` controls at `tests/evidence_harness.py:31-36`, so its
publication check at line 1225 inherits this ambient write switch.  With all
57 generations forced to fail, the run still rewrote the
swapped golden inventory before returning 1; restoring the producer then made
the corrupted placement pass.  An injected partial inventory write truncated
the file from 5,972 to 19 bytes with no rollback.

Nor can the advertised dump produce a consistent changed publication set in
one pass.  When a controlled valid generator changed all six pending documents,
both ordinary and `KRKDUMP` write modes returned 0 and reported 57 regenerated,
but the inventory still described the pre-write content.  The immediate
unchanged rerun returned 1 with eight placement diagnostics and `HELD`.

Treat every failed result as a hard no-write condition.  An executed-set
candidate cannot prove that its own smaller case set is intentional; promotion
therefore needs an explicit reviewed inventory change, or a stable source
registry independent of which cases happened to run.  Stage the case and guard
inventories as one reviewed change, require exactly one count header, and derive
covered status from the completed observation set rather than trusting a
downgraded committed status.  Derive a publication candidate from the pending
future documents only after every current-boundary and generation gate passes,
then stage that inventory with the documents in one recoverable transaction.
Check mode and every failing run must remain read-only.

### P2-1 — the new brief checker accepts citations without verifying the claimed repair

`tools/check_brief_claims.py` advertises protection against a response written
from intent rather than committed fact.  Its actual predicate at lines 64-92 is
only substring co-occurrence: any one case name, any covered code, or any path
changed somewhere in the response range makes the whole `FIXED` section pass.
It never runs the named case, binds a code to that case, inspects a cited hunk
or any diff contents, or connects any token to the claim.

That is already a live false green.  The current P1-2 and P2-2 sections pass the
checker even though the exact failed-boundary and partial-rename defects above
remain.  In a separate synthetic brief, three fabricated `FIXED` sections did
nothing but mention respectively:

1. the unrelated changed path `docs/krk-quarter-method-audit.md`;
2. the inventory case `genuine strict-wait no-action record`; and
3. the covered code `0c046b`.

The tool printed **3 claimed repairs, 0 unsupported** and exited 0.  A fourth
section spelling its disposition `Fixed` and a fifth whose first disposition
was `NOT FIXED` before a later `FIXED` were not counted at all, because
`DISPOSITION` is case-sensitive and first-match-only at lines 44-45 and 72-79.
The harness adds only the intended clean positive invocation at
`tests/evidence_harness.py:1501-1521`; it has no negative or mutation case for
the new checker.

Even that positive invocation is path-sensitive.  Lines 1507-1510 sort full
glob paths with `re.search(r"review(\d+)", f)` rather than matching the
basename.  Because this exact-head disposable worktree's directory contains
`.review28`, every brief receives the same key 28.  The exact Windows-worktree
glob ordering selects `docs/review9-brief.md`; an exact-head ext4 focused
control with a different tied enumeration selected `docs/review10-brief.md`,
whose direct checker reports two repairs and two unsupported.  A full
path-collision control on parent `b708cf2` finished **94/95**, with only that
brief result failing.  Neither collision exercises Review 27's brief.  A
neutral parent path is required just to exercise the intended latest brief.

The Git boundary does not fail closed.  `git()` suppresses every nonzero status
and stderr at lines 33-35, after which lines 57-61 silently substitute a
different range.  In the required disposable worktree on this Windows host,
WSL Git cannot resolve the Windows absolute `gitdir:` pointer: the direct
checker consequently reported P1-1 unsupported under `HEAD~5..HEAD` while the
other three sections still passed by case/code citation.  With valid WSL-native
Git metadata, the
intended range is `b74b52b4c3e684954809cd7543bff3226e85cc61..HEAD` and the same
brief reports four repairs and zero unsupported.  An evidence gate must fail
explicitly on unavailable history, not change meaning silently.

Require a machine-readable evidence mapping per disposition: exact changed
hunk or commit, exact case and expected result, and exact observed guard
identity.  Execute those references, select numbered briefs from the basename,
reject an unavailable Git range, and add negative fixtures in which a citation
remains but the repair is absent.

### P2-2 — six staged files are still committed by non-transactional sequential renames

Moving the count check before the write at
`tools/regen_published_games.py:295-304` is a real repair.  A 56-record missing
fixture and a 58-record duplicate/extra fixture both returned 1 with `HELD`,
left all six original hashes unchanged, and left no residue.  A late generation
failure is held the same way.  The new ordinary inventory gate also returns 1
and holds both Review 23 whole-block attacks: a same-count substitution and a
swap between two same-configuration positions.

The response makes the stronger claim that staging and rename mean “a failure
part-way cannot leave some documents new and others old” at
`docs/review27-brief.md:89-92`.  Lines 306-318 stage six temporary files but
then execute six independent `os.replace()` calls at line 314, without backups
or rollback.  Injecting an `OSError` immediately before each replace gave this
complete failure matrix:

| failing replace | destination | originals already replaced |
| ---: | --- | ---: |
| 1 | `docs/krk-quarter-method-audit.md` | 0 |
| 2 | `docs/krk-daniel-method-audit.md` | 1 |
| 3 | `docs/for-daniel-decision-lines.md` | 2 |
| 4 | `docs/for-daniel-l-route-decision.md` | 3 |
| 5 | `docs/for-daniel-confinement-decision.md` | 4 |
| 6 | `docs/for-daniel-closing-key-decision.md` | 5 |

Every failure raises an uncaught exception and removes the not-yet-renamed
temporary files, but leaves all earlier destinations new.  A partial `write()`
failure on staged document 3 changes no original but leaves
`docs/for-daniel-decision-lines.md.regen-tmp`, because `staged.append()` occurs
only after the write completes at lines 308-312.  The evidence harness exercises
only `--check` at `tests/evidence_harness.py:1219-1233`; it never runs either
write-failure path.

Use a recoverable all-document commit protocol with backups or a journal and
rollback, register each temporary path before opening it, and include the
publication inventory as the seventh staged artifact.  A successful per-file
atomic replacement is not an atomic publication-set transaction.

### P2-3 — the notation rule still misses common boundaries and has no executable regression

The reviewed head adds `coord` at `tests/evidence_harness.py:1701-1708` and
applies it beside the existing SAN expression at lines 1740-1749.  This is a
real partial repair of the concrete KRK gap from Review 25: focused combined-
gate probes find an isolated bare coordinate action, dashed and compact piece
long-algebraic actions, and the piece-capture form, while producing no hit for
a bare square or a `d4/d5/e4/e5` square-name list.  The new expression adds the
bare-coordinate and dashed-form coverage; existing SAN already handles the
compact and capture forms.  The edit to
`docs/review25-brief.md:18-25` correctly removes the literal action that the
strengthened gate would otherwise reject.

The same production expressions nevertheless report zero hits for each of
these KRK-relevant prose shapes:

| unparsed action shape | detections |
| --- | ---: |
| a move number immediately followed by a raw coordinate action | 0 |
| an ellipsis move number immediately followed by a raw coordinate action | 0 |
| a move number immediately followed by a dashed piece long-algebraic action | 0 |
| the same dashed form after an ellipsis move number | 0 |
| two raw coordinate actions separated only by `/` | 0 |
| two dashed piece long-algebraic actions separated only by `/` | 0 |

Comma-separated and parenthesized versions are detected.  The false greens
come from the dot and slash exclusions in the look-around at lines 1706-1708.
Those boundaries protect ambiguous two-character square names in the SAN
rule, but lines 1701-1704 themselves correctly state that a four-character
coordinate action and a piece-origin-destination form are unambiguous.

No regression binds even the forms that do work.  Review 25 explicitly
required positive and negative lexical fixtures at
`docs/review25.md:204-220`, but this commit adds no case to
`tests/case-inventory.txt`, no new `RESULTS` entry, and no fixture corpus.  Its
development probes were removed.  Scanning all 31 exact-head documents in the
operative scope produces zero coordinate-regex hits.  Mutating
`for pat in (san, coord)` to `for pat in (san,)` therefore loses the isolated
bare-coordinate and dashed long-algebraic detections while the shipped result
at lines 1750-1755 still passes.  The inventory remains 94 cases and the
overall denominator remains 95; its sole notation row is still
`tests/case-inventory.txt:68`, under the 94-case header at line 9.

Give unambiguous coordinate and long-algebraic tokens boundaries appropriate
to their full lengths, and commit the claimed positive forms, common
punctuation contexts, and square-name negatives as fixtures evaluated by the
production gate.  This is a guard-coverage finding, not a current
documentation violation: the independent exact-head scan found none.

### P2-4 — the publication inventory binds ordinal slots, not narrative anchors

The new inventory is a meaningful narrow repair.  In ordinary mode, exact
same-count block substitution and whole-block swapping now return 1 with
`MISSING`/`UNKNOWN` diagnostics.  Missing, extra, duplicate, reordered, and
unknown data rows also fail.  This finding does not reject those closures.

The committed claim at `docs/publication-inventory.txt:1-5`, reinforced by the
“narrative locations” claim at `tools/regen_published_games.py:247-252`, is
broader: it says placement is part of identity.  The implementation at
`tools/regen_published_games.py:253-264` records only document, zero-based game
ordinal, configuration, FEN, and normalized block hash.  It records no
surrounding narrative anchor.  Swapping only the section headings at
`docs/krk-quarter-method-audit.md:304` and line 324 while leaving the record
bytes and ordinals at lines 309 and 329 fixed returned 0 with **57 published
games, 0 stale or differing**.  The two relevant inventory rows at
`docs/publication-inventory.txt:11-12` did not change.

The record label cannot supply the missing anchor.  `_norm()` deliberately
removes each descriptive `Event` prefix at
`tools/regen_published_games.py:107-118`.  Replacing one such prefix, and a
separate probe swapping two distinct synthetic prefixes at the same two record
slots, each returned 0 with 57/0.  These are focused guard probes; no current
published record was found under the wrong heading.

Bind each game to a stable surrounding heading or other committed narrative
anchor and retain the document-owned descriptive label in that identity.  Add
negative fixtures for heading and label mutations.

### P2-5 — valid published games outside the partial parser and fixed path list remain invisible

The module contract says every published game is found, and the comments at
`tools/regen_published_games.py:27-31` equate the six configured paths with the
operative documentation scope.  `DOCS` is nevertheless a fixed list at lines
32-37, while `blocks()` at lines 54-67 accepts a bare fence or four-space block
but not a standard language-tagged `pgn` fence.

Appending one valid complete generated game under such a tagged fence inside a
configured publication document returned 0 with **57 published games, 0 stale
or differing**.  Adding the same valid game to a new `for-daniel-*` publication
also returned 0 with 57/0.  The controls work: a recognized bare-fence extra is
seen as 58 and fails with `UNKNOWN` plus `COUNT`, while removing a recognized
game is seen as 56 and fails.  The committed inventory header is not checked
either; changing `# 57 published games.` to `# 999 published games.` returns 0.

No adversarial regression was added with the inventory.  The evidence harness
still invokes only the pristine `--check` path at
`tests/evidence_harness.py:1219-1233`; removing the inventory logic leaves that
case green.  Parse the same Markdown fence forms as the complete-game gate,
reconcile a discovered or separately committed publication-document scope,
validate the inventory grammar and unique count header, and add missing-file,
unlisted-file, tagged-fence, substitution, and swap mutants.

## Independently verified repairs and regression evidence

- The response commit changes no Rust source.  A fresh WSL release build
  completed successfully, with the existing warnings preserved.
- `cargo test --release`: **47 passed, 0 failed** across the complete current
  release test suite; the unrelated stateful experiment remains explicitly
  ignored.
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
- Exact-head full evidence harness in a neutral-path ext4 control: **95/95**;
  all 94 inventoried cases ran, the intended Review 27 brief was selected, and
  its checker passed **4/4** with valid WSL-native Git metadata.  Focused
  path-collision controls at the reviewed head instead select Review 10 in
  ext4 and Review 9 in the exact Windows worktree; the Review 10 checker reports
  **2/2 unsupported**, and a direct Review 27 checker in the Windows worktree
  separately falls back after the incompatible `gitdir:` failure.  The full
  parent-head collision control finished **94/95**.  Those path-dependent
  failures are reported in P2-1, not counted as controller evidence.
- The current exact marked `unresolved` and backticked mutants are caught, and
  all seven Review 27 provenance sites were corrected.  P1-1 concerns a
  different live contradiction plus broader false-green shapes.
- The new coordinate expression detects isolated bare-coordinate and piece
  long-algebraic KRK forms without treating square-name prose as an action.
  P2-3 concerns common punctuation boundaries and the absent executable
  regression, not rejection of that partial repair.
- Direct wrapper observations genuinely changed the coverage record from
  74/207 to **84/207**.  Normal completed `pgn_case()` calls discard the owned
  stub basename; no completed-case document-classifier leak remains, so **no
  finding remains against the Review 27 P2-1 repair on its shipped path**.
- `tools/regen_published_games.py --check`: **57 published games, 0 stale or
  differing**, source id `588f9c8158280a6a`.
- The committed publication inventory contains 57 physical and unique rows,
  57 unique document/ordinal slots, 53 configuration/FEN identities, and 53
  normalized-content hashes.  Its per-document counts are 18/9/20/4/4/2 with
  contiguous ordinals and well-formed five-field rows.  Ordinary whole-block
  substitution and swapping now fail; P1-2, P2-4, and P2-5 concern the update,
  narrative-anchor, and completeness boundaries rather than that narrow
  closure.
- Independent publication parsing and replay found 18/9/20/4/4/2 records in the
  six configured documents, **57 total**: 53 mates, 1 stalemate, 2 final-state
  repetition records, and 1 genuine zero-ply no-action record, with 0 parser,
  legality, result, length, or fifty-move-budget faults.

## Open boundaries acknowledged by the response, not re-filed as findings

The Review 27 response accurately leaves the both-verdicts-in-one-clause shape,
executable provenance, registry origin/sink and dataflow-aware message binding,
and immutable ledger field identity open.  Pawn- and promotion-only notation
forms outside the KRK material are also outside the concrete repair verified
here.  Those boundaries remain open and were not counted again.

The reviewed head attempts to close publication placement, so that item is no
longer treated as merely acknowledged: its ordinary-mode exact whole-block
checks are fixed,
while P1-2, P2-2, P2-4, and P2-5 report the surviving update, transaction,
narrative-anchor, and completeness faults.  P1-1 concerns a current factual
contradiction and additional single-verdict false greens; P2-1 concerns the new
claim-evidence checker; and P2-3 concerns current notation-boundary misses plus
the absent regression for the newly implemented forms.

## Evidence boundary

This review changed no controller, wrapper, evidence harness, method document,
publication, or experiment result.  It distinguishes verified executable
behavior from documentation provenance and from the integrity of the tests
that report that behavior.  Clean action maps and valid published games do not
make contradictory provenance prose true, and a clean baseline does not prove
a safeguard against mutants that still defeat it.

No illustrative game is introduced here, so there is no hand-written game line
to validate or publish.
