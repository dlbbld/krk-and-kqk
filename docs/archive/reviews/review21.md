# Codex review 21 — independent re-review of the Review 20 response

Date: 2026-08-27

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `3bececa618056cdee5e1781cd1b4a2927abf918c`

Reviewed tree: `8b87cf93a5e11aa09f0cdf4f26f4be791ec6883a`

Freshly rebuilt release executable SHA-256:
`c8a86c32693c8a06e1441f6a9da6b658a5198bc07d0738faa8b8a0c65d8e351c`

## Verdict

The shipped quarter and half-board policies still reproduce at full scope.  A
fresh exact-head build, release tests, self-test, exhaustive reports, action-map
reconstruction, wrapper validation, and direct replay found no legality,
action-map, conversion, or fifty-move-budget regression.  **No finding remains
against either shipped policy map at the reviewed commit.**

The Review 20 response is not complete as an evidence repair.  The validator's
semantic check for the shrink census still parses retired wording and accepts
an impossible current-format row.  The harness still treats a syntax error as
the expected guard when the interpreter echoes that guard's code.  The rebuilt
provenance ledger is structurally countable, but its verdict semantics and the
labels propagated into audits, the decision packet, and source remain mutually
inconsistent.  The code inventory establishes uniqueness but not guard
presence or behavioural binding.  Published source identifiers vary with line
ending conversion, are accepted on child self-report, and are absent from nine
published games.  Finally, the new game-evidence checks miss two current bare
notation instances and accept both defaulted headers and a header-only
no-action marker.  There are **six actionable findings: three P1 and three
P2**.

| Review 20 repair | disposition |
| --- | --- |
| Intended wrapper rejection reasons | **incomplete** — the repaired runtime paths pass, but a syntax error carrying the expected code is still accepted and guard completeness is not regression-bound |
| Exhaustive report authentication | **incomplete** — the current shrink row is required syntactically, but its subset relation is checked only under obsolete wording |
| Provenance ledger and label propagation | **incomplete** — row counts are mechanically recoverable, but one verdict conflicts with a recorded audit claim and categorical labels still contradict the ledger boundary |
| Producer identity | **incomplete** — checkout line endings change the identifier, child output is self-attested, and 9 of 47 published games have no source identifier |
| Complete-game and positive-artifact checks | **incomplete** — current prose violations and two independent parser false greens remain |
| Shipped policy maps | **fixed and independently reproduced** — both exact maps remain universal, legal, and within budget |

## Findings

### P1-1 — the current shrink row bypasses its own semantic invariant

The response updated the expected quarter row to the ledger-qualified wording
at `tools/krk_validate.py:170-179`, and the generic row grammar uses the same
wording at `tools/krk_validate.py:461-465`.  The producer emits that form at
`src/bin/krk_daniel.rs:3573-3574`.  The semantic relation is still parsed with
the retired phrase at `tools/krk_validate.py:500-507`, however.  Consequently
the relation checker never runs on current output.

I reproduced the gap with a genuine `QSHRINKTIE=0` report and changed only that
row's three counts: 8,712 consultations, 1 narrowed set, and 2 separations.
Each component remains below the total, so the generic upper-bound checks pass,
but a separation cannot outnumber the narrowed sets of which it is a subset.
The exact-head validator exited zero, printed no problem, and never emitted
guard `0102f5`.  This is accepted, internally impossible experimental evidence,
not merely an untested mutation class.

Parse the row once under the current canonical grammar, use that parsed tuple
for both presence and semantic checks, and add a focused mutation that requires
`0102f5` while also excluding rival guard codes.

### P1-2 — a syntax error carrying a source-line code is still accepted as a guard rejection

`crashed()` at `tests/evidence_harness.py:147-156` recognises only the standard
runtime traceback banner.  `_case()` at lines 235-252 and the game case at
lines 388-419 otherwise accept a nonzero process whenever the expected code is
found in scanned output.  Interpreter syntax failures do not carry that
banner, but they do echo the offending source line.

An in-memory syntax-error probe placed the expected `6468a5` literal on the
offending line.  It produced exit status 1, zero traceback-banner matches, and
one expected-code match.  The exact harness predicates returned
`crashed=False` and `matches=True`.  Thus the same source-line oracle reported
in Review 20 survives for a different Python failure class, despite the stated
rule that a traceback is not a rejection.

Treat only a dedicated wrapper-owned rejection record as evidence that a guard
completed.  Interpreter termination, signals, and unstructured exception text
must fail the case regardless of codes incidentally present in source echoes.
Bind that rule with syntax, import, and runtime exception probes on both wrapper
paths.

### P1-3 — provenance verdicts and propagated owner labels still contradict the ledger contract

The ledger now has fifteen unique headings, six named fields per row, and a
mechanically matching 8/6/1 textual tally.  The semantic classification is not
consistent with the ledger's own rules.  `credits` explicitly includes commit
messages at `docs/provenance-ledger.md:11-18`; an audit document claiming its
own authorship is not settlement evidence at lines 20-23.  The near-rook row at
lines 134-140 nevertheless remains `unresolved` and omits commit `67b834db`
from its evolution.  That commit explicitly records the key as attributed to
the audit.  This has the same evidence shape for which the Manhattan row at
lines 78-84 uses `claimed, not established`: a recorded audit claim without a
settling credit.  Applying that stated distinction changes the derived tally
to 8/5/2.

The inconsistency is already visible downstream.  The quarter audit calls the
near-rook key `claimed, not established` at
`docs/krk-quarter-method-audit.md:1109,1134-1138,1419-1423`, while the ledger and
the decision packet's list call it unresolved.  The packet then directly
contradicts that list by calling the same key audit-attributed and
claimed-not-established at `docs/for-daniel-open-decisions.md:93-98`.  The same
quarter audit then:

- assigns categorical audit ownership at
  `docs/krk-quarter-method-audit.md:1216,1218-1221,1245-1250`;
- says all six attributions are claimed-not-established at lines 1271-1273;
  and
- summarises the six as four unresolved, one claimed-not-established, and the
  confinement rule credited to Daniel at lines 1404-1410, although the scoped
  confinement *widening* is itself a fifth unresolved selector in the ledger.

The half-board boundary has the same propagation failure.  It promises that
every unsearched row receives no owner at
`docs/krk-daniel-method-audit.md:609-614`, then assigns categorical owners to
eleven unsearched rows at lines 626-637; the tighten row is the one
ledger-searched exception.  The decision packet says every label
comes from the ledger and every unsearched attribution stays ownerless at
`docs/for-daniel-open-decisions.md:232-259`, yet categorically assigns the
unledgered half-board waiting key at lines 202-218.  Operative source comments
also retain categorical audit ownership at
`src/bin/krk_daniel.rs:2270-2276,2580,2864-2867,2983-2988,3009-3012,4320-4323,4480-4483`.

The new regression at `tests/evidence_harness.py:880-919` cannot detect these
semantic failures.  Replaying its parser gave 15 rows, the published 8/6/1
tally, and zero faults.  Zero faults remained after blanking both settlement
fields on a settled row, after putting same-commit text in `ratified`, and after
duplicating a semantic claim under a new heading while adjusting the published
total.  It verifies field names and arithmetic, not claim identity, settlement,
or propagation.

Give every claim a stable identity and one canonical verdict; encode the
settlement rule in a semantic checker; derive all audit, packet, report, and
source labels from that canonical record; and mutation-bind every verdict
transition.  The independently checked near-rook executor lineage itself is
sound: `977683cc` introduced the key, `77505a69` and `e52bb840` lowered its
priority, and `6a512161` added the current control.

### P2-1 — the reason-code inventory cannot preserve guard completeness or channel isolation

The AST inventory at `tests/evidence_harness.py:683-775` now finds the current
137 literal and 64 derived identifiers and correctly reports no collision or
message drift.  Its sole gate is `ok = not faults` at line 770.  It has no
expected guard set or expected count, so deleting an untested guard simply
lowers the displayed total and passes.

That is a live regression gap.  The six graph guards at
`tools/krk_graph.py:252,256,260,273,277,283` have only three focused cases at
`tests/evidence_harness.py:585-606`; identifiers `2103ae`, `327a57`, and
`d8719c` have none.  The split status/stderr pairs `e67395`/`311a36`,
`b1bcfd`/`9158be`, and graph stderr guard `f381e7` are also not independently
exercised.  Only 31 of the 124 inline literal identifiers occur anywhere as
harness expectations.

The defusing sweep at `tests/evidence_harness.py:810-853` inspects formatted
string AST nodes only.  A one-line scratch mutation changed the malformed graph
diagnostic from a defused formatted string to percent formatting with raw child
text.  The AST sweep, all three runtime `q()` probes, the identifier inventory,
and the malformed-record case all remained green: the case requires the
expected identifier to be present but never requires rival injected identifiers
to be absent.

Maintain a checked manifest derived from every rejection site, require every
site to have a focused case, and make each case assert the complete observed
code set.  Exercise alternate formatting and precomputed-message forms, not
only one AST node type.  The present production universe is collision-free and
all three current `q()` implementations neutralise rival codes; this finding is
about preserving those properties.

### P2-2 — published source identity is incomplete, platform-dependent, and self-attested

`build_id()` hashes the raw `include_str!` bytes at
`src/bin/krk_daniel.rs:7509-7524`.  `.gitattributes:1-5` fixes line endings for
selected shell and data files but not Rust.  On the exact reviewed Windows
checkout with `core.autocrlf=true`, the source is 310,599 bytes with 7,668 CRLF
pairs and hashes to `966d4b665d5baa20`.  The Git/LF content is 302,931 bytes and
hashes to the published `04edeb7b81bf1212`.  A fresh exact-head executable
therefore reports the former, and exact regeneration emits that value rather
than the value in the publications.  This directly contradicts the
any-machine claim at `tools/krk_pgn.py:104-108` and the publication claims at
`docs/for-daniel-decision-lines.md:28-29`,
`docs/krk-daniel-method-audit.md:178-179`, and
`docs/krk-quarter-method-audit.md:302-303`.

The wrapper does not independently bind the identifier either.
`tools/krk_pgn.py:109-118` accepts any child-supplied sixteen lowercase hex
characters.  An in-memory child returning `aaaaaaaaaaaaaaaa` caused
`artifact_identity()` to publish that exact value.  The check protects header
syntax, not source authenticity.

Coverage is incomplete as well.  Of 41 fenced games in the three publication
documents, only 38 carry a source identifier.  Binary-only Annotators remain at
`docs/krk-quarter-method-audit.md:231,247,1356`; six additional complete
indented games beginning at lines 57, 764, 778, 801, 1368, and 1382 have no
Annotator.  Thus 9 of 47 published games lack source provenance, while
`docs/review20-brief.md:169-176` says every one of 41 artifacts was regenerated.

Hash canonical Git bytes or embed a verified commit/tree identity, compute the
expected value independently of the producer process, compare it before
publication, and regenerate every published game under one explicit coverage
inventory.

### P2-3 — the game-evidence gates still accept prose and artifact false greens

The new notation scanner at `tests/evidence_harness.py:954-975` recognises only
numbered SAN and removes every fenced or four-space-indented block without
parsing it as a complete generated game.  Direct probes produced one hit for a
numbered prose token but zero for an unnumbered SAN token, arbitrary fenced
text, and arbitrary indented text.  The exact-head harness consequently reports
zero hits over 24 documents while two bare unnumbered SAN tokens remain outside
games at `docs/provenance-ledger.md:80` and `docs/review19-brief.md:94`.

The positive-artifact predicate at `tests/evidence_harness.py:111-144` has two
independent false greens.  It checks parsed `game.headers`, but python-chess
supplies default roster headers; a record omitting four raw headers that the
brief calls mandatory returned `None`.  For a zero-ply record it searches
`str(game)` for the no-action phrase rather than inspecting a parsed movetext
comment.  A record carrying that phrase only in the Event header, with no
comment, also returned `None`.  It never requires `Annotator`, `Opening`, or a
well-formed source identifier.

Parse and inventory every claimed game block before exempting its text, scan
all remaining prose for numbered and unnumbered SAN forms, inspect the raw
header set rather than parser defaults, and require the no-action marker in a
parsed root comment.  The current game content is sound: all 41 fenced blocks
parsed as exactly 41 records with zero parser, trailing-data, domain, legality,
outcome, length, or clock faults; 601 White actions matched the exact-head maps
and 561 Black replies matched independently reconstructed longest defence.
The finding is limited to provenance and regression gates, plus the two cited
current prose violations.

## Independently verified closures and regressions

### Shipped policies and build

- A fresh exact-head release build produced a 1,339,512-byte executable with
  the SHA-256 above.  `cargo test --release` passed 47 tests with zero failures
  and one ignored test; the mode suite passed 5/5.
- `selftest` enumerated 175,168 legal roots, found zero optimal unsolved roots,
  and reported optimal maximum 31 plies / 16 White moves.  Quarter converted
  175,168/175,168 at mean 21.185 and worst 32; half-board converted
  175,168/175,168 at mean 16.374 and worst 33.
- Both exhaustive policy reports had zero failures, zero illegal outputs, zero
  over-budget roots, and zero non-unique or undetermined rows.  The quarter
  action-map SHA-256 is
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`;
  the half-board SHA-256 is
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
  Fresh isolated builds of the reviewed Review 20 commit and the current head
  each emitted 175,168 records and 2,027,343 bytes per method; both byte
  comparisons and both canonical successor comparisons had zero deltas.
- `tools/krk_validate.py --quarter` and `--daniel` both exited zero, replayed
  400/400 generated games, and reported worst clocks 63 and 65 of 100.

### Review 20 repairs independently reproduced

- The complete official evidence harness exited zero and reported 73/73.  Its
  current cases reach the intended repaired branches; the findings above
  delimit omitted mutation classes and one stale semantic parser.
- All three `q()` implementations neutralise rival codes at runtime.  The
  numeric formatting crashes, raw debug echo, graph duplicate fixture,
  incomplete derived inventory, and shared-message fragment comparison from
  Review 20 are repaired.  The current 137-literal/64-derived universe is
  collision-free, and the label status/stderr arms are distinct and exercised.
- The ledger has fifteen unique six-field rows, and its displayed 8/6/1 tally
  is mechanically recoverable.  The named introduction/evolution commits
  checked in this review agree with repository history.  P1-3 concerns verdict
  semantics, propagation, and a checker that cannot enforce either.
- All 41 fenced published games are semantically valid and replay against the
  exact reviewed policy.  P2-2 and P2-3 concern incomplete/non-portable
  identity and false-green evidence gates, not malformed current movetext.

## Evidence boundary

This review changed no implementation or method document.  Temporary report
mutations, exception probes, source-identity probes, parser inputs, fresh build
targets, and virtual environments existed only for the audit.  Experimental
false greens are evidence about validators and regressions, never about either
shipped policy.  No illustrative game is included.
