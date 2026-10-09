# Review of fc9f1cd — the KQK method after the review08 adoptions

Reviewed 9 October 2026 at Daniel's request, on commit **fc9f1cd** of branch
`experiment/mandatory-one-strip-switch`, "Keep cage validity separate from the
mating instructions". Runtime source identity **`297686c4823b6456`**. Scope:
**KQK**. The two KRK methods are untouched by these eight commits and were not
re-reviewed; the harness still verifies them.

Read as if for the first time: the document from its first line, `src/kqk.rs`
from its first line, then every claim re-derived rather than carried over from
[review08.md](review08.md).

**This review does not count towards the publication gate's two independent AI
reviews**, for the same reason as review08: it was performed with the
implementation and the earlier reviews in hand.

**What was run.** `cargo test --all-targets` (54 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `tests/evidence_harness.py`,
`kqk_daniel audit`, `graph`, `moves`, the project's `review07_check.py`,
`kqk_corner_only_validity.py`, and two artifacts of mine:
[review08_check.py](review08_check.py), re-run unchanged, and the new
[review09_check.py](review09_check.py) for the definitions adopted since.

## Verdict

**Three of the review08 adoptions are clean, and I re-verified each of them.**
H4 by king distance removes Manhattan distance from the method at the same
32-move maximum. H1 as an explicit one-square step is bit-for-bit the old
behaviour and now carries a correctly scoped guarantee. Queen safety moved into
the definition of a cage, which removed the ambiguous clause from C1 and the
duplication from L2. All 144,508 legal starts still mate under every permitted
choice and reply, maximum 32, and the harness passes end to end.

**The fourth adoption has a defect.** The four-picture valid-cage definition is
*not* equivalent to the implementation: it excludes the pictures where Black
would be stalemated or forced, and not the picture where Black would be mated.
The document therefore permits — and in 64 positions uniquely requires — a
checkmate the verified method never plays, in **80 legal positions** (R9-1).
[kqk-geometric-valid-cage.md](kqk-geometric-valid-cage.md) states that "no
implementation or permitted-play change is needed"; that is the one claim in it
that does not hold. The same report already derives the wording that does hold.

**R8-1 is still open, and the document's new phase-two example now walks into
it** (R9-3). A reader following the written procedure literally plays `Qc6` where
the example plays `3. Kc6`, giving up a final cage the example has just built.

Everything else I checked agrees with the document.

## Reproduced

| claim | source | result |
| --- | --- | --- |
| 144,508 / 144,508 starts mate under every choice and reply | [review08-h4-response.md](review08-h4-response.md) | `audit` reproduces it |
| maximum 32 White moves, mean 14.295983613 | the same report | reproduced exactly |
| 173,468 states, 474,768 White choices | `review07_check.py` | reproduced |
| source identity `297686c4823b6456` | the same | `build-id` matches |
| "one pass … always provides a move" | the document, line 56 | **0** states with no instructed move |
| phase one ≤ 3 White moves, phase two ≤ 2, queen only | the document | longest runs **3** and **2** |
| H1's step is unique and finishes | the document, phase three | **416** reachable states, **1** move each, all establishing the final cage |
| "the queen is two squares from one of that corner's edges and three from the other" | the document, phase three | offsets **{2,3}** in all 416 states, destination **{1,3}** in all 416 |
| H2's inward destination is unique | the document, phase three | unique in **all 2,304** legal positions meeting the condition, not only the 4,616 reachable ones |
| the four a8 invalid pictures | the document, phase one | stalemate in 58 king placements, forced check in 5 — exactly as the explanation says |
| the a1/a8/h1/h8 knight-square table | the document, phase three | one unattacked square for every legal king placement |
| the eight target bands | the document, phase four | all eight reproduced square for square |
| the complete game mates in 13 | the document | every move permitted, phases 1→2→3→4→5, mate |
| phase four cannot break the final cage | not stated | **0** of 1,696 states, re-confirmed |
| full-domain graph replay, three methods | the harness | passes: 47 / 33 / 32 |

## R9-1 The four-picture definition is not the implementation's rule

The document now reads:

> **Valid cage.** A cage is valid unless the queen is at knight distance from
> a board corner and the black king is either: in that corner; or on an edge
> square next to that corner, diagonally adjacent to the queen.

`src/kqk.rs` still decides validity by counting: at least two cage squares
unoccupied by White and unattacked. Over all **80,980** cage placements with the
queen safe and our king outside, the two disagree in exactly **20** — and all 20
are **checkmate** with Black to move:

| picture, at the a1 corner | squares Black can still use | implementation | document |
| --- | --- | --- | --- |
| queen b3 or c2, Black a1 | 1 | invalid | invalid |
| queen b3, Black a2 / queen c2, Black b1 | 1, Black in check | invalid | invalid |
| **queen b2, Black a1** | **0** | **invalid** | **valid** |

The omitted picture is the queen *diagonally* next to the enclosed corner, not a
knight's move from it, so the quoted sentence does not reach it. It is mate in all
five legal king placements — the queen must be guarded, which fixes our king on
one of five squares.

That is not only a terminological gap. In **80 legal White-to-move positions**
the document permits a mating move the implementation does not play:

- **16 through C1**, where the document's permitted set is the code's plus the
  mate. From Kc2 Qb3 against Ka1, `Qb2` is mate; the code offers Qb4–Qb8.
- **64 through L2**, where the two permit *disjoint* moves, because the mate is
  the strictly smallest cage and L2 requires the smallest. From **Kc2 Qb5 against
  Ka1** the document requires `Qb2#`; the code requires `Qb4`.

Positions where Q1 already mates are excluded from both counts.

This cuts against the project's own stated design. [implementation.md](../docs/implementation.md)
says plainly that "the caging phases do not gain early mating choices from a
change in terminology", and `kqk-geometric-valid-cage.md` says "Earlier phases
gain no general mate override, and measurements must not add one." The intent is
unambiguous; the playing instructions, which are what define the method, no
longer carry it. Nothing catches this: `review07_check.py` decides validity by
the same count as the runtime, and no test asserts the four pictures.

**The fix is already in `kqk-geometric-valid-cage.md`**, in the "Earlier
geometric research" section:

> **Valid cage.** A cage is valid unless the queen is diagonally next to, or a
> knight's move from, a board corner inside the cage.

I verified this reading independently: it agrees with the implementation in
**all 80,980** placements, zero disagreements. It is also shorter than the
adopted wording, says nothing about where Black stands, and gives the reader
three squares per corner to avoid — relative to the enclosed corner a1, the
queen must not stand on **b2, b3 or c2**. The adopted wording needs four
pictures *and* Black's position, and still misses one case.

The alternative is to decide that those mates should be played, which means
changing `valid_cage`, re-measuring everything, and accepting that the caging
phases do look for a mate after all. Either way one of the two has to move.

## R9-2 The two invalid-picture tables cover different things

The document now has two tables about the same geometry, and neither matches the
implementation's rule:

- Phase one lists four pictures for the a8 corner, keyed by Black's square.
- Phase three lists, for each corner, the two knight squares that leave one
  unattacked square, with Black in the corner — a subset of the first.

Neither lists the diagonal picture from R9-1. The phase-one explanation,
"The invalid pictures leave only the corner square unattacked", is true of every
picture the document lists and false of the one it omits, which leaves none.

Under the enclosed-corner wording both tables collapse into one line of prose
and, if a picture helps, a single diagram of b2/b3/c2 beside an a1 corner.

## R9-3 R8-1 is now demonstrated by the document's own example

The procedure still says:

> After Black's reply, start again with the first rule of the current phase.

and separately that a phase ends "when its goal is reached", without saying when
that is tested. The new phase-two example is a case where the difference shows,
and the example's own continuation takes the other reading:

> With White king d6, queen h2 and Black king b8, **1. Qh7 Ka8** leaves White in
> phase two. **2. Qc7 is stalemate** … L2 requires **2. Qd7**, establishing the
> final cage a8/b8. One continuation is **2...Kb8 3. Kc6 Ka8 4. Qb7#**.

Every factual claim there checks out: after `1. Qh7 Ka8` phase two's only move is
`Qd7`, `Qc7` does stalemate Black, and `Qd7` does build the final cage. But `Qd7`
is **not** at knight distance from a8, so phase two's goal is not reached by
White's move. After `2...Kb8` the queen *is* at knight distance, so a reader who
tests the goal on their own turn moves to phase four and plays `3. Kc6`, as the
example does — while a reader who takes "start again with the first rule of the
current phase" at face value is still in phase two and finds **L1: Qc6**, a legal
move to knight distance keeping a valid cage. It gives up the final cage the
previous move just built.

So the example is correct and the sentence above it is not, for this position.
The suggested repair is unchanged from review08: say that the goal is re-examined
before each White move, and add that a final cage sends play to phase four from
whatever phase it appears in. 4,336 reachable phase-two moves build the final
cage without reaching knight distance; this example is one of them.

## R9-4 The new H1 is right, and leans harder on its scope than the old one

The document is now careful, and this is the correct fix for review08's R8-2:

> This guarantee concerns positions reached by the method, rather than arbitrary
> positions with Black in a corner.

Worth knowing how much is being carried by that sentence. Over all legal
positions with a valid, non-final cage and Black in a corner — the condition a
reader can see — the step "one square straight towards the nearest board edge" is:

| | positions |
| --- | ---: |
| not available at all | 2,644 |
| available and unique | 2,808, of which **2,392 do not establish the final cage** |
| ambiguous: two such steps | 1,040 |

For comparison, the old H1 ("the move that makes the final cage") was absent in
2,064 and doubled in 716 of the same population. The new wording is easier to
play and harder to misread, and it is strictly more fragile off the method's own
path: a learner practising from a set-up diagram will often find it unavailable,
ambiguous, or effective but pointless.

That is an argument for telling the reader the target as well as the step. The
final cage has exactly one shape — I re-derived this at this commit, 896 legal
final cages, the queen always three squares along the edge from the corner and
one square in: b4, d2, b5, d7, g4, e2, g5, e7. A reader who holds that picture
can see what the step is for, and can tell at once whether a position is one the
rule was meant for.

## R9-5 What landed well, re-verified

- **H4 by king distance.** 144,508 / 144,508, maximum still **32**, mean
  14.295983613. Manhattan distance appears nowhere in the method document or the
  README, and H4 now has the same shape as F2/F3. Both documented H4 examples give
  the same moves as before. `src/kqk.rs` keeps `manhattan` only for `corner_pair`.
- **H1 as a step.** `edge_distance` reproduces "towards the nearest board edge"
  exactly within the rule's scope, because a queen two and three squares from the
  corner's edges is four and five from the opposite ones. Unique in all 416
  reachable states, and both step directions are now tested (`c4`→`b4`, `d3`→`d2`).
- **Queen safety in the definition of a cage.** Correct, and vacuous where it
  could have changed something: in a legal White-to-move position the queen is
  never adjacent to Black, because that would be check. So moving the clause into
  the cage affects only move destinations, which is where `cage_moves` already
  applied it. C1 is no longer ambiguously worded and L2 no longer repeats it.
- **M1 free of cage conditions.** Matches the code, which tests checkmate
  directly, and matches the stated separation of mating from caging.
- **The README's KQK row** now cites the current verification rather than the
  0.2.0 release. The dated line above it still says 2026-10-06.
- **The new phase-two example** is a genuine improvement: it shows why knight
  distance alone is not the test. See R9-3 for its one problem.

## R9-6 Review08 findings still open

Unchanged and still worth doing; none is affected by the new commits:

- **Information paragraphs for phases three, four and five.** PROJECT_DNA.md asks
  for move bounds and which piece moves to live there. Phases one and two have
  them. Measured again at this commit: phase three ≤ **23** White moves, queen and
  king; phase four ≤ **6**, king only; phase five **1**, queen. The 32-move worst
  case from Ka1 Qh3 against Kc2 now spends 2 + 0 + 23 + 6 + 1 — the H4 change
  moved its phase-two move into phase three. Nothing anywhere says 32 of 50
  leaves 18 moves under the fifty-move rule.
- **Three explanations the document could give**: in the final cage the queen
  confines Black alone, so our king is free (no square outside the cage touches
  either of Black's two squares); the band is always outside the cage, which is
  why F1 needs no "outside the cage" clause; and a player who loses track of the
  phase can read it off the board, because every legal position is a sound
  starting point — which is exactly what the 144,508 roots prove.
- **The Q1 explanation's mate list is not exhaustive.** With our king on a3
  against Ka1 and the queen on c2, the mates are Qb2, Qc1, Qd1 **and Qa2**; the
  text says "b2 or the first rank".
- **"Three squares opposite the final cage"** still describes the band as
  opposite when it is parallel, two lines in, running away from the corner.
- **The complete game exercises 6 of the 14 rules** (C1, L1, H3, F1, F2, M1).
  Q1, C2, C3, L2, H1, H2, H4 and F3 need the separate examples TASKS.md calls
  for; the document covers all but F3 and Q1 under "Details and examples".
- **`review07_check.py` still defines `cage` and `initial` twice**, the first of
  each shadowed, and the dead first `cage` answers a different question ("Black
  still has a move") from the effective one. In an artifact cited as independent
  evidence that is a trap for the next reader.
- **The branch is still named after a rejected experiment**, and local `main`
  still points well behind `origin/main`.

## What was not checked

The KRK methods: unchanged by these commits, and the harness verifies them at
47 and 33. No human play was observed, so every statement here about what a
reader will find easy or hard is a prediction. R9-1's repair is a wording change
with no effect on measured play; if instead the mates are to be allowed, that is
a playing-rule decision for Daniel and needs its own verification.
