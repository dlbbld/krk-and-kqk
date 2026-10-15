# KQK quarter-board: local stalemate pictures and a corner-start finish

2026-10-15. Bounded research requested by Daniel. No production controller or
playing-method document is changed, and no complete quarter-board method is
adopted or verified here.

## Requested scope and presentation

Daniel resumed the queen quarter-board work after the half-board corner
finish. He asked to check concrete queen and king instructions against
stalemate, a corresponding phase zero, and king steps to shrink targets with
only two ranks or files left. His proposed cage pictures are interpreted as
Black in a corner or on the neighbouring edge square, with the queen creating
the corner trap directly or by check.

The recommendation is to write the target-band march and mate once inside the
quarter-board document, and give phase zero an explicit continuation there.
That keeps the method self-contained without repeating its finishing rules.
The quarter-board method document and full controller do not yet exist in this
repository; the existing finish is specified in the
[cage-knight instructions](../docs/methods/kqk-cage-knight-method.md) and the
[quarter-board final-cage proposal](kqk-quarter-final-cage.md). A later adopted
quarter document should contain its own finishing instructions rather than
requiring the player to consult another method.

## Queen cage-building pictures

Enumerate all **11,172 legal resulting guarded-cage arrangements with Black
to move**, using the quarter-board definition: our king guards the queen and
stands outside the inclusive rectangle. These are destination arrangements,
not counts of distinct source moves.

Exactly two two-square-interior pictures occur:

1. **Black is in the corner; the queen is at an inward knight post from that
   corner.** The 40 arrangements are all stalemate. For a8, the posts are c7
   and b6.
2. **Black is on the edge square next to the corner; the queen checks from
   the corresponding inward knight post of that corner.** The 40 arrangements
   force Black into that corner. Keeping the queen fixed and making any legal
   king move then stalemates. For example Kd7/Qc7 against Kb8 forces ...Ka8.

These are precise local pictures to exclude from cage-building moves. Merely
testing whether the queen gives check would miss the second trap. Conversely,
do not prohibit all small cages indiscriminately: the 20 guarded arrangements
with one interior square are immediate checkmates, not stalemates. For
example Kc6/Qb7 against Ka8 is mate with Black to move.

Within the guarded-cage scope, no other arrangement is stalemate. This does
not establish a complete rule for connecting moves that do not create a cage,
or for king moves that temporarily lose the cage.

## King shrink-target moves in two-line cages

"Two lines" means that the smaller interior dimension is two, excluding the
queen's walls. There are 1,352 legal guarded starting positions in this scope.
Among their **960 legal king moves onto shrink targets**, 96 stalemate and
864 do not.

The following proposed local condition catches exactly the 96 bad moves:

> In a two-line cage, if Black's king is on a board edge and our queen is at
> knight distance from it, do not move our king onto a shrink target.

For example Ke5/Qe6 against Kf8: Kf6 stalemates. The condition must include
Black on an edge, not just a corner. Conversely Kc3/Qc4 against Kb7 permits
the safe shrink-target step Kb4. A blanket ban whenever two lines remain
would remove that necessary route.

Apply this exclusion to both R3 and R5's candidate moves. Merely skipping R3
would let R5 choose the same bad target in some positions. For example
Ke7/Qf8 against Kh7: R5's orthogonal Kf7 would stalemate; Ke8 is permitted.

The [earlier queen-first proposal](kqk-quarter-two-line.md) can replace its
global stalemate filter with this local king condition while retaining its
existing requirement of at least three interior squares for queen cages.
Every choice and rule agrees in all **1,536 reachable states**, including R2
restorations. All 1,352 starts reach a usable one-line cage within 13 White
moves. This is a bound to the one-line cage, not to mate. The blanket-ban
negative control still permits repetition from 424 starts.

This successful bounded replacement does not adopt the full queen-first
proposal or settle the unguarded, nonfinal one-line handover.

## Proposed phase zero and reuse of the finish

Use the half-board starting pictures: Black in a corner, with our king in
opposition or our queen at knight distance. First take a corner-opposition
mate in one. Otherwise shift the queen to the final post, handling an occupied
shift by Qc6+ followed by Qb5 (reflected as appropriate).

Before referring to the finishing phase, establish its entry conditions.
There are **eight wall entries** where a direct reference would be invalid:

**Kd8/Qc7 against Ka8: 1. Qd7 Kb8.**

Our king on d8 is on the queen's wall and is inside the inclusive rectangle.
The target-band finish requires it outside. The concrete extra instruction
is to move our king one square along the board edge away from the original
corner: **2. Ke8 Ka8**, then enter the target-band finish. This works in all
eight reflected/rotated cases. The blocked queen-shift route needs no such
wall repair.

The bounded model includes every legal reply and every move allowed by the
written T1–T3/M1 finishing rules, without a general stalemate filter:

| Initial branch | Starts | Maximum White moves through mate |
| --- | ---: | ---: |
| Corner opposition | 376 | 1 |
| Ordinary queen shift | 448 | 8 |
| Blocked queen shift | 8 | 4 |
| Total | 832 | |

All 1,696 reachable preparation-and-finish states terminate. Once a starting
condition applies, the entire route leads through mate; it does not return
to ordinary connection or reduction. The model reuses only the existing
written finishing tail after verifying its entry conditions, not the
cage-knight preparation rules or a production controller.

## Evidence and limits

Exact committed checker, reusable model and input snapshot:
**e5eb0ee5219ec5e20cf24500f87490e5cf4842c5**.

The [raw results](evidence/kqk-quarter-local-stalemate-results.json) record all
input SHA-256 values normalized to LF, scope and python-chess version 1.11.2.
At recording time each hash was checked against that retained commit. There
is no new Rust build or runtime source identity: production code is unchanged.

Reproduce with:

```
python tools/checks/kqk_quarter_stalemate_check.py
```

The [checker](../tools/checks/kqk_quarter_stalemate_check.py) imports the
[reusable bounded model](../tools/checks/kqk_quarter_stalemate_model.py) and
retained research helpers. It asserts that its inputs match committed bytes
before recording results. Default output is ignored `target/`. Five focused
tests cover the checking trap, an immediate mate, the narrower shrink-target
condition, its application to R5 and the wall-entry boundary. The existing
65-test Python suite passed, followed by the added R5 regression test.

The earlier globally filtered model is used only as a reference for the
two-line move-set comparison. The new local policy itself does not search
for stalemate. Outcome checks in the research driver diagnose failures;
they do not select or exclude moves from that policy.

Connection C2–C4, cage building, wider reduction and all later handovers have
not been combined into one method. In particular, connecting moves may fail
to create a cage, and a general prohibition cannot be removed from those
unresolved experiments on the strength of this guarded-cage check. Full
termination and concrete continuations need checking after the parts are
specified and combined. Human usability remains separate.
