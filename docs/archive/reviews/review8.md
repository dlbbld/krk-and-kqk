# Review 8 — independent ground-up re-review

Date: 2026-08-24

Remote branch: `the-hard-work-claude-krvk`

Reviewed commit: `ca585320bae3c94b7bc126d7692ef459da8660d8`

Preceding review: `docs/review7.md`

Response reviewed: `docs/review7-brief.md`

I reviewed the exact remote commit in a clean detached worktree.  I read the
repository instructions, both current method documents, the complete current
controller source, all three Python evidence tools, Review 7 and the response.
I rebuilt under WSL, compared both complete action maps with the commit reviewed
by Review 7, independently reconstructed both all-defence graphs, reran the
policy reports, rule censuses, controls, covariance checks, official validators,
parser probes and adversarial wrapper harnesses.

No implementation or method document was changed during the review.  The only
published change from this review is this file.

## Verdict

The two shipped executable policies remain sound on the stated board-state
domain.  I found no changed policy action and no new legality, capture,
stalemate, cycle, symmetry or fifty-move failure in either controller.

The response is **not accepted as a complete repair**.  The main remaining
boundary is not conversion; it is whether the executable is the published
human method and whether the official evidence wrappers are fail-closed:

- the quarter confinement branch is still predominantly an audit-authored
  branch operating outside Daniel's stated precondition;
- the half-board corner-transfer priority is still audit-authored and conflicts
  with the later Daniel-authored cage-first instruction;
- the validator can accept an over-budget policy, the wrong policy's actions,
  and a sample with none of the true stress roots;
- the PGN no-action probe is still fail-open;
- several measurements and provenance statements claimed fixed remain
  contradictory.

The findings below are ranked by severity.  Measurements labelled controlled
were obtained by changing only the evidence stream or named control under test;
they are not claims about the real baseline streams, which passed.

## P1 findings

### P1-1 — The validator no longer enforces the zero-over-fifty contract

`tools/krk_validate.py:103-108,133-150` parses the budget row, but the explicit
rejection of a missing row or a nonzero count was removed.  The remaining test
checks only a partial relationship among the reported worst value, count and
status.

Three controlled reports passed with exit status 0:

1. the complete over-fifty row deleted;
2. one over-budget root, worst 59, status `BROKEN`, and a histogram adjusted so
   every reported total reconciled;
3. all 175,168 roots placed in the first histogram bucket while the report still
   claimed worst 32.

The first run printed `? over fifty`; the second printed `1 over fifty`; both
still reported 400/400 verified.  Histogram validation at lines 127-132 checks
only the sum, not the fixed bucket schema or consistency with worst and mean.
This directly contradicts the module contract at lines 7-18 and the response's
claim that the budget fields are cross-checked.  The wrapper must require
exactly one budget row, require the count to be zero for an official success,
validate its percentage, and reconcile every bucket, worst and mean.

### P1-2 — Replayed actions are not bound to the named controller

`tools/krk_validate.py:323-352` checks that child-supplied records are legal,
mate, have the child-supplied length and remain under the clock.  It never
checks that each White action is the action selected by the named method, and
it never checks that each Black reply is a longest defence under that method's
value graph.

In a controlled stream I kept the genuine half-board exhaustive report, the
genuine header and the exact genuine 400 starts, but substituted complete
quarter-policy game records at those starts.  The validator exited 0 with
400/400 verified.  All 400 White-action sequences differed from the half-board
controller and 287 differed on the first White action.

The real child is cooperative and its current streams are correct, but an
independent replay that does not bind actions to the named controller verifies
only that *some supplied line* mates.  It is not independent evidence for the
named policy.  Cross-check every White action against the complete named action
map and every claimed longest reply against independently reconstructed values.

### P1-3 — Only the uniform half of the advertised sample is verified

The response says the `200 uniform + 200 longest` composition is proved.
`tools/krk_validate.py:304-321` reconstructs and requires the 200 uniform roots;
it does not reconstruct or require a single root from the longest half.

Controlled streams retaining the exact genuine 200 uniform roots and replacing
all 200 ranked roots with legal mating roots having **zero overlap** with the
true ranked half passed for both methods.  The accepted half-board substitute
sample had maximum 32 although the exhaustive report says worst 33.

The current Rust sampler itself is correct: the quarter ranked half contains
200 roots of length 32; the half-board ranked half contains 28 of length 33 and
172 of length 32.  The failure is entirely in the response's claimed proof of
that composition.

### P1-4 — The PGN no-action truth probe remains fail-open

`tools/krk_pgn.py:194-199` ignores the probe return status and stderr, and
accepts any stdout containing the unanchored substring `NO MOVE`.  Three
controlled probes all produced rendered output with wrapper exit status 0:

- return status 7 plus fatal stderr and the accepted token on stdout;
- an ordinary controller response followed by an injected accepted token;
- the longer prefix-only text `NO MOVEMENT`.

The real controller correctly rejects the original false root marker, so the
repair works only when the probe is cooperative and well formed.  Require
return status 0, empty stderr, exactly one anchored qrule record, an exact FEN
binding and the exact no-action field.

### P1-5 — The quarter confinement branch remains a live audit-authored extension

The human rule at `docs/krk-quarter-method-audit.md:89-96` applies after the
black king is actually confined to one rank or file.  Source instead derives a
blind rectangle at `src/bin/krk_daniel.rs:2380-2389` and gates the branch on a
one-line rectangle at lines 2552-2591, without requiring an effective rook wall
or a real cage.

The fresh attribution split is:

    quarter confinement attributions                         664
    start with a real cage                                   536
    wall blocked by the white king                           120
    white king inside the would-be cage                        8

The selected king action creates a real cage in all 120 blocked-wall roots and
not in the remaining eight nonconfined roots.  More importantly, removing the
confinement branch and its legacy replacement changes **88 of the 128** actions
outside the stated precondition, but only **4 of the 536** real-cage actions.
Thus 88 of the control's 92 live action changes are the audit extension, not
Daniel's stated confined-position rule.

The document admits at lines 312-318 that a cage-creation-by-king branch exists
outside the rule list, but the provenance table at lines 654 and 666-676 assigns
the whole branch to Daniel and says only three live selectors are audit-authored.
The executable policy remains proved; the claim that the published human rule
produces that policy does not.

### P1-6 — The half-board corner-transfer priority is still audit-authored

The response now documents corner transfer as a higher-priority exception at
`docs/krk-daniel-method-audit.md:71-77`, and source dispatches it before cage
creation at `src/bin/krk_daniel.rs:2953-2959`.  That exception preempts an
available cage in **208 of 220** roots, including a king-protected cage
candidate in 80.

History fixes the evidence boundary.  Commit `b057017` introduced the transfer
repair without Daniel attribution.  Later Daniel-authored commit `d4a2287`
records the instruction to build a cage before any edge or corner trip, yet
keeps the earlier transfer exception ahead of cage creation.  The current
provenance table at `docs/krk-daniel-method-audit.md:293-319` discloses only the
audit's application of tie keys; it omits ownership of the rule and its
material priority.

Describing the behavior is not enough.  The branch and precedence must be
identified as audit-authored until Daniel rules on the contradiction, or the
executable order must be changed and re-proved.

### P1-7 — The dependent quarter ablation repair is still incomplete

The corrected rows at `docs/krk-quarter-method-audit.md:211,217` are real, but
contradictory current claims remain:

- lines 232-237 still say confinement carries 352 last roots and classify only
  four rules as length-only;
- line 604 and `src/bin/krk_daniel.rs:2833-2835` still report 28 changed actions
  for `QWTIE=box`;
- the retired-rule provenance row at document line 728 still says confinement
  carries 352 roots;
- table lines 212, 213 and 215 retain three stale rounded means.

Fresh reproduction gives:

    shipped Wait + confinement control       175168/175168, mean 21.195, delta 92
    historical Wait + same control           174816/175168, 352 loops, mean 21.202
    QWTIE=box under the shipped selector      delta 20

The number 28 is the pairwise delta inside the historical Wait selector, not
the current baseline delta.  The three current means printed by the binary are
22.259, 21.253 and 21.197, while the table says 22.260, 21.254 and 21.198.
The response's own lesson was that every dependent measurement must be rerun;
the remaining stale summary, flag audit, provenance and means show that this
was not done.

### P1-8 — Relabelling the half-board table did not repair its causal claims

`docs/krk-daniel-method-audit.md:201-230` now correctly calls the rows controls,
but the prose immediately uses them to say named rules carry conversion or
length.

`--no-herd` does not remove the shipped march and leave no replacement.  It
activates four legacy branches below the shipped branch at
`src/bin/krk_daniel.rs:633-1011`.  Their fresh decision census is 17,960,
2,868, 1,728 and 1,008 — **23,564 replacement decisions** — while that control
remains universal at mean 22.574, worst 43.  Likewise `QAPPROACH=manh` at
source lines 748-795 enables a different direct-distance controller; it does
not remove the shipped target-directed Manhattan rule.  The document already
admits that `--no-cage-now` is only a partial control, then still calls cage-now
conversion-carrying.

Those experiments price replacement controllers, not rule removal.  They
cannot establish the causal statements at document lines 225-229 or the later
pair-removal conclusion.  Either implement genuine deletion controls or limit
the conclusions to exact action-map and outcome changes under the named
controls.

## P2 findings

### P2-9 — The repaired corner-transfer cage sentence names the wrong predicate

`docs/krk-daniel-method-audit.md:83-86` says applying `fence_state` after the
220 transfers gives zero cages.  Independent reconstruction gives
`fence_state` in at least one orientation for **220 of 220**.

The composed half-board predicate is `fence_state` **and** the white king
strictly outside, as used at `src/bin/krk_daniel.rs:2906`; that complete
predicate gives 0 of 220.  The quarter predicate still gives 28 of 220.  The
flight-not-cage conclusion survives, but the claimed predicate and evidence
boundary do not.

### P2-10 — The cage-now protection-label repair is incomplete

The main half-board rule prose is corrected, but
`docs/krk-daniel-method-audit.md:112` and `hrule_name()` at
`src/bin/krk_daniel.rs:504` still call cage-now a protected-square branch.
`qrule` emits that false source label for all **82,196** attributions.

The independently reproduced split is 9,144 king-protected destinations and
73,052 unprotected destinations; in 18,052 roots an unprotected destination is
selected even though a protected candidate exists.  The census row and source
label must use the repaired noncapturability wording.

### P2-11 — Half-board inactive-clause accounting and priority remain inconsistent

`docs/krk-daniel-method-audit.md:194-197` says four shipped clauses decide no
action and removed squeeze is a fifth.  Lines 225-230 revert to three and omit
the Pass attack-safety key.

There is also an unreported order dependency.  Prose numbers Check before
Evade at document lines 38-41; source tests Evade first at line 592 and Check
later at line 637.  Exactly **336** live roots satisfy both conditions.  The
proposed Check is unsafe in every one; prose order attributes the common
fallback action to the hanging-Check clause, while source order attributes it
to Evade.  The action map is unchanged, but the claim that the hanging-Check
clause decides zero is not reproducible from the published order.

The public comment at `src/bin/krk_daniel.rs:461-464` also says only
shipped-reachable branches are named, while the match table names many
control-only branches and the newer inner comment at lines 468-474 acknowledges
that controls reach them.

### P2-12 — Quarter provenance and invariant cleanup remains contradictory

Several independently measurable statements still disagree:

- The 12-root nonforcing Wait fallback is load-bearing but omitted from the
  provenance table at `docs/krk-quarter-method-audit.md:655-676`.  Those roots
  contain 52 legal king actions: 16 stalemate and 36 expose the rook, leaving
  zero admissible king actions.  Source line 2861 still retains the disproved
  claim that no king action exists.
- L-route provenance calls vertical-first Daniel-authored at document line 649
  and audit-authored at line 662.  Fresh counts are 72,640 L roots, 72,328 with
  multiple legs, 72,076 decisions by target ordinal and 47,288 by
  vertical-first.
- The three named audit selectors can affect at most 76,276 disjoint
  setup/closing consultations, 43.54% of all roots, so lines 770-775 are wrong
  to say they decide most of the method's actions.
- The summary at lines 3-10 says there are exactly two exceptions to rook
  support.  All 1,512 mate-in-one actions finish with an unsupported rook, in
  addition to all 72,640 L-route actions and 64 Wait actions.  Safety still
  holds — none is capturable — but the claimed exact support invariant and the
  unqualified provenance row at line 645 do not describe the executable.

These are documentation and provenance defects, not newly observed policy
failures.

### P2-13 — Raw-state and downstream no-action boundaries remain incomplete

The repaired parser correctly rejects Review 7's malformed-board and
piece-multiplicity probes, but two boundaries remain:

1. `qrule` checks field count, side, rights and halfmove clock at
   `src/bin/krk_daniel.rs:5404-5420`, but never parses the fullmove field.
   Garbage, zero and negative values all receive ordinary controller answers.
2. `game` still parses placement only at source lines 3328-3346.  Placement-only,
   five-field, castling-rights, malformed-fullmove, Black-to-act and nonzero-clock
   inputs are silently normalized to the same fresh White-to-act record.

The new PGN probe exposes an additional mismatch.  Under the documented
no-entry control, four roots reach a genuine undefined state after two plies.
All four complete records are rejected because `tools/krk_pgn.py:194` probes
using the live nonzero halfmove clock, while `qrule` rejects every such record at
source lines 5417-5419.  A verifier for an internal state must either reset only
the clock field for the stateless policy query or provide a state-query mode
whose contract includes internal positions.

### P2-14 — Mode exclusivity covers only part of the dispatcher

The guard at `src/bin/krk_daniel.rs:6844-6852` omits 15 declared diagnostic
modes.  A controlled invocation naming `qrule` and `cornerstuck` silently ran
the latter, emitted 312 lines and exited 0.  The specifically claimed
`selftest full`, `validate qrule` and three-mode probes correctly reject.

Build the exclusive-mode set from the same complete mode declaration used by
dispatch, rather than maintaining a partial second list.

### P2-15 — Binding writing cleanup is still partial

The case-insensitive census of the prohibited ambiguous forms is genuinely
zero in the source and both method documents.  The generated-complete-PGN rule
is not fixed:

- source still contains 38 hand-written specific chess-action fragments across
  18 comment lines, including
  `src/bin/krk_daniel.rs:441-442,836-837,930,2012,2171-2199,2263-2277,2467,2511,2655-2656,2729,2821-2832`;
- standalone specific-action prose remains at
  `docs/krk-quarter-method-audit.md:113,132-133,256,717,763`.

Those locations must be replaced by complete output generated through
`tools/krk_pgn.py`, or rewritten without a specific chess action.  Existing
complete generated PGN blocks were not counted as violations.

## Independently verified successes

### Exact policy identity and exhaustive proof

Both current `allmoves` streams are action-for-action identical to the commit
reviewed by Review 7: 175,168 roots per method, zero additions, removals or
changed actions.  The current quarter stream has SHA-256
`f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`.

Independent graph reconstruction, using the serialized action maps and an
independent legal-move engine, gives:

| method | roots | Black-reply edges | illegal/capture/stalemate/bad successor | unresolved | exact mean | worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| quarter | 175,168 | 869,344 | 0 | 0 | 21.18533065400073 | 32 |
| half-board | 175,168 | 660,148 | 0 | 0 | 16.373926744610888 | 33 |

Horizontal reflection, vertical reflection and 180-degree rotation each have
zero action-map covariance mismatches for both methods.  `allmoves` has 175,168
unique well-formed records per method, with zero `NONE` and zero `ILLEGAL`.

The native reports independently reproduce:

    quarter      175168/175168 = 100.0000%   mean 21.185   worst 32   over fifty 0
    half-board   175168/175168 = 100.0000%   mean 16.374   worst 33   over fifty 0

### Rule attribution

The complete `qrule` censuses generated from the new committed corpus sum
exactly to 175,168 for each method and agree action-for-action with `allmoves`.

Quarter:

| rule | roots |
| --- | ---: |
| setup direct | 81,384 |
| setup L fallback | 72,640 |
| shrink | 8,712 |
| cage creation | 5,964 |
| close in | 3,744 |
| mate in one | 1,512 |
| confinement branch | 664 |
| same-line branch | 472 |
| Wait | 76 |

Half-board:

| rule | roots |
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

### Tools and regression checks

- `tools/krk_fens.py` emits 175,168 distinct, python-chess-valid canonical
  records in the required index order.
- Both official validators pass their real streams: quarter 400/400, longest
  32, worst final halfmove clock 63; half-board 400/400, longest 33, clock 65.
- Baseline PGN generation succeeds for both methods with complete required
  headers.
- `selftest` now runs the shipped 7/7 configuration and passes.  A destructive
  quarter control fails it, providing a positive failure case.
- `cargo test --release --bin krk_daniel` still runs zero tests.  The response
  acknowledges that remaining gap; no adversarial parser/wrapper harness is
  committed.
- The release build succeeds with eight nonfatal warnings, all inspected.

The response's artifact-identity gap also remains explicitly open: the wrappers
still emit no binary digest or effective-configuration manifest, and PGN
headers do not identify the method.  I have not relabelled those acknowledged
open items as new findings.

## Bottom line

The executable controllers at `ca585320` retain their universal fresh-clock
board-state proofs.  Review 7's policy repairs are not regressed.  Review 7's
documentation and evidence-path repairs are only partial: the two most
important human-method branches still have audit-authored behavior presented
under Daniel provenance, and the official wrappers remain vulnerable to
controlled but internally plausible false evidence.

No additional policy change should be made merely to answer this review.  Fix
the evidence validators, make the two provenance boundaries explicit, repair
the stale measurements and labels, add the admitted regression harnesses, then
rerun the same independent graph and wrapper suite.
