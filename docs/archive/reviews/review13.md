# Codex review 13 — independent re-review of the Review 12 response

Date: 2026-08-24

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `d1213f1ea2548e10a46426dbc79fd8dd43730c0f`

Reviewed tree: `a681146597baec619f6e7613f6053b9094f95bb7`

Rebuilt release executable SHA-256:
`d4e33681a85953ff9810df0fa18a91f069acf95d983c9a790b2838dcbde1ae2e`

## Verdict

The two shipped policies are still legal, symmetric in their stated frames,
within budget, and universal on all 175,168 legal White-to-move roots.  This
review found no shipped-policy action regression.

The Review 12 response is not accepted as a complete repair.  It says all
eleven findings are fixed, but six of those repairs are incomplete.  A fresh
audit also found a more fundamental false deletion experiment and a
false-green dependency boundary in the evidence harness.  There are **nine
actionable findings: six P1 and three P2**.

| Review 12 item | disposition |
| --- | --- |
| P1-1, action delta versus provenance | **incomplete** — operative and historical text still turns the delta union into dependence, share, or non-participation |
| P1-2, three promised edits | **incomplete** — the confinement and tighten edits hold, but the L-route passage still attributes Daniel's orderings to the audit |
| P1-3, introducing-commit standard | **not implemented across either provenance table** |
| P1-4, entry selector control | **verified** |
| P1-5, exact validator schema | **incomplete** — positive but impossible censuses remain accepted |
| P1-6, failed label child | **verified functionally**; the response's parser-path description is not the path the case exercises |
| P1-7, binding sweep | **verified** |
| P2-8, switch inventories | **verified for `QLSIDE` and `QSTALE`** |
| P2-9, executable identity in tests | **incomplete** — a stale prior-build executable passes all nine tests |
| P2-10, active QWCTRL counter | **verified narrowly** — the counter now follows the later comparator, but P1-1 below shows that the advertised deletion still retains the same key upstream |
| P2-11, half-board summaries | **incomplete** — the three-clause count is fixed, but the entry classification still contradicts itself |

## Findings

### P1-1 — `QWCTRL=1` does not delete the waiting-move preference

`fence_choices` already sorts candidates by distance from the black king and
then by centre distance at `src/bin/krk_daniel.rs:560-585`.
`waiting_move` copies that already ordered vector at
`src/bin/krk_daniel.rs:4543-4545`.  `QWCTRL=1` merely replaces the later
`second()` comparator with zero at `src/bin/krk_daniel.rs:4567-4578`; the stable
sorts at `src/bin/krk_daniel.rs:4585-4598` therefore inherit the same preference
from the input order.

The claims that this falls back to raw generation order are false in:

- `src/bin/krk_daniel.rs:4572-4574,4597-4598`;
- `docs/krk-daniel-method-audit.md:217-224,461-471`, including the method-wide
  claim that only three of eight keys cost anything;
- `docs/for-daniel-open-decisions.md:114-125`;
- `docs/review12-brief.md:140-146`, which says the control's published figures
  remain right.

I tested the actual raw-order deletion with an assertion-checked, temporary
source-stream transform that removed only the two upstream sorts.  No tracked
file was changed.  The temporary executable SHA-256 was
`1d4e85cb5091c66349769ee935858e7f0b92a1ecbf277ba11fa167318591a918`.
The transform changes zero actions in the shipped configuration, 336 only with
`QWCTRL=1`, and zero with `QWCTRL=inv`, isolating the effect from the other
callers of `fence_choices`.

With that true deletion and `QWCTRL=1`:

- 336 actions change;
- 175,140 of 175,168 roots remain winning, so **28 fail**;
- the independent graph finds 4 direct stalemates and 24 forced-stalemate
  predecessors;
- the winning roots total 2,911,304 White turns, mean
  `16.622724677400935`, worst 35;
- horizontal, vertical, and 180-degree covariance mismatches are
  `336 / 336 / 672`;
- the raw action-map SHA-256 is
  `313de791f73ee9209e453826b10aa9aef1dceb191f14afaaf6472d5ac4cac7fd`.

The 1,008 Pass roots split into 864 stay-side and 144 cross-side roots.  All 672
reported deletion ties are in the stay-side path, and raw order changes 336 of
them.  The cross-side path is resolved by the remaining attack-safety and rook-
distance keys.  This also explains why inversion changes 816 actions while the
purported deletion changes none.

This is an evidence/control defect, not a shipped-policy regression.  The
deletion must begin from an unsorted candidate set, and its full graph,
stalemate, budget, and covariance results must replace the current no-op claim.

### P1-2 — the evidence harness converts failed dependencies into successful stubs

`tests/evidence_harness.py:44-49` captures only stdout/stderr text and never
checks a producer's return code.  `stub()` at `tests/evidence_harness.py:52-60`
then replays that text and exits zero.  The PGN dependency path repeats the
problem: `pgn_stub()` at `tests/evidence_harness.py:171-183` proxies stdout from
`allmoves`, `qrulelabels`, and `qrule` while discarding both return status and
stderr, and the positive game capture at `tests/evidence_harness.py:199-202`
also discards status and stderr.

A controlled producer returned the genuine current streams but exited 7 for
`full`, `validate`, and `allmoves`.  Direct validation rejected it.  Capture and
replay changed the effective status to zero, after which the generated validator
wrapper accepted it.  The captured stream sizes were 1,754 bytes for `full`,
163,621 bytes for validation stdout, 127 bytes for validation stderr, and
2,027,343 bytes for `allmoves`.  The same experiment on the game dependency
turned a genuine-looking game stream with status 7 into a 547-byte accepted PGN.

Thus the normal 42/42 result does not prove that the harness fails closed when
its real dependencies fail.  Every positive capture must assert its expected
return code and stderr contract before generating fixtures, and every proxy
must preserve the dependency's return status and stderr.  Add positive-control
cases in which genuine-looking output accompanies a nonzero status.

### P1-3 — the validator still accepts fabricated positive and impossible censuses

Review 12 P1-5 added useful local inequalities, but it did not implement the
claimed exact schema.  The diagnostic patterns at `tools/krk_validate.py:205-231`
accept arbitrary nonnegative integers.  The checks at
`tools/krk_validate.py:255-284,355-371` cover only a few local inequalities,
nonzero consultation counts, and a generic aggregate lower bound.

Controlled mutations of otherwise genuine streams all exited zero:

- all nine live quarter rows set to 20,000 consultations and zero ties
  (aggregate 180,000);
- all six half-board rows set to 30,000 consultations and zero ties
  (aggregate 180,000);
- close-in set to 1 consultation, 999,999 Manhattan separations, and 999,999
  roots without an opposition candidate;
- entry-rook set to 1 choice and 999,999 non-unique choices;
- cage-wait set to 1 choice and 999,999 undetermined choices;
- shrink set to `1 / 1 / 1` while the live shrink rule still reports 8,712
  decisions elsewhere.

The real streams pass, and the malformed rows named in Review 12 now reject;
the remaining defect is that plausible-looking positive fabrications are not
bound to population, rule census, or related diagnostics.  For shipped-policy
validation, enforce the exact expected census or complete method-specific
arithmetic and cross-row identities.  Add the six positive-value attacks above
to the adversarial suite.

### P1-4 — the action-delta retraction did not reach every affected claim

The union arithmetic itself reproduces: the six individual baseline-versus-
control delta sets contain `980 + 1,000 + 88 + 324 + 12 + 20 = 2,424` roots,
with one 12-root overlap, hence a union of **2,412**.  That number is only an
action-delta union.

Contrary text remains:

- `docs/review11-brief.md:6-10,53-63` still calls 1.38% an audit-authored
  “share” or “bound”;
- `docs/krk-quarter-method-audit.md:1083-1092` says 2,412 outputs “depend on”
  the six selectors and says the setup-near key decides zero;
- `docs/krk-quarter-method-audit.md:853-854` and
  `docs/for-daniel-open-decisions.md:24-25` likewise turn zero action delta into
  zero decisions, although the same audit measures 1,760 separations;
- `docs/for-daniel-open-decisions.md:27` says throwing all six controls changes
  2,412 actions.  The simultaneous six-control configuration changes **2,346**:
  80 roots from the individual union are suppressed and 14 new roots appear.
  Its graph has 71,042 valued and 104,126 bad roots, or 40.5565% conversion.

The participation/dependence interpretation is quantitatively impossible even
before considering every selector: shrink narrowing accounts for 2,512 actual
shrink outputs and Manhattan separation for 2,400 actual close outputs.  Those
disjoint rule outputs already total **4,912**, greater than 2,412.

Keep 2,412 only as “the union of the six individual baseline-versus-control
action-delta sets.”  Use 2,346 for the simultaneous configuration.  Describe
the setup-near result as “separates 1,760 decisions and changes zero baseline
actions.”  Do not attach a provenance share to either measurement.

### P1-5 — the introducing-commit standard remains absent from both provenance tables

`docs/review11-brief.md:37-43` states the standing rule: name the introducing
commit for every ownership claim or do not make the claim.
`docs/review12-brief.md:72-77` says every applicable row now names that record or
explicitly says no record was found.  The repository does neither:

- the 24 ownership rows at `docs/krk-quarter-method-audit.md:813-836` contain
  three commit hashes, but only two are introducing commits for their own row
  (`:817` and `:825`).  The hash at `:826` is a half-board contrast.  Twenty-one
  rows have no hash, and no row says that no introducing record was found;
- of the 18 provenance/ownership rows at
  `docs/krk-daniel-method-audit.md:403-420`, only the tighten-detail row at
  `:417` names an introducing commit.  The Daniel, audit-extension,
  corner-transfer, implied, and dropped-rule claims elsewhere in that table do
  not satisfy the announced standard.

This matters because the same documents claim at
`docs/krk-quarter-method-audit.md:838-842,881-884` that introducing commits were
used to answer ownership.  Either add the actual introducing record to each
claim, explicitly mark an exhaustive history search as inconclusive, or stop
making the ownership claim.  Dates and current prose are not substitutes for
the stated commit-level check.

### P1-6 — one operative L-route passage still reverses the corrected attribution

`docs/krk-quarter-method-audit.md:680-684` still calls the target ordering and
vertical-first ordering “both audit orderings” and “the two audit keys.”  That
contradicts the corrected provenance at
`docs/krk-quarter-method-audit.md:817,832` and the introducing history:
`977683cc` records the centre target, side fallback, and vertical-first order;
`9b6b2734` calls that positional order Daniel's.  Only the ordering between the
two side targets lacks a textual record and belongs to the audit.

The stale paragraph's measurements are numerically correct.  Under
`QLROUTE=via`, reversing the target order changes 2,212 actions, changing the
leg order changes 1,128, their overlap is 520, and their union is 2,820.
`QLSIDE=rev` isolates the unrecorded side-to-side choice and changes 980 actions.
Repair the attribution without changing those measurements.

### P2-7 — the Rust tests still do not establish current-build executable identity

`checked_binary()` at `src/bin/krk_daniel.rs:7549-7567` accepts any executable
that exits zero and emits 13 nonempty `qrulelabels` lines.  It does not compare
the labels, a build identity, or an artifact digest.  It also ignores
`qrulelabels` stderr.

The `/bin/false` case is now caught, but the prior-commit executable from
`d675fb5a` has SHA-256
`00f808cd8d258cc78d27fbf03baa1d3ca644a29e243c6c6e686cc51dc46381c7`,
emits the same count of 13 labels, and makes the current-source
`cargo test --bin krk_daniel` pass **9/9**.  The current executable has SHA-256
`d4e33681a85953ff9810df0fa18a91f069acf95d983c9a790b2838dcbde1ae2e`.
The helper therefore proves interface resemblance, not “this build.”  Bind the
tests to Cargo's current binary artifact or to a current-build nonce/digest;
label count alone is not identity.

### P2-8 — the half-board entry classification still contradicts itself

The corrected three-clause count at `docs/krk-daniel-method-audit.md:227,235`
holds.  The replacement classification does not:

- `docs/krk-daniel-method-audit.md:88-91` calls all four rules part of the entry
  phase;
- the census at `docs/krk-daniel-method-audit.md:163` calls tighten “entry”;
- `docs/krk-daniel-method-audit.md:172-176` says tighten's 52,540 decisions are
  “not entry at all”;
- the executable label at `src/bin/krk_daniel.rs:506` also calls tighten entry.

Use one term consistently.  “Four composed-layer rules above `daniel2()`” fits
the implementation while leaving the before-cage subset distinct.

### P2-9 — two quarter-method completeness summaries still contradict their details

First, `docs/krk-quarter-method-audit.md:86` says `QCENTRE=0` makes near-rook
“the only key,” immediately before `docs/krk-quarter-method-audit.md:89-93`
retracts that exact statement because the global tie-break remains live.  The
independent matrix reproduces the later text:

| configuration | actions changed |
| --- | ---: |
| `QSETUPNEAR=0` | 0 |
| `QCENTRE=0` | 1,056 |
| `QCENTRE=0 QSETUPNEAR=0` | 0 |
| `QCENTRE=0 QCENTRETB=0` | 1,124 |
| `QCENTRE=0 QCENTRETB=0 QSETUPNEAR=0` | 1,124 |

Remove the stale clause at line 86.

Second, the table introduced as “every live key now has a control” at
`docs/krk-quarter-method-audit.md:918-940` lists confinement only as Manhattan
to the goal under `QCONFINE` at line 933.  It omits the audit-authored entry
predicate and never identifies the `QCONFINE=cageonly` setting that isolates
that predicate, even though
`docs/krk-quarter-method-audit.md:833,848-851` counts that predicate among the
six audit selectors.  Add the predicate and isolating control to the claimed
complete inventory.

## Independently verified shipped evidence

### Quarter method

- action-map SHA-256:
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`;
- 175,168 exact legal records, 869,344 reply edges, 175,168 valued, 0 bad;
- total 3,710,992 White turns, exact mean `21.185330654001`, worst 32;
- no malformed action, illegal action, rook capture, stalemate, loop, or
  over-budget root;
- horizontal, vertical, and 180-degree covariance mismatches `0 / 0 / 0`;
- the nine deciding qrule-label counts sum exactly to 175,168:
  `1,512 / 81,384 / 72,640 / 5,964 / 8,712 / 664 / 3,744 / 76 / 472`;
- the new diagnostics independently reconstruct as shrink
  `8,712 / 2,512 / 504`, setup `81,384 / 1,760`, and close-in
  consultations `3,800 / 2,440 / 2,768`.  The 3,800 consultation count includes
  56 roots eventually decided by Wait, so the nine consultation rows total
  175,224 rather than the decision-label total above.

The six individual control proofs also reproduce: `QLSIDE=rev` changes 980 and
remains universal; `QSHRINKTIE=0` changes 1,000 and remains universal;
`QCONFINE=cageonly` changes 88 and remains universal; `QWTIE=box` changes 20 and
remains universal; `QWAITSEL=strict` leaves 12 no-action roots; and
`QORD=danielonly` leaves 71,590 valued and 103,578 bad roots.

### Half-board method

- action-map SHA-256:
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`;
- 175,168 exact legal records, 660,148 reply edges, 175,168 valued, 0 bad;
- total 2,868,188 White turns, exact mean `16.373926744610888`, worst 33;
- no legality or q6-premise failure;
- horizontal, vertical, and 180-degree covariance mismatches `0 / 0 / 0`;
- the rule census sums exactly to 175,168:
  `82,196 / 52,540 / 21,548 / 7,284 / 4,944 / 4,420 / 1,008 / 1,008 / 220`.

Review 12 P1-4 reproduces exactly: `QPASSTB=0` changes zero actions;
`QPICK=norank` changes zero and reports 152 entry ties; `QPICK=wk` changes 928,
reports 280 ties, and remains universal at mean `16.374680306905372`, worst 33;
`QTIE=sq` changes 152, bypasses that diagnostic, and remains universal at mean
`16.373869656558277`, worst 33.

## Other checks and accepted repairs

- `selftest` passes with 175,168 legal roots and an optimal longest distance of
  31 plies.
- Both official validators pass 400/400 samples and bind the 175,168-position
  population; reported longest policy lengths are 32 and 33, with worst clocks
  63 and 65.  The half-board `--no-q6` negative control correctly fails with
  80,720 bad roots and 53.9185% conversion.
- The production wrappers directly reject the malformed diagnostic, label,
  summary, header, stderr, no-action, and graph streams exercised by the current
  suite.  The normal evidence harness reports 42/42; P1-2 limits what that
  headline proves about failed dependencies.
- Review 12 P1-6's functional repair holds: `krk_pgn.py` rejects a nonzero
  `qrulelabels` child, any non-whitespace label stderr, and an empty label list.  The canned
  nonzero-label case exits during label acquisition, not in the later qrule
  record parser as the response says.
- The authored-file binding sweep is fail-closed, includes untracked matches,
  and finds zero prohibited ambiguous forms over 20 current files.  The
  response's count of 19 is stale.
- The `QLSIDE` and `QSTALE` switch inventories are present.  The corrected
  88-action confinement extension and the tighten-source attribution both
  reproduce.
- The Review 12 P2-10 closure repair does use the active `second()` comparator
  and `QPASSTB` state.  Its shipped counters reproduce; P1-1 is the separate
  upstream-order defect that makes deletion semantics false.
- `cargo test --bin krk_daniel` passes 9/9 with the genuine current executable;
  P2-7 explains why that result alone is not an identity check.

## Evidence boundary

This review changed no implementation or method document.  The raw-order
experiment was a temporary source-stream transform used only to test the stated
deletion semantics; its isolation, executable digest, action digest, graph, and
covariance measurements are reported above.  The universal claims in this
review apply only to the two shipped stateless policies at the reviewed commit.
