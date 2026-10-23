# KQK half-board B1: diagonal-corner exclusion analysis

2026-10-22. Analysis requested by Daniel; no playing change adopted.
Inspected production snapshot: `6ec38c8`, runtime `4dcfaaa6a4cb8464`.
The production instructions and controller remain unchanged.

## Why the diagonal exclusion matters

A half-board cage requires separation on one axis, not both. With White Kd6,
Black Kb7 and the queen on c7 after White's move, the queen's c-file separates
the kings. That is a file cage of depth two even though Black is on the
queen's rank and in check. The corresponding quarter-board cage requires
Black to be off both queen lines, so the same placement is not a quarter-board
cage. The difference in B1 exclusions follows from different cage geometry.

The other example is similar: with White Kd5, Black Kb8 and Qb6 after White's
move, rank six separates the kings, making a rank cage. Black sharing the
queen's file does not invalidate that half-board rank cage.

Daniel's tentative initial Kd6/Qc2 against Kb7 already has a file cage and
does not enter B1. Moving the starting queen to d8 gives an actual B1 witness:

```text
White Kd6, Qd8; Black Kb7; White to move
3Q4/1k6/3K4/8/8/8/8/8 w - - 0 1
```

There is initially no cage. Qc7+ is legal, guarded and the sole safe
cage-building move before the diagonal-corner exclusion. Removing just that
exclusion therefore allows B1 Qc7+. After Black's legal Ka8, both half-board
cages exist. B1 proceeds to phase two; S3 permits rank play. The unchanged
rank-play rules prescribe FR6 Kc6, which stalemates:

```text
1. Qc7+ Ka8 2. Kc6 stalemate
```

The existing exclusion removes Qc7. B1 then supplies no candidate. B2 also
supplies none because Qd8 is already on an empty edge line. B3 selects Qh8.
No repair or new fallback is needed in the adopted method.

This is the reflected version of the earlier Kd3/Qd1 against Kb2 witness.
The historical [edge-only exclusion experiment](kqk-half-forward-b1.md)
reported 32 failing starts and led to the
[adopted all-neighbours exclusion](kqk-half-forward-b1-adopted.md). Those
figures belong to that retained old experimental source, not a new census.

## Scope of the new checks

The committed [Rust diagnostic](../examples/kqk_half_diagonal_exclusion.rs),
commit `f2ec2db7851aa258c38c1019c211e397de341790`, pins runtime
`4dcfaaa6a4cb8464`. It confirms the current B3 choice, the injected safe
cage-building move, Black's corner reply, both subsequent cages, the precise
FR6/FF6 king move and final stalemate in all eight orientations. This directly
queries the existing public downstream controller; it does not remove the
production exclusion. Native Windows execution passed with security unchanged.
Probe LF SHA-256:
`8f5a902b946950457f529d645a918d543dc9a43e6e1158bdf73a9cb609645b40`.

The separately committed [Python oracle](../tools/checks/kqk_half_diagonal_exclusion.py)
at `361e024` uses python-chess legality and the literal half-board separation
definition. It checks the raw and filtered B1 sets and legal three-ply
stalemate in all eight symmetries. Its
[retained results](evidence/kqk-half-diagonal-exclusion-2026-10-22.json)
record every FEN, candidate set, counterfactual line and checker identity.
The checker was committed before that recorded run. No all-start current
variant measurement or adopted method change is claimed.

Reproduce with:

```text
cargo run --release --example kqk_half_diagonal_exclusion
python -X utf8 -B tools/checks/kqk_half_diagonal_exclusion.py --output target/kqk-half-diagonal-analysis.json
```

The Rust diagnostic is pinned research: retain its pin and check out the
recorded source if subsequent production edits change the runtime identity.

## Availability wording

The general instruction already chooses the first rule supplying a candidate.
Consequently, when every safe cage-building move is excluded, B1 supplies no
candidate and the scan continues at B2. The current method is defined in that
case; its after-Black continuation is not executed without a White move.

Nevertheless, B1's initial existence test mentions safe cage-building moves
before stating the exclusions. For clearer local mathematical structure,
recommend forming the full eligible set first and then saying:

> After these exclusions, if any moves remain, choose as follows.

The subsequent rank/file minimum choices and after-move continuation can then
be scoped to that condition. This is an editorial recommendation pending
discussion, with unchanged exclusions, priorities and candidates. It is not
an adoption or justification for removing the diagonal condition.

## Follow-up: combine the two corner conditions

Daniel proposed replacing the separate corner and neighbouring-square cases
with one condition: Black is in a corner or at king distance one from that
corner. This is exactly the corner's 2-by-2 block, including the diagonal
square. For a8 the block is a8, b8, a7 and b7.

The equivalence is algebraic: distance zero or distance one is distance at
most one. A separate coordinate enumeration checked all 4,096 ordered
Black-square/queen-destination pairs, including coincident squares, against
the two existing exclusions and found zero differences. This does not change
the safety test or the requirement that the move actually make a cage.

Recommended combined exclusion:

> If Black's king is in a corner or at king distance one from a corner,
> exclude queen destinations at knight distance from that corner.

Daniel's proposed B1 opening also places exclusions inside the existence
condition: an eligible cage-building move must remain after filtering before
the three rank/file choices apply. Both wording proposals preserve play.
This follow-up evaluates the proposal against snapshot `9b7d066`, runtime
`4dcfaaa6a4cb8464`; the playing documents and controller were not edited.

## Adopted wording

Daniel approved implementation on 2026-10-22. B1 now includes safety and the
combined corner exclusion within its availability condition, followed by
the existing rank-only, file-only and both-axis choices. The continuation
remains "Then after any Black move, proceed to phase two." It applies after
the rule supplies and plays a move. The controller and permitted moves are
unchanged; the equivalence check above covers the combined exclusion.
