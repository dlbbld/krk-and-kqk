# Codex review 26 — independent re-review of the Review 25 response

Date: 2026-08-28

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `97926763a2daa613e120e6d195a5933cec21b55b`

Reviewed tree: `dff320692df53efca647c82909b037bba400cc3c`

Parent commit: `57c1452561458baced0ec1c37cc4acee03dc4c1b`

Fresh exact-head WSL release executable:

- size: 1,340,728 bytes
- SHA-256: `8f5cbb3a8fa35bd39f5432df91d4de0bed568fb4db1979e925f9a0c4ba6afbfd`
- controller-source id: `94e75a67e67a969b`

## Verdict

The two shipped controllers remain intact.  A fresh release build, the complete
release test suite, self-test, both complete action maps, both independent
400-game validators, publication regeneration, and independent replay of all 57
published games found no policy, legality, conversion, longest-defence, or
fifty-move regression.  **No finding remains against either shipped action map
at the reviewed commit.**

Several repairs are independently real.  The producer now rejects an action at
a root where the selected method's action map says no action.  Open-result
validation now implements the producer's final-state repetition rule.  Both
wrapper-facing abort probes detect a real abort.  The provenance ledger's 15
rows and 8/0/7 arithmetic are correct, and all 57 current publication records
are semantically valid.

The response is nevertheless incomplete.  The corrected provenance verdicts
were not propagated through the operative consumers, and the new propagation
gate certifies at least 22 contradictions.  The direct graph cases still do not
require declared co-fires, so the exact missing-code mutant from Review 25
remains green.  Zero-ply no-action authentication treats any non-real producer
as automatically valid, preserving the forged-artifact and notation-exemption
path.  Finally, a late regeneration failure still writes earlier documents
before returning nonzero.  There are **four actionable findings: two P1 and two
P2**.

## Findings

### P1-1 — the corrected provenance verdicts still have at least 22 contradictory operative consumers, while the new gate passes

The ledger repair itself is correct.  `docs/provenance-ledger.md` now contains
15 unique claim rows, all 90 required row fields, and a row-derived tally of **8
Daniel-attributed / 0 unresolved / 7 claimed-not-established**.  The historical
commits cited for the reclassifications are ancestors of the reviewed head and
do contain the relevant audit-attribution claims.  Those records support
`claimed-not-established`; they do not establish audit ownership.

The response says the new propagation gate passes 15 claims across ten
operative files at `docs/review25-brief.md:51-56`.  Current consumers still
publish the withdrawn verdicts:

- `docs/for-daniel-l-route-decision.md:19-20,183` says the side-order key is
  unresolved and that no record claims it, contradicting both the corrected
  verdict at line 173 and ancestor `d675fb5`;
- `src/bin/krk_daniel.rs:2584,2870` still labels
  `CONFINEMENT-ENTRY-WIDENING` unresolved;
- `docs/krk-quarter-method-audit.md:129,830-832,862-863,1079-1101,1162-1164,
  1214-1215,1234-1237,1271-1273,1383-1390` retains obsolete unresolved counts,
  no-record assertions, and categorical audit-ownership statements; and
- `docs/for-daniel-closing-key-decision.md:14-17` still says `4a034919` is the
  only audit-attribution record, although ancestor `47e7bb4` is a second record
  and the corrected ledger now cites both.

Excluding the ledger's correct zero tally, there are **16 literal stale
`unresolved` uses** across the L-route decision, quarter audit, and Rust source.
Five additional categorical or no-record contradictions remain in the quarter
audit, and the closing packet adds the false only-record claim: **at least 22
conflict sites in total**.

The false green follows directly from `tests/evidence_harness.py:1650-1703`.
The gate recognizes exact claim identifiers and selected canonical verdict
forms.  It misses a semantic alias without the identifier, a verdict embedded
in a broader bold phrase such as `**One key inside it is unresolved**`, and
unmarked categorical prose.  The scan traverses 15 claim names and ten path
entries, but the current content's 68 exact-name occurrences appear in only
eight of those files; passing that loop is not evidence that all operative
statements agree.

Propagate each corrected verdict through every operative occurrence and make
the gate consume a fixed inventory of the actual verdict-bearing statements,
not merely exact identifier hits.  This finding is about current contradictory
content and a claimed successful repair, not the separately acknowledged
general limitation of prose matching.

### P1-2 — the direct graph cases still accept a missing declared co-fire

The response says the remaining graph cases now use the same two-sided oracle
as wrapper cases at `docs/review25-brief.md:58-61`.  No graph-case code changed
in the response.  The loop at `tests/evidence_harness.py:947-977` still computes
only undeclared observed codes at lines 970-972:

```python
undeclared = sorted((got & EXPECTED_CODES) - {want}
                    - CO_FIRE - set(ALSO.get(label, ())))
ok = want in got and not undeclared
```

It never checks that every code declared by `ALSO` was actually observed.
`tests/guard-manifest.txt:182` accordingly changes `d8719c` to `uncovered`; the
207-row manifest now marks only 56 codes covered, even though both relevant
baseline graph fixtures emit this code and the response describes the graph
repair as complete.

An exact focused mutant supplied 175,168 map rows with trailing junk on one
action.  The parser accepted 175,167 rows and emitted only `654add`.  The
`trailing junk on an action` case declares `d8719c` as a required co-fire, but
because `654add` was present and there was no undeclared extra, the committed
case evaluated `ok=True` and the harness exited zero.  Removing the coverage
guard therefore still leaves the named graph regression green.

Route these three direct cases through `rival_leak()` or perform the same exact
required-versus-observed set comparison in the graph loop.  A guard may be
marked covered only after an executed case observes it.

### P2-1 — no-action authentication accepts every non-real producer, preserving the forged-artifact exemption

The response correctly added an action-map check for a zero-ply no-action
record, but `tests/evidence_harness.py:138-146` returns success immediately when
the `Annotator` does not start with `krk_daniel `.  It therefore authenticates
nothing in exactly the branch where it declines to load an action map:

```python
ann = game.headers.get("Annotator", "")
if not ann.startswith("krk_daniel "):
    return None
```

At a shipped positive root whose complete 175,168-row map contains a real
action, the same forged zero-ply open artifact produced the expected “method
DOES have an action” fault with a real producer header.  Replacing only the
producer name with a non-real name while retaining the exact current source id
made `positive_artifact_fault()` return no fault under both `provenance=True`
and `provenance=False`.  Removing `Annotator` and `Opening` entirely also
returned no fault under `provenance=False`.

This reaches a real consumer.  `_is_game()` at
`tests/evidence_harness.py:1752-1766` deliberately calls
`positive_artifact_fault(..., provenance=False)` to decide whether a block is a
complete game and therefore exempt from the notation gate.  A fabricated
no-action comment at a positive root can still turn an otherwise false artifact
into that exemption.  The harness-stub accommodation has leaked into the
document-facing acceptance rule.

Separate synthetic stub fixtures from artifact validation.  A document game
must authenticate a no-action claim against a named, reconstructible producer
configuration; an unknown or missing producer must be an authentication
failure, not success.  Stub-only cases can use an explicit test-only oracle or
fixture contract rather than weakening the production predicate.

### P2-2 — regeneration still writes earlier documents before a later generation failure

The all-fail repair is real: generation failure is counted separately, write
mode returns nonzero, and the affected document is held.  The promised
all-document boundary is not implemented.  Within
`tools/regen_published_games.py:187-241`, each document is constructed and
written inside the outer document loop.
At line 237 it writes whenever no failure has been seen **so far**.  A failure
in a later document cannot undo those writes.

An isolated mixed probe used the current 57 successful game outputs, made the
first artifact stale, and forced the final document's last artifact to be
`UNGEN`.  The tool returned **1** and reported **1 REGEN, 1 UNGEN, 1 HELD**, with
the accurate summary `57 published games, 1 regenerated, 1 could not be
generated`.  Nevertheless, physical SHA-256 values changed for **five earlier
documents** before the late failure: the first was semantically restored and
four were rewritten with normalized newlines.  The filesystem was therefore
partially published despite the failure status.

Generate and validate every candidate replacement and the complete 57-record
inventory before writing any document.  Only after the global generation phase
succeeds should the prepared document texts be installed.  Keep the corrected
failure count, summary, and nonzero exit behavior.

## Independently verified successes

### Shipped policy and build

- A fresh exact-head release build produced the executable identity recorded
  above.  The Rust response changes one report label and two comments; the
  controller actions are unchanged.
- `cargo test --release` passed **47 tests with zero failures**.  One unrelated
  stateful test remained explicitly ignored because its generated data file was
  absent; the isolated mode suite passed **5/5**.
- `selftest` enumerated 175,168 legal roots and zero optimal unsolved roots.
  Quarter converted 175,168/175,168 at mean 21.185 and worst 32; half-board
  converted 175,168/175,168 at mean 16.374 and worst 33.
- Both independent validators replayed **400/400** distinct games with every
  action legal, every positive game ending in mate, every length matching the
  exhaustive graph, and worst halfmove clocks 63 and 65 of 100.  Both complete
  reports had zero failures and zero roots over the fifty-move budget.
- The complete quarter action map hashes to
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`;
  the complete half-board map hashes to
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
  Both match Review 25 exactly: **zero controller actions changed**.

### Publication and evidence repairs that do work

- The complete committed evidence harness finished **93/93** with exit zero.
  The findings above are focused false-green probes beyond that clean baseline.
- Fresh exact-head `tools/regen_published_games.py --check` finished **57
  published games, 0 stale or differing**, source id `94e75a67e67a969b`.
  Independent replay counted 53 checkmates, two final-state repetitions, one
  stalemate, and one authenticated zero-ply no-action artifact.  There were
  zero parser errors, illegal plies, or header/body result mismatches.  All 57
  records carry the current source id.
- The response's publication refresh changed only expected metadata relative
  to the preceding reviewed controller: all Event, Site, White, Black, Result,
  Opening, Variant, SetUp, and FEN headers and every action sequence are
  unchanged.  Twenty-three Round headers and all 57 Annotators changed.
- The producer's no-action binding repair works end to end.  A genuine
  strict-wait no-action record exits zero; replacing it with a legal action at
  that same root exits one, emits zero PGN bytes, and reports structured guard
  `dc500a` plus the aggregate failure.
- The final-state repetition repair rejects a line that repeats at ply 8,
  diverges, and stops at ply 9 on a fresh ongoing state.  A genuine current
  final-state repetition record remains accepted.
- The real-abort consumer repair works.  The baseline validator and PGN inner
  cases reject ordinary negative records while their meta probes refuse a real
  abort.  Mutating only the validator consumer makes that validator meta-case
  fail while the PGN case remains green; mutating only the PGN consumer gives
  the converse result.
- The provenance ledger itself is internally consistent, its supporting
  historical citations are ancestors of the reviewed head, the shipped shrink
  report uses `claimed-not-established`, and all four validator patterns match
  that label.  P1-1 concerns incomplete propagation outside those repaired
  sites.

## Open boundaries acknowledged by the response, not re-filed as findings

The response accurately leaves source-scanned case identity, constant-folded
duplicate case keys, coordinate and long-algebraic notation, executable build
attestation, registry origin/sink and dataflow-aware message binding,
publication placement and stable identity, and immutable ledger field identity
incomplete.  Those boundaries remain open and were not counted again.  P1-1 is
narrower: current operative statements contradict the corrected rows.  P1-2 is
also narrower: the response explicitly claimed to have fixed the graph
co-fire check, but the old one-way implementation remains.

## Evidence boundary

This review did not modify either controller, any method document, any evidence
tool, or any experiment result.  It distinguishes current executable evidence
from historical attribution records: the cited commits establish that project
documents made claims, not that those claims are historically true.  The clean
action maps and published games establish the current controllers' behavior;
they do not upgrade an audit-attribution claim to established provenance.

No illustrative game is introduced here, so there is no hand-written game line
to validate or publish.
