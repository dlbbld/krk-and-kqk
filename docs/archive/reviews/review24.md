# Codex review 24 — independent re-review of the Review 23 response

Date: 2026-08-27

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `e3ccbfb0f69e4974214761e8a5854600b3a3895f`

Reviewed tree: `65ddfb0605cc25ebc59b034e26f49ae8abf82fe7`

Parent commit: `03bfd788a1839a01185ccff246e781e2a6efd5f8`

Fresh exact-head WSL release executable:

- size: 1,340,696 bytes
- SHA-256: `d692c103c4e0905735ff41b9edb612352f4bed0de2a2ede541ab25fe08a2fc4a`
- controller-source id: `b47983d744670543`

## Verdict

The two shipped controllers remain intact.  A fresh build, the complete release
test suite, self-test, both exhaustive reports, both complete action maps, both
independent validators, and semantic replay found no policy, legality,
conversion, longest-defence, or fifty-move regression.  **No finding remains
against either shipped action map at the reviewed commit.**

The Review 23 response is not complete as an evidence repair.  It says two
operative provenance contradictions were edited even though both files are
byte-identical to the reviewed parent.  Widening the rival-code universe to all
205 identities also made the manifest's case-coverage test true by definition.
The ledger's advertised settlement test accepts semantic opposites and duplicate
fields.  The publication gate omits ten operative games, the complete-game
predicate accepts a truncated current artifact as complete, and the real-abort
fixture still bypasses both wrapper-facing case paths Review 23 required.  There
are **six actionable findings: three P1 and three P2**.

## Findings

### P1-1 — the response says two operative provenance contradictions were fixed, but neither target file changed

`docs/review23-brief.md:67-79`, specifically lines 73-74, says the two remaining
categorical L-route sentences and the closing-key sentence were fixed.  They
were not.  The two target blobs are identical at the parent and reviewed commit:

- `docs/for-daniel-l-route-decision.md` is
  `7e28eb46e3d465f0dce9ada37ea1c0b5212f822c` at both commits;
- `docs/for-daniel-closing-key-decision.md` is
  `b2e15ae49221e794cb1a4ccdae494cf3078cd7ee` at both commits.

The contradictions therefore remain live.  `L-ROUTE-SIDE-ORDER` is unresolved
at `docs/provenance-ledger.md:54-60`, while
`docs/for-daniel-l-route-decision.md:19-23,186` still calls that ordering
genuinely audit-owned and the one audit key.  `MANHATTAN-CLOSING-KEY` is
claimed-not-established at `docs/provenance-ledger.md:78-84`, while
`docs/for-daniel-closing-key-decision.md:1,14-16` still says the audit chose and
supplied it.

The current propagation loop nevertheless reports all operative labels clean.
It checks only marked verdict spellings beside exact claim headings at
`tests/evidence_harness.py:1489-1542`; the response itself measures only 21
recognized labels among 66 heading mentions.  That openly stated general limit
does not make the specific claim that these files were edited true.

Correct the two operative documents, or correct the response's disposition.
Then derive every operative attribution from an explicit consumer inventory so
a claimed document repair cannot pass without a changed and consistent target.

### P1-2 — the all-code rival fix makes case coverage tautological, and co-fire declarations are only one-way

The useful part of the repair is real: `_registry_codes()` at
`tests/evidence_harness.py:324-340` loads all manifest identities, and line 343
adds them to `EXPECTED_CODES`, so `rival_leak()` can now see a rival drawn from
the complete 205-code universe.

The same union silently destroys the manifest's separate coverage promise.
`tests/guard-manifest.txt:1-11` says a code marked covered must retain a case and
publishes 56/205.  Yet the check initializes
`exercised = set(EXPECTED_CODES)` at
`tests/evidence_harness.py:1067-1074`.  Because `EXPECTED_CODES` already contains
every registry identity, every manifest row is exercised before a case is
examined.

An exact in-memory mutation changed unexercised code `064c92` from `uncovered`
to `covered` and adjusted the header from 56 to 57.  The current logic reported
`expected=205`, `covered=57`, `lost=[]`, and zero faults.  The source case scan
found 84 identities, not 205.  The final 89/89 tally is also derived from
whatever `RESULTS` entries remain at `tests/evidence_harness.py:2048-2053`; no
fixed case identity inventory detects a deleted case.

The advertised exact co-fire declaration is similarly one-sided.
`rival_leak()` at `tests/evidence_harness.py:410-421` rejects observed codes not
in the declaration, but never rejects declared codes absent from the observed
set.  `ALSO` at lines 355-407 therefore acts only as an allowlist.  It contains
33 unique declared codes and three physically repeated case keys, none of which
is checked for required presence or duplicate-key loss.

Keep `CASE_CODES` separate from `REGISTRY_CODES`.  Derive coverage from executed
case observations, require exact observed-versus-declared equality after the
small structural co-fire set, reject duplicate case keys, and pin the expected
case identities rather than accepting any self-counting total.

### P1-3 — the ledger's advertised settlement-rule check accepts semantic opposites and duplicate fields

`docs/provenance-ledger.md:178-184` says the harness fails any verdict that
contradicts the settlement rule, including same-commit evidence in `ratified`.
The implementation does not establish those semantics:

- `tests/evidence_harness.py:1369-1378` builds each row with `dict(...)`, so a
  repeated field silently overwrites the earlier physical field;
- lines 1420-1429 treat any occurrence of `Daniel` in `credits` or `ratified` as
  positive settlement;
- lines 1430-1432 reject a non-Daniel verdict only when the settlement prose
  contains the exact bold spelling `**Daniel's**`;
- lines 1437-1439 recognize same-commit evidence only through the literal words
  `same commit`, rather than comparing parsed commit identities.

Exact mutations through the current checker all produced zero ledger faults:

1. a Daniel verdict whose credits explicitly say Daniel did not supply the
   rule;
2. an unresolved verdict whose credits say the recorded commit attributes the
   ordering to Daniel;
3. a `ratified` hash equal to that row's `introduced` hash, without the literal
   phrase the regex expects;
4. a duplicate physical `verdict` field — 16 physical verdict fields still
   parse as 15 rows, with the last value winning.

The baseline 15-row arithmetic and 8/5/2 tally are correct; this finding is
about the semantic guarantee claimed for them.  Represent owner, evidence kind,
and commit identity as structured fields; require exactly one physical instance
of every field; encode polarity explicitly; and compare parsed `introduced` and
`ratified` commit identities.

### P2-1 — the regeneration tool claims every publication block but checks only 47 of 57 operative games

The module contract at `tools/regen_published_games.py:2-8` says every game in
every publication document is found and nothing is skipped.  `DOCS` at lines
26-28 hard-codes only three files, and `EXPECT_GAMES = 47` at line 95 merely
pins that restricted scope.

The same operative `krk-*` and `for-daniel-*` document scope used by the
language and notation gates contains **57** complete Event records across six
documents:

- 20 in `docs/for-daniel-decision-lines.md`;
- 18 in `docs/krk-quarter-method-audit.md`;
- 9 in `docs/krk-daniel-method-audit.md`;
- 4 in `docs/for-daniel-l-route-decision.md`;
- 4 in `docs/for-daniel-confinement-decision.md`;
- 2 in `docs/for-daniel-closing-key-decision.md`.

The ten omitted records retain legacy binary-only Annotators and no current
`source:` identity at `docs/for-daniel-l-route-decision.md:59,79,124,143`,
`docs/for-daniel-confinement-decision.md:64,83,128,146`, and
`docs/for-daniel-closing-key-decision.md:35,53`.  Extending the exact current
tool to those three files and changing only the expected count to 57 produced
**57 published games, 10 stale or differing**, exit one; all original 47 were
clean.  Independent semantic replay of all 57 found 53 mates, two repetitions,
one stalemate, and one no-action artifact, with no legality or terminal-class
failure.  The defect is current-generation and provenance coverage, not game
legality.

Define publication scope through a committed inventory covering every operative
document and regenerate the omitted ten.  Stable artifact identity and
narrative placement remain separate, openly admitted work.

### P2-2 — an open result turns an arbitrary truncation into a “complete game”

The response correctly added replay and now rejects an ongoing record claiming
a win.  But `positive_artifact_fault()` accepts every action-bearing open-result
record unless the final board is checkmate at
`tests/evidence_harness.py:193-221`.  It does not require a final stalemate, a
verified repetition, or an authenticated no-action condition.  `_is_game()` at
lines 1591-1605 delegates to that predicate with provenance disabled, despite
its docstring requiring one complete artifact and a terminal result.

A mutation of a current generated mate reproduced the remaining hole.  The
original artifact had 63 plies and ended in checkmate.  Removing only its final
ply and changing the header and body result to open produced a 62-ply record
whose final board was ongoing, not stalemate, and had zero repeated complete
states.  It had actions, so it was not a no-action artifact.  The predicate
returned no fault and `_is_game()` returned true, exempting the truncated record
from the notation scan.

Focused variants confirmed the boundary: a legal one-action ongoing open record
passes; a zero-action open record at a shipped-winning root passes solely when a
comment contains `no move here`; and an actual mate with its movetext result
marker removed passes.  The response at `docs/review23-brief.md:109-113` is
right that legitimate open-result classes exist, but those classes do not make
every arbitrary ongoing prefix complete evidence.

For an open result, require and verify one producer-defined terminal class:
stalemate, an actual repeated complete state under the producer's stop rule, or
an authenticated no-action answer at the root.  Require the movetext result
marker as part of structural completeness.  Only then may `_is_game()` exempt
the block.

### P2-3 — the real-abort regression still bypasses both wrapper-facing case paths

Review 23 required a real platform abort through both wrapper call paths at
`docs/review23.md:231-249`.  The response calls P2-3 fixed at
`docs/review23-brief.md:120-133`, and the new subprocess does invoke
`os.abort()`.  On this WSL run it produced status `-6`, and `crashed()` correctly
classified it.

The fixture at `tests/evidence_harness.py:1276-1325`, however, calls
`crashed(rr)` directly at line 1313.  It never passes that result through
`_case()`'s crash rejection at line 491 or nested `pgn_case()`'s rejection at
line 664.  Exact in-memory path mutants changed each consumer independently to
skip `crashed(r)`.  In each mutant the helper still recognized the abort, the
wrapper-facing case changed from red to green, and the committed direct probe
exited zero.

The runtime classifier is correct; its regression binding is incomplete.  Feed
real aborting results through both `_case()` and `pgn_case()`, retain ordinary
status 9 as a separate case, and assert that each wrapper-facing case is marked
as a crash rather than accepted as an ordinary rejection.

## Independently verified successes

### Shipped policy and build

- No Rust source changed in the response.  The fresh executable has the exact
  identity recorded above.
- `cargo test --release` passed 47 tests with zero failures; one unrelated
  stateful test remained explicitly ignored because its generated data file was
  absent.  The isolated mode suite passed 5/5.
- `selftest` enumerated 175,168 legal roots and zero optimal unsolved roots.
  Quarter converted 175,168/175,168 at mean 21.185 and worst 32; half-board
  converted 175,168/175,168 at mean 16.374 and worst 33.
- Both exhaustive reports had zero no-action, stalemate, rook-loss, or loop
  failures and zero roots over the fifty-move budget.
- Each complete action map contains 175,168 records and 2,027,343 bytes.  Quarter
  hashes to
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`;
  half-board hashes to
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
  Both match Review 23 exactly: **zero controller actions changed**.
- Both validators independently replayed 400/400 distinct games with every
  action legal, every positive game ending in mate, every length matching the
  exhaustive graph, and worst halfmove clocks 63 and 65 of 100.

### Evidence repairs that do work

- The complete committed evidence harness finished **89/89**.  Its all-code
  rival check now sees all 205 registry identities, physical duplicate manifest
  rows reject, and the genuine real-abort helper observed `-6`.
- Fresh exact-head regeneration of the tool's stated three-file scope finished
  **47 published games, 0 stale or differing**.  Normalizing the observed,
  unverified executable hash therefore fixes fresh-build content
  reproducibility for those 47 records.
- Replay rejects an ongoing board carrying a win result and rejects a zero-ply
  win.  All current 47 scoped records pass the strengthened predicate.
- The ledger currently parses as 15 unique headings with the correct 8/5/2
  tally.  An exact duplicate claim identity rejects, and a lone marked
  propagation contradiction rejects.
- The focused shrink mutation remains sound: the invalid 8,712/1/2 relation
  fired its intended semantic code with only its declared exact-row co-fire;
  restoring the relation removed that semantic code.  The liveness statement
  is also accurate: 7 of 13 literal relation patterns are live against both
  reports, and the other 6 are explicitly described as dynamic and unchecked.

## Open boundaries acknowledged by the response, not re-filed as findings

The response accurately leaves these incomplete: trusted executable
attestation and public-digest replay resistance; registry sink/origin binding
and dataflow-aware message analysis; immutable claim identity and general
propagation; stable publication identity and narrative placement; and complete
notation coverage for an unnumbered quiet pawn action.  Focused mutations
reproduced each boundary.  They remain open evidence limitations and none is
evidence against either shipped controller.

## Review conclusion

The exact reviewed action maps remain fully verified, and the fresh-build
publication normalization is a genuine repair within its 47-record scope.  The
evidence response is nevertheless not complete: six actionable findings remain,
including two claimed fixes that do not traverse their promised targets and one
claimed document repair for which the target files did not change.
