# Codex review 25 — independent re-review of the Review 24 response

Date: 2026-08-28

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `9a873b1d80b216a4bbcbdeb30d38e5755a783cff`

Reviewed tree: `2420c1e03337636c9120869a8b4c5a79bf44a56f`

Parent commit: `4786251847f21fb21e5d553c19186268910e1658`

Fresh exact-head WSL release executable:

- size: 1,340,696 bytes
- SHA-256: `d692c103c4e0905735ff41b9edb612352f4bed0de2a2ede541ab25fe08a2fc4a`
- controller-source id: `b47983d744670543`

## Verdict

The two shipped controllers remain intact.  A fresh build, the complete release
test suite, self-test, both exhaustive reports, both complete action maps, both
independent validators, the 91-case harness, publication regeneration, and
semantic replay found no policy, legality, conversion, longest-defence, or
fifty-move regression.  **No finding remains against either shipped action map
at the reviewed commit.**

Several Review 24 repairs are real: the two promised decision-document blobs
did change, all six publication documents now regenerate, the exact manifest
mutation from Review 24 fails, ordinary wrapper cases enforce missing co-fires,
and the simple truncated-game and missing-result-marker probes reject.  The
response is nevertheless not complete.  A no-action policy can still acquire a
fabricated action in generated evidence; the provenance tally contradicts the
ledger's own taxonomy; case coverage is still syntax-derived and graph co-fire
checking is still one-way.  Regeneration write mode reports producer failure as
success, two open-result terminal classes remain forgeable, the abort probe
still bypasses both consumer paths, and the notation gate misses three
unacknowledged action formats.  There are **seven actionable findings: three P1
and four P2**.

## Findings

### P1-1 — the PGN producer can attribute an action to a method whose action map says no action

`tools/krk_pgn.py:409-427` checks the streamed action against the named method
only under `if here is not None and amap.get(here)`.  An action-map entry equal
to `None` therefore suppresses the comparison just as a missing root does.  The
stream may then supply any legal White action even though the selected method
has no action at that root.

An isolated end-to-end probe used the genuine strict-wait no-action root already
established by `tests/evidence_harness.py:721-737`.  The complete map contained
175,168 roots with zero map problems, and the selected entry was exactly
`None`.  Replacing the no-action record with one legal White action led to
stalemate.  The negative terminal branch at `tools/krk_pgn.py:530-551` accepted
it: the wrapper exited zero with empty stderr and emitted one 596-byte PGN,
SHA-256
`b3fbc0eaa0ec186c5e7b5195825ed12ca04ff18612851523f0f9b3653a3beb22`.
The current `positive_artifact_fault(..., expect_records=1)` also returned no
fault.  The line is legal and terminal, but it is not a line played by the named
method.

On every White ply, require the root to exist in the action map and require the
streamed action to equal that entry.  If the entry is `None`, any action record
must reject.  Retain the existing authenticated no-action path and add the
derived no-action-to-stalemate case as a regression.

### P1-2 — all five `unresolved` ledger rows have recorded audit-attribution claims, so the published 8/5/2 tally is false under the ledger's own rule

The response says the 15-row arithmetic and **8/5/2** tally remain correct at
`docs/review24-brief.md:60-64`.  The ledger says an audit document asserting
audit ownership is the claim under test, not evidence for ownership, at
`docs/provenance-ledger.md:20-23`; lines 170-176 then define `unresolved` as the
case where **no record claims the rule in either direction**.  Every one of the
five rows currently labelled `unresolved` has such a project record:

- `L-ROUTE-SIDE-ORDER`: ancestor `d675fb5`,
  `docs/for-daniel-l-route-decision.md:19-22,174-177`;
- `SHRINK-SMALLEST-CAGE-ORDER`: ancestor `5738b51`,
  `docs/krk-quarter-method-audit.md:808`;
- `WAITING-BOX-CAGE-TIEBREAK`: the same ancestor and file at line 807;
- `CONFINEMENT-ENTRY-WIDENING`: ancestor `c82c6ba`,
  `docs/for-daniel-confinement-decision.md:25-26`, and ancestor `5738b51`,
  `docs/krk-quarter-method-audit.md:816,832`;
- `WAIT-UNRESTRICTED-SELECTOR`: ancestor `5738b51`,
  `docs/krk-quarter-method-audit.md:817,834`.

All cited commits are ancestors of the reviewed head.  The records do not
establish audit ownership; they require the ledger's **claimed, not
established** verdict.  Applying the published taxonomy yields **8
Daniel-attributed / 0 unresolved / 7 claimed-not-established**, not 8/5/2.
The new statement that no
record claims the L-route side order either way is therefore false at
`docs/for-daniel-l-route-decision.md:19-20`.  Current consumers retain the same
contradiction: `src/bin/krk_daniel.rs:2271-2278` marks the key unresolved and
then calls it audit-only, while `docs/krk-quarter-method-audit.md:1161-1163`
again calls it audit-owned.  The closing packet's “only record” statement at
`docs/for-daniel-closing-key-decision.md:14-17` is also too narrow: ancestor
`47e7bb4` separately records the same audit attribution.

Record every project claim in the appropriate ledger row, reclassify the five
rows without upgrading any claim to established ownership, recompute the
tally, and propagate the resulting verdicts through the operative consumers.
This is a defect in the baseline ledger data, not a re-filing of the response's
acknowledged prose-matching checker limitation.

### P1-3 — case coverage is still source-scanned and self-counting, while graph cases still treat co-fire declarations as optional

The response correctly separates `CASE_CODES=84` from
`REGISTRY_CODES=205` at `tests/evidence_harness.py:363-370`.  The exact Review
24 mutation that marked `064c92` covered now fails.  Coverage, however, is not
derived from executed case observations as Review 24 required.
`_expected_codes()` scans the source AST and every bare six-hex string at lines
306-340; the manifest check then adds every quoted code in the file at lines
1083-1094.  An exact mutant changed one existing case call to a dead,
short-circuited expression.  That case never executed, but `CASE_CODES`
remained 84, covered code `4af1a7` still counted as exercised, and the manifest
reported no fault.  The final total at lines 2094-2099 is computed only from
surviving `RESULTS`; there is no fixed 91-case identity inventory, so deleting
a result lowers the displayed denominator rather than failing.

The generic `rival_leak()` path now enforces both directions at lines 445-462,
but the three direct graph cases bypass it.  Lines 868-875 still compute only
undeclared extras.  In a focused graph-coverage mutant, a malformed map with
175,168 input rows parsed only 175,167 and emitted sole code `654add`.  The
`trailing junk` case declares co-fire `d8719c`, but that declared code was
absent; the case still returned green with status zero.  The repair's exact
equality claim at `docs/review24-brief.md:47-51` is therefore true for wrapper
cases and false for graph cases.

The new duplicate check is also narrower than claimed.  It collects only
literal `ast.Constant` keys at `tests/evidence_harness.py:432-442`.  Writing a
second, constant-foldable expression for an existing key produced 22 physical
rows, 21 runtime keys, no reported duplicate, and status zero.

Commit a fixed case inventory, register observations only when a case actually
runs, and compare the exact observed identity set with that inventory.  Route
the graph cases through the same two-sided co-fire oracle.  Count physical
`ALSO` entries after evaluating the supported constant grammar, or require
canonical literal keys and reject every other key form.

### P2-1 — regeneration write mode reports generation failure as successful regeneration and can leave a partial rewrite

The module contract says every publication block is regenerated and nothing is
skipped silently at `tools/regen_published_games.py:2-8`.  Generation failures
increment `stale` and print `UNGEN` at lines 187-207, but write mode replaces
each document incrementally at lines 226-227.  The final return at lines
229-234 is nonzero only when `--check` is active.  Ordinary write mode therefore
returns success for missing generation and count mismatch alike.

In an isolated 57-document probe, the candidate producer was replaced by a
program that always exited one.  The tool printed 57 `UNGEN` rows, summarized
the run as **57 published games, 57 regenerated**, and exited **zero**.  A mixed
success/failure run follows the same structure and writes successful
replacements while leaving failed blocks untouched.

Treat any `UNGEN`, missing FEN, or inventory mismatch as a failure in both
modes.  Compute and validate every replacement before writing any document,
then perform the rewrite as one successful boundary.  The summary must
distinguish regenerated blocks from failures.

### P2-2 — open-result validation still accepts a forged no-action record and a line that repeats once before diverging

The response closes its named simple truncation, but does not implement the
producer's complete terminal contract.  For a zero-ply open record,
`positive_artifact_fault()` authenticates no action only through the parsed
comment substring and result token at `tests/evidence_harness.py:206-212`.
A forged zero-ply artifact at a current positive root had 13 legal board actions
and a genuine generated mate line of 27 plies.  Adding only the accepted
no-action comment made the predicate return no fault.

For an action-bearing open result, lines 228-236 accept any repeated EPD
anywhere in the record.  A focused mutation of a current generated looping
artifact reached its first repetition at ply 8, then took a legal divergence
and stopped at ply 9.  The final board was ongoing and not stalemate, the final
EPD was new, and no threefold claim was available.  The predicate still
returned no fault because an earlier state had repeated.  The producer rule at
`tools/krk_pgn.py:539-558` correctly rejects that record because the **final**
state did not occur earlier.

Both false artifacts also pass `_is_game()` at
`tests/evidence_harness.py:1637-1651` and are exempted from the notation gate.
Authenticate a zero-ply record against the action map and require the producer's
exact stop rule for a repetition: the final complete state must have occurred
before.  Keep stalemate as the separate terminal class.

### P2-3 — the real-abort fixture still tests the shared helper directly, not either wrapper-facing path

Centralizing the decision in `case_verdict()` is useful, and an actual abort
returned status `-6`; the shared helper correctly refused it.  The committed
regression at `tests/evidence_harness.py:1345-1368`, however, invokes
`case_verdict()` directly at line 1365.  It never sends the abort through
`_case()` at lines 526-537 or nested `pgn_case()` at lines 669-688.
`FORCE_SELECT` and `QUIET_PROBE` at lines 507-509 are never assigned another
value, so they do not drive an inner consumer probe.

Focused call-site mutants independently bypassed each consumer's helper call.
In both, the wrapper-facing case treated the nonzero abort as the expected
ordinary rejection, while the committed direct meta-probe still refused the
abort and exited zero.  The runtime classifier is sound; the two promised
consumer bindings remain untested.  Feed a real aborting result through each
wrapper-facing case path and require each resulting case to fail as a crash.

### P2-4 — the notation gate misses two coordinate-action classes and long algebraic action notation

The binding gate claims to reject move notation outside a complete generated
PGN, but its regular expression at `tests/evidence_harness.py:1653-1668`
recognizes only selected SAN forms.  Focused probes confirmed that it catches
unnumbered piece SAN, unnumbered pawn-capture SAN, and numbered quiet-pawn SAN.
It misses both tested coordinate-action classes and the tested long-algebraic
piece-action class.  Those are concrete chess actions, not ambiguous square
names.  The response acknowledges only the separate bare quiet-pawn SAN gap at
`docs/review24-brief.md:144-145`.

The current implemented sweep reports zero hits over 28 documents, and an
independent broader scan found no current coordinate or long-algebraic action
token in that operative scope.  This finding is a guard-coverage failure, not a
current publication violation.  Extend the gate to the unacknowledged concrete
formats and add positive and negative lexical fixtures without weakening the
square-name exception.

## Independently verified successes

### Shipped policy and build

- No Rust source changed in the response.  Two isolated exact-head builds
  produced the executable identity recorded above.
- `cargo test --release` passed 47 tests with zero failures; one unrelated
  stateful test remained explicitly ignored because its generated data file was
  absent.  The isolated mode suite passed 5/5.
- `selftest` enumerated 175,168 legal roots and zero optimal unsolved roots.
  Quarter converted 175,168/175,168 at mean 21.185 and worst 32; half-board
  converted 175,168/175,168 at mean 16.374 and worst 33.
- Both exhaustive reports had zero failures and zero roots over the fifty-move
  budget.  Each complete action map contains 175,168 records.  Quarter hashes
  to `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`;
  half-board hashes to
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
  Both match Review 24 exactly: **zero controller actions changed**.
- Both validators replayed 400/400 distinct games with every action legal,
  every positive game ending in mate, every length matching the exhaustive
  graph, and worst halfmove clocks 63 and 65 of 100.

### Publication and evidence repairs that do work

- The complete committed evidence harness finished **91/91**.  The findings
  above are focused false-green mutations beyond that clean baseline.
- Fresh exact-head `tools/regen_published_games.py --check` finished **57
  published games, 0 stale or differing**, source id `b47983d744670543`.
  Independent semantic replay found 53 mates, two final-state repetitions, one
  stalemate, and one authenticated no-action artifact, with zero current
  legality or terminal faults.  Every record carries a body result marker.
- Publication scope now covers all six operative documents: 18 quarter-audit,
  9 half-board-audit, 20 decision-line, 4 L-route, 4 confinement, and 2
  closing-key games.  The ten newly covered records preserve Event, FEN, and
  complete action content while carrying current provenance.
- The L-route and closing-key blobs really changed in this response.  Their
  previously reported categorical sentences were edited; P1-2 concerns the
  ledger's newly exposed baseline misclassification and remaining consumers,
  not a repeat of the absent-edit finding.
- Separate `CASE_CODES` and `REGISTRY_CODES` close the exact `064c92`
  covered/header-57 attack.  Generic wrapper cases now reject both undeclared
  and missing declared co-fires, and literal duplicate `ALSO` keys reject.
- Replay rejects an ongoing board carrying a win, rejects the response's simple
  mate truncation, and requires a movetext result marker.  The actual abort
  classifier recognizes status `-6` and the shared decision refuses it.

## Open boundaries acknowledged by the response, not re-filed as findings

The response accurately leaves executable build attestation, stable publication
identity and narrative placement, registry sink/origin binding, dataflow-aware
message construction, immutable claim identity, the general prose-propagation
rewrite, and bare unnumbered quiet-pawn notation incomplete.  Focused probes
reproduced those boundaries.  The four previously reported ledger-checker
semantic mutants also remain green exactly as acknowledged.  P1-2 is narrower
and more concrete: the current row verdicts and tally are wrong even before a
stronger checker is considered.

## Evidence boundary

This review changes no implementation or method document.  Temporary build
targets, virtual environments, source stubs, AST mutations, document copies,
terminal probes, and report mutations were audit-only.  The false producer
output and forged checker inputs above are evidence about wrapper acceptance,
not current publication content or either shipped controller.  No illustrative
game is included.

## Review conclusion

The exact reviewed action maps and all 57 current publication artifacts remain
independently clean.  The response made several genuine repairs, but its
evidence toolchain and provenance record are not yet complete: seven actionable
findings remain, including a generator path that can assign an action to a
no-action method and a ledger tally that contradicts the repository history it
claims to summarize.
