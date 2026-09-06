# Codex review 19 — independent re-review of the Review 18 response

Date: 2026-08-27

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `6b0ea1145feda89774fec223d36bb673c225bf14`

Reviewed tree: `3c30bcdb9687707e9b245b8c421a0939dff4e914`

Freshly rebuilt release executable SHA-256:
`4823c2c061e3b9ffb9f2692d903c9f1711e6e298d166c407dbea213fddbaf6e1`

## Verdict

The shipped quarter and half-board action maps reproduce byte for byte.  Fresh
builds, regressions, self-test, exhaustive reports, independent graph
reconstruction, and wrapper validation found no action-map, legality, or
fifty-move-budget regression.  **No finding remains against either shipped
policy map at this commit.**

Four of the six claimed repairs work at runtime: the focused census bindings,
the Rust environment predicate, the complete `QESCORT` call inventory, and the
fixed semantic order for the two presets all reproduce.  The response is not a
complete repair, however.  The reason oracle remains producer-controllable
through raw child diagnostics and reflected stdout, still lacks one claimed
structured dependency code, and still uses one shared catch-all for four guards.
The provenance ledger is partial, does not implement its advertised schema,
and leaves false counts and unsupported ownership labels in the operative
documents.  The environment repair was applied only to the Rust integration
test while the Python evidence paths retain both sides of the defect.  Finally,
the preset runtime fix has no committed permutation regression, and positive
PGN harness cases do not require any artifact to be rendered.  There are
**five actionable findings: two P1 and three P2**.

| Review 18 item | disposition |
| --- | --- |
| P2-9, preset order | **runtime fixed, regression absent** — both exhaustive streams now agree, but no committed test invokes `--repaired` |
| P2-1, focused exact bindings | **fixed** — the four focused cases exist and reach the intended exact-row or per-root checks |
| P1-2, intended rejection reasons | **incomplete** — raw child diagnostics, reflected child stdout, a missing dependency code, and shared substrings still false-green the oracle |
| P1-4, provenance | **incomplete** — the new ledger is useful but partial, conflates fields, misses located history, and does not govern the audits or decision packet |
| P2-6, environment scrub | **Rust path fixed, Python paths open** — the exact 59-name predicate works only in `tests/modes.rs` |
| P2-8, `QESCORT` call paths | **fixed** — all five callers and the shipped/optional evidence boundaries reproduce |
| Positive PGN cases | **open** — the disclosed exit-status-only checks accept a zero-byte rendering |

## Findings

### P1-2 — child diagnostics can still forge rejection reasons, and generic matchers remain

The response says the producer-controlled oracle and the shared fabricated-
census matcher are fixed at `docs/review18-brief.md:69-80`.  The direct
nonzero-child path in `tools/krk_validate.py:283-296` and the direct PGN game
paths now prefix every child stderr line.  Two other stderr paths remain raw:
a successful `full` child at `tools/krk_validate.py:341-343`, and the shared
`allmoves` loader at `tools/krk_graph.py:166-172`, which is used by both the
validator and PGN wrapper.  Independent multiline probes left an injected
expected phrase searchable through all three affected wrapper runs.  The
`qrulelabels` path prefixes each line at `tools/krk_pgn.py:31-36`, but emits
neither of the `[E:child-failed]` / `[E:child-stderr]` codes claimed at brief
lines 75-76.

Child stdout reflected into wrapper diagnostics is not separated either.
`wrapper_says()` searches all retained wrapper text at
`tests/evidence_harness.py:109-123`, while the validator quotes arbitrary child
stdout into wrapper-owned diagnostics at
`tools/krk_validate.py:510-514,754-759,1039-1045`.  The PGN wrapper does the
same at `tools/krk_pgn.py:220-230,477-479`.

I left the reported percentage untouched and inserted one unknown audit-output
line containing the percentage case's expected reason.  The validator exited
one because the record was unrecognised, but `wrapper_says()` contained both
the unrelated guard and `percentage 0.0000% does not match`.  The current
`_case()` substring test at harness lines 136-154 therefore accepts the wrong
guard.  The corresponding PGN probe inserted the truncated-record phrase in
an unknown producer line; `pgn_case()` at lines 285-305 likewise found the
phrase in the wrapper's quoted diagnostic and would report PASS.

The second claimed closure is contradicted directly by the committed test.
The four fabricated-census mutations at harness lines 621-640 all pass through
the single call at lines 652-653 with
`because="the shipped configuration reports"`.  In a second probe I changed
only the unrelated quarter waiting row and left the close-in census untouched.
The waiting-row error contained that shared substring, so it would satisfy the
close-in case's oracle despite the close-in guard never firing.  An analogous
half-board orientation-only mutation satisfies the all-choice matcher.

The `qrulelabels` fixture at harness lines 536-552 mutates both exit status and
stderr, then searches only for generic `qrulelabels failed`.  Removing either
arm of the wrapper's `returncode != 0 or stderr` guard still rejects for that
same phrase.  It therefore does not independently bind either condition, and
does not exercise the structured code the brief says was added.

Make each guard emit a unique, structured, wrapper-owned code and compare the
complete code, not a substring.  Producer text quoted in diagnostics must be
kept outside the searched channel or prefixed on every reflected line.  Give
each of the four census cases its own code and mutation-check it against the
specific guard.  Give the two `qrulelabels` conditions distinct codes and
single-mutation fixtures as well.

### P1-4 — the partial ledger still leaves false provenance counts and decision-biasing ownership labels

The response says the new ledger keeps `introduced`, `credits`, `ratified`,
`note`, and `verdict` separate and that no full-table count remains at
`docs/review18-brief.md:83-103`.  The ledger defines those five fields at
`docs/provenance-ledger.md:7-19`, but its selector table at lines 23-30 omits
`ratified` and `note`; its Daniel table at lines 37-44 omits `ratified`, `note`,
and `verdict`, embeds verdicts in `credits`, and puts later record `9b6b2734`
in the `introduced` cell beside actual introduction `977683cc`.

Full-table counts remain throughout the operative documents:

- `docs/for-daniel-open-decisions.md:8-15,176-183` says exactly one of twenty-four,
  and later all but one, has repository support;
- `docs/krk-quarter-method-audit.md:848-868,962-965,1078-1084` repeats
  one-of-twenty-four, one-versus-twenty-three, and all-but-one claims while also
  saying no full-table count is published; and
- `docs/krk-daniel-method-audit.md:407-417,441-461` says only one row names an
  introducing commit and still counts three audit entries.

The quarter table itself disproves the one-of-twenty-four count without any
historical interpretation: the L-route row cites `977683cc` at
`docs/krk-quarter-method-audit.md:894`, and the waiting-key row cites
`977683cc:1851` at line 902.  The new ledger repeats both introductions at
`docs/provenance-ledger.md:25,27`.

The search is also not ground-up yet.  The ledger says the Manhattan closing
key and the no-admissible-action Wait path are not located at
`docs/provenance-ledger.md:28,30`.  History search locates the Manhattan key in
`c794d03d`, with later attribution record `4a034919`; it locates the Wait
fallthrough in `977683cc` and the later isolated second-path repair in
`67b834db`.  The near-rook correction at ledger lines 48-53 calls audit
authorship defensible from chronology even though the ledger's own rule at
lines 18-19 says chronology alone settles no ownership.

Most importantly, the ledger says none of the six selectors is established as
the audit's at lines 25-33, yet the quarter audit still declares six and a
seventh audit-authored at `docs/krk-quarter-method-audit.md:915-933` and routes
them as such at lines 1195-1212.  The half-board table still uses categorical
`NOT Daniel's` and `the audit's` at
`docs/krk-daniel-method-audit.md:434-461`.  The user-facing decision packet
then frames rulings through those labels at
`docs/for-daniel-open-decisions.md:96-108,137-146`.  That packet says a ledger
has started at lines 17-20 and that no ledger exists at lines 195-199; the
quarter audit has the same contradiction at lines 851-868.

Finish one row per ownership claim with every advertised field separate, plus
an implementation-evolution field where the current executor arrived in
stages.  Derive any coverage count mechanically from that ledger.  Until its
own settlement rule is met, drive both audit tables and the decision packet
from `unresolved` or `claimed, not established`, rather than categorical
ownership.

### P2-6 — the exact-name environment repair does not cover the Python evidence paths

The Rust repair is correct.  Static extraction found 77 environment reads and
exactly 59 unique control names; `tests/modes.rs:44-104` lists exactly those
59, and shared `keep_env_key()` at lines 106-115 is exercised by the test at
lines 218-226.

The Python evidence paths still use the old case-sensitive shape rule at seven
sites: `tools/krk_validate.py:267-274,331-336`,
`tools/krk_pgn.py:84-86,172-180`, and
`tests/evidence_harness.py:29-34`.  Two independent probes reproduce both
sides of the original defect:

- with unrelated `QUIET_HOURS=1`, validator `clean_env()` returns that key in
  its dropped list, and `krk_pgn.py --quarter` refuses to run with exit one;
- on native Windows, a real mixed-case `qescort=6` enumerates under that
  spelling while the Rust uppercase lookup resolves the value.  The Python
  regex does not match it.  The harness therefore inherits the control, and
  PGN identity omits it, allowing a controlled variant to carry shipped-method
  headers.

Use one exact, case-normalised control-name set in the Rust test, validator,
PGN wrapper, and evidence harness.  Regress both an unrelated uppercase key
that must survive and a mixed-case genuine control that must be removed or
reported.

### P2-9 — the preset runtime fix has no committed permutation regression

The implementation at `src/bin/krk_daniel.rs:7160-7187` works.  Both orders of
`--daniel` and `--repaired` produced the same exhaustive `qrule` SHA-256
`a6ffdbc371d3992f2915af29052b98c536d800c9e6294a698e438356bb71a005`
and the same exhaustive `allmoves` SHA-256
`a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
Moving `--no-manhattan` across both presets also preserved the census hash
`508ad26762605eb35ece63ae23c2168090222f0e53a9e5be0af493be59e819ab`.

No committed test invokes `--repaired`: a complete search of `tests/` returns
zero occurrences.  Reverting the fixed-order first pass to the former
argv-order implementation would therefore leave every current regression
green.  Review 18 explicitly requested a permutation test comparing census,
action map, and summary; the response instead lists census-level permutation
tests as future work at `docs/review18-brief.md:121-126` while claiming P2-9 is
fixed.

Commit a permutation regression that compares all three evidence surfaces for
the accepted preset combinations.  The census comparison is essential because
the original defect changed 35,268 labels and zero actions.

### P2 — positive PGN harness cases accept a zero-byte rendering

`pgn_case()` at `tests/evidence_harness.py:285-305` checks only whether the
wrapper exited zero.  The positive calls at lines 309, 416, and 712 make no
assertion about stdout or a generated PGN.  Replacing only the rendering loop
at `tools/krk_pgn.py:480-481` with a no-op produced exit zero and zero stdout
bytes; the shared positive-case predicate still reported PASS.  All three
positive calls use that predicate without an output assertion and therefore
would pass the same silent renderer.

The response accurately discloses at `docs/review18-brief.md:127-129` that
positive cases still pass by not failing.  That disclosure does not make the
test an artifact regression: a silent renderer can pass the official harness.
Require the expected number of non-empty, parseable PGN records for every
positive case, including the strict-wait no-action path.

## Independently verified closures and regressions

### Shipped policies and build

- A fresh-target WSL release build passed with eight existing warnings.  This
  review does not claim a warning-free build.
- Fresh-target `cargo test --release` passed: 24 library tests passed with one
  ignored, plus 1 composite test, 7 `krk_daniel` tests, 7 `krk_uci` tests, 3
  Telesin tests, and 5 mode integration tests.
- The official evidence harness passed all 64 cases at the reviewed commit.
  Focused guard-removal probes confirmed that the repaired mate, orientation,
  and per-root cases depend on their intended exact bindings; this does not
  close the separate reason-oracle finding above.
- `selftest` enumerated 175,168 legal roots, found both shipped methods
  universal, and printed `SELFTEST PASSED`.
- The quarter action map contains 175,168 records and has SHA-256
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`.
  The exhaustive report reproduces 100.0000% conversion, mean 21.185, and
  worst 32.
- The half-board action map contains 175,168 records and has SHA-256
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
  The exhaustive report reproduces 100.0000% conversion, mean 16.374, and
  worst 33.
- `krk_validate.py --quarter` and `--daniel` both exited zero and accepted
  400/400 generated games.  The longest games were 32 and 33 White moves; the
  worst clocks at mate were 63 and 65 of 100.
- `krk_validate.py --daniel --no-q6` independently reconstructed 80,720
  non-winning roots, classified the action map as a variant with digest
  `f0de68ff18b59e5c`, and failed closed.

### Review 18 repairs independently reproduced

- **P2-9 runtime:** fixed semantic order produces identical exhaustive action
  and rule-provenance streams, including with an ablation moved around both
  presets.  Only the committed regression is missing.
- **P2-1:** the two mate-row cases, the plausible orientation mutation, and the
  histogram-preserving per-root rotation all reject through the intended exact
  bindings.  The P1 finding above concerns other, still-generic cases and the
  reason oracle, not those four focused bindings.
- **P1-2 partial closure:** the direct failed-validator child, direct PGN game,
  and PGN `qrulelabels` paths prefix every stderr line; the budget fixture now
  mutates the budget count and matching percentage while leaving the mean
  intact; and dependency failures reject.  The remaining raw stderr paths,
  absent `qrulelabels` codes, stdout reflection, and generic matchers above
  delimit what the green harness establishes.
- **P1-4 narrow progress:** several introductions and credit records in the
  new ledger are correct, including `77505a69`, `e52bb840`, `977683cc`,
  `182cbd4a`, and `6538dd9b`.  The finding concerns completeness, schema, and
  propagation into operative claims.
- **P2-6 Rust path:** the exact 59-name predicate is complete for current
  source reads, shared by production test commands and the unit regression,
  and preserves `QUIET_HOURS`.
- **P2-8:** source has exactly five `guarded()` callers.  Exhaustive deltas
  reproduce 432 shipped actions, 424 without confinement, eight unique to the
  confinement caller, and 466 under `QCORNER=1`, including 34 optional-only
  actions.

The binding-language sweep found zero ambiguous whole-word references across
27 applicable authored files.

## Evidence boundary

This review changed no implementation or method document.  Temporary report
mutators, environment probes, producer failures, stream comparisons, and
fresh build targets existed only for this audit and were removed.  No
illustrative game is included.
