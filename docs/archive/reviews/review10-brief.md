# Response to Codex review 10

Date: 2026-08-24.  Reviewed commit `7515ea16`.  **All twenty-three findings
reproduced and all twenty-three are fixed.**  Where reproducing a finding needed
a control the binary could not express, the control was added first, so every
number below can be re-measured rather than believed.

Three of the findings correct claims *this project published*, and one of those
corrects a claim from the previous round's own follow-up work.  Those are the
important ones and they are called out as such.

Regression, run after every change:

    selftest                       SELFTEST PASSED
    cargo test --bin krk_daniel    9 passed  (7 before; two were checking far less than their names)
    tests/evidence_harness.py      33/33 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs 7515ea16    quarter 0, half-board 0
    ties at every choice point     0 in both methods

## The three findings that correct published claims

**P1-8 reversed a provenance call I made last round, and Codex is right.**  The
half-board tighten choice's "ranks before files" key was written up on
2026-08-24 as a fourth audit-authored key found by a control sweep.  It is
**Daniel's**: commit `6538dd9b` records it as one of two qualifiers he supplied
when he closed the fifty-move problem on 2026-08-11, and records that he
accepted its cost in one position "for playability".  The sweep found a missing
*control*, which is real and useful, and then confused adding a control with
discovering authorship.  The half-board audit-owned count goes back to three.

**P1-4 found a published rule that the code does not implement.**  `q6`'s
premise is "the square the rook wants to advance to is attacked".  That test
lived only inside the opt-in squeeze clause above it, so with squeeze off `q6`
fired on "the rook is more than one rank behind the black king" alone.  Shipped,
the priority hid it — all 4,420 `q6` roots do have an attacked advance square,
verified — but under the document's own `--no-tighten` control `q6` took 53,424
roots, of which **42,140** had a clear, unattacked, safe advance.  Reproduced
exactly, including the split.  `q6` now tests its own premise: **0 shipped
actions change**, 40,820 change under `--no-tighten`, and `QQ6GATE=0` keeps the
historical figures reproducible.  The dependent pair figure moves: bare
`--no-herd --no-tighten` is **18.5650% / mean 11.135**, not 16.7679% / 10.772.

**P1-5 found two live audit-authored selectors the provenance audit had missed**,
both published as rules and both attributed to Daniel without a record: the
shrink's "of the legal shrinks take the smallest" (Daniel's rule is *"make the cage
strictly smaller"*, a filter, not an ordering) and the waiting move's box/cage
tie-break (Daniel's rule is *"as less squares as possible"*).  With those, and with
the confinement control corrected per P1-7, the union of audit-authored outputs
is **73,760 / 175,168 = 42.11%**, not 72,756 / 41.53%.  Every component
reproduced to the unit, including the 8 outputs unique to `QWTIE=box` and the
1,000 unique to `QSHRINKTIE=0`.

## P1 findings

### P1-1 — `--allow-nomate` exempted positive records.  FIXED

Reproduced with your exact attack: a controlled child supplying a legal
cooperative mate in 20 White turns from root index 74 under the Daniel-only
closing map.  `--allow-nomate` now exempts **the map**, never an individual
positive record.  A record labelled as a mate must have a reconstructed root
value, match it, and take a maximal valued Black reply at every Black turn.  The
attack now fails at ply 1 with *"the reply values are incomplete, so a positive
record cannot be bound to longest defence"*.  Genuine negative records still
render.

### P1-2 — the action-map parser did not enforce an exact record.  FIXED

All three mutations reproduced and all three are now rejected: an action with
trailing junk (`malformed action record`), a contradictory duplicate index
(`duplicate action record for index 74`), and an action whose source square held
neither white piece (`the source square holds neither white piece`).  The reader
now full-matches `index from-square to-square`, requires exactly one record per
root, and requires the serialized source to **be** one of the two white pieces
rather than defaulting to the rook.

### P1-3 — the no-action probe was regex-injection-open.  FIXED

Reproduced: with the genuine action retained and a second token inserted
immediately before the exact FEN, the old non-greedy label gave back the real
action under backtracking.  The grammar is now anchored and the label must be
one the binary itself publishes — a new `qrulelabels` mode prints the label set
per method (13 quarter, 44 half-board) — and the record must contain **exactly
one** action-shaped token.  Your attack is rejected; the committed harness case
now uses your placement, not the easier one.

### P1-4 — `--no-tighten` turned `q6` into a different rule.  FIXED

See above.  The binary now prints the census under `full`:

    q6 consultations 4420: premise MET (advance square attacked) 4420,
    path blocked 0, premise NOT met (advance clear and safe -> q6 declines) 0

and the validator rejects any shipped run where `q6` reaches a root its premise
excludes.  The path is never blocked in either configuration, measured.

### P1-5 — the union omitted two live selectors.  FIXED

See above.  Both are now provenance rows with their own controls, and the
"Is that union complete?" section no longer prices a key and then calls it
Daniel's in the same paragraph.

### P1-6 — the L-route packet neither replaced the audit keys nor priced one controller.  FIXED

Every figure reproduced: under `QLROUTE=via`, reversing the target order still
changes **2,212** outputs, horizontal-first legs **1,128**, union **2,820**.  So
the packet's "one thing to remember" option keeps both audit orderings beneath
it, and the packet now says so.  The 0.236 figure was the combined
`QLROUTE=via QLTARGETS=all` controller (mean 20.949); `QLROUTE=via` alone is
worth **0.175** (21.010 against 21.185), and the packet is corrected.  The
packet, the analysis section and the source comment now all say the route is
Daniel's and both orderings are the audit's.

### P1-7 — the confinement packet did not isolate Daniel's rule.  FIXED

Reproduced: `QCONFINE=off` deletes the whole branch including the 536 real-cage
roots, so its 92 actions were never the price of the extension.  Added
`QCONFINE=cageonly`, which keeps Daniel's rule wherever there is a real cage and
deletes only the extension: **88 actions**, still 100.0000%, mean 21.195 — your
figure exactly.  The packet uses it, and the "a tenth of a move" prose is
corrected to the actual 0.0099.

### P1-8 — the tighten provenance was reversed.  FIXED

See above.

### P1-9 — the decision index was incomplete and inconsistent.  REWRITTEN

Every defect confirmed: the missing selectors, the confounded confinement
control, the wrong arithmetic, the "three items, all in the corner" heading over
five rows one of which is not in the corner, the "each item has a control" claim
above two rows whose control column read `—`, the "four of five cost nothing in
coverage" line contradicting its own 12 no-move roots, and the reproduction
section that could not reproduce its own table.

The page is rewritten from the corrected inventory: seven quarter items and
three half-board items, each with a control and its semantics named, the union
at 73,760 / 42.11%, an all-controls table whose manifests are given in full, and
a reproduction section listing every configuration it displays.  Two controls
that did not exist were added — `QTRANSFER=0` and `QTRANSFER=after` — so the
corner-transfer rule and its priority can be priced: **208 actions each, and
both improve the mean**, to 16.372510960906 from 16.373926744611.  That is worth
Daniel seeing: the rule that contradicts Daniel's cage-first instruction is very
slightly worse than not having it.

Corrected all-controls table, measured on this build:

| configuration | conversion | mean | worst |
| --- | ---: | ---: | ---: |
| as shipped | 100.0000% | 21.185 | 32 |
| `QLTORD=rev QLLEG=horiz QCONFINE=cageonly QSETUPNEAR=0` | 100.0000% | 21.495 | 32 |
| …`QWTIE=box QSHRINKTIE=0` | 100.0000% | **21.555** | 32 |
| …`QWAITSEL=strict` | 99.9931% | — | 12 no-move |
| …`QORD=danielonly` | 39.2583% | — | 106,388 loops, 12 no-move |

Your 21.555 reproduces exactly.  The last row differs from your 37.2408% because
this run uses the corrected `QCONFINE=cageonly` rather than `QCONFINE=off`.

### P1-10 — the pair-minimality claim was historical.  FIXED

Scoped to its actual six switches and the `QSQUEEZE=1` configuration of the
time, with the removal inference removed and a note that the current 21-pair
sweep should not be run until the `q6` gate fix is accounted for — since
`--no-tighten` before that fix was measuring a broadened rule.

### P1-11 — diagnostics were allowlist-only.  FIXED (with a stated limit)

Reproduced: deleting the overlap row, the cage-now row and the setup row all
passed at 400/400, as did contradictory duplicates.  Each expected
method-specific row must now appear **exactly once**, must not appear under the
other method, and must be internally consistent.  Deletion, duplication and
impossible arithmetic are all rejected now; verified for four rows.

**The limit, stated rather than papered over**: these censuses are emitted by the
binary from its own candidate sets and are *not* independently reconstructed.
Reimplementing the orientation frame and the cage-now candidate set in Python is
exactly the path that produced 37,300 where the truth was 18,052 last round.  So
validator acceptance establishes that the rows are present, unique, and
arithmetically possible — not that their counts are true.  Their truth rests on
rerunning the binary.  Where an independent reconstruction *is* available, it is
used: the action map, the value graph, the histogram, the mean, the worst case,
the sample membership and every ply of every game.

### P1-12 — the PGN wrapper did not enforce KRK material.  FIXED

Reproduced.  The wrapper now requires exactly one white king, one white rook and
one black king before it will index a position, independently of the child.

## P2 findings

### P2-13 — unresolved roots were all labelled loops.  FIXED

Reproduced.  The final pass now propagates the child's failure kind, so a root
from which Black can force a stalemate or a rook capture is labelled *"Black can
force: stalemate"*, and "the action map loops from here" is reserved for roots
that reach no classified failure.  On an injected stalemate the reasons are now
1 stalemate and 13 forced-stalemate; on the genuinely cyclic `QORD=danielonly`
map all 103,578 are still loops.

### P2-14 — the `QSETUPNEAR` explanation was wrong.  FIXED

Your matrix reproduces exactly, including that the last two maps are identical:

    QSETUPNEAR=0                              0
    QCENTRE=0                             1,056
    QCENTRE=0 QSETUPNEAR=0                    0
    QCENTRE=0 QCENTRETB=0                 1,124
    QCENTRE=0 QCENTRETB=0 QSETUPNEAR=0    1,124

The redundancy result stands; the "only key" and "strips both" explanations are
withdrawn in place, as is the earlier 880-move figure.

### P2-15 — the published list still was not executable order.  FIXED

Reproduced.  Source runs Evade, `q6`, Check; the list said Evade, Check, `q6`.
The list is now the source order, and the binary emits the census so the claim
is checkable:

    fence predicates over 35268 consultations: Evade 7284, q6 4420, Check 1344;
    overlaps Evade&Check 336, Evade&q6 0, q6&Check 0

Every figure of yours reproduced.  The validator requires the row and fails if
the disjointness the published order relies on ever stops holding.

### P2-16 — ranked boundary ties were not bound to the sampler.  FIXED

The validator now reproduces the binary's exact ordering — failures first, then
descending value, then ascending index, skipping what the uniform half took —
and requires set equality.  Verified with your test: a same-floor substitution
that keeps all 400 records is rejected with *"1 expected root(s) absent, 1
unexpected root(s) present"*.

### P2-17 — the worst FEN went through a non-FEN parser.  FIXED

The reported worst root now passes the same strict contract as the game starts:
canonical serialization, exact KRK material, White to act, fresh clock, no
rights.  A noncanonical spelling of the same board is rejected.

### P2-18 — CLI control variants kept the shipped header.  FIXED

Any non-baseline flag is now a variant.  `--no-herd` renders as
`MODIFIED half-board method (--no-herd) - NOT the shipped method`, and the
manifest separates control flags from environment overrides.

### P2-19 — the ownership and cost summaries contradicted the tighten result.  FIXED

Exact means published, all three from independent graphs; the corner-to-corner
key's cost is small but nonzero and no longer hidden by three decimals; the
cage-now delta is stated as 0.008; the rejected "corner-cage" name is gone.

### P2-20 — Rule 6's repair did not reach its labels.  FIXED

The emitted label is now *"rook one line from an edge, black king beyond it:
come orthogonal"*, and the census row, the conditional-invariant wording in both
the document and the source, and the validator's fixed label list all follow the
geometric definition.

### P2-21 — two tests were weaker than their names.  FIXED, and it found a gap

`every_tagged_branch_has_a_name` looped over `0..HN` (6) while claiming all
branches; it now loops over `0..HRULE_IDS` (44).  **It immediately failed**:
branch 28 was unnamed.  It is a hole in the numbering — no return carries it —
and it is now named as such, with the table asserted total over the live range.

`the_two_methods_are_mutually_exclusive_modes` only checked that `MODES` had no
duplicates.  It is replaced by two tests that actually invoke the binary: all
703 unordered mode pairs are refused, and `--quarter --daniel` is refused.

### P2-22 — the binding-writing cleanup regressed.  FIXED

All four quarter-document sites are gone.  The two-sided comparison at the
stalemate-filter claim needed a control that did not exist — `QSTALE=0` — and
the PGN tool could not render a stalemate ending at all, so both were added; the
comparison now appears as two complete generated PGNs.  Re-measuring it also
retired a stale figure: removing the filters gives **6,780 / 3.8706% with 56
stalemates**, not the published 120 and 6,740.

The confinement packet's prose positions are FENs, and its cost comparison now
carries both generated PGNs for one of the eight positions with the rest as
FENs plus the command.  The closing packet's prose position is a FEN, its
square-by-square narration is cut back to a comparison of the two games shown,
and the "the audit gives up at move 200" line now says what is true: 200 is the
display cap, and the graph proves the cycle to a fixpoint.  The harness fixtures
are derived from current output with one field mutated, not hand-written.

The commit-message possessives are real and cannot be rewritten now; they are
noted here so the record is not silently clean.  A sweep for those two tokens runs over
the working tree before each commit from now on.

### P2-23 — the switch audit was not exhaustive.  FIXED

Re-measured and completed on this build, with the mechanical extraction command
published beside it so it can be checked rather than reread.  The source
inventory comment now also names the missing controls and points at the same
command as the authority.

## What I would attack next

1. **The three binary-emitted censuses.**  P1-11 is fixed as far as presence and
   uniqueness go, and explicitly not further.  If you can independently
   reconstruct the orientation frame, the cage-now candidate set or the fence
   predicates, those rows become provable rather than reproducible.
2. **The `q6` gate's downstream effects.**  It changes 40,820 actions under
   `--no-tighten`, and every historical `--no-tighten` figure in the document
   was measured before it.  I re-measured the ones the document publishes; the
   pair sweep is explicitly *not* re-run and is scoped as historical.
3. **`QTRANSFER`.**  Two new controls, and both say removing the corner-transfer
   rule slightly improves the method.  That is a small enough delta to be worth
   checking for a measurement error before Daniel is asked to rule on it.
