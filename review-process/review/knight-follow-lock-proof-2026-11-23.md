# Knight Follow book: one proof that the queen reaches a lock square

**Status, later on 2026-11-23.** Daniel decided that this proof does not
belong in the island book: it is a mathematical piece, and the book is for
playing. The chapter is removed. In its place a short note at the end of the
Follow chapter says that the book does not explain why the queen always
reaches a lock square, that an explanation is quite complex, and that the
property is verified by computer over all 144,508 legal starts. The chapter
as described below is in the book at commit `e37a7ebc`. The checks in this
record are unchanged.

Asked by Daniel in chat on 2026-11-23. He read the chapter "How it works ·
Why does the queen always reach the queen cage lock square?" of the Knight
Follow method book and found no coherent proof in it: the formula "w + h = 3
+ the sum of Black's two gaps" came without a reason, the sections did not
say what each was for, and the chapter jumped from the lock square to the
one-line quarter cage without saying how the two connect. He asked for a
proof that states its claim first and ends with it.

Reviewer: Claude, 2026-11-23. Adopted graph of commit `9e03d172`, runtime
source identity `b3b10fc94a20f447`. No instruction and no controller is
changed. This is not an independent instruction-first review and does not
count towards the two independent AI reviews of the publication gate.

## What the chapter says now

Claim: whatever Black replies and whichever allowed move White chooses, the
chase (the following phase) ends with the queen on a lock square of the cage
corner.

One number is followed, the cage total: files plus ranks of the quarter
cage, walls included. At knight distance it equals 5 plus Black's distance
to the corner (files plus ranks from Black's king to the cage corner).

1. The cage total never rises. Every queen move of the chase lowers it,
   except a follow; a follow and a king wait keep it.
2. It cannot stay the same for long: at most seven follows one way, one king
   wait and seven follows back.
3. At a cage total of 6 the queen is on a lock square or reaches one with
   her next move.

Conclusion: the total falls until it is 6, and then the lock is there.

The argument is the one of the
[development proof](../../decisions/kqk-knight-follow-chase-proof.md) with
one measure in place of its label 1 + 16D + 8A + R: the cage total is D + 5.

## Why the one-line quarter cage is no longer a step

Daniel proposed to open with: once a one-line quarter cage is reached, the
queen easily reaches the lock square, so only the arrival at a one-line
quarter cage needs proof. Under the adopted rules this does not hold. With
White Ka1/Qb2 against Kd1 the cage towards h1 has one rank inside, and the
adopted follow Qc3 widens it to two. The
[record of 2026-11-23](../../decisions/kqk-knight-follow-direct-line-and-waits.md)
already notes this under "Which milestone is enough?". The route through the
one-line quarter cage is a proof only for a method that keeps the first such
cage, which is an experiment, not adopted. The chapter therefore proves the
lock square directly and no longer mentions the one-line quarter cage. The
passages on king-move and file-plus-rank distance and the countdown triple
are replaced by the three steps.

## Facts checked on the full graph

Every position-and-memory state of the following phase, every permitted
White move (rules 3.1 to 3.6) and every legal Black reply.

| Where the queen stands after White's move | Moves |
| --- | ---: |
| 3.1 Corner finish: on a lock square | 1,400 |
| 3.2 and 3.3 Invert: at knight distance | 4,344 |
| 3.4 Restore: at knight distance | 24,056 |
| 3.5 Follow: at knight distance | 11,816 |
| 3.6 King waiting move: queen already at knight distance | 5,264 |

| Rule | Change of the cage total |
| --- | --- |
| 3.1 Corner finish | −1 (768), −2 (632) |
| 3.2 and 3.3 Invert | −3 (2,424), −5 (1,920) |
| 3.4 Restore | −1 (8,200), −2 (14,712), −3 (1,144) |
| 3.5 Follow | 0 (11,816); every follow is one diagonal step |
| 3.6 King waiting move | 0 (5,264) |

The restores by −3 start from farther away than knight distance, on the
first move of the chase.

- At knight distance the cage total minus Black's distance to the corner is
  5 in all 45,480 cases.
- Black's replies at knight distance: one straight step nearer (distance −1,
  34,440 edges), one diagonal step nearer (−2, 27,616), or a diagonal step
  that keeps the distance and knight distance (the trade, 36,464). No other
  reply occurs.
- Runs of follows and king waits: the longest has 10 White moves, and no run
  has more than one king wait. Two follows in a row always go the same way
  (21,552 pairs); a follow after a king wait is always reversed (9,888).
- The cage total in the chase is between 6 and 15. Every queen on a lock
  square has total 6. With total 6 and Black to move the queen is on a lock
  square (3,592 edges) or on the square between the two lock squares; from
  there the next follow locks (2,496), or one king wait and then the follow
  (192).
- The longest chase has 23 White moves, for example from White Ka1/Qg2
  against Ke3.

The example lines in the chapter were looked up in the graph: Kd2/Qc4
against Kb6 with all continuations to b5 or d7; Ka1/Qb3 against Kc5 with
…Kd4 Qc2 Ke3 Qd1 Kf2 Qd3; Ka8/Qb6 against Kc8 with Ka7 Kd7 Qc5 and the walk
to Qg1, …Kh4 Qg2; Kd2/Qc6 against Ka7 with …Kb8 Qd7.

One claim of step 1 rests on enumeration and the chapter says so: on the
first turn of the chase a restore or a corner finish is always available
when the queen is not at knight distance. The geometric steps are the
formula, Black's three replies, the copied step of restore and follow, the
diagonal walk and the single king wait.

## Reproduction

In [knight-follow-lock-proof-2026-11-23](knight-follow-lock-proof-2026-11-23),
on the graph from `kqk_daniel --knight-follow graph`:

- `chase.py <graph>`: the tables above, the runs and the longest chase.
- `six.py <graph>`: the cage total of 6.
