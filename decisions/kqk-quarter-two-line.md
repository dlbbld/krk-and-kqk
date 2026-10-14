# KQK quarter-board: queen-first transition from two lines

Development research following the [new-final-cage investigation](kqk-quarter-final-cage.md).
Daniel proposed advancing the queen into a one-line cage when only two ranks
or files remain, allowing a diagonal move and preferring the final cage directly.
He confirmed that the proposed king-step restriction concerns R3's shrink target.
His example also permits the queen to leave our king's protection before the
final cage, provided its new square is unattacked.

## Daniel's example works

White Ke5/Qe6, Black Kf8, White to move:

**1. Qd7 Kg8 2. Qe7**

Qd7 creates a one-line cage without king protection. Qe7 then creates the new
final cage g8/h8. Both queen destinations are unattacked; our king stays outside
the inclusive cage. In the initial position, **1. Kf6 is stalemate**.

Here "two ranks" counts the remaining ranks on Black's side, excluding the
queen's wall: ranks seven and eight, with the queen initially on rank six.
The same convention applies to files.

## Prefer the queen advance; a blanket R3 ban is too broad

With other quarter-board rules retained, the two readings differ:

| Variant | Guarded two-line starts | Universally reach a usable one-line cage | Starts permitting repetition |
| --- | ---: | ---: | ---: |
| Forbid R3 throughout all two-line cages | 1,352 | 928 | 424 |
| Queen advance first; retain R3 when needed | 1,352 | 1,352 | 0 |

Every permitted White choice and every legal Black reply is included. Neither
variant has a local move gap, capture or stalemate edge. The blanket prohibition
fails through repetition, despite supplying a move everywhere.

For example, White **Kc3/Qc4**, Black **Kb7**:

**1. Kd3 Kb6 2. Kc3 Kb7**

This returns to the starting position. Both king moves obey the retained R5,
guard the queen, and avoid both shrink targets. Black is off the board edge,
so no queen move can yet establish a one-line cage with Black inside it.
R3's **Kb4** is legal and does not stalemate here; prohibiting it removes the
ordinary route into the R3--R2 reduction manoeuvre.

Thus the verified refinement is a **queen-first priority**, not a universal
prohibition on our king stepping to a shrink target whenever two lines remain.
That refinement remains a proposal for Daniel to consider, not an adopted
replacement for his broader restriction.

## Exact scope of the successful variant

All initial positions have a guarded queen, our king outside the inclusive
quarter-board cage, and a minimum interior dimension of exactly two. The model
uses the current global stalemate exclusion as a **temporary research baseline**;
the task of replacing it with concrete player guidance remains open.

The selection order, outside an already active R2 restoration, is:

1. A safe queen move directly creating the new final cage, if available.
2. Otherwise a safe queen move creating another one-line cage with at least
   three interior squares. In either case the queen may be unguarded if
   unattacked; our king must remain outside the inclusive cage.
3. Otherwise an ordinary guarded R1 shrink, retaining the smallest qualifying
   inclusive cage and the restriction against crossing Black's rank or file.
4. Otherwise R3, then its complete R2 restoration after Black replies.
5. Otherwise R5. R4 is omitted.

Queen advances also retain the non-crossing restriction. No size-one or size-two
interior cage is accepted. Merely avoiding immediate stalemate is insufficient:
a checking move can create a size-two strip and force Black into the corner.
The minimum of three makes the exit suitable for the new final-cage geometry.

The blanket-ban variant differs only by removing R3 and also forbidding R5 from
landing on either shrink target. The successful variant has 1,536 reachable
position-and-restoration states, including 184 R2 states; R3 supplies moves in
160 states. Its maximum is **13 White moves to a usable one-line cage**, not
to checkmate. Direct final cages are preferred over longer strips throughout.

With Black instead on g7 in Daniel's initial example, Qd7 does not create a
one-line cage. The existing R1 still supplies **Qf6+**. This check retains that
ordinary queen shrink ahead of king approach; omitting ordinary R1 in the
two-line case would be another variant requiring its own check.

## Handover still needs checking

An exit can now be an **unguarded, nonfinal** one-line cage. The preceding
final-construction experiment checked only guarded one-line entries, so its
seven-move result cannot simply be applied to every new exit. Daniel's Qd7--Qe7
example works, but the general unguarded one-line finish remains to be checked.
Wider cages, earlier phases, the full mating bound, phase zero and removal of
the global stalemate test are also outside this result.

## Reproduction

The exact checker and imported local helpers were committed before recording
the [raw result](evidence/kqk-quarter-two-line-results.json):

- Code/checker commit: `56ac3e9e5ab394c58b37be5e20bd8a10f598ae81`.
- Checker SHA-256, UTF-8 normalized to LF:
  `8a0a12fe6f8ee48aabdbfc1fa90a4b00fbb7dd7b869a26e5aef00ffceb258da3`.
- Chess legality and replies: python-chess `1.11.2`.

Run `python tools/checks/kqk_quarter_two_line_check.py` from that retained
snapshot. Results default to ignored `target/`; `--output` selects another
path. Before recording, it compares itself, its two imported local helpers and
both source instruction documents with the committed snapshot and records LF
hashes. The checker builds both complete graphs and solves universal
termination, retaining the R3--R2 continuation as explicit memory.

Five focused tests cover Daniel's example, releasing queen protection before
the final cage, final-cage priority, the blanket-ban repetition and a checking
but too-small exit. All 60 Python tests pass; document gates pass. No production
runtime or existing playing instructions were changed or measured here.
