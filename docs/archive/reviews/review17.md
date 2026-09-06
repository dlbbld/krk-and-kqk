# Codex review 17 — independent re-review of the Review 16 response

Date: 2026-08-27

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `74d80bbf75086f2dbab9aa7d397bb1914ad2cd17`

Reviewed tree: `8711c6c57e006d6dfae91ab4e5fab528f90160fb`

Freshly rebuilt release executable SHA-256:
`07d8baad69c28c88e64403cea99da01e9a8bf527cdfb8d37f4220289dbf86931`

## Verdict

The shipped quarter and half-board action maps reproduce byte for byte.  Both
still cover all 175,168 legal White-to-move roots, and the fresh build,
regression suite, self-test, exhaustive diagnostics, validators, and graph
checks found no shipped-policy action, legality, covariance, graph, or
fifty-move-budget regression.  **No finding remains against either shipped
policy map at this commit.**

The Review 16 response is not accepted as a complete repair.  The new exact
diagnostic and per-root bindings work only when the command-line spelling is
exactly the expected one; a default-equivalent flag disables them while leaving
the quarter policy unchanged.  The evidence harness still accepts rejection
text supplied by an untrusted producer and generic text shared by unrelated
guards.  The provenance documents combine a cautious standard with categorical
and mutually contradictory conclusions, and present a one-of-24 citation count
as though it covered repository history despite several explicit records.  The
Rust mode-test environment cleaning remains case-sensitive on an operating
system where environment keys are not.  Finally,
the source control inventory now names `QESCORT` but still gives an incomplete
call path.  There are **five actionable findings: three P1 and two P2**.

| Review 16 item | disposition |
| --- | --- |
| P1-1, exact diagnostic and per-root binding | **incomplete** — the checks reject the original attacks under the canonical argv, but a no-op flag disables all exact bindings and the claimed focused regressions are absent |
| P1-2, intended rejection reasons | **incomplete** — `because` is mandatory, but untrusted or generic text still false-greens unrelated rejections |
| P1-4, provenance correction | **incomplete** — the narrow citation headline is improved, but operative claims contradict it and citation coverage is presented as history coverage |
| P2-6, hermetic mode tests | **incomplete** — uppercase controls are scrubbed on WSL, but mixed-case controls survive the Rust test cleaner on Windows |
| P2-8, helper-path controls | **incomplete** — all three controls and measurements are present, but `QESCORT` is reached outside the documented close-in path |

## Findings

### P1-1 — a no-op flag disables every exact shipped binding, and the claimed focused regressions are absent

The new constants are effective only when the raw argument list has exactly one
non-depth/cut flag.  `rule_census()` selects its exact census and digest at
`tools/krk_validate.py:192-193`, and the validator selects the exact row tuples at
`tools/krk_validate.py:554-555`.  An additional flag makes both predicates
false, even when that flag leaves the selected policy semantically unchanged.
The exact digest check at lines 239-245 and the exact diagnostic-row checks at
lines 581-603 then do not execute.

`--walk=post` is such a flag.  Post is the default at
`src/bin/krk_daniel.rs:359-362`, the parser merely sets that same value at lines
7213-7214, and the quarter path returns `quarter()` without consulting the rest
of `Cfg` at lines 3181-3184.  I independently compared the complete action maps
and exhaustive summaries: `--quarter --walk=post` is identical to shipped
quarter, including the action-map SHA-256 and all 175,168 outcomes.

I then retained the genuine full report, action map, validation stream, and
per-root census, changing only the quarter mate-in-one consultation count from
1,512 to 20,000.  The canonical `--quarter` validator exited one solely because
the new exact tuple rejected the mutation.  The semantically identical
`--quarter --walk=post` validator exited zero and verified 400/400 games.  No
runtime diagnostic says that the exact bindings have been disabled.  Indeed,
the `rule_census()` docstring at lines 167-169 calls the result authenticated,
while the comment at lines 236-238 admits that a control result is only bounded.
This is an authentication bypass, not merely weaker evidence for a genuinely
different experimental policy.

The response also says at `docs/review16-brief.md:72` that all three original
attacks are committed harness cases.  They are not:

- `tests/evidence_harness.py:567-600` changes every quarter rule row to 20,000,
  rather than changing only the plausible mate row.  In a scratch copy with the
  new exact-row loop removed, that case still rejected on older lower bounds and
  therefore did not detect the regression it is said to cover;
- lines 639-645 change orientation to the implausible out-of-range value
  999,999, not the in-range value 100,000; and
- there is no same-histogram per-root label rotation case anywhere in the
  harness.

The underlying canonical repairs are independently verified: a sole 1,512 to
20,000 mate-row mutation rejects; an 87,808 to 100,000 orientation mutation
rejects; and swapping 1,512 mate labels with 1,512 close-in labels, preserving
the histogram, actions, positions, and all 175,168 records, rejects on the new
digest.  Preserve those checks, but decide shipped identity from a normalized
semantic configuration or reject irrelevant/default flags in certification
mode.  Add focused regressions that fail if each new check is removed, and say
explicitly at runtime when validation is bounds-only.

### P1-2 — required reason substrings are still attacker-controlled and do not identify the intended guard

Making `because` mandatory at `tests/evidence_harness.py:109-116` and
`tests/evidence_harness.py:261-275` fixes only omission.  `_case()` accepts the
substring anywhere in `stdout + stderr` at lines 119-135.  Those streams include
the candidate producer's raw output, so the component under test can supply the
expected phrase.  `pgn_case()` applies the same rule.  Several matchers are also
generic words such as `reports`, `illegal`, and `game`; eight PGN cases use the
same catch-all `did not verify` text.

I changed the percentage fixture to emit the mutated report, print the exact
expected phrase `percentage 0.0000% does not match` on stderr, and exit seven.
The validator aborted at the failed/stderr-producing dependency before reaching
the percentage comparison, yet the harness logic reported PASS because the
untrusted stderr contained the requested substring.

I also replaced the target status token in the `NOMOVE with Black to act` PGN
fixture with `BADFEN`, eliminating the condition named by the case.  The PGN
tool rejected the unrelated illegal-position condition.  Nevertheless the
case passed because `tools/krk_pgn.py:472-476` funnels every verification
problem through the generic `did not verify` summary.  The committed `budget
row deleted` fixture at `tests/evidence_harness.py:169-172` similarly expects a
missing-mean diagnostic because the whole line containing both budget and mean
is deleted; it does not demonstrate a budget-specific guard.  The raw failing-
producer check at lines 518-526 bypasses `case()` entirely and still accepts any
nonzero exit.

Require wrapper-owned structured reason codes or exact, guard-specific
diagnostics.  Exclude raw producer stderr from the reason oracle, isolate one
mutation per fixture, and make each negative case fail when the intended guard
is removed.  A nonzero exit plus candidate-controllable prose is not evidence
that a named guard fired.

### P1-4 — the provenance repair is internally contradictory and mistakes citation coverage for history evidence

The new caution at `docs/krk-quarter-method-audit.md:841-866` is useful.  It
correctly establishes that physical introduction and ownership are different
questions and corrects the waiting-key introduction from `4e5fd0c4` to
`977683cc`.  The operative table immediately contradicts that correction:
line 882 still says the waiting key was introduced in `4e5fd0c4`.  Lines
895-900 say ownership is unestablished for four of six selectors and then say
none of six has an establishing record.  Lines 1053-1055 retain the previous
“all but two rows” count despite the one-of-24 headline.  Lines 1091 and
1172-1185 continue to call unresolved items the audit's or audit-authored
categorically.

The half-board document has the same split.  Its caveat at
`docs/krk-daniel-method-audit.md:407-417` says every attribution except tighten
is unestablished, but the table and conclusion at lines 434-457 say three
entries are not Daniel's and are the audit's.  The decision packet warns at
`docs/for-daniel-open-decisions.md:8-20` that none of the six is settled, then
calls the setup key audit-authored at line 38 and says ownership is answered by
introducing commits at line 54.  The latter wording is at best ambiguous: it
does not distinguish physical introduction from contemporaneous attribution,
although the new standard says physical introduction alone is insufficient.

The sentence at `docs/krk-quarter-method-audit.md:846-848` that no introducing
commit has been identified for the other 23 rows is also not the result of a
ground-up history audit.  Independent history inspection found, among others:

- `182cbd4a599025e066f95ff165e793fd8c347f51`, which physically introduces and
  explicitly credits Daniel's confinement and mate-in-two waiting rules, the
  rows now at lines 879-880;
- `77505a69a5d88de30b99712822848961dc49205d`, which introduces and explicitly
  credits the smallest-cage setup choice at line 872; and
- `e52bb840c9a3e2b54645e85a3ac6064553e04d4a`, which introduces and explicitly
  credits the nearer-centre setup fallback at line 873.

Thus **one of 24** is defensible only as the count of rows that currently cite
an introducing record, not as the count for which repository history contains
one.  The response itself concedes that the underlying question remains
untouched; the documents cannot simultaneously present the citation count as a
history result and route Daniel's rulings through categorical ownership labels.

Build a row-by-row provenance ledger from history.  Record physical
introduction, attribution text in that commit, later ratification, external
dictation notes, and unresolved ownership as separate fields.  Until that is
done, use “claimed, not established” consistently in the operative tables,
summaries, and decision packet, and remove the stale `4e5fd0c4` statement.

### P2-6 — the Rust mode-test environment scrub remains case-sensitive on Windows

The four mode-test child commands now use `env_clear()` plus `clean_env()` at
`tests/modes.rs:62-66,83-87,112-116,131-135`, and the documented uppercase
`QGATE=size` hostile-environment case passes on WSL.  The cleaner itself,
however, removes only keys whose literal spelling starts with uppercase `Q` and
contains uppercase characters, digits, or underscore at lines 37-42.

Windows environment names are case-insensitive.  I set a process-local key
spelled `qgate=size`; Rust enumeration returned the lowercase spelling, the
Rust filter retained it, and an uppercase lookup returned `size`.  In compact
form, the reproduced observations were `ENUM_QGATE_KEYS=qgate`,
`FILTER_SURVIVORS=qgate`, and `UPPER_LOOKUP=size`.  A mixed-case spelling can
therefore alter the executable observed by a test that claims all project
controls are stripped.

This defect does **not** extend to the Python validator: CPython normalizes
Windows `os.environ` keys to uppercase, so the regular expression at
`tools/krk_validate.py:249-256` strips the same process-local key and the header
at lines 301-306 reports it.  That independent reproduction narrows the finding
to the Rust mode-test cleaner.

Normalize the Rust environment names to uppercase before matching, or remove an
explicit case-insensitive set of known controls, and add a Windows regression
with a mixed-case key.  The present Rust repair is verified only for correctly
cased controls on a case-sensitive environment.

### P2-8 — the `QESCORT` call-path annotation is still incomplete

The source contract now lists `QBOX`, `QESCORT`, and `QADVANCE` with the correct
action-delta measurements at `src/bin/krk_daniel.rs:2580-2588`.  The description
of `QESCORT` says the `guarded()` helper is reached “from the close-in path.”
That is not the complete shipped call path.  `guarded()` reads `QESCORT` at
lines 2396-2423; shipped quarter also calls it from the confinement branch at
line 2883, in addition to the close-in call at line 2958.  Optional control
branches call it elsewhere too.

The omission is observable.  Baseline versus `QESCORT=6` changes 432 actions.
Baseline versus `QCONFINE=off` changes 92.  With confinement disabled,
`QESCORT=6` changes 424 actions, and direct set comparison shows that 424 of the
432 baseline `QESCORT` deltas survive: eight depend on the omitted confinement
path.  This is not merely a broad static call graph.

Name both shipped call sites and distinguish optional-control call sites.  A
contract advertised as call-path complete for reproducible ablations must not
describe a live helper control as belonging to only one of its live callers.

## Independently verified closures and regressions

### Shipped policies and build

- A fresh-target `cargo build --release --bin krk_daniel` passed in 10.97
  seconds.  It emitted eight existing warnings; this review does not claim a
  warning-free build.
- Fresh-target `cargo test --release` passed: 24 library tests passed with one
  ignored, plus 1 composite test, 7 `krk_daniel` tests, 7 `krk_uci` tests, 3
  Telesin tests, and 4 mode integration tests.
- `selftest` enumerated 175,168 legal roots, found both shipped methods
  universal, and printed `SELFTEST PASSED`.
- The regenerated quarter action map has 175,168 records and SHA-256
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`.
  Independent graph evaluation reproduced mean 21.185 and worst 32.
- The regenerated half-board action map has 175,168 records and SHA-256
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
  Independent graph evaluation reproduced mean 16.374 and worst 33.
- Both maps had zero parse, action-legality, or D4 covariance problems and zero
  roots over the fifty-move budget.
- `krk_validate.py --quarter` and `--daniel` exited zero and accepted 400/400
  generated games.  Longest games were 32 and 33 White moves; worst clocks at
  mate were 63 and 65 of 100.
- `krk_validate.py --daniel --no-q6` failed closed: 94,448 roots valued, 80,720
  failures, 115/400 generated games replayed, exit one.
- The serial evidence harness passed all 60/60 committed cases.  The adversarial
  findings above delimit what that green suite proves.

### Review 16 repairs independently reproduced

- **P1-1 canonical exact checks:** all fifteen live rule/choice rows are exact
  under the canonical shipped argv, and both aggregate and per-root census
  bindings reject the original mutations.  The no-op-flag and missing-
  regression findings above remain.
- **P1-2 mandatory matcher:** every negative `case()` and `pgn_case()` call now
  supplies `because`, and both output streams are considered.  The reason oracle
  remains untrusted and non-specific as described above.
- **P1-4 narrow corrections:** `4e5fd0c4` did not introduce the waiting key;
  `977683cc` did.  The one-cited-row and zero-established-selector headline is a
  defensible statement about current citations, but not the complete history
  result asserted elsewhere.
- **P2-6 stated boundary:** the mode-test header now honestly calls its checks
  behavioural rather than identity authentication, and a fresh target supplies
  the intended artifact boundary.  Uppercase hostile controls were scrubbed in
  WSL; the Windows case-folding finding remains.
- **P2-8 inventory:** all policy-affecting quarter controls found by a whole-file
  call audit are named.  `QBOX=1`, `QESCORT=6`, and `QADVANCE=6` independently
  reproduce 720, 432, and 1,720 action deltas.  The first two remain universal
  at means 21.245 and 21.196, worst 32.  `QADVANCE=6` values 116,936 roots and
  leaves 58,232 loops, with mean 18.243 and worst 28 among wins.  The remaining
  finding concerns the incomplete `QESCORT` path description, not a missing
  control or incorrect measurement.

## Evidence boundary

This review changed no implementation or method document.  Temporary report
mutators, label swaps, producer failures, semantic no-op variants,
environment-spelling probes, and control maps existed only to test the claimed
evidence boundaries and were removed after use.  Generated game output was
checked through the repository's PGN path; no hand-written chess move or
illustrative line is included here.
