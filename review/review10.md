# Review of cc439eb — the KQK method, re-derived from the ground up

Reviewed 10 October 2026 at Daniel's request, on commit **cc439eb** of branch
`experiment/mandatory-one-strip-switch`. Runtime source identity
**`296768064c0f1e99`**. Scope: **KQK**.

Done the way review08 was done, not as an increment on review09: the document
read from its first line, `src/kqk.rs` read from its first line, and every claim
re-derived rather than carried over. The checker,
[review10_check.py](review10_check.py), implements the instructions **only** from
the document's wording — its own cage, cage size, validity, final cage, band and
all fourteen rules — and is then compared against the implementation over the
whole reachable domain.

**This review does not count towards the publication gate's two independent AI
reviews**: it was done with the implementation and the earlier reviews in hand.

**What was run.** `cargo test --all-targets` (56 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `kqk_daniel audit`, `graph`, `moves`,
`review10_check.py`, and five instruction experiments built from throw-away
copies of `src/`.

## Verdict

**The document and the implementation now say the same thing — everywhere.**
Across all **171,108** states and **474,760** White choices, the rule selected
and the exact set of moves permitted agree with an implementation written from
the document alone. **Zero differences.** That has not been true in any earlier
round: review09 found 80 positions where the document required a mate the code
would not play, and review08 found an instruction defect in the phase procedure.
Both are fixed, and fixed better than I proposed.

**The interior cage size is an exact restatement, not an approximation.** "A cage
with a cage size greater than two", with the walls uncounted, is identical to the
retired two-unattacked-square rule over **all 80,980** cage placements — zero
disagreements in either direction. It also removes the only arithmetic the player
had to do. This is the best single change the method has had: a reader counts
squares in a rectangle instead of reasoning about what is attacked.

**One substantive defect, and it is a regression.** "How to perform the
instructions" lost the two sentences that said rules are tried in order and that
a rule may permit several moves (R10-1). Rule order now decides the move in over
150,000 states, and the method's whole claim — every move the instructions allow
— is no longer stated anywhere.

**One simplification worth adopting.** Phases two and three can be merged, which
removes a phase, removes a rule, and makes the method *shorter*: maximum 32 → 30
White moves, mean 14.660 → 13.818, all 144,508 starts still mating (R10-4).

## Reproduced

| claim | source | result |
| --- | --- | --- |
| 144,508 / 144,508 starts mate under every choice and reply | [kqk-f4-adoption.md](kqk-f4-adoption.md) | `audit` reproduces it |
| maximum 32 White moves, mean 14.659506740 | the same report | reproduced exactly |
| 171,108 states, 474,760 White choices | the same | reproduced |
| source identity `296768064c0f1e99` | the same | `build-id` matches |
| "one pass through the phase's rules always provides a move" | the document | **0** states with no instructed move |
| "This phase takes at most three White moves" | phase one | longest run **3** |
| "at most two White moves. Only the queen moves" | phase two | longest run **2**, queen only |
| F1's step is unique, and establishes the final cage | phase three | **416** states, one move each, **416** leaving the final cage |
| "the queen is two squares from one of that corner's edges and three from the other" | phase three | offsets **{2,3}** in all 416 states |
| F2's destination is unique, and the inversion always shrinks the cage | phase three | **4,616** states, unique and strictly shrinking in every one |
| "every such king step lets the queen move again after any Black reply" | phase three, F4 | **18,944 of 18,944** resulting positions; no state can be followed by a second king march |
| cage sizes 42, 14, 15, 15, 6→10 in the examples | the document | all correct |
| invalid cage sizes two and one, with the a8 pictures | the document | 504 placements of size two, 20 of size one; the size-one picture is mate in all five legal king placements |
| the eight target bands | phase four | all eight reproduced square for square |
| the complete game mates in 13 | the document | C1, K1, F3×6, T2×3, T1, M1 — every move permitted, mate confirmed |
| phase four cannot break the final cage | not stated | **0** of 880 states |
| the final cage has one shape | not stated | **896** legal final cages, queen always three along the edge from the corner and one in |

## R10-1 The procedure no longer says that rules are tried in order

"How to perform the instructions" is now three sentences. Two sentences that were
there in review09's version are gone:

> Use the instructions of the current phase, starting with its first rule. Play a
> move allowed by the first rule that supplies one. If it allows several moves,
> any may be chosen.

Nothing replaced them. Only the `Note` — "one pass through the phase's rules" —
still hints that there is an order at all, and nothing at all says a rule may
permit more than one move.

That matters because the rules inside a phase are no longer written as
alternatives. The old L2 began "Otherwise, if…"; K2 now begins "If…". C3 began
"Otherwise move the queen…"; it now begins "Move the queen…". T2 and T3 lost
their "Otherwise" and "If no such step is possible" the same way. So where two
rules both apply, nothing on the page decides between them except the order they
are printed in. Measured over the reachable states, that is not an edge case:

| the earlier rule is used, and the later one would also have supplied a move | states |
| --- | ---: |
| K1 before K2 | 47,296 |
| C1 before C3 | 39,716 |
| C1 before C2 | 33,992 |
| F3 before F4 | 30,728 |
| F2 before F4 | 4,616 |
| F2 before F3 | 2,024 |
| T2 before T3 | 768 |
| F1 before F4 | 416 |

A reader who applies K2 where K1 also applies, or T3 where T2 also applies, is
playing a different method, and the document as written does not tell them they
are wrong. The second missing sentence matters just as much: there are **474,760
permitted choices across 171,108 states**, C1 alone offers up to sixteen, and a
reader of the current document has no way to know that choosing among them is
allowed.

**Suggested fix**, restoring one sentence to "How to perform the instructions":

> Use the rules of the current phase in order, and play a move allowed by the
> first rule that supplies one. If a rule allows several moves, any may be chosen.

## R10-2 K2 reads as though its move were unique

> **K2 Shrink the cage.** … play the one creating the smallest cage size

"The one" says there is exactly one. There are **1,432** reachable states where
two moves tie for the smallest cage size. The old L2 ended "If several moves give
the same smallest cage size, choose any"; that clause is gone. The document's own
example still shows a tie — "K2 permits **Qe3 or Qc5**. Both give the smallest
available cage, of 15 squares. Either may be played" — so the instruction and its
example now disagree about whether a choice exists.

Fixing R10-1 fixes this too, if the restored sentence covers ties. Otherwise K2
needs its clause back.

## R10-3 What was fixed, re-verified

Credit where it is due; I checked each of these rather than assuming.

- **Interior cage size.** Exactly equivalent to the retired rule, as above. The
  size-one picture that the four-picture wording missed — queen diagonally next to
  the corner, mate — is now correctly invalid, and the examples list it.
- **The phase procedure.** The per-rule continuations do the bookkeeping that
  review08's R8-1 asked for, and they do it precisely. A final cage can appear
  early: it happens under C1 (3,032 moves), K1 (4,304), K2 (4,336), F3 (2,056) and
  F1 (416). K2 and F3 name phase four explicitly, because their continuation is a
  *rule* ("continue with K1" / "continue with F1") and so triggers no entry check.
  C1 and K1 need no such clause because they say "proceed to phase two" and
  "proceed to phase three", and proceeding to a phase does check its entry
  condition. No other rule ever leaves a final cage — **zero** under C2, C3, F2 and
  F4 — so "continue with C1" and "continue with F1" are safe. The design is
  consistent, and the one case I broke it on in review09 is gone.
- **C2 and C3's continuation.** "Continue with C1" could waste a move if a C2 or C3
  move built a valid cage. It cannot: C2 and C3 are only reached when no queen move
  builds a valid cage, and their own moves are queen moves. Verified: **zero** C2 or
  C3 moves build a valid cage.
- **F4 without a distance test.** The explanation's claim is strong and it holds:
  of the 18,944 positions arising from F4's 7,424 king moves, **every one** lets
  the queen move again after Black's reply, and no F4 state can be followed by a
  second king march. "There is no need to compare distances to Black" is earned.
- **F1 and F2 omit the validity condition** the implementation applies. Verified
  vacuous: dropping the test changes the move set in **0 of 416** F1 states and
  **0 of 4,616** F2 states. The document is right to leave it out.

## R10-4 Phases two and three can be one phase, and the method gets shorter

K1 and F3 are the same rule. Both read: move the queen, without crossing Black's
rank or file, to a square at knight distance while keeping a valid cage. K1 is
that move made from a position not yet at knight distance; F3 is the same move
made from one. The split exists only because the phases are separate.

Merging them gives one phase — "reach the final cage" — with the rule list
**F1, F2, F3, K2, F4**, and phase two's entry condition and K1 both disappear.
A naive merge fails: 25,108 starts no longer mate, because F1 then fires from
positions where the queen has never been brought to knight distance, and its
one-square step only finishes from the offsets the queen reaches by that route.

Giving F1 the precondition the document already states as a fact — "the queen is
two squares from one of that corner's edges and three from the other" — fixes it
completely:

| | current five phases | merged, F1 given its scope |
| --- | ---: | ---: |
| starts mating | 144,508 / 144,508 | **144,508 / 144,508** |
| longest line | 32 | **30** |
| mean longest line | 14.659506740 | **13.817864755** |
| states | 171,108 | 144,868 |
| White choices | 474,760 | 438,040 |
| rules | 14 | **13** |
| phases | five | **four** |

Every structural guarantee survives, re-checked on the merged graph: no state
without a move, F1 still unique in 416 states, F2 unique in 2,312, K2's ties
unchanged at 1,432, phase one still at most three moves, the band phase still at
most six, the merged phase at most 21 where the two separate phases took 2 + 23.

The precondition is not really a cost. The document states the same fact today,
in prose, as the reason F1 works; moving it into the rule makes F1 self-checking
instead of dependent on a history the player cannot see — which also answers
review09's R9-4, where F1 is unavailable, ambiguous or ineffective in most
positions a learner could set up from a diagram.

This is independent of the diagonal-F3 tip in
[kqk-diagonal-follow.md](kqk-diagonal-follow.md), which reached 17/25 by a
different route and remains open. The two could compose.

## R10-5 Smaller items

1. **Phases three, four and five still have no Information paragraph.**
   PROJECT_DNA.md asks for the move bound and which piece moves to live there.
   Measured: phase three at most **23** White moves, queen and king; phase four at
   most **6**, king only; phase five **1**, queen. Nothing anywhere states that 32
   of 50 leaves 18 moves under the fifty-move rule.
2. **Retired vocabulary in three places.** Validity is now cage size, but the
   phase-three explanation still says "would leave only one unattacked square in
   the cage. Such a cage is invalid", the Qc7 example still says "a8 is the cage's
   only unattacked square", and the phase-three table is headed "Queen positions
   leaving only one unattacked square". Those now read as a rule the Words no
   longer contain. The phase-one explanation's use of "unattacked" is different and
   fine: there it explains *why* size two fails.
3. **Z1's list of mates is not exhaustive.** With Black on a1, our king on c1 and
   the queen on c2, Z1 permits **Qb1**, Qb2 and Qa4; with our king on a3, it permits
   **Qa2**, Qb2, Qc1 and Qd1. The explanation says "b2 or the a-file" and "b2 or the
   first rank", omitting the queen stepping between the kings in both. Nothing
   breaks — a listed pattern is always available — but Z1 says "play the mate in
   one", so the list should not read as closed.
4. **"Three squares opposite the final cage"** still calls the band opposite when
   it is parallel to Black's pair, two lines in, running away from the corner.
5. **One more term could go.** "King distance" is now used only to define "target
   band distance". Folding it in — "the larger of the file and rank difference
   between our king and the nearest band square" — removes an entry from the Words
   at no cost, since F4 no longer compares distances.
6. **The final cage's single shape is still unstated.** 896 legal final cages, and
   in every one the queen stands three squares along the edge from the corner and
   one square in: b4, d2, b5, d7, g4, e2, g5, e7. Phases four and five are one
   picture — Black on a1/a2, queen on b4, king to c1/c2/c3, mate — and a reader who
   holds that picture can see what F1 is for.

## What was not checked

The two KRK methods: untouched by these commits. No human play was observed, so
every statement here about what a reader will find easy or hard is a prediction,
not an observation. R10-4 changes the method and would need Daniel's decision and
its own verification report before adoption; R10-1, R10-2 and R10-5 are wording
only, with no effect on measured play.
