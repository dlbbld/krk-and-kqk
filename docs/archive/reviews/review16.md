# Codex review 16 — independent re-review of the Review 15 response

Date: 2026-08-27

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `d00e26120ae4d166aeae3b4ca9e0b2f42e71f735`

Reviewed tree: `07518224ebf4141d98d656e8363c74b76c498059`

Rebuilt release executable SHA-256:
`3b60a33195384e6bda1dd23f5211afe27debb6a07183d6f63d434656c9d90b50`

## Verdict

The shipped quarter and half-board action maps reproduce byte for byte.  Both
still cover all 175,168 legal White-to-move roots, and the rebuilt self-test,
exhaustive diagnostics, validators, graph checks, and regression suite found no
shipped-policy action, legality, covariance, graph, or fifty-move-budget
regression.  **No finding remains against either shipped policy map at this
commit.**

The Review 15 response is not accepted as a complete repair.  The validator
now fixes the aggregate rule histogram and nine selected summary rows, but it
still accepts plausible fabricated values in fifteen other required rows and
does not bind rule identity to each root.  Intended rejection reasons remain
optional in the evidence harness.  The provenance repair relies on a commit
that did not introduce the attributed tie-break.  The mode tests acknowledge
that output is not identity while still calling output authentication, accept a
hard-coded substitute, and inherit ambient controls.  Finally, the source-side
quarter-control inventory still misses three live helper-path controls.  There
are **five actionable findings: three P1 and two P2**.

| Review 15 item | disposition |
| --- | --- |
| P1-1, census and diagnostic authentication | **incomplete** — the five named attacks reject, but a same-histogram per-root relabelling and plausible live-row fabrications still pass |
| P1-2, proxy integrity and rejection reason | **incomplete** — proxy forwarding is fixed, but the intended reason remains optional for almost every negative case |
| P1-3, setup ruling heading | **verified closed** |
| P1-4, provenance conclusions | **incomplete** — the prose was softened, but one of the two claimed introducing records did not introduce the selector |
| P2-6, mode-set and release identity | **incomplete** — the fixed 40-mode set is real; the output-only check still accepts a substitute and is environment-sensitive |
| P2-8, quarter-control inventory | **incomplete** — the eight direct reads and the two requested interactions are documented, but three helper-path controls remain absent from the source contract |
| P2-9, raw-control row-set regression | **verified closed** |

## Findings

### P1-1 — shipped diagnostic authentication remains partial and accepts plausible forgeries

`EXPECTED_ROWS` at `tools/krk_validate.py:101-129` fixes only the three special
quarter rows and six special half-board rows.  The exact schema at
`tools/krk_validate.py:466-480` also requires nine live quarter rule rows and
six half-board choice rows.  Those fifteen rows are not fixed constants despite
the claim at `tools/krk_validate.py:540-541` that every shipped diagnostic row
is known exactly.

For quarter rule rows, `tools/krk_validate.py:499-538` requires a positive
consultation total, ties no greater than consultations, a total no greater than
175,168, consultations no fewer than the aggregate rule census, and an
all-rules sum no smaller than 175,168.  None of those checks fixes a row's
actual consultation or tie count.  For the six half-board choice rows,
`tools/krk_validate.py:583-619` ties four consultation totals to other candidate
rows, bounds the remaining orientation and rook-end totals only by population,
and fixes none of the six tie counts.

I exercised two minimal, otherwise-genuine shipped fixtures:

1. changing the quarter mate-in-one consultation count from 1,512 to 20,000,
   with its tie count unchanged, exited zero; and
2. changing the half-board orientation consultation count from 87,808 to
   100,000, with its tie count unchanged, exited zero.

Both fixtures retained the genuine action map, game stream, census, all other
diagnostics, and all special rows.  The committed 60-case harness tests the
quarter rule rows at 20,000 *each*, which violates a different aggregate lower
bound, and tests the two weak half-board totals at 999,999, which violates the
population upper bound.  It does not test a plausible in-bound fabrication.

The fixed `EXPECTED_CENSUS` closes candidate-defined labels, but it is only an
aggregate histogram.  `rule_census()` validates each action and position at
`tools/krk_validate.py:166-199`, then compares only `counts` with the expected
histogram at lines 200-204.  I rotated genuine rule labels among roots while
preserving every action, exact position, allowed label, and aggregate label
count.  The mutation changed 8,926 per-root labels and the shipped validator
still exited zero.  Thus the claimed “which rule decides each root” evidence at
`tools/krk_validate.py:132-134` is not authenticated per root.

Fix every required shipped row as an exact tuple, or reconstruct each value
independently and describe the weaker rows as bounds-only.  If per-root rule
identity is evidence, freeze or independently derive the expected root-to-rule
mapping rather than only its histogram.  The statement in
`docs/review15-brief.md:48-50` that shipped diagnostic rows are fixed constants
must be narrowed until all required rows are actually bound.

### P1-2 — intended rejection reasons remain optional, so negative cases can still false-green

The two custom dependency proxies now preserve stdout, stderr, and exit status;
the specific laundering route from Review 15 is fixed.  The deeper gate is not.
`case()` at `tests/evidence_harness.py:109-126` checks the intended rejection
substring only when the caller supplies `because`.  Across the negative
validator cases, only the calls at lines 581-582, 592-596, and 670-673 supply
one.  Nearly every `expect_reject=True` call still accepts any nonzero exit.

I changed the producer behind the committed `percentage mutated` case at
`tests/evidence_harness.py:136-137` to emit that mutation and then exit 7.  The
wrapper rejected the failed producer before applying the percentage guard, yet
the evidence harness recorded the case as PASS.  This is the same false-green
class the response says `because=` removed.

Require an explicit reason matcher or structured rejection predicate whenever
`expect_reject=True`; do not make it optional.  Match the relevant combined
diagnostic stream where a wrapper can report the reason on stderr.  A negative
test is evidence for a particular guard only when it proves that guard fired.

### P1-4 — the claimed second introducing record did not introduce the waiting tie-break

The response usefully removes three categorical summaries, but its repaired
count is historically wrong.  The declared standard at
`docs/krk-quarter-method-audit.md:841-855` is to name the introducing commit for
each ownership claim.  Lines 846-851 count two of 24 rows: the L-route record
and the waiting-move smaller-box tie-break, attributed to `4e5fd0c4`.

History does not support the second count.  The parent of `4e5fd0c4` already
contains the waiting candidate key with box/cage area in
`src/bin/krk_daniel.rs`; that commit adds the `QWTIE` control,
instrumentation, and retrospective attribution.  A pickaxe history search
locates the physical introduction in `977683cc`, whose commit message broadly
credits the quarter implementation to Daniel's dictation and whose comments
connect the waiting key to Daniel's examples.  It does not establish that the
audit supplied this tie-break.

Under the document's own standard, only the L-route row has a cited own
introducing record: **one of 24, not two of 24**.  Among the six live selectors
claimed for the audit at `docs/krk-quarter-method-audit.md:884-899`, neither the
L-route side-to-side ordering nor the waiting tie-break has an introducing
record establishing audit ownership, so the record settles **zero of six, not
two of six**.  The side-to-side ordering is a separate row from the L-route
target and vertical-leg ordering established by `977683cc`; a history search
finding no preference is not an introducing record for audit ownership.

The incorrect counts remain operative at
`docs/krk-quarter-method-audit.md:1021-1024` and are repeated in
`docs/for-daniel-open-decisions.md:8-14,163-168`.  The same logical conflict is
visible in the half-board contract: `docs/krk-daniel-method-audit.md:405-410`
says every row except tighten lacks an introducing record, while lines 434-452
categorically assign three entries away from Daniel.  Correct the counts,
distinguish physical introduction from ownership evidence, and make every
operative provenance conclusion obey the stated standard.  Measurements and
ownership claims must remain separate.

### P2-6 — the mode suite still authenticates output with output and inherits ambient controls

The fixed 40-entry `EXPECTED_MODES` at `tests/modes.rs:31-39` is a genuine
repair, and the real binary rejected all 780 unordered mode pairs.  The fresh
`CARGO_TARGET_DIR` instruction at lines 15-22 is also the right evidence
boundary.  But the executable tests do not authenticate that boundary.

`authenticate()` at `tests/modes.rs:48-63` accepts three public summary strings.
I retained a populated target's Cargo fingerprints and replaced the executable
with an unrelated 1.1 KiB shell program, SHA-256
`3b337c5eb271c71a70f61c83f8a55a9c0fafa9128b3483e5a8c00273ed276834`.
It hard-coded the 40 modes, the three summaries, and the expected mode-pair and
method-conflict diagnostics.  Cargo performed no compilation (`Finished` in
0.08 seconds), and all four mode tests passed in 1.24 seconds.  Lines 15-17
correctly admit this limit, but lines 10-13 and 41-47 still call the same
output-only check authentication and claim a substitute would have to solve
KRK.  It does not.

The test is also not hermetic.  Every `Command` inherits the parent environment.
With the genuine freshly built executable,
`QGATE=size cargo test --release --test modes
the_mode_list_matches_the_expected_set -- --exact --nocapture` failed because
the real control result has mean 21.193 rather than the shipped 21.185 asserted
at `tests/modes.rs:55-58`.

Scrub all `Q*` controls from every child process, as the validators do.  Treat a
fresh Cargo target as the artifact-identity control and the mode/output checks
as behavior checks; enforce the fresh-target invocation in the evidence job or
use an identity supplied outside the candidate.  Remove the contradictory
claim that public output authenticates a cached executable.

### P2-8 — the source-side quarter-control contract still omits three live helper-path controls

The updated source comment at `src/bin/krk_daniel.rs:2571-2586` now includes all
eight direct reads named by Review 15 and correctly says a grep cannot establish
reachability.  It still omits three controls reached through helpers:

- `QBOX`, read by `box_area_k()` at `src/bin/krk_daniel.rs:2198-2210` and
  reached from quarter candidate ordering at lines 2713-2717 and elsewhere;
- `QESCORT`, read by `guarded()` at `src/bin/krk_daniel.rs:2396-2423` and
  reached by the quarter close-in path at line 2951; and
- `QADVANCE`, read by `advance_ok()` at `src/bin/krk_daniel.rs:2426-2437` and
  reached by quarter cage creation and shrink at lines 2685-2689 and 2720-2722.

All three are already named as live in the document's exhaustive inventory at
`docs/krk-quarter-method-audit.md:763-772`.  I independently regenerated their
full 175,168-record maps.  Relative to shipped quarter, `QBOX=1` changed 720
actions and remained universal at mean 21.245, worst 32; `QESCORT=6` changed
432 and remained universal at mean 21.196, worst 32; `QADVANCE=6` changed 1,720
but left only 116,936 valued roots and 58,232 loops, with mean 18.243 and worst
28 among the wins.  Each map had zero parse, action-legality, or D4 covariance
problems.  These are live method controls, not incidental dead reads.

Make the source contract call-path complete, including controls consumed by
helpers.  A list advertised for reproducible ablations cannot stop at direct
environment reads in the controller body.

## Independently verified closures and regressions

### Shipped policies and build

- `cargo build --release --bin krk_daniel` passed.  The build emitted eight
  existing warnings; this review does not claim a warning-free build.
- `cargo test --release` passed: 24 library tests passed with one ignored, plus
  1 composite test, 7 `krk_daniel` tests, 7 `krk_uci` tests, 3 Telesin tests,
  and 4 mode integration tests.
- `selftest` enumerated 175,168 legal roots, found both shipped methods
  universal, and printed `SELFTEST PASSED`.
- The regenerated quarter action map has 175,168 records and SHA-256
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`.
- The regenerated half-board action map has 175,168 records and SHA-256
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
- Both hashes exactly match Review 15.  Independent graph evaluation reproduced
  quarter mean 21.185, worst 32 and half-board mean 16.374, worst 33, with zero
  parse, action-legality, or D4 covariance problems.
- `krk_validate.py --quarter` and `--daniel` both exited zero and accepted
  400/400 generated games.  Their longest games were 32 and 33 White moves;
  worst clocks at mate were 63 and 65 of 100.
- `krk_validate.py --daniel --no-q6` failed closed: 94,448/175,168 roots valued,
  80,720 failures, exit one.
- The serial evidence harness passed all 60/60 committed cases, including all
  genuine acceptance controls.  The adversarial findings above delimit what
  that green suite proves.

### Review 15 repairs that are closed or independently reproduced

- **P1-1 named attacks:** the sentinel-label, all-`NO MOVE`, candidate-published
  `FAKE`, rewritten-clock, and plausible 100,000 close-in mutations all reject.
  The broader diagnostic and per-root findings above remain.
- **P1-2 proxy repair:** both custom census paths now use the shared proxy and
  preserve child diagnostics and status.  The optional-reason finding above
  remains.
- **P1-3:** `docs/for-daniel-open-decisions.md:95-107` now says the setup key is
  still for Daniel to rule on and correctly separates present action redundancy
  from authorship.  **No setup-heading finding remains.**
- **P2-8 requested subset:** the isolated `QOFFLINE` result reproduces exactly:
  under `QCONFINE=0`, both action maps are identical and universal at mean
  21.195, worst 32, while the confinement row changes from 176 consultations to
  absent and close-in changes from 4,288 to 4,464.  Against `QGATE=size`,
  `QFORCE=0` and `QFORCE=3` each change a disjoint eight actions but leave only
  6,756 and 28,752 valued roots.  The documentation now distinguishes action
  equality from execution reachability.
- **P2-9:** baseline reports the rook-end row as 12,712 consultations and zero
  non-unique choices; `QWCTRL=raw` reports 12,712 and 12,712.  The committed
  row-set regression executes both variants and passed.  The raw half-board map
  has 175,140 valued roots and 28 failures; quarter baseline and raw-control
  maps are identical.  **No row-set or raw-instrumentation finding remains.**

## Evidence boundary

This review changed no implementation or method document.  Temporary output
mutators, label rotations, producer failures, substitute executables, and
control maps existed only to test the claimed evidence boundaries and were
removed after use.  Generated game output was checked through the repository's
PGN path; no hand-written chess move or illustrative line is included here.
