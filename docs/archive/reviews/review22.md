# Codex review 22 — independent re-review of the Review 21 response

Date: 2026-08-27

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `afa2263f9df24b22b9a508773e16cd9d91d2ee4c`

Reviewed tree: `d52e90a5c37092a3b492b060f76c6f4a172d456f`

Fresh exact-head WSL release executable:

- size: 1,340,408 bytes
- SHA-256: `260d275aace86fbbfbab3d9503891e268c6351f0226940e39cd99f193d85e035`
- source id: `0ae55f7286480d70`

## Verdict

The two shipped controllers remain intact.  A fresh build, release tests,
self-test, exhaustive reports, complete action-map hashes, independent graph
validation, sampled replay, and a fresh regeneration/replay of all 47 published
games found no policy, legality, conversion, longest-defence, or fifty-move
regression.  **No finding remains against either shipped action map at the
reviewed commit.**

The Review 21 response is not complete as an evidence repair.  Its canonical
ledger has the right 8/5/2 tally, but the executable and current documents still
publish contradictory owner labels, and the ledger checker still has no stable
claim identity.  The guard manifest omits every derived reason code, case-level
code-set checks see only 35 of 202 live identities, and a deleted derived row
binding permits a plausible forged census.  The published source check can be
redirected to an ambient file and still cannot bind a candidate executable to
the stated source.  The shrink invariant is repaired in production but has no
focused behavioural regression.  The publication checker accepts both a
deleted game and corrupted movetext, while the notation and positive-artifact
predicates retain several complete-record false greens.  A Windows abnormal
termination after a structured diagnostic also passes the crash oracle.  There
are **seven actionable findings: three P1 and four P2**.

| Review 21 repair | disposition |
| --- | --- |
| shrink-row parser and invariant | **runtime fixed, regression incomplete** — current output is parsed correctly, but disabling the relation remains green |
| structured wrapper rejection oracle | **partly fixed** — the three committed interpreter probes close, but a Windows abnormal exit after a diagnostic is accepted |
| provenance ledger and propagation | **incomplete** — 8/5/2 is right; runtime and document labels still conflict, and semantic duplication passes |
| guard inventory and case binding | **incomplete** — literal identities are locked; all derived identities and most rival codes remain outside the gates |
| canonical source identity | **incomplete** — line-ending normalization works, but ambient redirection and executable self-assertion still pass |
| 47-game regeneration inventory | **current content fixed, gate incomplete** — all 47 current games are sound, but deletion and content corruption pass check mode |
| complete-game and positive-artifact checks | **incomplete** — incomplete/compound fences, pawn-form notation, and several header/result faults remain accepted |

## Findings

### P1-1 — the canonical provenance verdict is still not propagated to runtime or current narrative

The response says the near-rook verdict and categorical labels were propagated
to the audits, packet, and operative source comments
(`docs/review21-brief.md:69-99`).  The ledger itself is now internally correct:
`SETUP-NEAR-ROOK-TIEBREAK` is `claimed, not established` at
`docs/provenance-ledger.md:134-140`, with the classification explained at lines
170-176, and the derived tally is 8 Daniel / 5 unresolved / 2
claimed-not-established.

The executable still publishes the old verdict.  The producer string at
`src/bin/krk_daniel.rs:3641-3644` labels the key `unresolved`; a fresh exhaustive
quarter report emitted that exact label for 81,384 direct-setup decisions and
1,760 separations.  The nearby operative comment also says `UNRESOLVED` at
`src/bin/krk_daniel.rs:2524-2529`, while the instrumentation comment still calls
the key audit-authored at lines 1549-1552.

Current publications retain the same contradiction in several live summaries.
For example:

- `docs/krk-quarter-method-audit.md:1184-1189` assigns categorical audit
  ownership to unresolved selectors, lines 1213-1224 both assign and deny that
  ownership, and line 1296 calls the claimed-not-established Manhattan key the
  audit's;
- `docs/krk-daniel-method-audit.md:141-144,414-422` assigns two applications to
  the audit, while its corrected table at lines 638-641 says the same claims
  are not established; and
- `docs/for-daniel-open-decisions.md:154-162` says the audit added an
  unrestricted selector that the ledger classifies as unresolved.

The checker cannot prevent recurrence.  It rejects only an identical heading
at `tests/evidence_harness.py:1119-1129`; the semantic rules at lines 1147-1175
do not bind a stable claim identity and do not inspect downstream labels.  An
in-memory mutation copied the complete `L-ROUTE-TARGETS` claim under a new
heading and updated the displayed totals.  The exact checker accepted 16 rows,
9 Daniel / 5 unresolved / 2 claimed-not-established, with zero faults.

Use one stable identifier per atomic claim, derive every runtime/document label
from the canonical verdict, and make the harness compare every operative label
to that record.  A renamed duplicate must fail even when all displayed totals
are updated.

### P1-2 — the guard manifest and “complete observed set” checks still permit reason-gate deletion and cross-binding

The response says all guards are preserved and every case declares its complete
observed code set (`docs/review21-brief.md:101-134`).  The implementation does
not enforce either statement over the full universe.

The inventory derives 64 row codes at
`tests/evidence_harness.py:842-874`, but the manifest comparison sets
`current = sorted(literal)` at lines 876-896.  Exact inventory is 138 literal
plus 64 derived identities, 202 total; the manifest contains all 138 literals
and zero derived identities.  Deleting one expected quarter rule row removed
two derived identities, reduced the derived count from 64 to 62, and left the
manifest/collision checker at zero faults.  With that row binding absent, a
plausible mutation of its consultation count from 72,640 to 80,000 passed the
exact validator with exit zero and no reason code.

Case binding is partial too.  `_expected_codes()` at
`tests/evidence_harness.py:214-237` discovers only the 35 identities named by a
`because=` argument.  `rival_leak()` at lines 260-271 intersects observed codes
with that subset, making the other 167 live identities invisible as rivals.  A
synthetic structured rejection containing expected code `6468a5` plus
undeclared live code `f97116` returned an empty rival set.  The graph cases at
lines 682-715 bypass `_case` altogether: two current fixtures emitted their own
code plus coverage code `d8719c`, yet passed without declaring that co-fire.

The interpolation sweep remains local to the sink expression at lines
937-1000.  Precomputing a raw percent-formatted child message into a variable
and appending that variable produced zero sweep faults; a concatenated format
string has the same escape.  This is the precomputed-message class Review 21
explicitly requested.

Manifest stable derived origins as well as literal codes, compare every
observed structured code against a per-case declared set drawn from all 202
identities, route direct graph cases through the same assertion, and either
trace precomputed messages or ban unmarked intermediates at rejection sinks.

### P1-3 — the “verified source” can be selected by ambient state and asserted by an unrelated executable

Line-ending normalization itself is fixed.  Independent FNV-1a calculations
over the normalized 303,771-byte checkout, the exact Git blob, and synthetic
CRLF content all equal the binary's `0ae55f7286480d70` build id.

The remaining trust boundary is not fixed.  `source_digest()` gives ambient
`KRKSRC` first priority at `tools/krk_pgn.py:103-130`, although its comment says
the explicit override comes last.  That variable is neither a reported method
control nor a trusted parameter.  `artifact_identity()` at lines 135-173 then
accepts a child value whenever it equals the digest selected by that ambient
path.  The positive-artifact predicate at
`tests/evidence_harness.py:141-148` checks only the sixteen-hex shape.

Two exact hostile-child probes returned success:

- an ambient fake source plus a matching child produced source id
  `03356fcf23c096ee`, wrapper exit zero, and no positive-artifact fault; and
- an unrelated child hard-coded the public current id `0ae55f7286480d70`, again
  yielding wrapper exit zero and no positive-artifact fault.

The emitted binary hash distinguishes those files for a human reader, but no
expected binary hash or fresh-build relation is checked.  Remove the ambient
override from publication, or pass a trusted source path explicitly and report
it; reject unavailable/disagreeing identities; and bind the executable to a
fresh exact-source build rather than accepting a public digest the child can
repeat.

### P2-1 — the shrink invariant is fixed in production but still has no behavioural regression

The production repair at `tools/krk_validate.py:500-515` works.  Current output
parses as 8,712 consultations, 2,512 narrowed sets, and 504 separations.  A
mutation to 8,712 / 1 / 2 exits nonzero with semantic code `0102f5`; deleting
the row emits missing-row code `5b1d20`.

The committed harness does not bind that success.  Code `0102f5` appears zero
times in `tests/evidence_harness.py`.  Its existing shrink fixture at lines
1390-1399 uses 1 / 1 / 1, which satisfies the subset relation, and expects the
generic exact-row code instead.  Replacing the semantic condition with
`if False` leaves the liveness check at lines 1086-1114 unchanged.  That
meta-check also inspects only 7 of 13 `re.search(..., full)` call sites and
silently skips six dynamic patterns while printing that it checked every one.

Commit the exact impossible 8,712 / 1 / 2 variant as a focused case that
requires `0102f5` and excludes every undeclared co-fire, then mutation-kill the
condition itself.  Report the liveness check as 7/13 until dynamic patterns are
covered.

### P2-2 — the publication freshness gate accepts both artifact deletion and content corruption

The current publication is clean: 47 games, each with the current source id.
The new checker does not preserve that state.  Its block inventory at
`tools/regen_published_games.py:45-64` enumerates whatever blocks remain, and
main skips a block immediately when the current source substring is present at
lines 95-110.  It does not regenerate or compare that block.  The harness at
`tests/evidence_harness.py:1047-1058` accepts exit zero plus any summary line and
never asserts the expected count.

Two isolated document mutations both passed:

- deleting one complete game produced `46 published games, 0 stale`, exit zero,
  and a true harness predicate; and
- replacing one complete movetext body with invalid text while retaining the
  source header produced `47 published games, 0 stale`, exit zero, and the same
  true predicate.

Store stable artifact identities and the expected count, regenerate every
current block even when its source tag looks current, and compare normalized
headers, result, comments, and movetext to generated output.  Deletion, addition,
or any content delta must fail check mode.

### P2-3 — “complete game” and positive-artifact predicates still exempt incomplete or compound evidence

The notation scanner's `_is_game()` at
`tests/evidence_harness.py:1230-1238` reads one record and requires only parsed
Event/FEN headers plus no parser errors.  It does not require end-of-input, a
terminal result, provenance, or a completed game.  The scanner then removes the
whole accepted fence at lines 1248-1253.  Its regex at lines 1240-1242 covers
piece and castling forms but omits pawn-form SAN.

Exact probes gave these false greens:

- bare generated piece-form notation produced one hit, while bare pawn-form
  notation produced zero;
- a minimal ongoing one-action record returned `_is_game=True` and was wholly
  exempted; and
- a valid first record followed by trailing bare notation also returned
  `_is_game=True`, hiding the trailing material.

The positive predicate at `tests/evidence_harness.py:111-155` also accepts a
missing raw `Round`, a header/body result disagreement, and a two-record input
where only the first record supplies the aggregate raw-header matches.  It
accepts both hostile source-id artifacts from P1-3 because validation is
shape-only.

Require exactly one complete record and whitespace-only EOF for each exempted
block, validate raw mandatory headers per record, bind header and movetext
results, require the claimed terminal condition, and compare the exact current
source id.  Replace the partial notation regex with a parser-backed token check
or include every SAN class.

### P2-4 — Windows abnormal termination after a structured diagnostic is accepted as a guard result

`crashed()` treats a negative return code as signal death at
`tests/evidence_harness.py:158-181`.  That convention is POSIX-specific.
`_case()` at lines 330-352 otherwise accepts a nonzero exit carrying its expected
structured code.

On the current Windows host, both wrapper-name variants registered an abort at
process shutdown and then emitted a normal structured `6468a5` diagnostic.
Each process terminated with status `3221226505`; `crashed()` returned false,
`wrapper_codes()` returned the expected identity, and the exact case predicate
would pass.  The three committed probes at lines 1060-1084 cover ordinary
status-one syntax, import, and runtime exceptions, not this status channel.

Treat any wrapper status outside the documented normal accept/reject set as a
crash on every platform, and add a shutdown-abort probe for both wrapper paths.

## Independently verified closures and regressions

### Build and shipped policy

- A fresh exact-head release build produced the executable recorded above.
  `cargo test --release` passed 47 tests with zero failures; one unrelated
  stateful test remained explicitly ignored.  The mode suite passed 5/5.
- `selftest` enumerated 175,168 legal roots and found zero optimal unsolved
  roots.  Quarter converted 175,168/175,168 at mean 21.185 and worst 32;
  half-board converted 175,168/175,168 at mean 16.374 and worst 33.
- Both exhaustive reports had zero failures and zero positions over the
  fifty-move budget.  The quarter report emitted the expected 8,712 / 2,512 /
  504 shrink relation; its near-rook verdict is the P1-1 failure.
- Each complete action map contains 175,168 records and 2,027,343 bytes.  Their
  SHA-256 values are respectively
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`
  and `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`,
  exactly matching Review 21.  No action changed.
- Both independent validators exited zero.  Each replayed 400/400 distinct
  sampled games with every action legal, every positive record ending in mate,
  and every length matching the exhaustive graph.  Worst halfmove clocks were
  63 and 65 of 100.

### Current evidence content

- The ledger parser finds 15 unique current headings and the correct 8/5/2
  tally.  The cited introduction/evolution history supports the two
  claimed-not-established rows.  P1-1 concerns propagation and stable semantic
  identity, not that tally.
- The full committed evidence harness passed `76/76` after the scratch
  virtual environment was rebuilt with its required parser dependency.  The
  findings above are independently reproduced omitted mutation classes and
  current cross-platform gaps.
- The present guard universe has 138 unique literal and 64 unique derived
  identities, with no collision.  The manifest exactly preserves the literals;
  P1-2 concerns the omitted derived set and partial per-case comparisons.
- The current 47-game check reports zero stale artifacts.  Independent parsing,
  regeneration, and graph replay found 18 quarter-audit, 9 half-board-audit, and
  20 decision-line games: 41 fenced and 6 indented, spanning 15 configurations
  and 43 unique configuration/FEN records.  Across them, 896 White actions had
  zero map mismatches, 851 Black replies had zero longest-defence mismatches,
  and there were zero regeneration mismatches or other faults.
- Current authored files contain zero forbidden possessives and current
  publication prose produces zero notation hits outside parsed game blocks.
  P2-3 concerns accepted adversarial inputs, not a current loose token.

## Evidence boundary

This review changes no implementation or method document.  Temporary build
targets, virtual environments, document copies, source stubs, crash probes,
AST mutations, and report mutations were audit-only.  False-green mutations
are evidence about the wrappers and regressions, never about either shipped
policy.  No illustrative game is included.
