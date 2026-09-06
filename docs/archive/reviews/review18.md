# Codex review 18 — independent re-review of the Review 17 response

Date: 2026-08-27

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `c9009c18a4ad950f5ef425b2ca998cccaafbdd74`

Reviewed tree: `1cc5717f508f4639a57a5a3e1025c5ba07d54536`

Freshly rebuilt release executable SHA-256:
`452eccdbf0b88b877b75359093ae8669d1f252ee232cf747513d57240ed1f814`

## Verdict

The shipped quarter and half-board action maps reproduce byte for byte.  Fresh
builds, regressions, self-test, exhaustive policy runs, graph reconstruction,
and wrapper validation found no action-map, legality, or fifty-move-budget
regression.  **No finding remains against either shipped policy map at this
commit.**

The Review 17 response is not accepted as a complete repair.  The map-digest
repair works, but the three regression cases said to protect it do not exist.
The reason oracle remains producer-controllable through multiline stderr and
still uses generic or wrong-guard matchers.  The provenance documents remain
internally contradictory and route decisions through unestablished ownership
labels.  The mixed-case cleaner works, but its new test copies rather than
calls the production predicate.  The `QESCORT` inventory still omits three
optional call paths.  A new ground-up audit also found that the two accepted
presets remain order-dependent in exhaustive rule provenance.  There are
**six actionable findings: two P1 and four P2**.

| Review 17 item | disposition |
| --- | --- |
| P1-1, shipped action-map identity | **implementation fixed, regression incomplete** — map identity now enables the exact checks for a default-equivalent flag, but none of the three claimed focused cases was committed |
| P1-2, intended rejection reasons | **incomplete** — a multiline producer diagnostic still supplies the expected reason, PGN dependency errors are not separated, and generic or wrong-guard matchers remain |
| P1-4, provenance | **incomplete** — narrow corrections landed, but citation counts, history claims, operative ownership labels, and the decision packet still disagree |
| P2-6, mixed-case environment scrub | **implementation fixed, regression incomplete** — production normalizes case; the test duplicates that logic in a separate closure |
| P2-8, `QESCORT` call paths | **incomplete** — the two shipped callers and 424/8 split are correct, but three reachable optional callers remain absent from the advertised inventory |
| new P2-9, preset order | **open** — reversing `--daniel` and `--repaired` preserves every action but changes 35,268 exhaustive rule labels |

## Findings

### P1-2 — multiline child stderr still controls the reason oracle, and generic or wrong-guard matchers remain

`wrapper_says()` at `tests/evidence_harness.py:109-123` discards only a line
whose literal beginning is `child stderr:`.  The validator embeds up to 400
characters of untrusted stderr in one formatted string at
`tools/krk_validate.py:277-291`.  An embedded newline therefore prefixes only
the first child line; every later line is retained as wrapper-owned text.

I made a producer exit seven after writing an unrelated first line and the
percentage case's exact expected phrase on the second line.  The validator
stopped at `[E:child-failed]`, before parsing a percentage, but
`wrapper_says()` still contained the expected percentage phrase.  The current
`case()` logic at lines 136-154 would report that unrelated rejection as PASS.

The PGN path is even broader.  Dependency errors interpolate raw stderr at
`tools/krk_pgn.py:23-35` and `tools/krk_pgn.py:182-187`, without the validator's
prefix.  A failing label-table producer supplied the phrase expected by the
truncated-record case; the PGN wrapper stopped at the dependency failure, but
the phrase remained visible to `pgn_case()` at
`tests/evidence_harness.py:280-300`.  This independently reproduces the same
false-green path in both wrappers.

The response's other two closure claims are also overstated:

- four fabricated-census cases still share the catch-all
  `because="reports"` at `tests/evidence_harness.py:613-646`; and
- the budget-row case at lines 188-191 deletes the combined budget/mean line
  and expects a missing-mean diagnostic, so it neither makes one mutation nor
  proves that the budget guard ran.

The raw failing-producer case now correctly requires `[E:child-failed]`, and
the strict-wait fixtures plus the no-action unpack repair are independently
verified.  Preserve those repairs, but make rejection reasons structured and
wrapper-owned.  Prefix every child line or keep child output in a separate
channel that the oracle never searches, give each guard a unique exact code,
and require each negative fixture to fail when that guard alone is removed.

### P1-4 — the provenance repair still contradicts itself and the repository history

Two narrow repairs are correct.  The waiting tie-break row now identifies
`977683cc:1851` as the physical introduction and limits `4e5fd0c4` to the
control and instrumentation at `docs/krk-quarter-method-audit.md:862-878,894`.
The new caveat at lines 849-860 also correctly separates a citation count from
a history result.

The repair immediately makes the advertised citation count false.  Lines
846-847 say only the L-route row cites an introducing record, but the repaired
waiting row at line 894 now cites a second one.  The table therefore contains
at least two such rows.  Lines 907-912 say four of six selector attributions
are unestablished and then say none of six has establishing evidence.  Lines
952-957 and 1065-1067 restore the stronger false claim that only one ownership
row has a commit record.

Ground-up history inspection found many records absent from that count.  Among
them, `977683cc` introduces the setup, L ordering, mate-first priority, and
waiting keys in a dictation-encoding commit; `77505a69` introduces and credits
the smallest-cage setup; `e52bb840` introduces and credits the centre fallback;
and `182cbd4a` introduces and credits confinement and mate-in-two waiting.  The
quarter document itself acknowledges three of those records at lines 851-856,
then repeats the one-of-24 history claim at lines 952-957.

The operative documents still use categorical ownership despite their own
disclaimer.  Examples include quarter-audit lines 895 and 900-905, the six and
seventh audit-authored selectors at lines 907-924 and 1182-1197, and the
half-board rows saying `NOT Daniel's` and `the audit's` at
`docs/krk-daniel-method-audit.md:434-436`.  The decision packet then asks for
rulings through those labels at `docs/for-daniel-open-decisions.md:97-103` and
`:132-141`.  It says ownership is answered by introducing commits at lines
53-58, says all but one attribution rests outside repository history at lines
171-178, and then says physical introduction does not answer ownership and no
ledger exists at lines 190-194.  The newer caveat does not repair those
operative claims.

Build the row-by-row ledger already identified as missing: physical
introduction, attribution text in that commit, later ratification, external
dictation note, and unresolved ownership must be separate fields.  Recompute
all counts from that ledger and use `claimed, not established` consistently in
tables, summaries, and the decision packet until each row is settled.

### P2-1 — the map-digest repair works, but the three claimed focused regressions do not exist

The implementation now authenticates shipped action-map identity.  The fixed map
digests and normalization are at `tools/krk_validate.py:109-124`; the per-root
census selects exact expectations from that identity at lines 185-263; and the
main validator uses the same identity at lines 579-625.  A default-equivalent
`--walk=post` invocation therefore reaches the exact checks, announces
`SHIPPED`, and rejects the plausible mate-row mutation that bypassed Review 17.
That closes the runtime authentication bypass.

The response also says at `docs/review17-brief.md:42-45` that three focused
regressions now exist and that each fails when its own check is removed.  An
exhaustive search of the committed tests contradicts that statement:

- `tests/evidence_harness.py:613-617` still changes **every** quarter rule row
  to 20,000.  It does not make the sole plausible mate-row mutation, and older
  census lower bounds reject it without the new exact-row tuples.
- Lines 685-691 still inflate the orientation and rook-end rows to 999,999.
  That exceeds the population bound; there is no focused 87,808 to 100,000
  orientation case.
- No test rotates or swaps genuine per-root labels while preserving the
  histogram, actions, records, and allowed label set.  There is also no
  `--walk=post` case anywhere in the harness.

The close-in 100,000 case at lines 766-769 is a different aggregate row and
does not exercise the missing orientation tuple.  Thus the reported green
harness cannot detect deletion of each new authentication check, even though
the current checks work.  Commit the three exact attacks already described in
Review 17, run the mate-row case through the default-equivalent flag as well as
canonical argv, and verify by mutation that each case fails if its intended
check is removed.

### P2-6 — the mixed-case repair works, but its test does not exercise production code

The production repair at `tests/modes.rs:37-48` is correct.  It uppercases each
environment key before matching, and all four child-command paths consume
`clean_env()` at lines 67-71, 88-92, 117-121, and 136-140.  A fresh native
Windows process probe confirmed the platform's case-insensitive lookup and the
equivalent normalized filter.  Separately, all five mode tests passed under
hostile uppercase and mixed-case controls, exercising `clean_env()` through
the executable-facing paths.

The new test at `tests/modes.rs:149-166`, however, never calls `clean_env()` or
a shared production predicate.  Lines 156-163 reproduce the same uppercase
filter in a second closure over three synthetic pairs.  Reverting the
production cleaner to the old case-sensitive implementation while leaving the
new test unchanged would keep that test green.  This does not satisfy the
Review 17 request for a regression that binds the repair.

Extract one key-retention predicate, call it from `clean_env()` and the unit
test, and retain a process-level hostile-environment check for the complete
child-command path where the platform permits it.

### P2-8 — the `QESCORT` inventory still omits three reachable optional callers

The repaired source contract at `src/bin/krk_daniel.rs:2583-2590` now names the
two shipped `guarded()` callers: confinement at lines 2860-2887 and close-in at
lines 2946-2962.  The stated measurement is exact: `QESCORT=6` changes 432
shipped actions, 424 remain with confinement disabled, and eight depend on the
shipped confinement caller.

Review 17 also required optional-control callers to be distinguished.  The
inventory still omits three: the `QCORNER=1` path at lines 2809-2831, the
`QCONFINE=0` and `QOFFLINE` path at lines 2905-2915, and the `QOPP=1` path at
lines 3086-3112.  This is observable rather than merely static.  Under
`QCORNER=1`, adding `QESCORT=6` changes 466 actions: all 432 shipped deltas plus
34 variant-only deltas exposed by the omitted caller.  The other two optional
paths overlap the shipped set in the measured configurations.

Add all three optional callers to the helper-control inventory and label each
as optional.  The existing 424/8 statement should remain as the correctly
measured split for the two shipped callers.

### P2-9 — the accepted presets remain order-dependent in exhaustive rule provenance

The source says presets are applied first regardless of command-line position
and that the first pass makes order irrelevant at
`src/bin/krk_daniel.rs:7156-7160`.  The method document repeats the broad claim
at `docs/krk-daniel-method-audit.md:536-540`.  But the first pass itself walks
argv in order at source lines 7161-7173: `--daniel` replaces the complete
configuration, whereas `--repaired` mutates five fields and enables strict
entry.  Reversing those two flags therefore changes which assignment wins.
The retained repair enables the stalemate wrapper that rewrites the recorded
rule at lines 545-559; `qrule` emits that record at lines 5875-5893.

I generated all 175,168 legal roots and compared the two exhaustive `qrule`
streams in lockstep.  `--repaired --daniel` hashed
`d7b9caa36240ed0a5f6e220e1e94f226363a45f20bd3f9cbe6cbaad850bb2962`;
the reverse order hashed
`a6ffdbc371d3992f2915af29052b98c536d800c9e6294a698e438356bb71a005`.
Exactly 35,268 records changed label across five rule categories.  The parsed
action and root record changed zero times, and the complete action maps and
`full` reports were byte-identical.  This is therefore an instrumentation and
evidence-identity defect, not a shipped policy defect.

Detect the two presets independently, apply them in one documented semantic
order, or reject their combination.  Add permutation tests that compare the
rule census as well as the action map and summary; action-only checks cannot see
this defect.

## Independently verified closures and regressions

### Shipped policies and build

- A fresh-target release build passed with eight existing warnings.  This
  review does not claim a warning-free build.
- Fresh-target `cargo test --release` passed: 24 library tests passed with one
  ignored, plus 1 composite test, 7 `krk_daniel` tests, 7 `krk_uci` tests, 3
  Telesin tests, and 5 mode integration tests.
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
- `krk_validate.py --daniel --no-q6` classified the policy as a variant with
  map digest `f0de68ff18b59e5c`, reported 80,720 non-winning roots, and exited
  one.  This negative control still fails closed.
- The official evidence harness passed all 60/60 committed cases and exited
  zero.  The P2-1 and P1-2 findings delimit what that green count proves.

### Review 17 repairs independently reproduced

- **P1-1 runtime repair:** map digests, not raw argv spelling, now decide when
  exact shipped checks apply.  Default-equivalent `--walk=post` is recognized
  as shipped and the original plausible mutation rejects.  The finding above
  concerns the absent committed regressions.
- **P1-2 partial closures:** the raw failed-producer check requires the exact
  child-failure code; strict-wait fixtures reach the named no-action guards;
  and the no-action map entry no longer crashes PGN rendering.  Multiline child
  text and non-specific matchers remain open.
- **P1-4 narrow corrections:** the stale waiting-key commit statement is fixed,
  and the new caveat correctly separates physical introduction, attribution,
  and citation coverage.  The contradictions and missing ledger remain.
- **P2-6 runtime repair:** the normalized predicate handles mixed-case Windows
  keys, and executable-facing hostile-environment tests pass.  Only the unit
  regression's connection to production remains open.
- **P2-8 shipped split:** both shipped callers are now named and the 432 total,
  424 surviving, eight confinement-only split reproduces exactly.  Only the
  optional-call inventory remains open.

## Evidence boundary

This review changed no implementation or method document.  Temporary report
mutators, producer failures, environment probes, action-map comparisons, and
rule-provenance streams existed only to test the claimed evidence boundaries
and were removed after use.  Generated game output was checked through the
repository PGN path; no hand-written chess move or illustrative line is
included here.
