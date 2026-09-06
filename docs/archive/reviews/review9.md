# Independent Review 9 — response to Review 8

Date: 2026-08-24

Branch: `the-hard-work-claude-krvk`

Reviewed commit: `e27da4af0d3f837650f4b04ffdb54364b5e2ce89`

Response reviewed: `docs/review8-brief.md`

I reviewed the exact remote commit in a clean detached worktree.  I read
`AGENTS.md`, `CLAUDE.md`, Reviews 7 and 8 and their response briefs, both method
contracts, the complete Rust implementation, and all three KRK front-end tools.
I rebuilt under WSL, reran the native and independent exhaustive checks,
regenerated both complete action maps and rule censuses, checked invariants and
symmetries, reran the official wrappers, and attacked every claimed checker
repair with controlled child streams.  I also re-audited the implementation,
documents, provenance, raw input boundary and artifact boundary from scratch.

## Verdict

The two executable policies did not regress.  Independent all-defence graphs
still prove universal conversion from all 175,168 in-scope roots: quarter-board
mean 21.185 / worst 32, and half-board mean 16.374 / worst 33, with zero illegal
controller outputs, rook captures, stalemates, cycles, unresolved roots or
over-budget roots.  Both action streams are byte-for-byte unchanged from the
ones reviewed previously.

The response is nevertheless not closed.  Six proof-facing repairs remain
acceptance-open, the quarter-board apply-first method still omits behavior used
by the proved controller, provenance remains contradictory, and the control
tables still draw conclusions their controls do not establish.  Review 8's
binding-writing finding was silently omitted rather than fixed or carried.

The findings below are ranked by severity.  A controlled mutation result says
only that a checker accepted the stated false artifact; it is not evidence that
the shipped controller has that defect.  The shipped-controller result is
reported separately under independently verified successes.

## P1 findings

### P1-1 — The new “independent” all-root graph can certify stalemate as mate

`tools/krk_validate.py:86-100` accepts an action-map record without checking its
root domain or controller-output legality.  More decisively,
`tools/krk_validate.py:171-178` assigns value 1 whenever the resulting position
has no legal Black reply; it does not require the black king to be in check.
Thus checkmate and stalemate are identical to the reconstructed graph.

There are **381 unsampled quarter-board mate-in-one roots** with a different
legal White output that immediately stalemates.  I replaced one unsampled
`allmoves` record with such an output while leaving the genuine `full` and
`validate` streams untouched.  The graph called the mutated root value 1, and
the official validator exited 0 with 400/400 verified, longest 32 and final
clock 63.  A policy containing a real stalemate therefore passes the claimed
independent proof of all 175,168 controller outputs.

Validate every map key and White output independently, distinguish checkmate
from stalemate at terminal nodes, and require the complete map domain to equal
the independently enumerated legal-root set.

### P1-2 — The replay still does not prove longest defence or audited lengths

The new graph at `tools/krk_validate.py:455-484` computes a value for every
root, but the game replay at lines 486-525 never compares a Black response with
the maximum-valued legal response and never requires `GAME n` to equal the
reconstructed value of the start.  It checks the named White output, legality,
terminal mate, the child-selected label and clock only.

A controlled quarter-board stream retained the genuine `full` report, header,
400 starts and complete action map, but selected a minimum-value legal Black
response at every turn and relabelled each record with its resulting length.
**387 of 400** records became shorter, 13 stayed equal, sample mean fell from
**26.6525 to 13.665**, and sample maximum fell from **32 to 21**.  The validator
still exited 0, printed 400/400 verified and advertised longest 21.

At each Black turn the checker must require the response to attain the maximum
successor value, and each start label must equal the independently reconstructed
root value.

### P1-3 — The ranked half can omit every true worst root

`tools/krk_validate.py:473-484` checks only that a non-uniform root is no shorter
than the cutoff floor.  It does not reproduce the Rust sampler's exact ranked
membership and does not even require all roots strictly above the cutoff.

The half-board graph has **28 roots of value 33**, followed by enough value-32
roots to fill the ranked half.  I retained the exact 200 uniform roots and
supplied 200 non-uniform value-32 roots, with genuine named-policy,
longest-defence records for all 400 starts.  The stream contained **zero of the
28 value-33 roots** and had sample maximum 32 although the reconstructed worst
is 33.  The validator exited 0 and verified 400/400.

Reproduce the sampler's complete ordering and compare the exact set.  At a
minimum, require every root strictly above the boundary plus the declared
deterministic selection among boundary ties.

### P1-4 — Positive PGNs are not bound to either method header

`tools/krk_pgn.py:78-83,140-176,248-259` trusts the child's ordinary `game`
stream.  It checks process hygiene, requested start, legality, mate, the child's
length label and clock, but it never queries the named controller and never
checks that Black holds out longest.

For a genuine quarter-board root whose official record lasts 13 White turns, a
controlled child supplied a legal mate lasting two White turns; its first White
output differs from the named controller.  The wrapper exited 0, rendered the
record and still labelled White as the method and Black as the defence that
holds out longest.  This is an **11-White-turn false attribution**, not merely
an artifact-identity nicety.

Bind every White output to the named action map and every Black response and
length to an independently reconstructed value graph before emitting those
headers.

### P1-5 — The no-action probe remains token-injection-open

`tools/krk_pgn.py:205-208` now checks return status, stderr, line count and the
FEN suffix, which is a real improvement.  The claimed exact action-field repair
is not present: the implementation performs an unanchored regex search for the
no-action token anywhere in the line.

A one-line ordinary-action response with that token injected before the exact
queried FEN passes the probe; the wrapper exits 0 and renders the negative
record.  The repaired cases do reject: a wrong FEN suffix, two lines, nonzero
child exit, fatal stderr, and a longer word sharing the token's prefix all fail.

Parse or full-match the complete `qrule` record and require the action field,
not arbitrary line text, to equal the no-action marker.

### P1-6 — The exact Review 8 histogram attack still passes

`tools/krk_validate.py:244-277,466-472` checks the fixed bucket labels and
forbids a nonzero bucket whose lower bound is above the reported worst.  It does
not reconstruct the histogram from `values`, require the worst bucket to be
occupied, validate the over-fifty percentage, or bind the reported worst FEN to
a root having the reported value.

I replayed the exact prior controlled report: all **175,168** roots in bucket
0-9, zero in every other bucket, reported worst still 32, with all subordinate
streams genuine.  The current validator exits 0 and verifies 400/400, directly
contradicting `docs/review8-brief.md:14-24`.  A value-13 root can also be named as
the worst FEN, and zero over-fifty can be paired with **99.9999%**; both fields
are parsed or matched but never checked.  Deleting the budget row now fails
closed, but crashes later while extracting the absent mean instead of producing
the promised diagnostic.

Construct the exact histogram, mean, over-fifty count and percentage, worst
value, and set of eligible worst roots from the independent graph, then compare
every report field before replaying the sample.

### P1-7 — The published quarter-board rule list still does not produce the proved controller

`docs/krk-quarter-method-audit.md:90-94` tells a reader to apply Rule 6 when the
black king is actually confined to one rank or file.  Source instead derives a
blind rectangle at `src/bin/krk_daniel.rs:2380-2388` and dispatches the branch at
lines 2561-2595 when one rectangle dimension is one, even if there is no
effective rook wall or real cage.

The fresh complete census remains:

- 664 Rule-6 attributions;
- 536 start with a real cage;
- 120 have the apparent wall blocked by our king;
- 8 have our king inside the would-be cage.

Removing the confinement branch and its legacy replacement changes **88 of the
120 blocked-wall outputs**, **4 of the 536 real-cage outputs**, and none of the
eight inside-cage outputs.  The new provenance bullet correctly labels the
88-output extension as the audit's, but labelling an undocumented predicate
does not make the human apply-first method executable.  Document the actual
entry predicate and resulting cage-creation-by-king behavior, or change and
re-prove the controller.

### P1-8 — Quarter-board provenance still contradicts itself and omits a load-bearing path

Three independent contradictions remain:

1. The L route's vertical-first order is Daniel-authored at
   `docs/krk-quarter-method-audit.md:515-519,529-534,649` and
   `src/bin/krk_daniel.rs:2137-2148`, but audit-authored at document line 662.
   It decides **47,288** choices; the target ordinal decides 72,076 of the
   72,640 L-route roots.
2. The nonforcing Wait fallback is accurately described at document lines
   102-122 and source lines 2861-2868, but is absent from the provenance table
   at document lines 643-680.  Strictly removing nonqualifying Wait candidates
   leaves exactly **12 roots undefined**; those roots have 52 legal king
   outputs, of which 16 stalemate and 36 expose the rook.  This is load-bearing
   audit behavior, not something the blanket “everything else is Daniel's” can
   absorb without attribution.
3. Document line 666 says **three** live audit selectors immediately before
   four bullets.  The open list at lines 774-779 returns to three and omits the
   confinement extension and the Wait fallback; its 76,276 / 43.54% bound
   accounts only for the three selector families it names.

Resolve ownership once, include every live audit-authored entry condition and
selector, and make the prose, source comments, table, count and open list agree.

### P1-9 — The replacement-control repair still makes unsupported causal claims

`docs/krk-daniel-method-audit.md:212-226` correctly warns that the controls are
not generally deletions.  Lines 247-252 immediately say the controls establish
that named rules cost conversion or carry length, and lines 285-303 again say
pairs are removable and that herding and tightening were jointly
budget-critical.

Fresh results reproduce the numerical table, but not those interpretations:

- the no-herd control changes 6,240 outputs and remains universal at mean
  22.574 / worst 43 while four legacy branches decide **23,564** roots;
- the alternate approach controller changes 5,100 outputs and converts
  **17,416/175,168**;
- the no-cage-now control changes 71,864 outputs and converts
  **169,404/175,168**, while legacy paths retain 10,332 baseline selections;
- conversely, the new blanket statement that every row substitutes another
  rule is also false: no-entry4 reaches the explicit no-action return at
  `src/bin/krk_daniel.rs:2967-2972`, giving 4,944 immediate undefined roots and
  four downstream loops.

The same category error remains in the quarter document: lines 198-201 say the
setup control swaps implementations and supports no removal claim, while lines
233-235 say the smallest-cage setup choice carries the last 24 roots.  Describe
each control's exact replacement or deletion semantics and limit conclusions to
the action-map and outcome delta actually measured.

### P1-10 — The quarter-board length-only summary is still stale

`docs/krk-quarter-method-audit.md:237` says four controls are worth length only,
over a range of 0.008 to 1.075 White turns.  The current table has **five**
universal-but-slower controls, with rounded mean increases from **0.008 to
0.068**.  The 1.075 endpoint belongs to the alternate setup implementation,
which leaves 24 roots undefined and therefore is not length-only.

The other dependent Review 8 repairs reproduce: current confinement is 92
changed outputs / 100% / mean 21.195; the historical Wait selector restores 352
loops and mean 21.202; the current cage-tie delta is 20 while the historical
pairwise delta is 28; and the three corrected setup means are 22.259, 21.253 and
21.197.  Correct the remaining summary from the same fresh table.

## P2 findings

### P2-11 — The half-board provenance conclusion omits its new audit-owned rule

The new row at `docs/krk-daniel-method-audit.md:333` correctly labels the
corner-transfer rule and its priority above cage-now as audit-owned.  Fresh
reconstruction confirms 220 decisions, an available composed cage candidate in
208, a king-protected candidate in 80, and zero selected transfers that create a
composed half-board cage.  History also supports the correction: `b057017`
introduced the transfer, while `d4a2287` later recorded Daniel's conflicting
cage-first instruction.

But lines 338-344 still conclude that only **two entries** are not Daniel's and
discuss only the two selector extensions.  The newly admitted rule and priority
immediately above are a third audit-owned entry and must appear in the section's
conclusion.

### P2-12 — Half-board priority and inactive-clause accounting remain inconsistent

`docs/krk-daniel-method-audit.md:197-201` says, “stated once,” that four shipped
clauses decide nothing.  Lines 249-252 repeat a count of three and omit the Pass
attack-safety key.  Fresh controls again give zero changed outputs for that key,
the corner-vacating branch, the no-closer Pass fallback, and the
hanging-Check fallback under executable order.

The published list still puts Check before Evade at document lines 38-41,
whereas source executes Evade at line 592 and Check at line 637.  Exactly **336
live roots** satisfy both predicates, and the proposed Check is unsafe in all
336.  The selected action is unchanged, but the published order assigns it to a
different branch and cannot reproduce the zero-attribution claim.  The response
calls this fixed while explicitly saying the order still needs correction.

The public metadata is stale too: `src/bin/krk_daniel.rs:461-464` says only
shipped-reachable branches are named, while lines 468-473 and the match table at
474-517 explicitly name control-only branches.

### P2-13 — The repaired cage predicate is still ambiguous in the public label

The prose at `docs/krk-daniel-method-audit.md:83-90` now correctly separates the
three predicates: after corner transfer, `fence_state` alone is true in 220/220,
the composed half-board predicate is true in 0/220, and quarter `cage_size` is
true in 28/220.  But `hrule_name(29)` at
`src/bin/krk_daniel.rs:503` still emits the unqualified claim “creates no cage.”
The label must name the composed half-board predicate.

The cage-now protection repair itself is sound: source and census now say
non-capturable, and fresh counts reproduce 82,196 decisions, 9,144
king-protected destinations, 73,052 unprotected destinations, and 18,052 cases
selecting an unprotected destination despite a protected candidate.

### P2-14 — Quarter-board invariant and switch contracts remain overbroad

The method header correctly lists 72,640 L-route, 1,512 mate-in-one and 64 Wait
rook outputs as systematic exceptions to king support.  The provenance row at
`docs/krk-quarter-method-audit.md:645` nevertheless says without qualification
that the rook is protected by our king when it moves.  Lines 395-397 and 508-510
also call “may not advance beyond its own king's support” the exact invariant;
that statement must be scoped to the specific cage/shrink advance predicate
rather than read as a global support postcondition.  Independent replay confirms
all outputs satisfy the actual weaker invariant: the rook is never capturable.

Source makes a separate reproducibility claim that the document itself refutes.
`src/bin/krk_daniel.rs:2341-2345` says every quarter rule has a switch that turns
it off, while `docs/krk-quarter-method-audit.md:198-201` correctly says setup,
shrink and close-in have no true off switch.

### P2-15 — The strict raw-state boundary is still incomplete

The `qrule` fullmove repair works: garbage, zero, negative and overflowing
values reject, as do wrong side, rights and clock records.  The shared 37-mode
guard also works; all **666 unordered mode pairs** reject, including the pair
missed by Review 8.

But `parse_fen` at `src/bin/krk_daniel.rs:6627-6673` adds each placement digit
independently and accepts consecutive empty-run digits, which FEN grammar
forbids.  Two different malformed encodings of an empty rank and the canonical
encoding all receive the same ordinary `qrule` answer and exit 0.

The response accurately carries the other half of this boundary open:
`game_mode` at source lines 3332-3350 still parses placement only and normalises
placement-only, short-field, wrong-side, rights, malformed-fullmove and
nonzero-clock inputs to a fresh White-to-act record.  Use one strict complete-FEN
parser for both public raw modes.

### P2-16 — Review 8's binding-writing finding was omitted, not fixed

`CLAUDE.md:20-43` requires every specific chess action to appear only in a
complete generated PGN.  The exact prohibited ambiguous-name forms are now zero,
which is verified.  The other half of Review 8 P2-15 remains unchanged:

- source contains 38 hand-written specific-action tokens across 18 comment
  lines at `src/bin/krk_daniel.rs:441-442,836-837,930,2012-2013,2171,2186,2199,
  2263-2264,2276-2277,2467,2511,2655-2656,2729,2821-2832`;
- standalone specific-action prose remains at
  `docs/krk-quarter-method-audit.md:114,132-134,721,767`;
- `docs/review8-brief.md:32-34` adds a new raw UCI quotation and an incomplete
  comparison.

Complete PGN blocks already in the method document were not counted.  This is a
fourth unresolved Review 8 item beyond the three items listed as carried at
response lines 103-113.

### P2-17 — The adversarial suite still disappears at session end

`cargo test --release --bin krk_daniel` succeeds while running **zero tests**.
No committed test invokes the validator or PGN mutation cases.  The same classes
of acceptance defect have now survived or reappeared through multiple checker
rewrites; this response itself says the scratch harnesses are ephemeral.

Commit the controlled child-stream fixtures and assert both the positive
baseline and every negative case: complete map legality and terminal status,
exact histogram/report reconciliation, exact sample membership, named White
outputs, longest Black responses, exact root lengths, strict qrule grammar,
strict raw FENs, and exact no-action record grammar.

### P2-18 — Published artifacts still have no identity

This carried item is unchanged.  Neither wrapper records a binary or source
digest and effective configuration manifest.  PGNs at
`tools/krk_pgn.py:149-158` do not identify which of the two named methods was
used, and deliberate `--keep-env` variants receive the same method-facing
headers.  A legal, mating artifact still cannot be tied to the executable and
configuration whose evidence it is said to represent.

## Independently verified successes

The following results do not rely on trusting the mutated wrappers above.

| check | quarter-board | half-board |
| --- | ---: | ---: |
| complete action records | 175,168 | 175,168 |
| action-stream SHA-256 | `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc` | `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c` |
| independent Black-response edges | 869,344 | 660,148 |
| resolved roots | 175,168 | 175,168 |
| unresolved / illegal / capture / stalemate | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| exact mean White turns | 21.18533065400073 | 16.373926744610888 |
| worst White turns | 32 | 33 |

Both streams have zero duplicates, undefined markers or illegal markers and are
identical to the previously reviewed streams.  Independent python-chess replay
also found zero immediate stalemates and zero legal rook-capture responses.
Horizontal reflection, vertical reflection and 180-degree rotation each have
zero action-map covariance mismatches for both methods.  Diagonal covariance is
intentionally not claimed because the published rank-before-file tie-break is
not diagonal-invariant.

Fresh complete `qrule` censuses sum exactly to 175,168 and agree action-for-action
with each `allmoves` stream:

| quarter-board rule | count |
| --- | ---: |
| direct setup | 81,384 |
| L-route setup | 72,640 |
| shrink | 8,712 |
| cage creation | 5,964 |
| close in | 3,744 |
| mate in one | 1,512 |
| confinement | 664 |
| same line | 472 |
| Wait | 76 |

| half-board rule | count |
| --- | ---: |
| cage-now | 82,196 |
| tighten | 52,540 |
| march | 21,548 |
| Evade | 7,284 |
| entry4 | 4,944 |
| q6 | 4,420 |
| Check | 1,008 |
| Pass | 1,008 |
| corner transfer | 220 |

The release build succeeds with eight inspected nonfatal warnings; native
`selftest` passes.  The official validators also pass their genuine baselines:
quarter-board 400/400, longest 32, final clock 63; half-board 400/400, longest
33, final clock 65.  Those baseline outputs are true, but Findings P1-1 through
P1-6 show that the wrappers do not yet prove them fail-closed.

The following Review 8 repairs are independently confirmed:

- no executable policy action changed;
- `qrule` checks fullmove number and the complete mode set is now exclusive;
- the PGN internal no-action clock reset works on a genuine downstream
  undefined state;
- the quarter confinement extension and half-board corner-transfer rule are now
  explicitly labelled audit-owned at their new provenance rows;
- the half-board cage predicates and cage-now non-capturability label are
  corrected in the method prose;
- the corrected current/historical quarter ablations and all numerical rows in
  the half-board control table reproduce;
- the prohibited ambiguous-name census is zero.

No executable policy failure was found.  The correct conclusion is narrower:
the shipped action maps are independently proved universal and within budget,
while the official proof wrappers, published quarter method, provenance and
artifact contracts still have the actionable defects above.
