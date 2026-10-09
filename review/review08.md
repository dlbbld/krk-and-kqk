# Review of 87f5238 — the KQK method: instructions, code and what is left to simplify

Reviewed 9 October 2026 at Daniel's request, on commit **87f5238** of branch
`experiment/mandatory-one-strip-switch`, "Simplify KQK H1 to Corner finish".
Runtime source identity **`3862b13d949db253`**. Scope: **KQK**, with the whole
repository checked for health but the two KRK methods not re-reviewed.

Three questions were asked: are the instructions clear, does the code follow
them, and what else stands between this and a method worth teaching.

**This review does not count towards the publication gate's two independent AI
reviews.** It was performed with the implementation, the prior reviews and the
project DNA in hand, which is exactly what
[publication-readiness.md](publication-readiness.md) excludes for that evidence.
It is a development review.

**What was run.** `cargo test --all-targets` (52 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `tests/evidence_harness.py`,
`kqk_daniel audit`, `graph` and `moves`, the project's own independent checker
`review07_check.py`, and two new artifacts retained beside this report:

- [review08_check.py](review08_check.py) — thirteen checks derived from the
  document's wording, independent of `src/kqk.rs`, over the complete graph and
  over all 64³ = 262,144 square triples where the claim is about every legal position.
- [review08_variants.py](review08_variants.py) — the seven instruction
  experiments tabulated below, each a single edit to a throw-away copy of
  `src/`, built and audited over all legal starts. It changes no repository file.

## Verdict

**The method is correct and the code follows the instructions.** Every claim the
document makes about its own behaviour holds, including the two tables, which I
re-derived exhaustively rather than sampling. I found no wrong move, no rule gap
and no place where `src/kqk.rs` says something the document does not.

**One instruction defect, in the phase-advance procedure** (R8-1). It cannot
produce a draw, but a reader who follows the written words literally can throw
away a finished final cage and leave the verified set of lines. It is one
sentence to fix.

**One unscoped claim** (R8-2), of the kind PROJECT_DNA.md explicitly warns
against: H1's uniqueness is a fact about reachable phase three, stated as a fact
about Black being in a corner. It is false in 43% of the positions a reader
could reasonably think it covers.

**And the method is still carrying weight it does not need** (R8-3 to R8-6). The
single most useful finding is that the final cage has exactly one shape, which
turns H1 from a search into a one-square step at no cost at all.

## Reproduced

| claim | source | result |
| --- | --- | --- |
| 144,508 / 144,508 legal starts mate under every permitted choice and reply | [kqk-corner-finish.md](kqk-corner-finish.md) | `audit` reproduces it |
| maximum 32 White moves, mean 14.201677416 | the same report | reproduced exactly |
| 173,468 position-and-phase states, 473,952 White choices | the same report | reproduced |
| source identity `3862b13d949db253` | the same report | `build-id` matches |
| "one pass through the phase's rules always provides a move" | the document, line 56 | **0** states with no instructed move |
| "This phase takes at most three White moves" | phase one | longest run **3** |
| "at most two White moves. Only the queen moves" | phase two | longest run **2**, queen only |
| the corner table — b3/c2 and reflections leave one unattacked square | the document, line 254 | **1** for every legal king placement, all eight entries |
| the band table — eight bands | the document, line 281 | all eight reproduced square for square |
| the complete game mates in 13 moves | the document, line 297 | every move permitted, phases 1→2→3→4→5, mate |
| independent instruction alignment over every state and choice | [kqk-corner-finish-alignment.log](kqk-corner-finish-alignment.log) | `review07_check.py` passes at this commit |
| full-domain graph replay for all three methods | [release-0.2.0-verification.md](release-0.2.0-verification.md) | harness passes: 47 / 33 / 32 |

## Measured experiments

Every figure from `review08_variants.py`, over all 144,508 legal starts with
every permitted White choice and every legal Black reply. Move-clock draw rules
excluded, as elsewhere in this project.

| instruction change | mating starts | longest | mean | finding |
| --- | ---: | ---: | ---: | --- |
| current instructions | 144,508 / 144,508 | 32 | 14.201677416 | — |
| H1 as one step towards the nearer edge | 144,508 / 144,508 | 32 | 14.201677416 | identical graph, R8-3 |
| march by king distance, dropping Manhattan | 144,508 / 144,508 | 32 | 14.295983613 | candidate, R8-5 |
| valid cage = not in check and still has a move | 144,508 / 144,508 | **33** | 14.157721372 | candidate, R8-6 |
| both of the above together | 144,508 / 144,508 | **33** | 14.250975725 | candidate, R8-6 |
| valid cage = still has a move, checks allowed | 144,364 / 144,508 | 32 | — | **144 fail**, R8-7 |
| as above, and no check in C2/C3 either | 144,500 / 144,508 | 33 | — | **8 have no move**, R8-7 |
| Follow may not enlarge the cage | 97,408 / 144,508 | 20 | — | **47,100 fail**, R8-7 |

## R8-1 The phase-advance procedure does not say when the goal is re-examined

"How to perform the instructions" says two things that pull apart:

> After Black's reply, start again with the first rule of the current phase.

> When its goal is reached, continue to the next phase and apply the same check.

The second sentence never says *when* the goal is tested. The implementation
re-derives the phase from the board before every White move, so a goal reached
by Black's reply is noticed at once. A reader who takes the first sentence at
face value tests the goal only against their own move.

That difference is not theoretical. Phase two's goal is queen knight distance,
and an L2 shrink can make the **final cage** without reaching it — in **4,336**
reachable states. Such a reader stays in phase two with the cage already
finished.

Concretely, from White Ka1 Qc1, Black Kh8:

```text
1. Qg5   L2, the smallest cage: the final cage h7/h8 is now standing
1...Kh7  forced, and it restores knight distance
2. Qf6?  L1 — because the reader is still in phase two
```

`Qf6` abandons the finished cage and starts the squeeze again. It still mates:
every legal position is a sound fresh start, so the player rejoins the method.
But the 32-move bound was measured over the implementation's bookkeeping, not
this reader's, and two moves are thrown away for nothing.

In all 4,336 cases Black's forced reply restores knight distance, so the
intended reading and the literal reading converge after one move — which is why
no measurement has caught this. The document should not depend on that accident.

**Suggested fix**, replacing the first sentence:

> After Black's reply, check the current phase's goal again. If it is reached,
> move on to the next phase whose entry condition holds. Otherwise start again
> with the first rule of the current phase.

A second sentence would make the common case unmissable: **if the final cage
appears, go straight to phase four, whatever phase you were in.**

## R8-2 H1's uniqueness is a claim about reachable play, stated unconditionally

The phase-three explanation says:

> With Black in a corner, H1 supplies the unique queen move establishing the
> final cage.

Over the 416 reachable phase-three states with Black in a corner, that is true:
exactly one move, verified. Over **every legal position a reader can recognise
as H1's case** — a valid cage, no final cage yet, Black in a corner — it is not:

| final-cage queen moves available | positions |
| ---: | ---: |
| none | 2,064 |
| exactly one | 3,712 |
| two | 716 |

The guarantee comes from the preceding play, not from anything visible on the
board, and a learner practising from a set-up diagram has no way to know which
side of that line they are on. PROJECT_DNA.md asks for exactly this distinction:
"Separate a statement about a particular phase or an existing cage from a claim
about every legal position." Scope the sentence — "in a position reached by
following these instructions" — or, better, give the move outright (R8-3).

**H2 is the opposite case, and the document undersells it.** H2's inward move is
unique in **all 2,304** legal positions meeting its visible condition, not only
the 4,616 reachable ones. "This move is always possible and unique under those
conditions; do not ask the player to check its availability" is therefore true as
written, for any position a reader can construct. That is worth saying, because
it is a stronger promise than H1's.

## R8-3 The final cage has exactly one shape, so H1 is a one-square step

Over all legal positions, a valid cage confines Black to a corner and its
neighbour **only** with the queen on one square. Normalised to Black on a1/a2:

> the queen stands on **b4** — one square in from the edge Black's pair runs
> along, three squares from the corner. Three along, one in.

All **896** legal final cages have that shape. The eight concrete posts are b4
and d2 at a1, b5 and d7 at a8, g4 and e2 at h1, g5 and e7 at h8 — the posts
[kqk-corner-final-cage-research.md](kqk-corner-final-cage-research.md) already
named for a1 as "the standard final queen posts". What is new here is that they
are the *only* ones, and that this lets H1 stop being a search.

In every one of the 416 reachable H1 states the queen stands at offset {2,3}
from the corner, and the move H1 selects is at offset {1,3}: **one square
straight towards the nearer of the two edges that meet in Black's corner.**
Implemented that way, the exported graph is **identical** to the current one —
all 173,468 states, 473,952 White choices, every Black reply, every remembered
phase, every longest-line value (`review08_variants.py`,
`corner-finish-as-a-step`).

So H1 can read, at zero cost:

> **H1 Corner finish.** If Black is in a corner, move the queen one square
> straight towards the nearer edge.

The player plays it without evaluating anything. The reader who has seen the
final-cage picture recognises the result; the reader who has not still plays the
right move. It also disposes of R8-2: a step cannot be non-unique.

## R8-4 Three things the explanations could say and do not

All verified here, none currently in the document:

1. **In the final cage the queen holds Black alone.** No square outside the cage
   is adjacent to either of Black's two squares, in either orientation. Our king
   is therefore irrelevant to the confinement and free to take any route. This is
   why phase four needs no validity condition — and I confirmed it: across all
   1,696 phase-four states, **no** F1/F2/F3 move destroys the final cage or even
   changes the band.
2. **The band is always outside the cage**, which follows from the single shape.
   F1 omits the "outside the cage" clause that F2 and F3 carry; the omission is
   harmless, but the three rules should read alike or the reason should be given.
3. **If you lose track of the phase, read it off the board.** Every legal
   position is a sound starting point — that is precisely what the 144,508 roots
   prove — so a player who forgets where they are can re-derive the phase from
   the entry conditions and still mate within 32 moves. For a method meant to be
   memorised, that is a reassurance worth printing.

## R8-5 Manhattan distance can leave the method entirely

`review07.md` already noted that "H3 and H4 use different measures — Manhattan
for the march, king distance for the hold" and accepted it because the document
says so. It is removable. H4's reducing step by **king** distance:

> **H4 King march.** Otherwise move our king to any legal square outside the
> cage. Reduce its king distance to Black if possible; otherwise keep it
> unchanged.

mates from all 144,508 starts with the **same 32-move maximum**; the mean rises
from 14.2017 to 14.2960, about one tenth of a move. Both documented H4 examples
give the same answers. In exchange, **Manhattan distance disappears from the
Words**, one of nine defined terms, and H4 becomes the same shape as F2/F3 —
reduce this distance, else hold it — with one metric in the whole method.

## R8-6 The valid cage could be two things a player can see

The counting condition is the most expensive thing the method asks for, on every
move of phases one to three:

> **Valid cage.** A cage containing at least two squares unoccupied by White and
> not attacked by our king or queen.

Here is what it is actually buying. Over the 80,980 cage positions with our king
outside and the queen not capturable — the shape of every position a permitted
queen move can create — "at least two unattacked squares" and "Black still has a
move" agree **except in 40 positions, every one of them a check**. So for a quiet
move the condition is exactly "do not stalemate Black", and the extra strictness
only ever concerns checks. At a phase entry it concerns nothing at all: White is
to move there, so Black is never in check.

Adding the check to the definition makes it visible:

> **Valid cage.** A cage in which Black is not in check and still has a move.

That mates from all 144,508 starts, raises the maximum from 32 to **33** and
lowers the mean to 14.1577. Every structural guarantee survives, re-checked with
`review08_check.py` against the variant graph: no state without a move, H1 and
H2 still unique, phase one still ≤ 3 and phase two still ≤ 2, phase four still
unable to break the final cage. All 19 example positions named in the
document give unchanged move sets; four C1 fixtures in
`tests/kqk_instructions.rs` change, none of them a position the document uses.

Combined with R8-5: 144,508 / 144,508, maximum 33, mean 14.2510.

This is a method decision, not a cleanup, and it is Daniel's. The honest summary
is: one worst-case move, in exchange for deleting the only arithmetic in the
method and giving the player two ordinary chess perceptions instead — do not
check, do not stalemate, just squeeze.

## R8-7 Three things that look simpler and are not

Worth recording, because each justifies current wording that might otherwise
look arbitrary:

| experiment | result |
| --- | --- |
| "valid cage = Black still has a move", checks allowed | **144 failing starts** |
| as above, and no check in C2/C3 either | **8 starts with no instructed move at all** |
| "Follow may not enlarge the cage" | **47,100 failing starts** |

The second is a clean little proof that the preparation moves must be allowed to
check: from Kc2 Qh3 against Ka1, C3's only free corners are h1 and h8, and both
give check. The third shows that "Follow can enlarge the cage; do not describe it
as a shrinking rule" is not a wart but load-bearing — forbid the growth and a
third of the board stops mating. [kqk-phase-two-validity.md](kqk-phase-two-validity.md)
already recorded the related result that *dropping* the two-square test from L1
admits 4,752 stalemating moves; R8-6 differs in replacing it rather than
removing it.

## R8-8 Phases three, four and five have no Information paragraph

PROJECT_DNA.md asks for phase facts — move bounds, which piece moves — under
Information in the explanations. Phases one and two have them; three, four and
five have none. The measurements:

| phase | longest run of consecutive White moves | moves |
| --- | ---: | --- |
| one | 3 | queen only |
| two | 2 | queen only |
| three | 23 | queen, and the king when no queen move is permitted |
| four | 6 | king only |
| five | 1 | queen |

The bounds are not additive: the 32-move worst case, from Ka1 Qh3 against Kc2,
spends 2 + 1 + 22 + 6 + 1.

Also unstated anywhere: **32 White moves is the whole method's maximum**, so a
player who reaches a KQK position by capture has 18 moves of margin under the
fifty-move rule. The gate asks for the move-count convention to be explained
whenever reserve is discussed; it is currently not discussed at all.

## R8-9 Smaller instruction notes

1. **C1's safety clause parses two ways.** "a valid cage with the queen not
   attacked by the black king or guarded by our king" can be read as "not
   (attacked or guarded)". L2 says the same thing unambiguously — "The queen must
   be unattacked by the black king or guarded by our king". Make C1 match L2.
2. **The safety clause is stated in exactly the right four places.** It appears
   in C1, C2, C3 and L2 and not in L1, H1, H2, H3 — and it provably has no force
   in those four: a knight-distance square is never adjacent to Black, and H1's
   forced post is a knight's move from Black's other square. The implementation
   applies the filter to every queen move, so in four of eight cases it is
   redundant. The document is right; the code could drop the dead test or say
   why it is kept.
3. **Q1 is checked only at the start, and the document does not say why.** The
   pattern does arise later: 64 reachable non-mating states have corner
   opposition and the method plays on past a mate in one. 64 of 173,468 is a good
   trade for not carrying a check through every move, but a reader who notices
   the missed mate deserves the sentence.
4. **The Q1 explanation's list of mates is not exhaustive.** It omits the queen
   stepping between the kings. Its own second example, our king on a3 against Ka1,
   says "b2 or the first rank"; with the queen on c2 the mates are Qb2, Qc1, Qd1
   **and Qa2**. The listed patterns always include an available mate, verified for
   all 376 Q1 starts, so nothing breaks; but Q1 says "play the mate in one" and M1
   says "choose any", so the explanation should not look like a closed list.
5. **"Three squares opposite the final cage"** is the wrong word for the band: it
   is parallel to Black's pair, two lines in, running away from the corner. The
   bullets underneath are exact; the summary line is not.
6. **"Invert" carries no chess meaning.** The explanation ("from an edge, the cage
   spans all eight files or all eight ranks; moving inward shortens that span")
   is the idea. A name like "Step inside" would say it. Opinion, not a defect.

## R8-10 The documented game exercises six of the fourteen rules

[TASKS.md](../TASKS.md) asks whether the existing complete game enters all five
phases. It does — verified move by move against the graph, with the rule and the
remembered phase at each turn:

```text
1. Qf3  C1      2. Qd3  L1      3. Qc2  H3      4. Qb1  H3
5. Qb2  H3      6. Qb3  H3      7. Qb4  H3      8. Qb5  H3
9. Ke3  F2     10. Kd4  F2     11. Kc5  F2     12. Kc6  F1     13. Qb7# M1
```

So it demonstrates C1, L1, H3, F1, F2 and M1, and leaves **Q1, C2, C3, L2, H1,
H2, H4 and F3** without an appearance. The task list's instruction to "keep any
additional examples needed for rules absent from the game separate" therefore
needs eight of them; the "Details and examples" section already covers C2/C3,
L2, H1, H2 and H4, so F3 and Q1 are the gaps.

## R8-11 Repository and evidence notes

1. **The current method lives on a branch named after a rejected experiment.**
   `experiment/mandatory-one-strip-switch` is 21 commits ahead of `origin/main`
   and carries the whole KQK rework — the knight-distance vocabulary, the
   four-rule phase three, the corner finish. `origin/main` still shows the old
   L-cage instructions, so the default branch of a repository whose purpose is a
   citable record does not describe the current method. The gate permits
   development branches; the naming is the problem. A branch called something
   like `kqk-phase-rework` would not invite the reading that these decisions are
   part of the one-strip experiment. The local `main` ref is also stale, pointing
   well behind `origin/main`.
2. **`review07_check.py` defines `cage` and `initial` twice each.** The first of
   each pair is dead code, and the first `cage` uses a *different* validity rule
   ("Black still has a move") from the second, which implements the document. The
   effective definition is the right one and the alignment result stands — I
   re-ran it — but in an artifact cited as independent evidence, a shadowed
   definition that answers a different question is a trap for the next reader.
3. **The README's verification status is dated 2026-10-06** and cites the 0.2.0
   verification, two KQK instruction changes ago. Its numbers are still correct —
   I reproduced 144,508 and 32 — but the KQK row should cite
   [kqk-corner-finish.md](kqk-corner-finish.md) for the current method.
4. The alignment and audit logs are named after the decision rather than the
   script that produced them. `review07_check.py` produces the alignment logs;
   saying so in [README.md](README.md) would save the next reviewer the search.

## What was not checked

The two KRK methods were not re-reviewed; the harness passes for them and this
commit does not touch them. No human play was observed, so every statement here
about what a reader will find easy or hard is a prediction, not an observation —
the gate's distinction, and it still has no human evidence on either side of it.
The experiments in R8-5 to R8-7 were measured, not reviewed: each changes the
method, and adopting any of them needs Daniel's decision and then its own
verification report.
