# Independent Review 10 — response to Review 9

Date: 2026-08-24

Branch: `the-hard-work-claude-krvk`

Reviewed commit: `7515ea16b842dc6e501b3ab292912d056602b1e1`

Response reviewed: `docs/review9-brief.md`

I reviewed the exact remote commit in a clean detached worktree.  I read the
repository instructions, Reviews 8 and 9 and their response briefs, both current
method documents, the complete Rust implementation, all proof/front-end
tools, and the new committed evidence harness.  I rebuilt the binary, regenerated
both complete action maps and rule censuses, independently reconstructed both
all-defence graphs, checked policy invariants and symmetries, reran the native and
Python regression checks, reproduced every claimed repair before accepting it,
and attacked the new proof boundaries with controlled child streams.  I also
re-audited the rules, controls, evidence claims and provenance from scratch.
The remote advanced twice while this review was in progress, by eleven commits
in total.  Before publication I moved the audit first to a second and then to a
third clean worktree at each new head, read all four current decision packets
and every intervening delta, rebuilt, and repeated every check affected by those
commits.

## Verdict

The two shipped policies still have the same actions and still pass the actual
exhaustive chess proof.  Independent graphs resolve all 175,168 in-scope roots
for each method with no illegal action, rook capture, stalemate, cycle,
unresolved root or fifty-move failure.  Quarter-board remains mean 21.185330654
/ worst 32 White turns; half-board remains mean 16.373926745 / worst 33.

The response is not closed.  Several front-end acceptance defects remain, the
action-map boundary is not an exact serialized contract, and the new
method-diagnostic checks are optional.  More substantively, the half-board
no-tighten control silently broadens `q6` over 42,140 roots; the quarter-board
audit-authored union omits two live selectors; and the decision packets misstate
what their controls isolate.  The proposed L-route simplification still depends
on both unratified audit tie-breaks, while the new central decision index is
neither complete nor internally consistent.  These are evidence and
method-contract defects; they are reported separately from the independently
verified shipped-policy result.

The findings are ranked by severity.  A controlled mutation result means a
checker accepted the stated false or malformed artifact; it is not evidence
that the genuine action stream contains that mutation.

## P1 findings

### P1-1 — `--allow-nomate` lets a bad graph authorize a positive PGN

The default positive wrapper now rejects an incomplete graph, but
`tools/krk_pgn.py:166-170` suppresses the global bad-root error whenever
`--allow-nomate` is present, regardless of whether the requested record is
negative or positive.  The per-ply longest-defence check at lines 234-245 then
silently stops checking whenever any reply is unvalued, and the terminal check
at lines 334-337 explicitly skips the reconstructed root value when the root is
in `gbad`.

I reproduced the resulting positive-claim path against the known nonuniversal
Daniel-only closing map.  From a root classified bad by the reconstructed
graph, a controlled child supplied a legal cooperative mate in 20 White turns.
With `--allow-nomate`, the wrapper exited 0 with empty stderr and rendered it as
a positive mate by the named method against “the defence that holds out
longest.”  Thus a flag intended to display negative examples also disables the
proof obligations on positive examples and permits a bad root to support a
false longest-defence claim.

This is the complete wrapper-generated artifact from root index 74; its FEN is
the tested position and the deliberately false Black header is the defect:

```pgn
[Event "KRK method - mate in 20 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "1"]
[White "MODIFIED quarter method (QORD=danielonly) - NOT the shipped method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "stub.py sha256:5afb7a9c30acf4b1"]
[Opening "flags: --quarter --depth=7 --cut=7 | env: QORD=danielonly"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/2k5/KR6 w - - 0 1"]

1. Ka2 Kd2 2. Rb3 Kc2 3. Ka3 Kd2 4. Kb2 Ke2 5. Rc3 Kd2 6. Kb3 Ke2 7. Kc2 Kf2 8. Rd3 Ke2 9. Kc3 Kf2 10. Kd2 Kg2 11. Re3 Kf2 12. Kd3 Kg2 13. Ke2 Kh2 14. Rf3 Kg2 15. Ke3 Kh1 16. Rf2 Kg1 17. Kf3 Kh1 18. Kg3 Kg1 19. Rf3 Kh1 20. Rf1# 1-0
```

Allow mode may admit a verified negative record, but every positive record must
still have a reconstructed root value, must match that value, and must take a
maximal valued Black reply at every Black turn.  Reject a positive record whose
root or any required reply is unvalued; do not use `gbad` as an exemption from
positive verification.

### P1-2 — The action-map parser does not enforce an exact action record

`tools/krk_graph.py:173-191` accepts two whitespace-separated fields but does
not full-match the action grammar, does not reject duplicate indices, and does
not require the serialized source square to be either the white king or the
rook.  Any source other than the white king is silently interpreted as the
rook; characters after the fourth action character are ignored; and a later
duplicate silently overwrites an earlier record.

Three controlled mutations of the genuine 175,168-record quarter map all
returned `problems = []` and the full semantic domain: an action with trailing
junk, a contradictory duplicate record followed by the genuine record, and an
action whose source square held neither white piece while retaining the genuine
rook destination.  The last mutation also passed the complete official
validator: exit 0, 400/400, longest 32.  A serialized proof artifact with
175,169 contradictory records or a move attributed to a nonexistent source is
therefore certified as exact.

Full-match the index and action, require exactly one record per root, and
require the source to equal the independently reconstructed moving piece before
converting the record to `(new_king, new_rook)`.

### P1-3 — The no-action probe remains regex-injection-open

`tools/krk_pgn.py:287-290` uses a non-greedy unrestricted label group before a
two-space separator.  Regex backtracking can consume the genuine ordinary
action and treat a second no-action token inserted immediately before the exact
FEN as the action field.  The label itself is neither validated nor restricted
to a known `qrule` label.

In a controlled child stream, the genuine ordinary `qrule` answer was retained
and only that second token was inserted.  The wrapper accepted a false no-action
claim, exited 0 and rendered a “does not mate” artifact.  The committed harness
case at `tests/evidence_harness.py:275-290` injects the token earlier, leaving an
ordinary action between it and the FEN, so its rejection does not exercise this
backtracking placement.  Parse and full-match the complete `qrule` grammar,
including a known label and exactly one action field, instead of searching for a
separator that can migrate during backtracking.

### P1-4 — `--no-tighten` silently turns `q6` into a different rule in 42,140 roots

The published half-board rule says `q6` applies when the desired advance square
is attacked (`docs/krk-daniel-method-audit.md:42-43`).  Source computes whether
that square is reachable and safe at `src/bin/krk_daniel.rs:625-640`, but uses
the result only for the opt-in squeeze.  With squeeze off, lines 643-650 take
`q6` solely because the rook is more than one rank behind the black king.

The shipped priority masks the discrepancy: all 4,420 shipped `q6` roots have a
clear path and an attacked, capturable desired square; zero are blocked or safe.
Under the document's `--no-tighten` control, however, `q6` receives 53,424
roots.  Only 11,284 satisfy the written attacked-square premise; **42,140** have
a clear, unattacked, safe advance.  That is exactly the population handled by
restored squeeze when tightening is disabled.

Consequently the no-tighten results at
`docs/krk-daniel-method-audit.md:146-152,256,319-322` do not measure the written
method with tightening removed.  They measure a replacement controller in
which `q6` has been broadened over 42,140 roots without being named as a
replacement.  Gate `q6` on its own published premise independently of
`QSQUEEZE`, then rerun the no-tighten single and pair controls.

### P1-5 — The 41.53% provenance union omits two live audit-authored selectors

The Wait selector at `src/bin/krk_daniel.rs:2950-2967` uses the smaller box/cage
after minimising Black replies.  The operative rule publishes that key at
`docs/krk-quarter-method-audit.md:164-165`, but the provenance table and open
list at lines 715-759 and 891-902 omit its ownership.  Historical commit
`4e5fd0c4a5614768d2cec467f0ccc6359de50c2a` introduced that term among the
tie-breaks supplied by the audit; I found no subsequent Daniel ruling.

The shrink code likewise chooses the **smallest** resulting cage at
`src/bin/krk_daniel.rs:2611-2620`.  Daniel's recorded rule and provenance row say
only “make the cage strictly smaller”
(`docs/krk-quarter-method-audit.md:121-123,725`); they do not order multiple legal
shrinks.  The original audit at commit `c91270d` used the same written rule
while the implementation already supplied the minimum-area selector.  The new
inventory nevertheless
labels this size key Daniel's at lines 775 and 785-792, and source repeats that
unsupported attribution at lines 2612-2616.

Both omissions are live.  `QWTIE=box` changes 20 shipped actions, eight outside
the published union; `QSHRINKTIE=0` changes 1,000 actions, remains universal,
and raises the exact mean from 21.18533065400073 to 21.23549963463646.
Correcting the confinement control to the 88 extension-only changes identified
in P1-7 takes the published
five-set union to 72,752; Wait adds eight unique actions and shrink adds 1,000.
The union of the seven live audit-authored entries/selectors is therefore
**73,760 / 175,168 = 42.1081%, or 42.11%**, not 72,756 / 41.53%.  The
output-inert setup-near key is an eighth audit-authored key.  The section titled
“Is that union complete?”
actually lists both missed keys and their controls at lines 775 and 778, then
still declares that every other deciding key is Daniel's at lines 792-799.

### P1-6 — The L-route packet neither replaces the audit keys nor prices one controller

The operative rule and provenance rows correctly say Daniel supplied the L
route and target squares while the audit supplied both target ordering and
vertical-first leg ordering
(`docs/krk-quarter-method-audit.md:102-115,734-750`).  The analysis at document
lines 585-606 nevertheless repeatedly calls the shipped ordering Daniel's and
concludes that it is Daniel's rule.  Source repeats the false attribution at
`src/bin/krk_daniel.rs:2186-2192,2211-2222`, immediately after acknowledging
the ownership conflict.

The new decision packet begins with the correct ownership statement at
`docs/for-daniel-l-route-decision.md:12-17`, then repeatedly calls the same two
audit-authored orderings “your order” at lines 90, 94 and 137-148 before asking
Daniel to ratify them at lines 151-157.  More importantly, its proposed
`QLROUTE=via` alternative does not replace either ordering.  Source appends the
target ordinal and leg order as final tie-breaks after the cage score at
`src/bin/krk_daniel.rs:2223-2237`.  Under `QLROUTE=via`, reversing the target
order still changes 2,212 outputs, horizontal-first legs still change 1,128,
and their union changes 2,820.  The packet's “one thing to remember” option
therefore still requires Daniel to ratify or replace both audit-authored
fallbacks.

The packet also attributes a 0.236-move saving to `QLROUTE=via` at lines 29-32
and 146-157, but its own reported means 21.185 and 21.010 differ by 0.175.
The 0.236 figure belongs to the separate combined controller
`QLROUTE=via QLTARGETS=all`, mean 20.949, in
`docs/krk-quarter-method-audit.md:599-606`.  It cannot price the single change
that the packet asks Daniel to choose.  Option 1's promise that ratifying the L
keys leaves only four smaller authorship items is also stale: P1-5 identifies
two additional live selectors, leaving six non-L authorship items under the
packet's convention: five live plus the output-inert setup-near key.

Fresh complete controls confirm this is load-bearing attribution, not wording
at the margin: reversing the target order changes 72,076 actions; horizontal
leg first changes 47,288; their intersection is 47,036 and union 72,328.  Both
replacement controllers remain universal, at means 21.683 and 21.598.  Make
the source, analysis, table and open list use the one historically supported
ownership statement.

### P1-7 — The confinement decision packet does not isolate Daniel's rule

`docs/for-daniel-confinement-decision.md:30-35,105,119-125` presents
`QCONFINE=off` as Daniel's dictated rule alone and prices the audit extension at
92 changed outputs.  Source says otherwise: at
`src/bin/krk_daniel.rs:2675-2679`, that value removes the entire confinement
branch and the older sharpening it replaced.  It therefore removes Daniel's
real-cage case as well as the audit extension.

The packet's own split already reveals four changed real-cage outputs.  An
independent hybrid preserving the 536 real-cage roots and deleting only the
blocked extension changes **88** actions, remains universal, has exact mean
21.195241139934236 and worst 32.  The published 92-action aggregate and
distribution therefore do not isolate the decision being offered.  The
featured blocked-wall PGN pair remains a valid example because that root is
outside Daniel's precondition and the two comparators agree there.  The prose
calls the 21.185 to 21.195 change “a tenth of a move” at line 35; the exact delta
is 0.009910485934, approximately one hundredth.  Add an extension-only control
and regenerate the aggregate measurements and distribution for that comparator.

### P1-8 — The new half-board sweep reverses provenance and leaves a live key uncontrolled

The new provenance row calls rank-before-file at the tighten choice an
audit-derived extension (`docs/krk-daniel-method-audit.md:368,374-390`; also
`docs/for-daniel-open-decisions.md:78,86-92`).  History says the opposite.
Commit `6538dd9b26c5fd45fc6c6f40c32d5ffeaa7b51f8` introduced
`smallest_cage` specifically to implement Daniel's newly supplied tighten rule,
and records both “strictly smaller” and “ranks before files” as Daniel's two
load-bearing qualifiers.  Its source comment names Daniel as the reason for
rank cages.  The current rule and provenance table still retain the correct
Daniel attribution at document lines 90-91 and 358, while the new row reverses
it.  Current source is self-contradictory in the same function at
`src/bin/krk_daniel.rs:4184-4206`.

The new control measurement itself is real: `QTIGHTTB=0` changes 6,916 actions,
leaves all 175,168 roots winning, has exact mean 16.382649799050053 and worst
33.  It prices a **Daniel-owned** key; it does not discover a fourth
audit-authored choice.

The accompanying claim that every half-board choice now has a control also
fails.  `QWCTRL=1` says it drops the cage-waiting move's second key at source
lines 4406-4418, but it is read only by a diagnostic closure **after** the real
sort at lines 4391-4402.  Fresh output reports 672 newly undetermined choices,
yet the complete action map changes by **zero** actions and all outcomes are
identical.  The control never reaches the controller.  Correspondingly, the
document's eight choice sites at lines 161-170 become only six in the “every
choice point” inventory at lines 395-405.

Restore the historical ownership, apply the waiting-key control to the actual
sort, and price its action/outcome change before claiming a complete sweep.

### P1-9 — The central open-decision index is neither complete nor self-consistent

`docs/for-daniel-open-decisions.md:3-22` presents one complete list of seven
audit choices, says every item has a control, and calls 72,756 / 41.53% the
honest current extent.  It omits both live selectors in P1-5, carries the
confounded 92-action confinement control from P1-7, and repeats the unsupported
setup-near causality from P2-14.  Its arithmetic is internally wrong even before
those corrections: the implemented L union 72,328, confinement control 92 and
closing control 324 are disjoint and total **72,744**, not 72,756.  The printed
number includes the 12-root Wait path listed separately at line 18.  Using the
literal 88-action confinement extension makes the first-three total 72,740.

The “all controls” experiment at lines 24-42 is likewise incomplete.  I
reproduced its four-control row at 100% / mean 21.495 / worst 32.  Adding the
omitted `QWTIE=box` and `QSHRINKTIE=0` controls leaves conversion and worst
unchanged but raises mean to **21.555**.  Adding Wait deletion and Daniel-only
closing then gives **37.2408%**, 109,922 loops and 12 no-move roots, not the
published 37.4772%, 109,508 loops and 12 no-move roots.  Even that corrected
implemented-control run is not a literal handback because `QCONFINE=off` still
removes four actions inside Daniel's real-cage case.

The prose also says four of five choices cost nothing in coverage and Wait is
free to rule either way (lines 35-42), contradicting its own 12 no-move roots at
lines 32-38 and 52-56.  “Each item has a control” at lines 8-9 and “exactly what
dropping each one costs” at lines 97-104 contradict the `—` controls for the
corner-transfer rule and its priority at lines 74-75.  Finally, “Three items,
all in the corner” at line 70 heads five rows, one of which is the non-corner
tighten choice.

Generate the index from the complete owned-choice inventory and exact changed
sets, add genuine controls where none exist, and distinguish substitutions from
deletions before calling it an exact handback price.

Its reproduction section at lines 106-113 is not sufficient to reproduce its
own table either.  It gives the baselines, one L-plus-confinement run and the
cage-now control, but omits the displayed all-controls configurations and the
controls for closing, Wait, setup, corner transfer and tightening.  Publish the
exact complete manifests for every aggregate row.

### P1-10 — The current pair-minimality claim is a historical six-control result presented as current

`docs/krk-daniel-method-audit.md:313-328` says all fifteen pairs of “the six
active switches” were tested and concludes that no pair is removable.  The six
are not named there.  The current single-control table has **seven**
conversion-losing controls because tightening now also carries conversion, so
the current pair set would contain 21 pairs.  History and the document's own
lines 324-327 show that the fifteen-pair sweep used the older squeeze-enabled
configuration; lines 313-314 present it as the current set, and line 328 slides
back from switch behavior to rule removability.

Scope the result to its named historical six switches and exact
`QSQUEEZE=1` configuration, and remove the removal inference, or run the
current 21 switch pairs after fixing the `q6` control contamination in P1-4.

### P1-11 — Method diagnostics are allowlist-only; even the Evade/Check evidence row is optional

The grammar permits the overlap row at `tools/krk_validate.py:189-217`, while
lines 237-242 run the promised check only under `if m`.  There is no requirement
that the row exist exactly once and no independent reconstruction of either
count.  Deleting the row entirely passes; replacing the genuine 336 / 336 with
0 / 0 also passes; and contradictory duplicate permitted rows can make
`re.search` inspect only the first.

All three controlled mutations left the official half-board validator at exit
0, 400/400.  The committed harness checks only unequal values at
`tests/evidence_harness.py:153-155`; new cases at lines 157-167 exercise only
impossible internal inequalities, not absence, exact values or uniqueness.
Require exactly one row, independently recompute the two predicates and compare
both exact counts.  Mere equality does not establish the published premise.

The same acceptance gap is broader than this one row.  The consultation,
tie-break and rule-attribution diagnostics at `tools/krk_validate.py:189-247`
are only entries in an allowlist plus optional internal checks.  The validator
does not require them, require uniqueness, bind them to the named method, or
reconcile their counts with an independent census.  All can be deleted; any
plausible internally consistent count matching the broad grammar can be
substituted; contradictory duplicates and diagnostics for the other method are
permitted.  These rows support published liveness,
uniqueness and provenance measurements, so either verify each expected
method-specific row exactly or stop presenting validator acceptance as support
for those measurements.

I exercised the new diagnostic rows directly as well.  Omitting the setup row;
supplying a zero-count setup row plus a contradictory duplicate; omitting both
cage-now and overlap rows; and supplying internally plausible zero rows plus
contradictory duplicates all exited 0 with 400/400 verified.  The new internal
inequalities therefore do not bind the published censuses.

### P1-12 — The PGN wrapper does not independently enforce KRK material

`tools/krk_pgn.py:74-91` requires a valid chess position but never requires
exactly white king plus rook against black king.  Later controller, graph and
defence binding at lines 210-245 calls `krk_graph.idx_of_fen`, whose parser at
`tools/krk_graph.py:141-162` silently ignores every additional piece.  A
controlled child can therefore return a legal record for a position carrying
an inert extra piece; the wrapper indexes it as the corresponding KRK root and
can render it under KRK method headers.

The validator already has the missing exact-material check at
`tools/krk_validate.py:306-324`, principally lines 317-323.  Mirror that
independent domain check in the
PGN wrapper rather than relying on the child to report `BADFEN`; the child is
precisely the stream the wrapper is meant to distrust.

## P2 findings

### P2-13 — The graph now rejects unresolved maps but misclassifies downstream failures as loops

The new final pass at `tools/krk_graph.py:237-245` correctly turns every
unvalued root into a rejection, closing Review 9's positive-cycle acceptance
defect.  Its reason is not generally correct.  During induction, lines 221-233
leave a root unresolved whenever any legal Black reply reaches an existing
`bad` child, but the final pass labels **every** such root “the action map loops.”
A predecessor from which Black can force a classified rook capture or stalemate
is unwon for that reason, whether or not any cycle is reachable.

I measured the misclassification on an otherwise acyclic controlled map by
changing one value-1 terminal into stalemate.  The graph then returned 83,344
valued and 91,824 bad roots, covering the full domain.  It labelled the one
mutated terminal correctly and labelled all **91,823** finite downstream losses
as loops, even though the construction contained no action cycle.  The harness
at `tests/evidence_harness.py:136-147` checks only the hard-coded bad-root count
of the wholly cyclic variant; it checks neither failure reasons nor wrapper
behavior.

This does not weaken acceptance—the map is now rejected—but it corrupts the
failure boundary that the shared graph advertises.  Propagate the child failure
kind, use a generic “unresolved/unwon” reason until a strongly connected cycle
analysis establishes a loop, and reserve the loop label for roots actually
reaching a nonterminal cycle.

### P2-14 — The `QSETUPNEAR` conclusion is supported, but its stated experiment is not

`docs/krk-quarter-method-audit.md:84-93` says `QCENTRE=0` makes near-rook the
only key, and that `QCENTRE=0 QSETUPNEAR=0` strips both centre-related keys.
The global `qtb` centre selector at `src/bin/krk_daniel.rs:1564-1580` remains
later in the direct-setup key at lines 2386-2399, so neither statement is true.

The exact baseline-relative action-map matrix is:

| configuration | changed actions |
| --- | ---: |
| `QSETUPNEAR=0` | 0 |
| `QCENTRE=0` | 1,056 |
| `QCENTRE=0 QSETUPNEAR=0` | 0 |
| `QCENTRE=0 QCENTRETB=0` | 1,124 |
| `QCENTRE=0 QCENTRETB=0 QSETUPNEAR=0` | 1,124 |

The last two maps are byte-identical.  The 1,056 interaction occurs because
near-rook temporarily outranks the still-live centre tie-break; disabling it
lets that tie-break recreate baseline.  With both centre selectors genuinely
removed, near-rook changes zero outputs.  The new 81,384 / 1,760 diagnostic
reproduces, but its “Daniel keys” tuple at source lines 2400-2410 omits `qtb` and
counts before that additional Daniel key decides the move, so it does not cure
the causal claim.  Retain the valid shipped redundancy result, but withdraw the
“only key,” “strips both” and “separates Daniel's ties” explanations.

### P2-15 — The published half-board list still is not executable order

The document lists Evade, Check, then `q6` and explicitly calls that executable
order at `docs/krk-daniel-method-audit.md:38-50,210-219`.  Source executes
Evade, then `q6`, then Check at
`src/bin/krk_daniel.rs:598-676`.

This is action-equivalent today.  Across 35,268 loop consultations, the raw
predicate counts are Evade 7,284, `q6` 4,420 and Check 1,344; intersections are
Evade/Check 336, Evade/`q6` zero and `q6`/Check zero.  The document can therefore
publish true source order, or explicitly prove and document the disjoint swap,
but it cannot call the current list executable order.  The diagnostic phrase
“the Check the published order would propose” at document lines 48 and 220-221,
source lines 1489 and 3422, and validator lines 210 and 237-238 is also stale: the
current printed order chooses Evade first.

### P2-16 — Ranked boundary ties still are not bound to the sampler

The Rust sampler orders the ranked half by failure status, descending length
and then ascending root index (`src/bin/krk_daniel.rs:3828-3847`).  The validator
constructs a differently ordered pool at `tools/krk_validate.py:445-460`, then
requires only every root strictly above the cutoff and forbids roots below it.
Arbitrary substitutions among eligible cutoff-tied roots are accepted as long
as every strictly higher root remains and the stream still has 400 distinct
records, so the sample is not the deterministic 200 roots the binary advertised.

This is lower risk than omitting a genuinely longer root, but Review 9
explicitly required deterministic boundary selection.  The committed “longest
ranked game omitted” case at `tests/evidence_harness.py:239-255` simply deletes
one game, so it rejects on the independent 399-record count without testing the
ranked-membership logic at all.  Reproduce the exact Rust ordering and compare
the exact ranked set; add a same-floor substitution that keeps all 400 records.

### P2-17 — The reported worst FEN is parsed through a non-FEN parser

The sample starts go through `python-chess`, but the report's worst root goes
directly to `krk_graph.idx_of_fen` at `tools/krk_validate.py:440-444`.
`tools/krk_graph.py:141-162` does not require eight ranks, eight files per rank,
one of each piece, legal auxiliary fields or canonical empty runs.  It merely
accumulates digits and remembers the last matching piece.

Thus a malformed/noncanonical board spelling that maps to the same three
squares can satisfy the worst-root value check.  A controlled replacement of
the genuine worst-root spelling with such a noncanonical encoding passed at
exit 0 with 400/400 verified and no reported problem.  Apply the same strict
FEN and domain contract used for game starts, require canonical serialization,
and then compare the reconstructed root value.

### P2-18 — CLI control variants retain the shipped-method White header

`tools/krk_pgn.py:21-44,196-204` labels a PGN “MODIFIED” only when a `Q*`
environment override is present.  Method-changing CLI controls are recorded in
the `Opening` field but do not affect the `White` field.  A run with a control
such as `--no-herd` therefore remains labelled “the half-board method” even
though it has a different action map.

Artifact identity should classify every effective non-baseline flag as a
variant, not just environment switches, and the human-facing method header
should agree with the complete manifest.

### P2-19 — The half-board ownership and cost summaries contradict the new tighten result

The rule summary says only two of eight application sites are audit-owned and
only the cage-now key costs anything
(`docs/krk-daniel-method-audit.md:115-118,172-184`).  The later provenance
section now adds tighten as a third application site, albeit with the false
ownership in P1-8.  Independent exact graphs give:

| configuration | action delta | total-turn delta | mean | worst |
| --- | ---: | ---: | ---: | ---: |
| shipped | — | — | 16.373926744611 | 33 |
| `QCCTB=0` | 4,020 | +1,316 | 16.381439532335 | 33 |
| `QCTCTB=0` | 180 | +80 | 16.374383449032 | 33 |
| `QTIGHTTB=0` | 6,916 | +1,528 | 16.382649799050 | 33 |

All three variants remain universal.  The corner-transfer key has a small but
nonzero cost hidden by the three-decimal display; the cage-now delta is
0.007512787724, which rounds to 0.008 rather than 0.007; and the newly exposed
tighten key costs 0.008723054439.  Reconcile the method-wide ownership and cost
summaries with the choice-level evidence after correcting P1-8's provenance.
The same summaries also revive the rejected “corner-cage” name at document
lines 115-116 and 367, and the central index repeats it at line 76, although the
document's own lines 189-193 correctly explain that `cage-now` is generic and
does not require a corner.  Use the operative rule name consistently.

### P2-20 — Rule 6's operative repair did not reach its labels and dependent explanations

The geometric rule is now stated accurately at
`docs/krk-quarter-method-audit.md:123-145`, and the fresh 664-root split and
92-action branch-deletion control reproduce.  The census at document line 235,
historical analysis ending at line 383, and executable label at
`src/bin/krk_daniel.rs:1549` still call every one of those roots confined.  The
conditional-invariant wording at document lines 187-189 and source lines
2434-2437 likewise remains narrower than the actual geometric predicate in the
128 nonconfined roots.

Update the emitted label and every dependent explanation from the same
geometric definition.  In particular, the historical section can no longer
say the rule list fails to describe the extension when the operative section
now does.

### P2-21 — The advertised regression coverage is materially weaker than its names

Two Rust tests do not test what their names and comments claim:

- `every_tagged_branch_has_a_name` loops over `0..HN` at
  `src/bin/krk_daniel.rs:7279-7284`, but `HN = 6` is the tie-instrumentation-site
  count.  There are 43 tagged half-board branch IDs; the test checks six and
  misses 37.  All 43 happen to be named today.
- `the_two_methods_are_mutually_exclusive_modes` at lines 7288-7294 checks only
  that the 37 strings in `MODES` are unique.  It never invokes a pair or tests
  the method-flag or mode-exclusivity guards, despite its comment claiming that
  every unordered pair is refused.

The committed Python suite now covers a fully cyclic configuration, but still
misses the action grammar, the downstream-failure classification in P2-13,
same-floor ranked replacement, absent/forged overlap row and actual no-action
backtracking cases above.  Its 29/29 result is real for its 29 cases;
`docs/review9-brief.md:21,279,338` reports 27.  Neither number is the stated
coverage of those proof boundaries.

### P2-22 — The binding-writing cleanup regressed in the new evidence itself

`CLAUDE.md:20-40` requires every concrete action or line to be generated and
shown only as a complete PGN.  Contrary to
`docs/review9-brief.md:262-273`, the quarter method document still has six
standalone action tokens at four sites
(`docs/krk-quarter-method-audit.md:166,185-186,838,884`), including a two-sided
comparison without the two required generated PGNs.

Three intervening commit messages (`47e7bb4`, `251210a` and `1f9ec3b`) also
contain four uses of the prohibited ambiguous possessive, despite the binding
rule explicitly covering commit messages.

The new committed harness introduces additional hand-written action records at
`tests/evidence_harness.py:202-222,258-290` rather than deriving each case from
current output and mutating one field, contrary to both the binding rule and the
brief's description of the harness.  The new confinement packet describes all three
piece locations in prose at `docs/for-daniel-confinement-decision.md:39-44`
instead of identifying the following PGN start by FEN.  Its eight-start
controller-cost comparison at lines 102-110 gives starts and numerical outcomes
but no generated PGN for either side of each comparison.  The prohibited
ambiguous possessive also remains at `docs/krk-quarter-method-audit.md:838`,
`docs/krk-daniel-method-audit.md:369` and `src/bin/krk_daniel.rs:2390`.

The new closing packet adds another direct regression: line 26 describes all
three piece locations in prose, and lines 68-78 narrate specific alternative
actions and square-by-square comparisons outside the two complete PGNs.  The
PGN blocks themselves are complete; duplicating their concrete content in prose
still violates `CLAUDE.md:26-40`.  Its line 62 also says the audit gives up at
move 200, although the graph proves the cycle to a fixpoint; 200 full moves is
only the display cap.  The introducing commit message separately calls those
200 full moves 200 plies.  Generate fixtures from the binary, mutate only
the intended field, replace position prose with FEN, and keep concrete chess
actions inside the complete generated PGNs.

### P2-23 — The quarter-board “Every switch” audit is no longer exhaustive

`docs/krk-quarter-method-audit.md:669-691` claims to list every switch but omits
`QSETUPNEAR`, `QLTORD`, `QLLEG`, `QCONFINE=off`, `QWAITSEL`, `QCREATETIE` and
`QSHRINKTIE`, as well as the provenance-facing `QORD` variants.  The source
inventory at `src/bin/krk_daniel.rs:2439-2444` also omits both new tie controls.
The omissions include the largest action deltas in the document and controls
used in the claimed complete provenance audit.  Restore a generated complete
inventory or rename and scope the section so it does not claim exhaustiveness.

## Independently verified successes

The current action streams are byte-for-byte unchanged from Review 9.  The
following results come from fresh independent graph reconstruction rather than
trusting the proof-facing wrappers attacked above:

| check | quarter-board | half-board |
| --- | ---: | ---: |
| complete legal action records | 175,168 | 175,168 |
| action-stream SHA-256 | `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc` | `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c` |
| independent Black-response edges | 869,344 | 660,148 |
| resolved roots | 175,168 | 175,168 |
| illegal / capture / stalemate / unresolved | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| exact mean White turns | 21.18533065400073 | 16.373926744610888 |
| worst White turns | 32 | 33 |

Horizontal reflection, vertical reflection and 180-degree rotation each have
zero action-map covariance mismatches for both methods.  Fresh complete
`qrule` streams agree action-for-action with `allmoves` and sum exactly to the
root domain:

| quarter-board rule | count |
| --- | ---: |
| direct setup | 81,384 |
| L-route setup | 72,640 |
| shrink | 8,712 |
| cage creation | 5,964 |
| close in | 3,744 |
| mate in one | 1,512 |
| geometric Rule 6 | 664 |
| same line | 472 |
| Wait | 76 |

| half-board rule | count |
| --- | ---: |
| cage-now | 82,196 |
| tighten | 52,540 |
| march | 21,548 |
| Evade | 7,284 |
| entry4 | 4,944 |
| `q6` | 4,420 |
| Check | 1,008 |
| Pass | 1,008 |
| corner transfer | 220 |

The release build and native selftest pass; all seven Rust tests pass.  The
committed evidence harness reports 29/29 for the cases it contains.  Both
genuine official validators accept 400/400 records at longest 32 and 33,
respectively.  The graph now correctly distinguishes terminal mate from
terminal stalemate and
rejects every root left unresolved by induction; the
reconstructed histogram, mean, worst and over-fifty fields agree with the
genuine reports; and the positive replay checks named White actions, longest
Black replies and root lengths when the graph is complete.

I also retested the graph fix independently on a controlled legal two-root
cycle derived from the genuine map.  Closure classified 65 roots bad, covering
all 175,168 roots together with the valued set, and the default positive PGN
wrapper rejected the record with no artifact.  That confirms the default fix;
P1-1 is the narrower residual path opened only by `--allow-nomate`.

The substantive response measurements I independently confirmed include:

- quarter Rule 6: 664 = 536 real-cage + 120 blocked-wall + 8 inside-strip
  roots; `QCONFINE=off` changes 92 (4 + 88 + 0), stays universal, mean 21.195;
- the extension-only confinement comparator changes 88 actions, stays
  universal, has exact mean 21.195241139934236 and worst 32;
- `QCREATETIE=0` and `QSHRINKTIE=0` change 928 and 1,000 actions respectively,
  both remain universal at means 21.215 and 21.235 and worst 32;
- `QLROUTE=via` remains universal at mean 21.010 and worst 32, but still depends
  on both audit-authored fallback orders in 2,820 outputs;
- Daniel-only closing changes 324 actions, leaves 112 choices undetermined and
  produces exactly 103,578 loops, for 40.8693% conversion;
- `QTIGHTTB=0` changes 6,916 half-board actions and remains universal at exact
  mean 16.382649799050053 and worst 33;
- the five published rook-support exceptions sum to 74,816 exactly;
- strict Wait selection leaves 12 no-action roots whose 52 legal king actions
  split into 16 stalemates and 36 rook exposures;
- shipped half-board `q6` has 4,420/4,420 genuinely attacked desired squares;
- the four half-board inactive clauses still change zero actions;
- corner transfer fires 220 times, preempts an available composed cage in 208,
  has a king-protected candidate in 80, and creates zero composed half-board
  cages.

No executable shipped-policy regression or new chess failure was found.  The
remaining work is to make the written methods, provenance, controls and proof
artifacts as exact as the two unchanged policies.
