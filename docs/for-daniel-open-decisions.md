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

## And the answer to the second question, measured the same day

You do not have to pick which keys to free one at a time.  **All six can go.**
Each row drops one key and takes every move the remaining keys leave equal as
free, with all of them required to mate against every defence:

| the rule read loosely | control | free choices | widest | conversion | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **as it stands** | — | 0 | — | 100.0000% | 21.006 | 32 |
| any move the other keys leave equal, not the one along the rank | `QRANK=0` | 1,824 | 2 | 100.0000% | 21.251 | 32 |
| shrink: **any** shrinking move | `QSHRINKTIE=0` | 2,512 | 2 | 100.0000% | 21.127 | 32 |
| cage creation: **any** cage | `QCREATETIE=0` | 832 | 2 | 100.0000% | 21.063 | 32 |
| setup: drop "nearest to where the rook stands" | `QSETUPNEAR=0` | 1,760 | 2 | 100.0000% | 21.018 | 32 |
| waiting move: drop the cage term | `QWTIE=box` | 36 | **7** | 100.0000% | 21.006 | 32 |
| closing rule: Manhattan, no tie-break | `QORD=manhpure` | 1,600 | 2 | 100.0000% | 21.251 | 32 |
| **all six at once** | all of the above | **12,512** | **12** | **100.0000%** | **21.678** | **32** |

With all six dropped the method offers more than one move in 12,512 positions,
twelve of them in the widest case, and mates from all 175,168 whichever allowed
move is played — **0.672 moves per game over the tightest reading, and the same
worst case, 32**.

Six keys nobody established as yours, and the method does not need any of them.

One row is NOT free and is the only one: `QWAITSEL=strict` deletes the waiting
move's second way in and leaves 12 roots with no move at all, 99.9931%.  And
`QCENTRE=0` is a substitution, not a loosening — it replaces the setup's centre
key with the near key, 0 free choices, mean 21.017.

## So what is left for you

1. **Do the six keys go?**  Dropping all of them costs 0.672 moves per game and
   nothing in coverage or worst case.  That is the smallest version of this method
   that has been measured.
2. **Which closing ordering**, if the six do not all go together — the shipped
   Manhattan-plus-rank (0 free), Manhattan alone (1,600 free, +0.245, same worst
   case), or your Chebyshev-and-opposition (800 free, +0.601, worst 34).
3. **The naming convention** for this method's rules, which are still numbered
   while the half-board method's are named and grouped.
4. **The four decision packets**, whose prose is from before 2026-08-29 and whose
   control pairings now say the wrong thing; re-pairing them changes which control
   each packet is about, which is yours to decide.

**Two more retractions, both measured above.**  The confinement widening is
recorded here and in
[for-daniel-confinement-decision.md](for-daniel-confinement-decision.md) as worth
fifteen moves at `8/8/8/k7/8/8/1K6/1R6 w - - 0 1` (10 against 25); on this build
the shipped method and the widened one play the SAME game from that root, 12
White moves.  And `QCONFINE=cageonly` is now the shipped DEFAULT, so it is no
longer a control at all — `QCONFINE=widened` is the one that moves anything.  The
decision packets that pair a shipped game with a control game have not been
re-paired for any of this; their PGNs are regenerated from the current build and
are correct, but the prose figures around them are from before 2026-08-29.

A seventh key attributed to the audit — again claimed, not established — the
setup's nearest-the-rook tie-break,
**separates 1,760 decisions and changes 0 baseline actions** (`QSETUPNEAR=0`).
Those are two different measurements: it takes part in 1,760 choices, and
another of your keys happens to pick the same square in every one.  It still
carries an authorship question, even though dropping it moves nothing today.

Throwing all six controls **at once** changes **2,346 of 175,168 actions**.  The
union of the six controls thrown **one at a time** is **2,412** — the two differ
because 80 roots from the individual union are suppressed when the controls
combine, and 14 new ones appear.

That is an *action-delta* figure and it is deliberately not called "the size of
the method that is not yours" any more. A control's delta is suppressed wherever
one of your own keys independently picks the same move — the shrink key changes
1,000 actions but distinguishes candidates in 2,512 decisions, and the setup key
changes 0 actions while separating 1,760. How much of the method is yours is
answered by [the ledger](provenance-ledger.md) under its settlement rule — a
commit that *credits* or *ratifies* a person — not by these deltas, and not by
an introducing commit on its own.  (An earlier version of this sentence said
"answered by the introducing commits", which contradicts the standard stated
at the end of this page.)

**This number has been wrong three times, always too large, and the last time
badly.** It was 76,276 / 43.54% (summed consultation counts), then 72,756 /
41.53% (two selectors missing, confounded confinement control), then 73,760 /
42.11% — which counted the L route's target ordinal and vertical-first leg as
the audit's. They are **yours**: commit `977683cc` records both as dictated, and
`9b6b2734` repeats it. Only the choice *between the two side squares* is
unrecorded, and that key alone is 980 outputs. The method is far more yours than
the last two versions of this page said.

### What handing the quarter-board method back to your stated rules would cost

Every row measured on this build. The manifests are complete: each row is the
row above it plus the named switches, all on `--quarter full`.

**Re-measured 2026-09-30.**  `QCONFINE=cageonly` is dropped from the rows because
it is now the default and changes nothing.

| configuration | conversion | mean | published mean |
| --- | ---: | ---: | ---: |
| **as shipped** | **100.0000%** | **21.006** | 21.185 |
| `QLSIDE=rev QSETUPNEAR=0` | 100.0000% | 21.013 | 21.203 |
| …`QWTIE=box QSHRINKTIE=0` | 100.0000% | 21.135 | 21.253 |
| …`QWAITSEL=strict` | 99.9931% | 21.136, 12 roots with no move | — |
| …`QORD=danielonly` | 99.9931% | 21.555, 12 roots with no move | 40.5565% |

So **handing the quarter method back to your stated rules costs 0.549 moves per
game and twelve roots** — not a collapse to 40%.  The twelve roots are Wait's
second way in and nothing else; every other control is free in coverage.  Four of
the six cost 0.129 moves between them.

Two honest qualifications, both changed by the re-measurement. Wait's path is
still not free: deleting it leaves 12 roots with no move at all, so something must
cover them — the question is only whether that something is your waiting move or a
rule of your own. But the closing key is **no longer load-bearing for
conversion**: it costs 0.403 moves per game and 800 undetermined close-in choices,
not the board. So of the six, five are free in coverage, one costs 12 roots, and
the sixth costs moves and determinacy rather than the win.

No row here is a literal "handback" either, because two of the six controls are
substitutions: some ordering has to exist, so they price how much rides on
*whichever* ordering is shipped rather than what the method would do without any
choice.  Who chose that ordering is the ledger's question, not this table's.

### Wait's second way in — 12 roots

Your waiting move is the mate in two: *"as less squares as possible, so one move
back, and then next move is mate."* A second way to reach it exists — when the
king has **no admissible move at all** — and who added it is **claimed, not established**
(`WAIT-UNRESTRICTED-SELECTOR`; the fallthrough itself is yours, dictated in
`977683cc`). Those 12 roots do have legal
king moves, 52 between them, but every one either stalemates (16) or exposes the
rook (36), so none survives the method's own constraints. The audit's opinion:
this is bookkeeping rather than a second rule, and folding it into your Wait as
"…or when nothing else is playable" is the smallest honest statement.

### The setup's nearest-the-rook key — still yours to rule on

Listed because it still needs a ruling even though throwing its control moves
nothing.  Redundancy in today's action map is not authorship: the key takes part
in 1,760 decisions, and another of your keys happens to choose the same square in
every one.  If your rule changes, or another key does, this one starts deciding.
An earlier version of this page headed the section "no ruling needed". It
separates 1,760 of 81,384 setup decisions and changes **0** baseline actions.
Those are two different statements and the second does not imply the key decides
nothing. An early draft priced it at 880 moves (that came from replacing it with
generator order, not removing it); a later one explained the zero by saying
`QCENTRE=0` leaves it "the only key" (it does not — the ratified tie-break is
still appended). The result stands; both explanations are withdrawn.

## The half-board method — three items

| what | control | semantics | it moves |
| --- | --- | --- | ---: |
| the corner-transfer rule itself | `QTRANSFER=0` | deletion | 208, and the mean **improves** to 16.3725 |
| its priority **above** cage-now | `QTRANSFER=after` | reordering | 208, identical outcome to deleting it |
| your keys, applied to the cage-now choice you were never shown — the *application* is unledgered | `QCCTB=0` | substitution | 4,020, mean 16.3814 |
| your keys, applied to the corner-to-corner choice you were never shown — the *application* is unledgered | `QCTCTB=0` | substitution | 180, mean 16.3744 |

Four rows, three items: the transfer rule and its priority are one decision with
two controls, and they turn out to be the same decision — running the transfer
after cage-now gives exactly the outcome of removing it.

The transfer rule is the sharper question. Its introducing commit names no
author and the ledger has not searched it, so it is *claimed, not established*;
it runs **before** cage-now, so in 208 of its 220 roots the method
takes a corner trip when a cage was available — a king-protected one in 80 of
them. On 2026-08-16 you said to build the cage first. That instruction and the
shipped ordering disagree, the code currently follows the shipped one, and the
measurement says following yours would be **very slightly better**: 16.3725
against 16.3739.

The other two apply keys you did choose, to choice points you were never shown.
Reusing a key you picked elsewhere is not provenance, which is why they are
listed rather than quietly counted as yours.

### The waiting-move key — priced, ownership not searched

`QWCTRL` controls the half-board waiting move's second key.  It was wired to the
real selector on 2026-08-24 but never priced.  It is:

- `QWCTRL=1` — **not a deletion**, despite its name.  The candidate list arrives
  already ordered by the same key, so zeroing the later comparator changes
  **0** actions and the 672 "undetermined" choices it reports are not
  undetermined at all;
- `QWCTRL=raw` — the genuine deletion, suppressing the upstream sort too:
  **336** actions change and **28 roots stop winning** (4 stalemates, 24
  positions where Black can force one);
- `QWCTRL=inv` — reverse the key: **816** actions and conversion collapses to
  **17.3228%**.

So the key is live and load-bearing.  It is not on the ruling list because the
*rule* it sits in is attributed to you — but that attribution rests on a
dictation note and **the ledger has not searched this row**, so under this
page's own boundary it is *claimed, not established* and gets no owner here.
The first bullet is worth remembering as a
caution: a control reporting 0 proves nothing until you have checked that it
does what its name says.

**Not on this list**, though an earlier version of it was: "ranks before files"
at the tighten choice. That is **yours** — commit `6538dd9b` records it as one
of two qualifiers you supplied when you closed the fifty-move problem on
2026-08-11, and records that you accepted its cost in one position for
playability. It had no control until 2026-08-24; `QTIGHTTB=0` prices it at 6,916
outputs and mean 16.3826. Adding a control to a key is not the same as
discovering who chose it, and the audit briefly confused the two.

## A word on how firm any of this is

Every ownership label above — "yours", "unresolved", "claimed, not established"
— comes from [docs/provenance-ledger.md](provenance-ledger.md), which searches
the history row by row and refuses to settle a row on chronology, on a physical
introduction, or on the audit asserting its own authorship.  Where the ledger
has not reached, the label is *claimed, not established* and no owner is named.
Four attributions have already turned out to be wrong and were reversed.  Read
the tables as *what the record currently supports*: the measurements beside them
are solid, and the ownership labels are only as strong as the ledger row behind
them.

## What a ruling looks like

For any item, one of:

1. **"Yes, that's mine"** — the ledger row gains a `ratified` entry naming you,
   its verdict becomes *yours*, and the ledger's coverage table is re-derived;
2. **"No, here is my rule"** — it gets implemented, measured against all 175,168
   positions, and you get both PGNs of whatever changes;
3. **"Drop it"** — the control already exists, so the cost is known before you
   decide: the numbers above are exactly what dropping each one costs.

Note that "ownership is answered by the introducing commits" — a phrase earlier
versions of this page used — is **not** the standard any more.  A physical
introduction says when a line appeared, not whose rule it is.  The standard is
the ledger's settlement rule: a row is settled only when a commit message
*credits* a person or a later commit records you *ratifying* it.  The ledger has
searched 15 atomic claims so far; every other attribution in the audits is unsearched and
is labelled *claimed, not established* rather than given an owner.

## Reproduction

Every aggregate row above, in full:

```bash
./target/release/krk_daniel --quarter full
./target/release/krk_daniel --daniel  full
QLSIDE=rev QCONFINE=cageonly QSETUPNEAR=0 ./target/release/krk_daniel --quarter full
QLSIDE=rev QCONFINE=cageonly QSETUPNEAR=0 QWTIE=box QSHRINKTIE=0 ./target/release/krk_daniel --quarter full
QLSIDE=rev QCONFINE=cageonly QSETUPNEAR=0 QWTIE=box QSHRINKTIE=0 QWAITSEL=strict ./target/release/krk_daniel --quarter full
QLSIDE=rev QCONFINE=cageonly QSETUPNEAR=0 QWTIE=box QSHRINKTIE=0 QWAITSEL=strict QORD=danielonly ./target/release/krk_daniel --quarter full
QLSIDE=rev   ./target/release/krk_daniel --quarter full
QSHRINKTIE=0 ./target/release/krk_daniel --quarter full
QWTIE=box    ./target/release/krk_daniel --quarter full
QWAITSEL=strict ./target/release/krk_daniel --quarter full
QORD=danielonly ./target/release/krk_daniel --quarter full
QSETUPNEAR=0 ./target/release/krk_daniel --quarter full
QTRANSFER=0     ./target/release/krk_daniel --daniel full
QTRANSFER=after ./target/release/krk_daniel --daniel full
QCCTB=0         ./target/release/krk_daniel --daniel full
QCTCTB=0        ./target/release/krk_daniel --daniel full
QTIGHTTB=0      ./target/release/krk_daniel --daniel full
QWCTRL=1        ./target/release/krk_daniel --daniel full
QWCTRL=raw      ./target/release/krk_daniel --daniel full
QWCTRL=inv      ./target/release/krk_daniel --daniel full
```
