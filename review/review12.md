# Review of de8e0d6 — the quarter-board method, re-derived from the ground up

Reviewed 12 October 2026 at Daniel's request, on commit **de8e0d6** of branch
`further-grinding`, "Refine quarter-board instructions and split connection
rules". Runtime source identity **`b7a958e86f1a9c91`**. Scope: **KRK
quarter-board**, read from the first line of `docs/krk-quarter-board-method.md`
and the first line of `src/quarter.rs`, with no finding carried over from the
earlier quarter-board records. Daniel asked for this one before going final.

[review12_check.py](review12_check.py) implements all eighteen ordinary rules
and the three Quick shapes from the document alone — its own cage, cage size,
guarded square, final targets, C4 two-move preparation, R2 manoeuvre and
mating sequences — and compares them with the implementation over the whole
reachable domain. Two measurements come from throw-away builds and say so.

**This review does not count towards the publication gate's two independent AI
reviews.**

**What was run.** `cargo test --all-targets` (58 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `krk_daniel --quarter audit`,
`graph`, `moves`, `review12_check.py`, and three patched builds.

## Verdict

**The ordinary rules are in excellent shape.** C1–C4, B1–B4, R1, R2, FR1/FR2,
FF1/FF2 and all four mating rules agree with the implementation on **all
178,044 states and 472,288 White choices** — zero differences against an
implementation written from the document's words. Every worked example and all
ten rows of the Q1/Q2/Q3 table are correct. No state is without a move.

**One real defect, and it is in the Quick tasks** (Q12-1). "Find and play the
mate in at most three moves" is sound only if the player carries out a mating
sequence they have found. Read the way every other rule in the document is read
— one move at a time — it permits **3,216 starting positions to go unmated**,
with a two-move shuffle I can show. The implementation plays the shortest mate
and is safe; the document permits strictly more in **1,628 of the 1,824** Quick
positions. This is the thing to fix before going final.

**Three documentation gaps** that cost nothing in play but matter for a reader
learning from the page (Q12-2 to Q12-4), and **one measured simplification**
that is the exact analogue of the KQK change just adopted (Q12-5).

## Reproduced

| claim | result |
| --- | --- |
| 175,168 / 175,168 starts mate under every choice and reply | reproduced |
| maximum 33 White moves, mean 23.828210632 | reproduced |
| 178,044 states, 472,288 White choices | reproduced |
| source identity `b7a958e86f1a9c91` | `build-id` matches |
| "one pass through the phase's rules always provides a move" | **0** states with no instructed move |
| phase five mates "in at most two White moves" | longest run **2** |
| Quick covers 1,824 positions: 952 mate in one, 684 in two, 188 in three | reproduced exactly |
| the ten-row Q1/Q2/Q3 table | every quoted first move is permitted, all ten rows |
| `Kc1 Rd1` vs `Ka2`: no phase-zero match, B4 plays `Rd2`, then B1 | reproduced, `Rd2` unique |
| `Kc1 Re3` vs `Ka2`: C4 permits `Re2+`, then C1 owns the mate and `Rb2` is excluded | reproduced; `Rb2` does stalemate and is not offered |
| `Ke5 Rd4` vs `Ke3`: R2 requires `Kd5` | reproduced, unique |
| `1...Ke2 2.Ke4 Kf2 3.Rd3` completes the manoeuvre; `1...Kf3 2.Re4` is R1 | both reproduced, with the manoeuvre recorded |
| the rank-cage and file-cage finishes at a1 | both replay to mate |

## Q12-1 "Mate in at most three moves" is unsound read move by move

The three Quick rules, and C1 and B1, all say: *find and play the mate in at
most three moves*. Two readings are available, and the document does not choose
between them.

- **Commit to a sequence.** Work out a forced mate of at most three moves and
  carry it out. Sound by construction.
- **One move at a time.** Each turn, play a move that keeps a forced mate within
  three available. This is how every other rule in the document is applied, and
  the procedure says "After Black's reply, follow the rule's continuation. If
  none is given, restart the phase's rules…".

The second reading fails. Measured on a patched build that retains every move
forcing mate within three: **3,216 of 175,168 starting positions no longer
mate**. Here is the whole of it, from `Kc1 Rd1` against `Ka1` — a Q1 position:

```text
White Kc3, Re1, Black Ka2
   Kc2  Ka3
   Kc3  Ka2      and the position repeats
```

Both king moves keep a forced mate within three available, which is exactly why
the wider reading permits them, and neither makes progress. The budget never has
to decrease, so the shuffle can continue for ever.

The implementation does not have this problem: `quick_mate_moves` tries
`moves_left` 1, then 2, then 3, and returns the first non-empty set — the
**shortest** mate only. That is sound, and it is also narrower than the document
in **1,628 of the 1,824** Quick positions (Q1 336, Q2 564, Q3 728). From
`Kc1 Rb3` against `Ka1` the implementation offers one move; the document's
wording permits ten.

So the project's contract — "each implementation returns every move those
instructions allow" — does not hold for the Quick tasks, and the reading under
which it would hold is the unsound one.

**Suggested fix**, either of:

- *"find and play the fastest mate"* — then the implementation is exactly right,
  and 1,824 positions have a verified move set; or
- *"find a mate in at most three moves and play it through to the end"* — sound,
  wider than the implementation, and it would need its own measurement.

The explanation already leans the second way — "Once a mating task applies,
concentrate on completing that mate even when the king positions change" — but
that is advice, not an instruction, and the rule text is what a reader will
follow.

## Q12-2 The phases have no stated goals

"How to perform the instructions" says:

> If none is given, restart the phase's rules unless **its goal is reached**;
> then proceed to the next phase.

No phase states a goal. Each states an entry condition instead, as prose in bold
— "Use these rules when our king and rook are not connected". The goals are
guessable (connected, a cage, one line, both final targets, mate) but a reader
following the procedure literally has nothing to check. The KQK document gives
every phase an explicit **Result:**; this one should too, and then "its goal"
has a referent.

## Q12-3 No phase move bounds except phase five's

PROJECT_DNA asks for phase facts — move bounds and which piece moves — under the
explanations. Phase five states its bound ("at most two White moves") and the
Quick rules state theirs. Phases one to four state none. Measured here:

| phase | longest run of consecutive White moves | moves |
| --- | ---: | --- |
| zero (Quick) | 3 | rook or king |
| one, connect | 2 | rook only |
| two, build | 2 | rook (B2, B4) or king (B3) |
| three, reduce | **27** | rook (R1) or king (R2, with its rook follow-up) |
| four, final cage | 12 | rook (FR1/FF1) or king (FR2/FF2) |
| five, mate | 2 | rook only |

Phase three's 27 is nearly the whole 33-move maximum, which is worth saying
plainly: the squeeze is the method, and everything else is short.

## Q12-4 Three invariants the code relies on and the document does not state

All three verified here; none can go wrong in play, but each is a place where
the document and the implementation would part company in a position a learner
could set up.

1. **B4 presupposes a shared line.** "Move the rook one square perpendicular to
   the rank or file it shares with our king" has no meaning when the pieces are
   only diagonally adjacent, and `src/quarter.rs` yields no move there. It never
   matters: of the 2,460 phase-two states with the pieces diagonally adjacent,
   every one is handled by B2 (2,452) or B1 (8) before B4 is reached.
2. **FR2/FF2 with our king already on the final king target.** The document
   would have the king move to the nearest square to a target it is standing on,
   i.e. step off it. The implementation returns no move, with a source comment
   that ordinary play cannot create the position. Confirmed: **0** such states.
3. **A cage is lost in play only inside R2's manoeuvre.** 3,960 moves from a
   caged, connected position lead to a connected position with no cage — all of
   them R2 king steps onto a cage wall, all of them carrying the recorded
   follow-up, and after an R2 move the implementation never falls back to phase
   two. That matters because the document's phase order is forward-only: were a
   cage lost outside the manoeuvre, "proceed to the next phase" could not send
   the player back to phase two, while the implementation would go there. The
   manoeuvre is the only case, and the document describes it correctly.

Worth noting on the other side: C2, FR1, FR2, FF1, FF2 and all four mating rules
always have **exactly one** permitted move, so most of the method is forced once
the phase is known.

## Q12-5 The last area minimisation can go, as it did in KQK

C2 says "do so, making the **smallest available cage**". It is the only place in
the method that asks the player to minimise an area, and it does real work: of
the 60,312 C2 states, **22,600** offer two or three cage-making connections to
choose between (12,552 with two, 10,048 with three). After the filter the move is
always unique.

Dropping the requirement — C2 keeps every cage-making connection — measured on a
patched build:

| | smallest available cage | any cage |
| --- | ---: | ---: |
| mating starts | 175,168 / 175,168 | **175,168 / 175,168** |
| longest line | 33 | **33 — unchanged** |
| mean | 23.828210632 | 24.247602302 |

Nothing in the worst case, **0.42 moves in the mean**, and the player stops
comparing cage areas when connecting. That is the same trade as K2's adjacency
change in KQK, which cost 0.063 moves, and the same kind of gain.

**R1's comparison is not removable the same way.** "Making the cage strictly
smaller" looks as if it could be replaced by "move the rook towards the black
king's line", but it cannot: the two disagree in **11,088** rook moves, because
R1 legitimately allows the rook to cross Black's line and still shrink. From
`Ka1 Rh2` against `Kc3`, `Rb2` crosses the c-file and takes the cage from 56 to
49. R1 compares the new cage with the old one, which is a far easier task than
minimising over candidates, so this is where the counting should stop.

## What was not checked

The half-board and KQK methods. No human play was observed, so every statement
here about ease of play is a prediction. Q12-1 needs a wording decision from
Daniel and, if the sequence reading is chosen rather than the fastest-mate
reading, its own full measurement; Q12-5 changes the method and would need its
own verification report before adoption; Q12-2 to Q12-4 are wording only, with
no effect on measured play.
