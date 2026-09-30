# For Daniel: everything waiting on your ruling, in one place

> **2026-09-06: the half-board method changed** (rule 44, mate in one, added
> per your instruction) — mean moved from 16.373 to 16.322. The half-board
> mean figures quoted below (16.3725, 16.3739, 16.3814, 16.3744) are all
> measured against the PREVIOUS method and have not been re-run; read them as
> historical until a row here says otherwise, same as
> `docs/krk-daniel-method-audit.md`.

Both methods mate from all 175,168 legal positions and neither needs a decision
from you to keep doing so. What is waiting is **provenance**: places where the
audit chose something you never stated, and the standing goal is a method that
is yours.

**How firm the attributions below are — weaker than any earlier version of this
page said.** The row-by-row search of the history now lives in
[docs/provenance-ledger.md](provenance-ledger.md), and it is the only place a
provenance count in this project comes from.  It has searched **15 atomic
claims** — 8 yours, 0 unresolved, 7 claimed-not-established — and of the seven
quarter-board items below **not one is established as the audit's**.  Naming
each by its ledger claim:

- **claimed, not established** — a record claims it for the audit and nothing
  settles it — is now the verdict on **all seven**: `MANHATTAN-CLOSING-KEY`,
  `SETUP-NEAR-ROOK-TIEBREAK`, `L-ROUTE-SIDE-ORDER`,
  `SHRINK-SMALLEST-CAGE-ORDER`, `WAITING-BOX-CAGE-TIEBREAK`,
  `CONFINEMENT-ENTRY-WIDENING` and `WAIT-UNRESTRICTED-SELECTOR`.

  Five of those were filed `unresolved` until 2026-08-28, on the reading that
  no record claimed them either way.  That was wrong: this project's own
  documents claim every one of them for the audit — `d675fb5` for the L-route
  side order, `5738b51` for the shrink key, the waiting tie-break, the
  confinement widening and Wait's second way in, `c82c6ba` for the widening
  again, `47e7bb4` for the closing key.  Those are claims, and under the
  ledger's rule a claim this project makes about its own work is the thing
  under test, not evidence for it.  **Nothing is upgraded to established
  ownership by this correction** — the record is simply filed where it belongs,
  and `unresolved` is now empty;
- **yours outright**, which narrows two items below: `182cbd4a` credits
  `CONFINEMENT-RULE` to you, so item four is only about the widening; and
  `977683cc` records `WAIT-FALLTHROUGH` as dictated, so item six is about the
  *selector*, not the path.

An earlier version of this paragraph said "13 rows" and "3 unresolved, 2
claimed-not-established".  That count double-counted the confinement rule and
bundled the side-order claim inside another row, so it was not recoverable from
the ledger's own records; the ledger now carries one row per atomic claim and
the harness recomputes these three numbers from them.

Any row of the audits' tables that the ledger has not searched is **claimed, not
established** and is labelled that way — no owner is assigned to it, and no
count is published over those tables.  Four attributions have already been
reversed. The measurements are exact; the ownership labels are this audit's
reading of dictation notes, and if one looks wrong to you, saying so is worth
more than any measurement here.

**Every action-changing control now also has a line you can play**, in
[for-daniel-decision-lines.md](for-daniel-decision-lines.md): a position where
the shipped method and the control differ, and **both complete games** from it,
pasteable straight into Lichess.  Until today this page was numbers and no
moves, which is exactly what it should never have been.

*Coverage, exactly:* this page has **ten decisions and eleven controls**, and
that file covers **ten of the eleven controls over nine of the ten decisions**.
The corner-transfer decision carries two controls and so appears twice there.
The one gap is the setup's nearest-the-rook key, and it **cannot** be filled:
`QSETUPNEAR=0` changes **0** of 175,168 actions, so no position exists where
the two differ.  An earlier version of this paragraph promised a line for
"every item"; for that item the promise was impossible and is withdrawn.

Three things are visible in those lines that no number here said:

- the shrink's smallest-cage key is worth **seven moves** at
  `8/8/8/8/8/k7/3R4/2K5 w - - 0 1` (mate in 12 against 19), and the
  confinement widening **fifteen** at `8/8/8/k7/8/8/1K6/1R6 w - - 0 1`
  (10 against 25);
- the waiting move's tie-break changes the move and costs **nothing** at
  `8/8/8/8/8/8/1R6/k1K5 w - - 0 1` — both sides mate in 14.  Which move each
  plays is in that file, in two complete games; naming them here, outside a
  PGN, is what the binding rule forbids;
- and at `8/8/8/8/2k5/8/8/K2R4 w - - 0 1` your keys on the cage-now choice are
  **one move worse** than the accident they replaced (32 against 31), even
  though they are better averaged over all 175,168 roots.

Nothing below is changed until you say so. **Every item now has a control**, so
whichever way you rule the result is measured the same day — and each control's
semantics is named, because a control that *substitutes* a different key proves
something weaker than one that *deletes*.

## The quarter-board method — seven items

*(No item below is labelled with an owner the ledger has not established.  Each
carries the ledger's verdict — **yours** or **claimed, not established**; the
ledger currently has no `unresolved` rows at all — and the note above says
which is which.)*

> **RE-MEASURED 2026-09-30, and four of the six figures below had moved.**  The
> table as it stood was measured before the rulings of 2026-08-29, which changed
> the shipped defaults, so several controls now mean something different or
> nothing at all.  Both columns are given: what this page said, and what the
> current build does.  Every row is one `krk_daniel --quarter full` and one
> `allmoves` diff against the shipped action map, on the build at this commit.

| what | control | semantics | it moved (published) | it moves NOW | conversion NOW | mean NOW |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| [the closing rule's second key](for-daniel-closing-key-decision.md) | `QORD=danielonly` | substitution | 324, conversion 40.8693% | **1,040** | **100.0000%** | 21.409 |
| the shrink's smallest-cage ordering | `QSHRINKTIE=0` | deletion | 1,000 | **2,512** | 100.0000% | 21.127 |
| [the L route's side-to-side ordering](for-daniel-l-route-decision.md) | `QLSIDE=rev` | substitution, isolated | 980 | 980 | 100.0000% | 21.013 |
| [the confinement rule's entry test](for-daniel-confinement-decision.md) | `QCONFINE=widened` | restores the widening Daniel ruled out | 88 (as `=cageonly`) | **8** | 100.0000% | 21.006 |
| the waiting move's box/cage tie-break | `QWTIE=box` | deletion | 20 | **4** | 100.0000% | 21.006 |
| Wait's no-admissible-move path | `QWAITSEL=strict` | deletion | 12 roots with no move | 12 | 99.9931% | 21.006 |

**The one that matters: the closing key is no longer load-bearing for
conversion.**  This page told you it was the item to read first and that without
it the method loops from over half the board.  On this build **every** ordering
the program offers mates from all 175,168 positions:

| ordering | conversion | mean | close-in choices left undetermined |
| --- | ---: | ---: | ---: |
| Manhattan, then the rank tie-break — **as shipped** | 100.0000% | 21.006 | **0** of 3,928 |
| `QORD=danielonly` — Chebyshev, then opposition (your stated ordering) | 100.0000% | 21.409 | 800 |
| `QORD=danielraw` — the same with no tie-break | 100.0000% | 21.359 | 1,120 |
| `QORD=manhpure` — Manhattan with no tie-break | 100.0000% | 21.020 | 1,600 |
| `QORD=manh` | 100.0000% | 21.211 | — |
| `QORD=opp` | 100.0000% | 21.592 | — |

What the shipped key buys is **executability, not conversion**: it leaves 0 of
the 3,928 close-in choices undetermined, where your stated ordering leaves 800 to
whatever order the program generates moves in.  The 40.8693% figure could not be
reproduced by any configuration tried — `QORD=danielonly` alone, with
`QCENTRETB=1`, with `QCONFINE=widened`, with both, and with `QKINGCAGE=0` all
convert 100.0000% — so it is retracted rather than explained.

**And it is now measured, so this is no longer a decision about the win.**  Built
2026-09-30 as `krk_multi quarter-free`: every move the deciding rule's keys leave
equal is allowed, and all of them must mate against every defence.  The control
`QFREEALL=1`, which declares every legal move allowed, reads 0/175,168, so the
fixpoint can report failure.

| ordering | free choices | conversion | mean | worst |
| --- | ---: | ---: | ---: | ---: |
| Manhattan, then the rank tie-break — as shipped | 0 | 100.0000% | 21.006 | 32 |
| `QORD=danielonly` — your stated ordering | 800 | 100.0000% | 21.607 | 34 |
| `QORD=danielraw` — the same with no tie-break | 1,120 | 100.0000% | 21.612 | 34 |
| `QORD=manhpure` — Manhattan with no tie-break | 1,600 | 100.0000% | 21.251 | 32 |

**Your stated ordering is complete.**  Whichever of the two tied moves you play in
each of those 800 positions, the method mates from all 175,168.  It costs 0.601
moves per game and two moves in the worst case, and nothing in coverage.

**And the ruling you withdrew on 2026-08-29 was sound.**  "The closing key is
Manhattan" alone was withdrawn the same day because it left 1,600 close-in choices
undetermined.  They need no settling: 100.0000%, mean 21.251, **worst 32, the same
as shipped**, for 0.245 moves per game — and the closing rule loses its tie-break
entirely.  That is the smallest version of this rule that has been measured, and
it is yours.

## And the second question, measured the same day

**CORRECTION, same day.**  An earlier version of this section said "all six of the
keys recorded as claimed but not established can go".  That was wrong: the set
measured was six TIE-BREAK keys, only three of which are on the ledger, and it
included two of your own (the rank tie-break of 2026-08-16 and the setup's centre
key) plus one on no ledger row (cage creation's smallest-cage key).  The
measurements below are unchanged; the label was false and is withdrawn.

### The ledger's seven, each with the control that prices it

| ledger claim | control | free choices | conversion | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: |
| `MANHATTAN-CLOSING-KEY` | `QORD=manhpure` | 1,600 | 100.0000% | 21.251 | 32 |
| `SETUP-NEAR-ROOK-TIEBREAK` | `QSETUPNEAR=0` | 1,760 | 100.0000% | 21.018 | 32 |
| `SHRINK-SMALLEST-CAGE-ORDER` | `QSHRINKTIE=0` | 2,512 | 100.0000% | 21.127 | 32 |
| `WAITING-BOX-CAGE-TIEBREAK` | `QWTIE=box` | 36 | 100.0000% | 21.006 | 32 |
| **those four together** | | **5,908** | **100.0000%** | **21.374** | **32** |
| `CONFINEMENT-ENTRY-WIDENING` | `QCONFINE=widened` | 0 | 100.0000% | 21.006 | 32 |
| `WAIT-UNRESTRICTED-SELECTOR` | `QWAITSEL=strict` | 0 | **99.9931%** | — | 12 roots, no move |
| `L-ROUTE-SIDE-ORDER` | `QLSIDE=rev` | 0 | 100.0000% | 21.013 | 32 |

**Four of the seven can be dropped**: 5,908 free choices, 100.0000%, the same
worst case of 32, for 0.368 moves per game.  Whichever allowed move you play in
each of those 5,908 positions, the method mates from all 175,168.

**Two are not tie-breaks, so reading them loosely means nothing.**  The
confinement widening changes the rule's REACH, not a choice inside it.  Wait's
unrestricted selector is a second way INTO the rule, and deleting it leaves 12
roots with no move at all — still the only item on this page that costs coverage.

**One cannot be measured read loosely at all.**  `QLSIDE=rev` only REVERSES the L
route's two side squares; no control says "either side is allowed".  So
`L-ROUTE-SIDE-ORDER` has no figure for the free reading, and the reversal's 0 free
choices is not an answer to the question.  That is a gap in the controls, and it
needs a control before it needs a ruling.

### And separately: every tie-break key in the method

Six keys, three of them yours, dropped together: **12,512 free choices,
100.0000%, mean 21.678, worst 32** — 0.672 moves per game over the tightest
reading, the same worst case, and no tie-break key left in the method at all.
The rows are in
[krk-quarter-board-method.md](krk-quarter-board-method.md).

The control for all of it: `QFREEALL=1` declares every legal move allowed and
reads 0/175,168, so the fixpoint can report failure.

## RULED 2026-09-30: drop every key that can be dropped

Daniel: *"drop the ones which can be dropped."*  Seven keys are out.

    QRANK        the tie-break itself - no "along the rank rather than the file"
                 anywhere in the method
    QCENTRE      the setup's centre key
    QSETUPNEAR   the setup's nearest-the-rook key; with the centre key gone too,
                 the setup's key is the cage size and nothing else
    QSHRINKTIE   the shrink's smallest-cage ordering - any shrinking move
    QCREATETIE   cage creation's smallest-cage ordering - any cage
    QWTIE        the waiting move's cage term
    QORD         the closing rule's tie-break - Manhattan and nothing after it

**The method as ruled: 100.0000% of 175,168, mean 21.678 White moves, worst 32.**
12,512 positions offer more than one allowed move, twelve in the widest case, and
every one of those choices is free — whichever allowed move is played, the method
still mates against every defence.  Cost over the tightest reading: **0.672 moves
per game and nothing else.**  The same worst case, the same conversion.

`krk_multi quarter-free` is the audit and now reads the ruled method by default;
`QRULED=0` audits the tight reading, so the ruling itself stays measurable.  The
shipped `krk_daniel --quarter` is untouched and still plays the tight reading, which
is the precedent the half-board method set.

**Three of the ledger's seven are NOT dropped, and none of them by choice:**

- `CONFINEMENT-ENTRY-WIDENING` changes a rule's REACH, not a choice inside it —
  there is nothing to free.  Restoring it (`QCONFINE=widened`) costs nothing.
- `WAIT-UNRESTRICTED-SELECTOR` is a second way INTO the waiting move.  Deleting it
  leaves 12 roots with no move at all (99.9931%), so it is the one item that costs
  coverage and it needs a rule of its own before it can go.
- `L-ROUTE-SIDE-ORDER` has **no control that can express the free reading**.
  `QLSIDE=rev` only reverses the two side squares and frees nothing.  Dropping a
  key that has never been priced is not what the ruling says, so it stays until a
  control exists.  That is the next piece of work here.

## So what is left for you

1. **The L route's side order** needs a control before it needs a ruling — see
   above.  It is the only key the ruling could not reach.
2. **Whether any rule should be read looser than its stated keys.**  The ruling
   dropped every key that could be dropped; it did not widen a rule beyond its
   keys.  "Any cage at all", "any safe square along the line" — those are yours to
   state, and then they can be measured.
3. **The naming convention** for this method's rules, still numbered while the
   half-board method's are named and grouped.
4. **The four decision packets**, whose prose is from before 2026-08-29 and whose
   control pairings now say the wrong thing.
