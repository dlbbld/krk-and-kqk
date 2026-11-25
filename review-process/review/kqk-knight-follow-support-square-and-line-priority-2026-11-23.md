# Knight Follow: the king's support square and the one-line priority

Asked by Daniel in chat on 2026-11-23, after
[Codex's handoff](../feedback/kqk-knight-follow-design-handoff-2026-11-23.md)
and its [record of the discussion](../../decisions/kqk-knight-follow-direct-line-and-waits.md).
Reviewer: Claude, 2026-11-23, on commit `f17b3a26` of `codex/post-0.7.0`.

Everything here is an **experiment**. The adopted instructions and the
controller are unchanged; adopted runtime source identity `f22ca3c8c77ccf8d`.
This is not an independent instruction-first review and does not count towards
the two independent AI reviews of the publication gate.

## Questions

1. Why does our king go to c7 (corner a8, queen on b5) and not to c6, and how
   much would c6 save?
2. What does the method look like if creating a one-line quarter cage gets
   priority over the knight-distance queen move?

## Where c7 comes from

Until 2026-10-15 the queen method let the king go to any of three squares
(c6, c7 or c8 for the lock b5). On that day Daniel asked for one fixed square
instead, accepting a longer line for simpler instructions
([decision](../../decisions/kqk-fixed-finish.md), commit `05ba8cc6`). The
middle square of the three was taken. The inner square as the single fixed
square was not measured then.

## Result 1: the inner square saves two thirds of a move

"Inner square" means two diagonal steps from the corner: c3, c6, f3 or f6. It
guards the mating square, and it is the same square for both locks of a
corner, so the table needs one king square per corner.

All 144,508 legal starts, longest game over every permitted White move and
every Black reply, in White moves:

| King's support square | Longest | Mean | Shorter | Equal | Longer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Adopted (c7 for b5, b6 for d7) | 32 | 14.7251 | | | |
| Inner square only (c6) | 31 | 14.0477 | 99,780 | 42,840 | 1,888 |
| Nearer of the two | 31 | 14.0346 | 99,780 | 44,728 | 0 |
| Nearest of the old three | 31 | 14.0308 | 100,324 | 44,184 | 0 |

Every difference is exactly one move. Rule 4.1's stepping instruction still
gives exactly one king move in every position with the inner square. Offering a
choice of squares gains another hundredth of a move and removes the 1,888
longer starts.

A start that gets longer: White Kc1/Qd1, Black Ka1. Adopted 5.Kc2 and 6.Qb2#;
with c3 as the square 5.Kc2, 6.Kc3 and 7.Qb2#.

Check: the inner-square graph was replayed with python-chess (472,496 White
moves, every reply present, all mating moves are mate, no problem). The other
two rows have recomputed values without that replay. No repetition check was
run; the change touches only phase four, where the queen stands still and the
graph has no cycle.

## Result 2: priority for a one-line cage

Reading tested, as in Daniel's line 15.Qb2+ from White Ka1/Qc2 against Ka3:

- In phase three, if a queen move to a square guarded by our king or not
  attacked by Black's king makes a valid one-line quarter cage, play it.
- While a one-line cage exists, stay on its wall: take the lock when the queen
  can; otherwise follow along the wall to knight distance; otherwise make one
  king step outside the cage.

The second part is needed. Without it rule 3.5 leaves the one-line cage at
once: after 15.Qb2+ Ka4 it plays Qc3.

| Procedure | Longest | Mean | Shorter | Equal | Longer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Adopted | 32 | 14.7251 | | | |
| Priority before 3.1 | 29 | 14.4996 | 44,480 | 58,264 | 41,764 |
| Priority after 3.3, before 3.4 | 29 | 14.4996 | 44,480 | 58,264 | 41,764 |
| Build only where the king would wait | 30 | 14.0986 | 38,988 | 104,232 | 1,288 |
| Priority and inner square | 28 | 13.7940 | 80,624 | 35,952 | 27,932 |
| Build only where the king would wait, and inner square | 29 | 13.3663 | 115,572 | 25,768 | 3,168 |

The first two rows after the adopted one reproduce Codex's figures (29 and
14.4996). The place in the rule order makes no difference. The row "build only
where the king would wait" is my own additional variant: the build replaces
rule 3.6's king move and has no priority over the queen's ordinary moves.

With priority, the changes range from nine moves shorter to eight longer. Most
of the 41,764 longer starts lose one to three moves: taking the line early
commits to the far corner of that edge, where the adopted inversion would have
chosen the nearer one.

From Daniel's start (White Ka1/Qh3, Black Kc2) the adopted longest game is 32.
With priority it is 28: his line with 15.Qb2+ mates on move 26, and Black does
two moves better with 3...Kd3.

The old chase rules all stay in use under priority (3.1, both inversions,
restore, follow and the king wait still occur). The proposal adds four rules
and shortens the end; it does not replace the explanation of the chase.

Check: the priority graph, the priority-and-inner-square graph and the
wait-only graph were replayed with python-chess without a problem. Codex's
history checks cover the priority procedure; I did not repeat them.

## Reproduction

Apply [the experiment patch](kqk-knight-follow-experiment-2026-11-23.patch) to
a separate copy of commit `f17b3a26` and build `kqk_daniel`. Two environment
variables select the variant; unset, the program plays the adopted method and
its graph equals the adopted one apart from the source line.

- `KF_SUPPORT`: 1 inner square, 4 nearer of the two, 5 nearest of three
  (2 and 3 are the same sets with a looser king step and are not reported).
- `KF_LINE`: 1 keep an existing one-line cage, 2 priority before 3.1,
  3 priority before 3.4, 4 build only where the king would wait.

Export `kqk_daniel --knight-follow graph` for each setting, then run
[the value script](kqk_knight_follow_experiment_values.py) with the adopted
graph first and [the replay script](kqk_knight_follow_experiment_verify.py).

## For Daniel's decision

1. Whether to adopt the inner square as the support mating square of Knight
   Follow. The frozen queen methods share the present table and would keep it.
2. Whether to pursue the one-line priority, and in which form.
