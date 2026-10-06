# Where the half-board program decides more than the document says

> **2026-09-30: Q1 was extended from 48 roots to 56**, and its three-move sequence
> was replaced for all of them. The current method is described in the
> [Q1 instructions](krk-half-board-method.md#quick--the-one-check-at-the-start).
> The findings below are the record of what was
> measured on 2026-09-27 and are **left exactly as they were written**: their 48s
> are historical and correct for that date.  What changed since: Q1 owns 56 roots
> (`krk_multi corner-series`, 56/56); the stateful audit covers 190,512 states at
> mean 21.818; the stalemate-hazard shape is still 48 and all 48 lie inside the
> 56; and the no-entry claim for the enlarged shape is `krk_multi q1-entry`, 0,
> because `stale-entry`'s entry set is the hazard states and not Q1's roots.

## Current status — 2026-09-28

The current ordinary method and its prose transcription agree in all 275,456
compared position-plus-axis states; the independent coordinate-based reviewer
check agrees too.  The stateful audit mates in all 190,512 reachable states,
mean 21.818 White moves, worst 47.  Q1 separately handles 56 starting positions,
each mating in exactly three moves.  Ordinary play cannot enter that shape.

Findings 1–9 below preserve the history, including withdrawn claims and proposed
repairs that were not adopted.  Their old figures describe the configurations
at the time, not the current method.  The current interpretation and conclusion
sections follow that history.  The remaining stale summaries identified in
[review02](../review/review02.md) are corrected here; the changes and checks are
recorded in [its response](../review-process/review02-response.md).

## Historical opening — 2026-09-26

Written 2026-09-26, after Codex found that "the axis you hold" is not something
the program can know.  Daniel: *"I would have published it and said it's
machine checked, where it's in fact not machine checked."*  He is right, and
this document is the sweep he asked for: every place where
`krk_multi audit` decides something
[the written method](krk-half-board-method.md) does not state, each with its own
count over all 175,168 positions.

**What was machine-checked on 2026-09-26:** the program's own policy converts every
position, 175,168/175,168, mean 21.393, worst 47, with every choice the program
leaves open played out adversarially.

**What was not yet checked then:** that a person following the document plays inside that policy.
Where the document is silent and the program is not, the audit measures the
program, not the method.  The three findings below are exactly those places.

**The rules are named, not numbered** (Daniel, 2026-09-26): Prepare cage and
Cage now while there is no cage, then Tighten cage, Evade rook, Rook advance
square attacked, Check, King approach and Wait once there is one.  Each group
counts from one, so a bare number would name two rules.

## Finding 1 — "the axis you hold" is not in the position — CLOSED 2026-09-26

Tighten cage says: tighten **within the axis you hold**; the other axis only when
strictly smaller, and then optional.  Which axis a player holds is a fact about
the game so far, not about the position.  The program keeps no such memory: in
every position it recomputes the cage as the smaller of the two, ranks before
files when they are equally deep, and calls that the axis held.

- positions with a cage on **both** axes: **12,544**, of which **2,240** are
  equally deep;
- of those, Tighten cage decides in **6,068**, and in **all 6,068** the answer depends
  on which axis is held.

At [FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"] both cages are six lines deep.
Holding the ranks, the rules allow the rook to c2 or our king to b1; holding the
files, only the rook to c2.

It also reaches further than Tighten cage: the whole fence layer is read in
the frame of the axis held, so the same ambiguity sits under every one of them.

**Daniel ruled on 2026-09-26**, and it is memory, not a key: a cage on one axis
alone is the axis you hold and you keep holding it; meeting a position with a
cage on both axes and nothing held yet, you may follow either; the only way to
change axis afterwards is the optional switch to a strictly smaller cage.

**The audit is now stateful.**  A state is a position plus the axis held, an
action carries the axis it leaves you on, and a root has no history, so its
hold is whatever the position forces — "none" when both cages are there.  Only
states a game can actually reach are counted.

    krk_multi audit-stateful
    190,636 / 190,636 states (100.0000%), mean 21.799 white moves, worst 47

    AXIS=fast krk_multi audit-stateful
    185,216 / 185,216 states (100.0000%), mean 16.467, worst 31

15,468 was the excess of states over positions then, and this document twice read
such an excess as a count of positions.  It is not one: a position a game can reach
under **all three** histories contributes two to it.  Measured on the current method
(`krk_multi hold-census`): of the 175,112 positions the ordinary rules own,
**10,208** can be reached under more than one history — 5,016 under two and 5,192
under all three — and 5,016 + 2 × 5,192 is exactly the current excess of 15,400.
What the figure was reaching for is real: that memory is what the old audit did not
have.  At
[FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"], both cages six deep, the audit now
gives what the rule says: holding nothing yet, the rook to c2 or our king to
b1; holding the files, only the rook to c2.

The old stateless audit remains as a cross-check (`krk_multi audit`, 175,168
positions, mean 21.393, worst 47); it is no longer the authority, because the
axis it holds is its own key rather than the player's memory.

## Finding 2 — "the other end of the fence" is two ends — CLOSED 2026-09-26

Evade rook and Rook advance square attacked say the rook goes to **the other end of the fence**.  That names a
square only when the rook stands at one end of it.

- those two rules decide **11,704** positions;
- the rook stands **in the middle** of the fence, so both ends are open, in
  **10,024** of them.

The program takes the end **farther from the black king**.  It is always an end
— measured, 0 of 11,704 go anywhere else — and the rook never already stands on
that end, so the rule has no edge case.  The document never said which end, and
in 10,024 positions a reader had two.

**Daniel ruled on 2026-09-26: the end farther from the black king.**  Both
rules say so now, and this finding is closed.

Examples: [FEN "8/8/8/8/8/8/1R6/K1k5 w - - 0 1"] for Evade rook and
[FEN "8/8/8/8/8/8/1R6/K2k4 w - - 0 1"] for Rook advance square attacked.

## Finding 3 — our king never steps onto the fence line — CLOSED 2026-09-26

The king rules are written in the frame, where our king is below the fence.  The
program enforces more than that: a king step onto the fence line, or beyond it,
is refused outright.

- king steps the king rules look at: **140,976**;
- refused because the step would put our king **on or past the fence line**:
  **6,612**;
- refused because the step would leave the rook **to be captured**: **0**.

The second number matters twice over: it was not in the document, and it is the
very move Daniel once wanted as a special case, our king stepping onto the cage
border.  A reader who tried it was outside the audited policy.

**Daniel ruled on 2026-09-26: it goes into the instructions.**  The frame
section now says our king stays on its own side of the fence — never onto the
fence line, never past it — and King approach and Wait carry it.  This finding is
closed.

## Finding 4 — King approach walked to a different square than the document said — CLOSED 2026-09-27

Codex found it while reviewing the rewritten instructions, and it is correct.
CR5/CF5 as the document now words them name a **target square** and then walk
our king towards it: along the target's file when our king stands on that file,
along the target's rank when it stands on that rank, and diagonally otherwise.
The program does something else: it takes the step that is **closest to the
black king by Manhattan distance**, and the target only decides which side of
the black king our king lands on once it reaches the rank next to the fence.

- the two readings are both single-valued wherever the king approach is read,
  and they name **different squares in 3,360** of the 175,168 positions — never
  overlapping sets, one square each;
- at [FEN "8/8/8/k7/2R5/8/8/K7 w - - 0 1"] the target is b3.  The document's
  rule steps diagonally towards it; the program steps straight up the a-file,
  because that is the step closest to the black king.

So the headline figure was measured on the program's reading, not on the
document's.  **Measured on the document's own wording** — the single step
towards the target, with the axis held as state exactly as the headline audit
carries it — the written instructions also convert everything:

    krk_multi audit-stateful                  (the method, since the ruling)
    190,636 / 190,636 states (100.0000%), mean 21.799 white moves, worst 47

    KING=side3f krk_multi audit-stateful      (the old reading, for comparison)
    190,636 / 190,636 states (100.0000%), mean 22.071 white moves, worst 47

The worst case is the same 47 and the same root, so that claim survives the
difference; the mean 22.071 is the program's and 21.799 is the document's.
Two further things the same run settles, both of which could have been gaps:

- the written target is described as **a knight's move from the black king** and
  as being **on the rank next to the fence**.  Those name one square only while
  the black king stands exactly one rank above the fence — and it always does
  when the king rules are read: **0** of the 24,724 consultations have it
  further out (`fence_loose` in the census);
- the written step is a single square and the document says to take the first
  rule that applies **and can be executed**, so a step that is illegal would
  fall through to Wait.  It never has to: the step was executable in **all**
  24,724 consultations (`approach_wait: 0`).

**Daniel ruled on 2026-09-27: the written method is the method.**  The program
now plays the document's reading, so the figures above swap places — 21.799 and
47 is the method's, 22.071 the old program's, and `KING=side3f` restores that old
reading so every figure published before the ruling stays reproducible.  Not one
word of the instructions changed for it; the code moved.

    krk_multi king-follow write own-if-between      the method's reading
    krk_multi king-follow side3f own-if-between     the reading before the ruling
    krk_multi king-follow-acts write own-if-between < fens

## Finding 5 — P1's farthest square was two squares in 48 positions — CLOSED 2026-09-27

P1 said: with the black king in a corner, *choose the square the rook travels
farthest to reach*.  Singular.  The program kept **every** square tied for
farthest travel and treated the choice as free, and they tied often enough to
matter.  Measured before the ruling below, with the proviso still in force
(`ENTRY=proviso` restores it):

- P1 decided 4,956 positions, of which **288** had the black king in a corner;
- in **48** of those the farthest-travel square was **not unique**.

At [FEN "8/8/8/8/8/8/7R/k1K5 w - - 0 1"] the rook has two squares it travels
equally far to reach, and the audit plays both.

Nothing failed because of it: the document's own reading, audited in Finding 8
below, played every tied square and still mated every state.

**Closed by Daniel's ruling of 2026-09-27**, which removed the clause the tie was
in: with **Q1** owning all 48 positions of the corner shape, P1 no longer takes
the farthest square at all — its choice is simply free among the squares the black
king does not attack, which the document already calls free.  `ENTRY=proviso`
restores the old clause.

    krk_multi choice-census

## Finding 6 — RETRACTED the same day it was written — 2026-09-27

**The claim was wrong and is withdrawn.**  It said CR1/CF1's "a square the black
king does not attack" forbids a square the program tightens onto, in 720
positions.  The 720 counted positions where **any** move the method allows in a
Tighten cage position lands on a square the black king attacks and our own king
defends — and nearly all of those are the **switch**, whose own sentence in the
document says "the rook must not be capturable on its new square" and therefore
permits exactly that.

Measured properly — the program's own same-axis tightening square against the
document's reading of it, axis by axis:

- states where either reading tightens: **56,000**;
- the program's tightening square is one the black king attacks and our king
  defends: **0**;
- the two readings reach a different smallest depth: **0**.

So CR1/CF1 as written agrees with the program everywhere.  The `TIGHTEN=notattacked`
control that appeared to support the claim applies the stricter test to the
**switch** as well as the tighten, which is why it moved the reachable state count
by 8 states; it measures a broadened rule, not the document's wording.

    krk_multi tighten-cmp

## Finding 7 — the document stalemated in 48 states — CLOSED 2026-09-27

**This is the one that matters.**  The document says the method carries no
stalemate condition, because its rules cannot produce one.  The program has one
anyway, hard-coded where the document does not mention it, and without it the
document's own words draw.

`corner_cage` — the program's test for "a cage can be made" — skips any rook move
that stalemates.  That is not the `STALE=1` control and not `stale_filter`: it is
an unconditional clause inside the shipped rule.  P3's words do not carry it, so
at [FEN "8/8/8/8/8/8/2R5/k1K5 w - - 0 1"] the document's P3 has exactly **one**
move, the rook to b2, which makes the smallest file cage, cannot be captured —
our king defends it — and **stalemates**.  A reader following the document draws.

Transcribed from its own words and audited as a policy in its own right:

    krk_multi prose-solve
    190,688 / 190,736 states (99.9748%), mean 21.795, worst 47
    48 states do not mate — and in all 48 the document's words allow a
    stalemating move (krk_multi prose-fail)

The clause that fixes it is not "never stalemate": with that alone, P3 has no
move at all in those 48 states.  What works is one word about what counts as a
cage — **a cage that stalemates is not a cage you can make** — so "no cage can be
made" becomes true and P1 applies, which is exactly where Daniel's farthest-travel
square of 2026-09-26 lives, and exactly what the program plays:

    PROSE=nostale2 krk_multi prose-solve
    190,736 / 190,736 states (100.0000%), mean 21.794, worst 47

Daniel's call on the wording.  The program needs no change either way.  The
exact sentence, ready to go into **P3** if he wants it:

> A cage that leaves the black king with no legal move is not a cage you can
> make: if the only cage available is one of those, treat it as no cage and use
> **P1** or **P2**.

That is the whole repair, and it is the same fact Daniel's ruling of 2026-09-26
already relies on — P1's farthest-travel square exists precisely because that
shape must be reached through P1.

**Daniel ruled on 2026-09-27 and it is now the method.**  Q1 is in the
instructions as the one check before the first move, P1's proviso is gone, and the
program carries both: `krk_multi audit-stateful` leaves Q1's 48 roots to Q1 and
reports them, `Q1=0` audits them under the ordinary rules instead.  The section
below is the measurement that settled it.

### Daniel's repair of 2026-09-27, measured

He chose the other repair, and it removes three things from the instructions
instead of adding one.  **Check the initial position once.**  If it is of this
kind — the black king in a corner, our king two squares from it on the corner's
line, the rook on the line beside them — play a **series of three moves** and the
game is over.  Nothing else in the method changes, and the instructions then need
**no stalemate clause**, no caveat that a cage may not be one line deep, and not
even **P1**'s farthest-travel proviso.

**It is not three rules.**  The player is not asked to recognise the pattern's
intermediate shapes move by move.  It is one check, at the start, and then three
moves.  If an intermediate shape turns up later in a game, it is treated by the
ordinary instructions like any other position.

**The series is self-contained.**  From every one of the 48 positions of the shape
it mates in **exactly three moves**, and Black is forced throughout: one legal
reply after the first move, one after the second, none after the third
(`krk_multi corner-series`).  So it needs no audit interaction with the rest of the
method — it is a proof on its own.

At [FEN "k7/8/K7/8/8/1R6/8/8 w - - 0 1"], Daniel's own example, the series mates
in three where the instructions as they stand take eleven moves.

**48, not 40 — and both numbers are real.**  The shape is **48** positions, every
one with no cage, and they are exactly the 48 where **P3**'s words allow a
stalemating cage.  Of those, **40** are the ones where **P1** without its
farthest-travel proviso would *also* pick a stalemating edge square: that is the
40 Daniel remembers, and it is what the proviso was invented for.  The other **8**
are positions where the rook already stands on an empty edge line, so **P2**
applies rather than P1 — the trap there is P3's alone.

    krk_multi shape-census, forty-or-eight

**Daniel's reachability claim holds.**  Over every allowed move from every state and
every legal Black reply, play reaches one of those 48 **0** times
(`krk_multi stale-entry`).  It can only be the position you start from, so
checking it once at the start is enough, and the audit below drops those 48 as
roots because the series owns them.

**Audited, that reading converts everything** — no stalemate clause anywhere, P3
free to build a one-line cage:

    krk_multi prose-solve            the document as it now stands
    190,688 / 190,688 states (100.0000%), mean 21.809 white moves, worst 47

    PROSE=proviso krk_multi prose-solve          P1's proviso put back
    190,688 / 190,688 states (100.0000%), mean 21.795 white moves, worst 47

    krk_multi audit-stateful         the program, which is a subset of it
    190,588 / 190,588 states (100.0000%), mean 21.814 white moves, worst 47
    plus Q1's 48 roots, each mating in three (krk_multi corner-series)

**What this buys, in one line: P and C never have to think about stalemate.**
Over every state they are left with — the whole board minus Q1's 48 — there is
**not one** where their words allow a move that stalemates (`krk_multi
prose-fail`: 0 states failing, 0 allowing a stalemating move).  At
[FEN "8/8/8/8/8/8/7R/k1K5 w - - 0 1"], Daniel's own example, **P3** would play the
rook to b2 and stalemate — and that position is one of the 48, so P3 is never
asked.  Nothing in P or C needs a stalemate clause, and nothing needs the rule
that a cage may not be one line deep.

Q1 is load-bearing, and the control says so: `Q1=0 krk_multi audit-stateful`
converts 99.9790% instead of 100%.  It fails in 40 of the 48 rather than all 48
only because the *program* is not the document here: its own cage-now code skips
a stalemating cage outright (`if !rook_safe(..) || stalemates(..) { continue }`,
an unconditional line), so with Q1 off it falls through to the entry rules, and
those can stalemate in the 40 where **P1** applies but not in the 8 where the rook
already stands on an edge line and **P2** does.  The document, which has no such
skip, would fail in all 48.  None of this matters with Q1 in place; it is recorded
only so the control's figure can be read.

## Finding 8 — RETRACTED, replaced, and CLOSED the same day — 2026-09-27

**What this section claimed until Daniel read it** was that CR1/CF1's switch names
a *cage* while a cage is a whole line, so many squares make it and the document
therefore allows more moves than the program — 35,672 of them.  **That was my
misreading of one word**, and Daniel caught it on the board.

"You may move the rook to **make** the smallest available file cage" means *bring
one into being*.  Where the other axis already has its cage, nothing has to be
made: choosing which axis to play is the free choice the **C preamble** already
gives, it costs no move at all, and that axis's own rules then decide.  Reading
"make" as "end up with" let the rook shuffle up and down a fence that was already
in place and call it a switch.

At [FEN "8/8/8/8/8/3k4/2R5/K7 w - - 0 1"] — Daniel's position — the rook on c2 is
attacked by the black king on d3, and there are cages on both axes: six ranks and
five files, neither of which can be tightened, because the black king stands right
beside both fences.  So the player picks the axis and **CR3/CF3 Evade** gives the
move: the rook to the far end of the rank, h2, in rank play; to the far end of the
file, c8, in file play.  Holding the ranks it is h2 alone, holding the files c8
alone, and with no axis chosen yet either of the two.  The rook to c1, c5, c6 or c7
is **not a move these instructions produce**.

**The divergence is real and it runs the other way.**  With "make" read properly,
the document allowed **fewer** moves than the program, in **9,144** states
measured against the rules as they now read — the 13,728 first quoted here was the
loose program against the stricter `PROSE=create` reading, which Daniel did not
rule (review01 finding 3) — and never more (`krk_multi prose-cmp`).  That is the dangerous direction: those extra
moves were inside the audited policy while not being in the method.  At
[FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"] holding the ranks the program offers the
rook to c2 beside the king move; the document, on the strictest reading, offers the
king move alone.

**The document's own figure, on the corrected reading:**

    krk_multi prose-solve
    190,512 / 190,512 states (100.0000%), mean 21.818 white moves, worst 47

    PROSE=makeloose krk_multi prose-solve        the misreading, for the record
    190,688 / 190,688 states (100.0000%), mean 21.809, worst 47

### Daniel settled it the same day, and the program was changed to match

**The switch compares depths, and the move must leave the other axis strictly
smaller than it is now.**  At [FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"] holding the
ranks, the rook to c2 turns a six-file cage into a five-file one, so it **is** a
valid optional switch — while at Daniel's first position no move makes the file
cage smaller than the five it already is, so there is no switch and Evade decides.
Both instructions now carry the clause, and `switch_bar` in the program carries the
same rule (`SWITCH=loose` restores the old one).

**And the switch names one square, not a line.**  That was Finding 8's whole
premise, and with "make" read properly it is simply false: over every state, the
switch offers **one square or none, never more** — 13,872 states with one, 86,480
with none (`krk_multi switch-unique`).  Under the misreading it offered four, five
or six squares in some five thousand states.  So no tie-break sentence is needed,
and the control that once pinned the square has been deleted along with the
misreading that made it look necessary.

**The result is the one this document was written to reach.**  The instructions,
transcribed independently from their own words, and the program now allow **exactly
the same moves in every state**:

    krk_multi prose-cmp
    over 275,456 states, the allowed sets differ in 0

    krk_multi audit-stateful  /  krk_multi prose-solve
    190,512 / 190,512 states (100.0000%), mean 21.818 white moves, worst 47
    plus Q1's 48 roots, each mating in three (krk_multi corner-series)


## Finding 9 — the review of 2026-09-27, acted on — 2026-09-28

Codex reviewed commit `b22be3c` and published the report and its artifacts in
[../review](../review); what was done about it, finding by finding, is in
[../review-process/review01-response.md](../review-process/review01-response.md).
The report carries an independent coordinate-based reading of the rules that
shares none of this repository's frame transforms, cage recognition or move
generation, a python-chess check of Q1, and a reviewer-only executable for the
two-line hint.  Its five findings were re-derived here before anything was changed,
and **every one of them reproduced**.

**1. The two-line hint was measured with the wrong policy.**  Confirmed by reading
the code: the `narrow` branch sat in the *stateless* solver and returned the
depth-two switch **before** `cross_is_smaller` was consulted, so it switched where
the method offers no switch; and `moves_holding` had no `narrow` case at all, so
`AXIS=narrow audit-stateful` quietly measured the base method.  The hint is now
stateful and restricted to switches the rules themselves offer, and an
implementation written here from the review's description reproduces the reviewer's
diagnostic to the digit:

    AXIS=narrow krk_multi audit-stateful
    189,960 / 189,960 states (100.0000%), mean 19.250 white moves, worst 39

The published 19.804 and 41 are withdrawn, and the stateless `axis-narrow` mode is
deleted rather than left to be quoted again.

**2. Q1's last step was ambiguous.**  A cornered black king stands on two edge
lines and the sentence named neither.  Checked here with python-chess, on roots
built from the geometry rather than from this code: the intended third move mates
in **all 48**, and the other reading is legal but **not mate in 40** of them (and
illegal in the remaining 8).  Q1 now names the line the kings do **not** share, and
its first two moves say which line the rook travels along.

**3. The 13,728 was mislabelled.**  Reproduced exactly: the loose program against
the rules as they now read differs in **9,144** states; 13,728 is the loose program
against the stricter `PROSE=create` reading, which Daniel did not rule.  Corrected
in both documents and in the source comment.

**4. The stateful total moved by more than Q1's 48.**  Reproduced cell for cell:

| Switch policy | Q1 | states | mating |
|---|---|---:|---:|
| `SWITCH=loose` | `Q1=0` | 190,636 | 190,596 |
| `SWITCH=loose` | on | 190,588 | 190,588 |
| current | `Q1=0` | 190,568 | 190,528 |
| current | on | 190,512 | 190,512 |

So 190,636 → 190,512 is Q1's **48** roots **plus 68** axis-history states the
switch ruling makes unreachable.  The stateless 175,168 → 175,112 is exactly the 48.

**5. Stale present-tense statements.**  Four, all fixed: the closing discussion
still described the withdrawn Finding 8; the check rule was called the method's only
mate, when Q1 also ends in one; the preparation scope still read 4,956 rather than
4,908; and this document's own summaries needed marking as historical where they
described earlier configurations.

One more thing the review supplies that this project could not: its comparison
shares no infrastructure with the program, so the agreement is evidence about the
*rules*, not about two copies of the same helpers.  All three readings — the
program, the transcription here, and the reviewer's — now allow the same moves in
every one of the 275,456 states.

## Current interpretation of the instructions

Writing the second engine exposed places where a reading needed checking.
The table gives the current reading and the measurements supporting it.  Where
an earlier reading was rejected, the historical finding above retains that
record; it is not an alternative rule for the current method.

| The words | The reading taken | Does it matter? |
|---|---|---|
| CR2/CF2 "could move **one square** to tighten" | one square along the rook's own file, towards the black king | no: the black king is exactly two lines above the fence in all 4,420 positions the rule decides, so one square is the only tightening square there |
| CR2/CF2, CR3/CF3 "the **end** of the rank" | the edge square of that rank, and the rook must be able to reach it | no: the move is an end in all 11,704, and the farther end in all 11,704 |
| CR5/CF5 target: "a **knight's move** from the black king" and "on the rank **next to the fence**" | the rank next to the fence, one file to the side | no: the black king is one rank above the fence in all 24,724 consultations, where the two descriptions name the same square |
| CR5/CF5 "move it **towards** that square … **diagonally** otherwise" | the single step reducing both distances | no: that step was legal in all 24,724, so the "can be executed" fall-through never fires |
| CR6/CF6 "**when** our king stands on the target square" | also the fall-through when CR5/CF5 cannot be executed | no: never needed, by the row above |
| P1 "any square on **one**" | any empty edge line, not the nearest one | no: the program allows the same set |
| CR1/CF1 "**as far as possible**" | the smallest depth reachable on the axis held | no: 0 ties, and the same depth as the program in all 56,000 |
| CR1/CF1 switch bar: "the smallest rank cage you could **reach this move**", else "its current depth" | exactly that, two cases | no: identical to the program |
| CR1/CF1 "move the rook to **make** the smallest available file cage" | create a cage or tighten an existing one on the other axis; the result must be strictly smaller than the held axis can reach and, if the other cage exists, strictly smaller than that cage now | current prose and program agree; the old `SWITCH=loose` policy differs in 9,144 states; forbidding a switch merely because that cage already exists is the rejected `PROSE=create` reading |
| Whether a fence or king move can change the axis held | it cannot; only the switch does | no: the program agrees |
| P3 "a cage **can be made**" | a rook move making a cage on either axis exists on a square where the rook cannot be captured; P3 is consulted only outside Q1's starting shape | no current discrepancy: Q1 mates from all 48 exceptional roots, ordinary play enters that shape 0 times, and P3 permits no stalemating move in its remaining domain; no extra stalemate instruction is needed |

## What the sweep found clean

Each of these was a candidate for the same kind of gap, and each is measured at
zero, so the document and the program agree:

| Check | Count |
|---|---|
| Cage now firing when a cage already exists (the document's order would allow reading it so) | 0 |
| Prepare cage firing with no entry square, so the program falls back to the shipped move | 0 |
| Rook advance square attacked firing on an advance square that is merely blocked rather than attacked | 0 |
| Rook advance square attacked firing where the tightening move is more than **one square**, which is how the rule words it (all 4,420 have the black king exactly two lines above the fence) | 0 |
| Check's "the check would hang" branch, which the document does not mention | 0 |
| The document lists **Rook advance square attacked before Evade rook** and the program takes them the other way round; positions where both premises hold, which is the only way the order could matter (of 35,052 fence consultations — Evade and Check do overlap, in 336, and there both orders agree with the document) | 0 |
| Tighten cage: two different moves reaching the smallest depth on the axis held | 0 |
| Cage now: two different moves reaching the smallest cage on one axis | 0 |
| Wait: two waiting squares equally far, so the choice would be undetermined | 0 |
| Wait: a waiting square the black king could attack next move | 0 |
| Prepare cage: "not attacked" differing from "cannot be captured" | 0 |
| Rook advance square attacked: the advance square **attacked but defended by our own king**, where the rule's "it would then be attacked" and the program's "could be captured" would part company (of 11,284 attacked advance squares) | 0 |
| A move the method allows anywhere that stalemates: the code's stalemate filter is **off** by default (`STALE=1` restores the old condition), so nothing is filtered and the guarantee rests on the rules alone — of the 68 stalemate positions with Black to move, the method can produce | 0 |
| Live positions where the method offers no move at all, against "the rules are designed always to offer at least one move" | 0 |
| Cage now's two moves being two cages on the **same** axis, which "the smallest rank cage or the smallest file cage" does not describe (of 21,260 pairs) | 0 |
| Check: the black king on the frame's last rank and the rule's move not mate (of 168), and the rule mating anywhere else (of 1,008) | 0 |
| Wait: the square the rule names read with **no** safety test differing from the move the program makes (of 1,008) | 0 |
| Tighten cage: two different moves reaching the smallest depth on the axis held, so "as far as possible" would name two squares | 0 |
| A configuration flag the program still uses with no rule in the document: `manhattan` picks the shipped binary's single entry move, which the method replaces with its free set, and the fallback that would use it fires 0 times; every other flag answers to a named rule (`q6` → CR2/CF2, `entry4` → P1/P2, `herd` → CR4/CF4, `cage_now` → P3, `tighten` → CR1/CF1, `evade_undefended_only: false` → CR3/CF3's "attacked is attacked") | 0 |
| Ties inside the program's own single-move selection, each counted where it is made: the orientation to work in (87,592 consultations), which smaller cage to tighten to (52,540), the rook's end of the fence (12,664), the cage-now square (81,108) | 0 |
| stalemate positions with Black to move that the method can produce | 0 of 68 |

## What this means for the claim

Findings 1 to 5, 7 and 8 are closed; Findings 6 and 8 both began as **retracted
claims of mine**.  Nothing is open.  The one real hole — the document drawing in 48 states, because
the program refused a stalemating cage and the document did not — was closed on
2026-09-27 by **Q1**, the check before the first move, which took the whole shape
out of the rules' hands and took **P1**'s corner proviso with it.

The current claim concerns the **document**, not merely the program.  Its policy
is audited with every permitted preparation square, cage choice, optional switch,
and held axis.  Q1's starting positions are handled by the separate three-move
proof; neither the withdrawn farthest-travel clause nor Finding 7's proposed
stalemate clause is part of the current instructions:

**every move the written instructions allow, from every state a game can reach,
against every defence, mates** — 190,512 states, 100.0000%, mean 21.818 white
moves, worst case 47 — plus **Q1**'s 48 starting positions, each mated in exactly
three with Black forced throughout.

And the program is no longer a *different* policy at all: since the switch was
given the same rule the words carry, the transcription and the program allow
exactly the same moves in all 275,456 states — **0 differences**.  A reviewer's
independent coordinate reading, sharing none of this repository's helpers, agrees
with both in every one of those states (Finding 9, [../review](../review)).  The
claim is about the instructions, and the program is now a faithful implementation of
them.

**The stronger bounds for the optional hints are measured separately.**  Both
hints restrict the method's choices, so they also satisfy its 47-move guarantee:
taking an offered
switch to a two-line cage gives 19.250 and worst 39 over 189,960 states, and taking
every offered switch gives 16.648 and worst 31 over 188,768.  The two-line figure
was wrong until 2026-09-28 — it was measured on a solver with no axis memory and a
switch the method does not offer — and being a hint rather than a rule is why that
went unnoticed while the rules themselves were being checked three ways.

That claim rests on this sweep being complete.  Findings 1 to 3 cover the rules
as written on 2026-09-26, Finding 4 the rewrite of 2026-09-27, and Findings 5 to
8 the rule-by-rule review of the rewritten instructions on 2026-09-27, including
an independent transcription of them audited as a policy in its own right; any
further change to them needs it run again.

**The controls are audited too.**  A control that changes no move is how this
project has been fooled before, so `krk_multi prose-ctls` counts, for each one, the
states where its move set differs from the method's.  The live ones are
`PROSE=makeloose` (9,984 states — the misreading), `PROSE=create` (4,584 — the
stricter reading of "make" that Daniel rejected), `PROSE=proviso` (160 — P1's
withdrawn clause) and `PROSE=corner` (96 — Q1 read as three positional rules
rather than a series).  Seven others measured 0 and have been deleted with the
code behind them.

Reproduce: `krk_multi prose-solve`, `krk_multi prose-cmp`, `krk_multi prose-fail`,
`krk_multi tighten-cmp`, `krk_multi choice-census`, `krk_multi prose-audit`, `krk_multi prose-audit2`,
`krk_multi rule3-constraints`, `krk_multi axis-hold`, `krk_multi cage-kept`,
`krk_multi stalemate-census`, `krk_multi cage-time-free`,
`KING=side3f krk_multi audit-stateful`.  Historical counts belong to the revisions
and policies described in their findings.  Current results were rechecked on
2026-09-28; running these commands on the current build does not reproduce every
historical configuration unless its corresponding revision and controls are used.

Two notes on reading it.  The historical difference 190,636 − 175,168 was 15,468
additional position-plus-axis states.  The current difference is
190,512 − 175,112 = **15,400** additional states; this subtraction is not itself
a count of distinct board positions with two possible histories — that count is
**10,208** (`krk_multi hold-census`), because 5,192 of those positions can be
reached under all three histories and so contribute two each.  And
`krk_multi axis-memory`, the probe that hunted for a line where the missing
memory bites, now reports "no such line found" — the audit keeps the memory, so
there is nothing left for it to find.
