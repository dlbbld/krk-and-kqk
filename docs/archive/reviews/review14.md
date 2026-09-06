# Codex review 14 — independent re-review of the Review 13 response

Date: 2026-08-25

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `05f32c9e9bdf87dad0591a01cf915198bdb479ee`

Reviewed tree: `96affdaf34f2d14418b8334a9f9894c17955fa5a`

Rebuilt release executable SHA-256:
`16d5006fc27d5e7dbf4dc179e4826a0b4752055bf740eec798fc1c651a65924b`

Reported build id: `7da79df0673613f8`

## Verdict

The two shipped policies reproduce exactly.  Both action maps remain legal,
universal over all 175,168 legal White-to-move roots, symmetric in the stated
frames, and within the fifty-move budget.  I found no shipped-policy action
regression.  No further finding remains against the shipped maps after the
independent graph, legality, covariance, and budget checks.

The Review 13 response is not accepted as a complete repair.  The new raw
waiting-key control reproduces the prior review's graph exactly, but four
claimed P1 closures remain false in the validator, harness, or operative
documents.  Four additional P2 defects remain in executable identity,
terminology, switch coverage, and control instrumentation.  A fresh PGN check
also found that a genuine no-action record cannot pass the wrapper's own label
whitelist.  There are **nine actionable findings: five P1 and four P2**.

| Review 13 item | disposition |
| --- | --- |
| P1-1, genuine waiting-key deletion | **verified for actions and graph**; P2-9 below records a diagnostic regression in that control |
| P1-2, failed harness dependencies | **incomplete** — three later custom proxies still discard child status and stderr |
| P1-3, fabricated positive censuses | **incomplete** — arbitrary census labels and impossible positive totals still pass |
| P1-4, action-delta retraction | **incomplete** — two operative summaries still turn zero action delta into zero decisions |
| P1-5, introducing-commit standard | **incomplete** — the admission is followed by categorical claims that contradict it |
| P1-6, L-route attribution | **verified** |
| P2-7, current-build identity | **incomplete** — the candidate executable supplies the public token used to authenticate it |
| P2-8, composed-layer terminology | **incomplete** — source, census, and prose still disagree |
| P2-9, two quarter summaries | **verified narrowly**; the current review's P2-8 is a separate incomplete flag inventory |

## Findings

### P1-1 — arbitrary `qrule` labels bypass the claimed diagnostic binding

`rule_census()` at `tools/krk_validate.py:66-105` accepts any nonempty text as a
rule label.  It does not require a known label, one record for each requested
root, the requested FEN in the corresponding record, or an action matching the
action map.  The only global census identity is the sum at
`tools/krk_validate.py:417-418`.

That makes the new binding optional.  For each diagnostic row,
`tools/krk_validate.py:419-424` looks up the row name in the candidate-supplied
census and silently continues when the name is absent.  Even the 175,168 upper
bound at `tools/krk_validate.py:428-430` occurs after that continue.  The
remaining checks are lower bounds or local inequalities:

- quarter consultations have only the aggregate lower bound at
  `tools/krk_validate.py:431-434`;
- close-in and shrink at `tools/krk_validate.py:436-453` accept any total above
  the rule's decision count so long as each component is no larger than that
  reported total;
- only four of the six half-board choice rows are bound at
  `tools/krk_validate.py:454-484`; orientation and rook-end are not;
- entry-rook and cage-wait have only component-versus-total inequalities at
  `tools/krk_validate.py:486-496`.

I reproduced three independent acceptance failures with otherwise genuine
streams:

1. every one of the 175,168 `qrule` records kept its genuine action and FEN but
   used the label `FAKE`; all nine quarter diagnostic rows were changed to
   20,000 consultations and zero ties.  Validation still exited zero and
   accepted 400/400 games;
2. the genuine close-in row `3,800 / 2,440 / 2,768` was changed to
   `999,999 / 999,999 / 999,999`; validation again accepted 400/400;
3. the half-board orientation and rook-end consultation counts were each
   changed to 999,999; both mutations were accepted.

This directly contradicts `docs/review13-brief.md:64-73`, which says all six
positive attacks reject, no row may exceed 175,168, and the choice rows are
bound.  It also means a candidate executable is being used as the independent
counterpart to its own diagnostics without first authenticating its records.

Require the exact method label set, exact root identity and multiplicity, exact
FEN order, and action agreement with the independently parsed action map before
using the census.  Apply the population upper bound to every emitted row even
when no census key matches.  Then either enforce the exact shipped census or
reconstruct every diagnostic identity independently.  Add the fake-label,
singleton inflation, 999,999-total, and two unbound half-row cases to the
committed adversarial suite.

### P1-2 — later harness proxies still launder failed dependencies

The response repaired `capture()` and the shared `pgn_stub()` and added two
valuable direct failure cases.  Three custom fixtures later in the same suite
still reimplement the old defect:

- the no-mate proxy at `tests/evidence_harness.py:300-309` forwards only stdout
  from `allmoves` and `qrule`;
- the injected-record proxy at `tests/evidence_harness.py:313-323` does the
  same;
- the forged-negative proxy at `tests/evidence_harness.py:370-385` discards
  status and stderr from `allmoves`, `qrulelabels`, and `qrule`.

I reproduced a false-green with the suite's own failed-dependency fixture.  A
controlled `allmoves` child emitted the genuine current 2,027,343-byte action
map and exited 7.  Directly, it returned status 7, the full stdout, and empty
stderr.  Routed through an exact stdout-only copy of the forged-negative proxy,
the same bytes returned status 0.  `krk_pgn.py` then rejected the forged record
for the intended graph mismatch, so that harness case reported PASS even though
the action-map dependency had failed.

The genuine serial suite still reports 48/48 because the real dependencies
succeed.  That headline does not prove that every fixture fails closed at its
subprocess boundary.  Use one proxy helper everywhere, forward stdout, stderr,
and return status, and assert dependency success before applying a mutation.
Add a controlled failure to each custom path and require the expected boundary
failure rather than accepting any later rejection as equivalent.

### P1-3 — setup-near still alternates between redundancy and non-participation

The response says at `docs/review13-brief.md:89-91` that the zero-delta reading
was corrected everywhere.  It was not:

- `docs/krk-quarter-method-audit.md:77-85` says the key decides nothing while
  the same paragraph says it separates 1,760 choices;
- `docs/krk-quarter-method-audit.md:870-871` again says it decides nothing;
- the user-facing decision packet at
  `docs/for-daniel-open-decisions.md:24-25` says it decides zero outputs and
  needs no ruling.

The exhaustive result is unambiguous: setup decides 81,384 roots, the near-rook
key separates candidates in 1,760 of them, and `QSETUPNEAR=0` changes zero
baseline actions.  The action maps are byte-identical because other active keys
select the same actions, not because the near-rook key never participates.
Correct wording already exists at
`docs/krk-quarter-method-audit.md:892-896,1119-1122` and
`docs/for-daniel-open-decisions.md:84-92`.

Remove every zero-decision statement.  Keep the two distinct measurements:
**1,760 separations; zero baseline action delta**.  A redundant authorship
choice can still require a provenance ruling even when deleting it changes no
current action.

### P1-4 — the provenance admission is contradicted by the operative conclusions

The response says at `docs/review13-brief.md:95-100` that three quarter rows
have introducing commits and every other row is marked unestablished.  The
quarter note at `docs/krk-quarter-method-audit.md:817-826` correctly admits that
the table does not meet the standing standard, but its own count is wrong.

The 24 rows at `docs/krk-quarter-method-audit.md:830-853` contain a hash on only
three rows.  The L-route row at line 834 and waiting-tie row at line 842 cite
their own introduction.  The shrink row at line 843 cites `6538dd9b` only as a
half-board contrast, not as the quarter shrink's introduction.  Thus **2 of 24
rows have an own-row introducing record and 22 do not**.  The note omits the
valid `4e5fd0c4` waiting-tie citation while counting the irrelevant contrast.

More importantly, the global caveat does not govern the conclusions that
follow it:

- `docs/krk-quarter-method-audit.md:855-859` says each of six selectors was
  checked against an introducing commit;
- `docs/krk-quarter-method-audit.md:898-901,992-994` says ownership is answered
  by the commits in the table and resumes categorical ownership;
- `docs/for-daniel-open-decisions.md:3-6,13-25,32-45,146-154` presents the
  resulting provenance and rulings categorically, without the
  claimed-not-established caveat.

This does not satisfy the Review 11 standard quoted at
`docs/krk-quarter-method-audit.md:817-819`: cite the introducing commit for an
ownership claim or do not make the claim.  Correct the two-row count.  For each
remaining row, either cite its actual introducing record, explicitly record
that an exhaustive history search was inconclusive, or make every downstream
decision packet label the attribution provisional.  Do not say that all six
selectors were checked against records that are absent.

### P1-5 — a genuine no-action record cannot pass the PGN label whitelist

Quarter `qrule` uses the sentinel `(no rule)` when no selector returns an action
at `src/bin/krk_daniel.rs:5831-5842`.  `qrulelabels`, advertised as every label
that `qrule` can emit, prints only `QNAMES` at
`src/bin/krk_daniel.rs:7467-7475`; it omits that sentinel.  The PGN wrapper
loads that list at `tools/krk_pgn.py:23-39` and requires every probed record's
label to be present at `tools/krk_pgn.py:42-61,392-400`.

I tested one of the 12 genuine no-action roots under `QWAITSEL=strict`.
`game` emitted a negative record with `NOMOVE`.  `qrule` exited zero with empty
stderr and reported `(no rule)` plus `NO MOVE`.  `qrulelabels` exited zero with
empty stderr and 13 labels, none equal to `(no rule)`.  Consequently
`krk_pgn.py --quarter --allow-nomate --keep-env` exited 1 and said the probe did
not establish the no-action claim, even though both the action map and direct
probe agree that no action exists.

This makes the repository's own generated-PGN path unable to render an actual
negative result from the documented strict-wait control.  The harness's
positive no-mate case exercises a different variant and does not cover the
no-rule sentinel.  Publish a dedicated no-action label through `qrulelabels`
(or otherwise type it separately and only with `NO MOVE`), then add a genuine
strict-wait negative record as a positive PGN control.

### P2-6 — `buildid` is public candidate self-attestation

`binary_under_test()` at `src/bin/krk_daniel.rs:7563-7580` may select an
executable from externally supplied `CARGO_TARGET_DIR`.  `build_id()` at
`src/bin/krk_daniel.rs:7449-7465` is a deterministic public FNV hash of the
checked-in source.  `checked_binary()` at
`src/bin/krk_daniel.rs:7592-7618` asks the untrusted candidate to emit the
public quarter labels and that public hash, then treats matching text as
identity.

I put a wholly unrelated Python executable at the selected target path.  Its
SHA-256 was
`6321a52ea8bde5f38bb1d9c1b299e2c493c2b7dd94944839c19c50e7c304fe43`.
It hard-coded the 13 public labels and `7da79df0673613f8`, returned zero for
those two probes, and returned nonzero for the refusal probes.  With that file
as the binary under test, `cargo test --bin krk_daniel` passed **9/9**.

The repair rejects a stale executable that lacks `buildid`, but it still proves
interface resemblance rather than artifact identity.  This contradicts
`docs/review13-brief.md:108-115` and the identity comments at
`src/bin/krk_daniel.rs:7607-7610`.

Use a Cargo-produced executable path supplied out of band to an integration
test, or bind the executed artifact to a digest/nonce that the candidate cannot
choose.  Do not authenticate an executable with text that the same executable
is asked to report.

### P2-7 — the composed-layer rename remains internally contradictory

The response says the four rules above `daniel2()` are called composed-layer
rules throughout and that only before-cage rules retain the entry term
(`docs/review13-brief.md:117-122`).  The executable now correctly labels tighten
as `27 composed:` at `src/bin/krk_daniel.rs:509`, but adjacent and operative
text remains stale:

- `src/bin/krk_daniel.rs:506-508` still says all four share the entry prefix;
- `docs/krk-daniel-method-audit.md:88-94` says all four executable labels still
  carry that prefix;
- the census at `docs/krk-daniel-method-audit.md:163-173`, especially line 166,
  still classifies tighten as entry;
- the introduction at `docs/krk-daniel-method-audit.md:3-6` still describes
  `daniel2()` plus entry rules.

Tighten is in the composed layer but is not a before-cage entry rule.  Update
the source comment, introduction, and census label to match the executable and
the already-correct analysis at `docs/krk-daniel-method-audit.md:175-180`.

### P2-8 — the claimed complete quarter flag audit is not method-specific

`docs/krk-quarter-method-audit.md:750-780` says it lists every switch that
reaches the quarter method.  The list includes `QWCTRL=raw` at line 767 while
explicitly calling it half-board.  The quarter path returns before that
controller at `src/bin/krk_daniel.rs:3152-3156`; quarter baseline and
`QWCTRL=raw` action maps are identical.

Conversely, two switches that do reach the quarter path are absent:

- `QOFFLINE` at `src/bin/krk_daniel.rs:2870-2875` participates when confinement
  is disabled;
- `QFORCE` at `src/bin/krk_daniel.rs:3024-3031` changes the forced-gate
  threshold.

`QFORCE` is materially load-bearing in the documented `QGATE=size` variant.
The default threshold remains universal at mean 21.193, worst 32.  Against that
map, `QFORCE=0` changes only 8 root actions but leaves 6,756 valued roots and
168,412 loops (mean 7.364 among the valued roots, worst 14); `QFORCE=3` changes
a disjoint set of 8 actions and leaves 28,752 valued roots and 146,416 loops
(mean 12.062 among the valued roots, worst 20).  Small root-action deltas
therefore hide a large downstream effect.  `QOFFLINE` appears in
combined ablations at `docs/krk-quarter-method-audit.md:328,360`, but is still
missing from the promised inventory.

The whole-file grep advertised at `src/bin/krk_daniel.rs:2564-2565` cannot
establish method reachability and explains the foreign half-board entry.  Build
the inventory from path-sensitive reads or runtime switch-access tracing,
separate the two methods, and include interaction configurations for dormant
default-path controls.

### P2-9 — `QWCTRL=raw` suppresses a different choice-point diagnostic

The raw control returns from `fence_choices()` at
`src/bin/krk_daniel.rs:579-586`, before the rook-end sort and `htie(2, n)` at
`src/bin/krk_daniel.rs:588-610`.  Slot 2 is “the rook's end of the fence” at
`src/bin/krk_daniel.rs:1604-1621`.  Because `full` prints half-board rows only
when their fire count is nonzero (`src/bin/krk_daniel.rs:3563-3572`), the raw
control silently removes the entire row.

The shipped half-board run reports **12,712 consultations and zero non-unique
choices** for that site.  `QWCTRL=raw full` emits no rook-end row at all, while
the separate cage-wait counter still reports the waiting-move choices.  This
contradicts the complete-choice claims at
`docs/krk-daniel-method-audit.md:453-460,526-527` and weakens the evidence for
the very control added to repair a false zero.

Keep consultation instrumentation live in every control configuration and
measure ties against the active key, including the intentionally empty key.
Require the expected diagnostic row set per variant so a missing row cannot be
mistaken for zero.

## Independently verified shipped evidence

### Quarter method

- action-map SHA-256:
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`;
- 175,168 exact legal records, 869,344 reply edges, 175,168 valued, 0 bad;
- total 3,710,992 White turns, exact mean `21.185330654001`, worst 32;
- no malformed action, illegal action, rook capture, stalemate, loop, or
  over-budget root;
- horizontal, vertical, and 180-degree covariance mismatches `0 / 0 / 0`;
- the nine deciding labels sum exactly to 175,168:
  `1,512 / 81,384 / 72,640 / 5,964 / 8,712 / 664 / 3,744 / 76 / 472`.

### Half-board method

- action-map SHA-256:
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`;
- 175,168 exact legal records, 660,148 reply edges, 175,168 valued, 0 bad;
- total 2,868,188 White turns, exact mean `16.373926744610888`, worst 33;
- no legality or q6-premise failure;
- horizontal, vertical, and 180-degree covariance mismatches `0 / 0 / 0`;
- the rule census sums exactly to 175,168:
  `82,196 / 52,540 / 21,548 / 7,284 / 4,944 / 4,420 / 1,008 / 1,008 / 220`.

The new raw waiting-key experiment also reproduces independently.  Its action
map has SHA-256
`313de791f73ee9209e453826b10aa9aef1dceb191f14afaaf6472d5ac4cac7fd`;
336 actions change; 175,140 roots remain winning; the independent graph finds
4 direct stalemates and 24 forced-stalemate predecessors; winning roots total
2,911,304 White turns, exact mean `16.622724677400935`, worst 35; horizontal,
vertical, and 180-degree covariance mismatches are `336 / 336 / 672`.

## Other checks and accepted repairs

- `selftest` passes with 175,168 legal roots and optimal longest distance 31
  plies.
- Both genuine official validators accept 400/400 samples and bind the
  175,168-position population.  The half-board `--no-q6` negative control
  rejects with 80,720 bad roots and 53.9185% conversion.
- The genuine current executable passes all 9 Rust tests.  P2-6 limits what
  those tests prove about the external executable they invoke.
- The committed evidence harness passes **48/48** serial cases, including the
  two new nonzero-dependency controls.  P1-1 is an uncovered schema bypass;
  P1-2 limits what the aggregate result proves about the remaining custom
  proxies.
- The individual-versus-simultaneous action arithmetic reproduces: individual
  union 2,412, simultaneous configuration 2,346, with 80 suppressed roots and
  14 new roots.  The simultaneous graph has 71,042 valued roots, 104,114 loops,
  and 12 no-action roots.
- The corrected L-route attribution and measurements reproduce.  The stale
  centre-key sentence was removed, and the confinement inventory now names the
  88-action entry-predicate control as promised by Review 13 P2-9.

## Evidence boundary

This review changed no implementation or method document.  The fabricated
diagnostics and unrelated executable were temporary adversarial fixtures used
only to test the claimed evidence boundaries.  The QWCTRL and QFORCE figures
are explicitly experimental-control results.  Universal claims above apply
only to the two shipped stateless policies at the exact reviewed commit.
