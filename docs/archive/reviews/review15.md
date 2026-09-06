# Codex review 15 — independent re-review of the Review 14 response

Date: 2026-08-26

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `689079b2a30038a7c069a6a57224e108b7b5dbee`

Reviewed tree: `b07bd0fc669a4913a7c4335a297cc5d1e2ae69fd`

Rebuilt release executable SHA-256:
`8dc012ac0820d75522908609e8675eb82854b88025df87e02065f1412082d8d4`

## Verdict

The two shipped action maps reproduce byte for byte.  Both still cover all
175,168 legal White-to-move roots, and the current self-test, exhaustive
diagnostics, validators, and independent map checks found no shipped-policy
action, legality, covariance, graph, or fifty-move-budget regression.  **No
finding remains against either shipped policy map at this commit.**

The Review 14 response is not accepted as a complete repair.  The validator's
new census still authenticates candidate output with more candidate output and
can be bypassed in several independent ways.  Two harness fixtures still
launder a child diagnostic and can make a negative test pass for the wrong
reason.  The setup and provenance corrections coexist with unchanged operative
claims that contradict them.  The Cargo integration test closes the clean
target case but still accepts an unrelated executable in a populated target.
The quarter-control inventory remains incomplete, and the repaired raw-control
diagnostic has no requested variant row-set regression.  There are **seven
actionable findings: four P1 and three P2**.

| Review 14 item | disposition |
| --- | --- |
| P1-1, census authentication | **incomplete** — synchronized labels, the no-action sentinel, normalized FENs, false actions, and plausible false totals still bypass the binding |
| P1-2, fixture proxy integrity | **incomplete** — two later custom paths still drop child stderr, and a committed negative case can false-green |
| P1-3, setup-key interpretation | **incomplete** — the measurements are corrected, but the operative decision packet still says “no ruling needed” |
| P1-4, provenance conclusions | **incomplete** — the 2/24 and two-of-six corrections are valid, but three categorical conclusions still contradict them |
| P1-5, genuine no-action PGN | **verified closed** |
| P2-6, release-build identity | **incomplete** — clean-target replacement works, but a populated Cargo target still accepts an unrelated executable |
| P2-7, composed-layer terminology | **verified closed** |
| P2-8, quarter-control inventory | **incomplete** — the prose correction is partial and the source-side contract remains stale |
| P2-9, raw-control instrumentation | **behavior verified fixed; requested regression still absent** |

## Findings

### P1-1 — the `qrule` census still self-authenticates and does not bind the claimed evidence

`qrule_labels()` at `tools/krk_validate.py:66-72` obtains its whitelist from the
same candidate executable whose census is being checked.  `rule_census()` then:

- treats `G.idx_of_fen(fen) == root` as “exact identity” at
  `tools/krk_validate.py:108-114`, although that parser normalizes noncanonical
  clock fields;
- checks an action against the independently parsed map only when the candidate
  action is not `NO MOVE` at `tools/krk_validate.py:123-132`;
- accepts every candidate-published label at `tools/krk_validate.py:99-121`,
  including the sentinel without applying the typing rule in
  `tools/krk_pgn.py:61-65`; and
- still skips a diagnostic row whose expected key is absent from the resulting
  census at `tools/krk_validate.py:450-458`.

I exercised five otherwise-genuine quarter fixtures.  Every one exited zero,
accepted 400/400 games, and retained the genuine `full`, `validate`, and action
map streams except for the stated mutation:

1. every census label became the published `(no rule)` sentinel while every
   genuine action was retained;
2. every census action became `NO MOVE` while every genuine label was retained;
3. `FAKE` was added to `qrulelabels` and every census label became `FAKE`;
4. every returned position kept the same board root but changed the canonical
   clock/fullmove suffix to `99 99`; and
5. the genuine close-in total of 3,800 became 100,000.

The first and second attacks independently defeat the claimed label/action
agreement.  The third demonstrates that candidate publication is not
authentication.  The fourth disproves the “exact FEN” comment.  The fifth is a
false but superficially plausible value below 175,168, so the new upper bound
does not authenticate that diagnostic.  The committed `FAKE` test at
`tests/evidence_harness.py:546-572` changes only `qrule`; it deliberately proxies
the genuine `qrulelabels`, so it does not test a synchronized candidate forgery.

Fix the allowed method labels independently of the candidate, compare the exact
requested canonical position text, type the sentinel consistently, require
`NO MOVE` exactly when the independent map has no action, and reject missing or
unexpected census keys.  Exact consultation diagnostics need an independently
reconstructed identity; otherwise the validator must state that it checks only
bounds rather than authenticating the reported value.

### P1-2 — two custom fixture proxies still launder a failed evidence boundary

The comment at `tests/evidence_harness.py:65-79` says `proxy_body()` is the one
proxy every fixture uses.  It is not.  The generated fabricated-census fixture
at `tests/evidence_harness.py:530-543` manually forwards stdout and status for
`qrule` and `qrulelabels` but drops stderr.  The custom census mutation at
`tests/evidence_harness.py:548-570` also drops `qrule` stderr.

At the exact boundary, a controlled successful `qrule` child produced 110
stdout bytes and the stderr diagnostic `controlled qrule diagnostic`.  The
leftover proxy returned the same 110 bytes and status zero but empty stderr;
the shared helper preserved the diagnostic.

I then routed that child through the committed 20,000-count
fabricated-census case.  The validator exited one only because the fabricated
setup and L-route counts were below their independent lower bounds.  It did not
report the failed `qrule` boundary.  Since `case(expect_reject=True)` accepts any
nonzero result, the test reports PASS while the dependency violation is
laundered—the same false-green class as Review 14 P1-2.

Use the shared proxy for every pure dependency path, forward stderr in custom
mutation paths, and make negative cases assert the intended rejection reason
rather than any nonzero status.

### P1-3 — the setup correction still tells Daniel that no ruling is needed

The response correctly repairs the numerical statement.  The quarter audit at
`docs/krk-quarter-method-audit.md:891-893,1149-1152` and the decision packet at
`docs/for-daniel-open-decisions.md:32-36` now consistently distinguish **1,760
decisions separated** from **zero baseline actions changed**.  The latter
location expressly says the authorship question remains.

But the same operative decision packet still heads the detailed section
“The setup's nearest-the-rook key — no ruling needed” at
`docs/for-daniel-open-decisions.md:95-103`.  Redundancy in the current action map
does not settle authorship, and zero action delta does not remove the provenance
decision.  `git blame` confirms that heading was not changed by the reviewed
commit.  Remove the no-ruling conclusion or supply a provenance record that
actually settles it.

### P1-4 — corrected provenance counts are followed by the old categorical claims

The repairs at `docs/krk-quarter-method-audit.md:833-847` and
`docs/for-daniel-open-decisions.md:8-14` are accurate: only two of 24 ownership
rows cite their own introducing record.  History confirms the two named cases,
and `docs/krk-quarter-method-audit.md:1009-1012` now correctly says two of six
selectors are settled against the record and four are not.

Three unchanged operative conclusions contradict that correction:

- all six selectors are said to have been checked against their introducing
  commit at `docs/krk-quarter-method-audit.md:876-880`;
- ownership is said to be answered by the table's introducing commits at
  `docs/krk-quarter-method-audit.md:920-923`; and
- every other action-producing rule is categorically attributed to Daniel at
  `docs/krk-quarter-method-audit.md:1022-1024`.

`git blame` shows all three blocks predate this response.  With 22 rows and four
of the six selectors still lacking an introducing record, those conclusions
cannot follow from the corrected evidence.  Reconcile every operative summary
with the stated “claimed, not established” boundary; do not leave the caveat
and the categorical claims in the same method contract.

### P2-6 — the Cargo mode test still accepts an unrelated populated-target artifact

The move to `tests/modes.rs` is a real improvement for a clean build.  I planted
an unrelated 32-byte executable before the first isolated-target test; Cargo
replaced it with the authentic release artifact and all three integration tests
passed.

It does not settle the stronger identity claim in the response.
`CARGO_BIN_EXE_krk_daniel` at `tests/modes.rs:7-11` supplies a path, not a digest
or provenance proof.  The test then asks that executable to define the mode set
at `tests/modes.rs:13-27` and tests only its supplied behavior at lines 30-69.

After retaining the successful build's Cargo fingerprints, I replaced the
release executable with an unrelated executable (SHA-256
`7cf56905de27fb050f7ddecd4aa5f821a610623c90d44f135452754d803a7cff`).
It printed the public 40-mode list for the enumeration request and otherwise
returned the expected rejection diagnostic.  Re-running the exact integration
test performed no compilation (`Finished` in 0.07 seconds) and all three tests
passed in 0.79 seconds.  The authentic binary itself reports 40 modes and the
real pair test checks all 780 unordered pairs, so this is an identity failure,
not a failure of the genuine implementation.

Also, `tests/modes.rs:13-14` claims a
`the_mode_list_matches_the_binary` test keeps the two lists synchronized, but no
such test exists; `tests/modes.rs:64-71` checks only duplicates in the
candidate-reported list.  Use a freshly isolated target as part of the evidence
contract and compare an independently fixed expected mode set or authenticated
artifact identity.  Do not describe a candidate-defined list at a cached path
as out-of-band authentication.

### P2-8 — the quarter-control inventory remains internally incomplete

The audit now correctly removes `QWCTRL=raw`, names `QOFFLINE` and `QFORCE`, and
warns at `docs/krk-quarter-method-audit.md:787-796` that a whole-file grep is not
a method inventory.  The source-side contract says the opposite:

- `src/bin/krk_daniel.rs:2571-2578` advertises the controls but omits eight of
  the 21 direct quarter-path reads: `QCHECKRULE`, `QCORNER`, `QFORCE`,
  `QFORCEM`, `QNEARER`, `QOFFLINE`, `QOPP`, and `QSETUP`;
- `src/bin/krk_daniel.rs:2580-2581` still calls the whole-file grep
  authoritative; and
- the actual newly acknowledged reads include `QOFFLINE` at line 2890 and
  `QFORCE` at line 3041.

The document also promises every quarter-reaching switch at
`docs/krk-quarter-method-audit.md:752-756`, then retains `QQ6GATE=0` while
explicitly saying it cannot reach quarter at lines 774-776.  `QOFFLINE` is named
at lines 778-780 but is not isolated: the only prior table measurement combines
it with `QCONFINE=0` at line 330.

An independent interaction check shows why this matters.  Under `QCONFINE=0`,
toggling `QOFFLINE` changes zero actions and both variants remain universal at
mean 21.195 and worst 32, but the confinement row changes from 176 consultations
to absent while close-in rises from 4,288 to 4,464.  Thus the switch genuinely
reaches the method even though an action-map-only audit would miss it.  Make the
source and document inventories method-specific, include interaction paths for
dormant controls, and distinguish action equality from execution reachability.

### P2-9 — the raw diagnostic is fixed, but the requested variant row-set gate is absent

The implementation at `src/bin/krk_daniel.rs:590-614` now keeps the rook-end
instrumentation live while suppressing only the raw-mode sorts.  I independently
reproduced the repaired output: baseline reports 12,712 consultations and zero
non-unique choices; `QWCTRL=raw` reports 12,712 and 12,712.  The raw graph has
175,140 valued roots and 28 failures (four direct stalemates and 24 forced
predecessors), mean 16.623, and worst 35, matching the intended control result.
**No implementation-behavior finding remains for Review 14 P2-9.**

Review 14 also required the expected diagnostic row set per variant so a
missing row could not again be read as zero.  No test under `tests/` mentions
`QWCTRL`; the generic baseline mutations at
`tests/evidence_harness.py:526-529,580-585` do not execute the raw variant.
Add a committed `QWCTRL=raw full` case that asserts the expected row is present
with the active-key count.

## Independently verified closures and regressions

### Shipped policies and build

- `cargo test --release` passed: 24 library tests passed with one ignored, plus
  1 composite test, 7 `krk_daniel` tests, 7 `krk_uci` tests, 3 Telesin tests,
  and 3 mode integration tests.  The build emitted existing compiler warnings
  in untouched code; this review does not claim a warning-free build.
- `selftest` enumerated 175,168 legal roots, reported optimal longest distance
  31 plies, found both shipped methods universal, and printed `SELFTEST PASSED`.
- The regenerated quarter action map has 175,168 records and SHA-256
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`.
- The regenerated half-board action map has 175,168 records and SHA-256
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
- Both hashes exactly match Review 14.  Therefore its deterministic map-level
  legality and covariance results remain unchanged; the current build's
  exhaustive diagnostics likewise report zero illegal shipped outputs and
  universal conversion.
- `krk_validate.py --quarter` and `--daniel` both exited zero and accepted
  400/400 generated games.  Their longest games were 32 and 33 White moves;
  worst clocks at mate were 63 and 65 of 100.
- `krk_validate.py --daniel --no-q6` failed closed: 94,448/175,168 roots valued,
  80,720 failures, exit one.
- The serial evidence harness passed all 53/53 committed cases, including all
  five genuine acceptance controls.  The adversarial findings above show why a
  green negative suite is not by itself proof of boundary integrity.

### Review 14 repairs that are closed

- **P1-5:** `src/bin/krk_daniel.rs:1661,7497-7511` publishes the no-action
  sentinel; `tools/krk_pgn.py:61-65` types it.  The genuine strict-wait record
  produced complete generated PGN and was accepted.  Removing the sentinel or
  pairing it with an action was rejected.  **No PGN-wrapper finding remains for
  P1-5 itself.**
- **P2-7:** source, half-board audit, and census now consistently name the four
  rules above `daniel2()` as the composed layer.  The exhaustive census had
  175,168 records and the tighten row decided 52,540.  **No terminology finding
  remains for P2-7.**
- **P2-8 measurement subset:** the documented `QFORCE` interaction figures
  reproduce exactly.  Against `QGATE=size`, default values all 175,168 roots;
  `QFORCE=0` changes 8 actions and values 6,756; `QFORCE=3` changes a disjoint
  8 actions and values 28,752.  All three 175,168-record maps had zero parse or
  action-legality problems and zero horizontal, vertical, or 180-degree
  covariance mismatches.

## Evidence boundary

This review changed no implementation or method document.  Temporary
executables, synchronized-label fixtures, census/action/FEN mutations, and
proxy diagnostics existed only to test the claimed evidence boundaries and
were removed after use.  The generated strict-wait output was validated as a
complete PGN; no hand-written chess line is included here.
