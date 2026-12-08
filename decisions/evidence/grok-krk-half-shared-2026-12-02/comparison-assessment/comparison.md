# Comparison

Verdict: complete equivalence of the compared play.

The coordinator's pairing found no difference of any recorded kind, every `established` flag is true, and `comparison/by-board.json` records no per-board difference. `selector.py` was not changed. No difference was repaired.

The author's source identity is build id `443117dacc17f82e`, the `graph.source` value in `paired.json`. It is the FNV-1a defined in `src/lib.rs` over the zip's runtime sources. The compared command is `krk_daniel --half`, which constructs `half::Play::new` and calls `Play::moves`. That path sets `optimized` false and `SwitchPolicy::Never`.

## Counts

From `comparison/paired.json`, measured by `tools/review_paired_compare.py`:

| Indicator | Result |
| --- | --- |
| Comparison complete | true |
| Starts paired | 175168 |
| Paired states | 313984 |
| Author nodes paired | 242840 |
| Author nodes not reached by pairing | 0 |
| Selector states paired | 313312 |
| White move sets compared | 313984 |
| Shared moves compared for rule number | 359936 |
| Shared moves compared for manoeuvre step | 359936 |
| Black reply sets compared | 359936 |
| Successors paired | 1404656 |
| Moves with several continuations under one rule | 0 |
| Every difference kind | 0 |
| `established.no difference on any paired state` | true |
| `established.at least one start paired` | true |
| `established.every node of the author graph paired` | true |
| `established.starts of the graph equal the expected starts` | true |
| `established.expected starts` | 175168 |
| `complete equivalence on every paired state` | true |

Difference kinds, each 0: expected starts missing from the graph; starts of the graph that are not expected; selector exception; selector reports a gap; selector result that cannot be read; White move sets that differ; rule numbers that differ on a shared move; continuations of one move under one rule that differ; manoeuvre steps that differ; Black reply sets or game endings that differ; game ends where the selector expects a reply; selector states mate where the game continues; selector states mate at stalemate; reply without a successor.

`examples` is empty. `comparison/differences.jsonl` is empty. There is no paired example to replay.

From `comparison/by-board.json`: `passed` is true, `differences` is empty, `rule_numbers_agree` is true, and `rule_number_differences.count` is 0. Both sides have 175168 starts, 175168 mating starts, maximum 37, and mean 18.143610705. Board counts are 175168 and 175168. Move-rule pair counts agree for every rule from 0.1 through 2.F7. Those equal aggregates are the same facts as the blind measurement. The equivalence verdict uses the zero difference counts, the `established` flags, and the empty per-board difference list, not the aggregates alone.

Selector states (313312) are fewer than paired states (313984), and author nodes (242840) are fewer again. All author nodes were paired. The pairing compared moves, rule numbers, steps, replies, and endings. It did not require the two memory representations to be the same object.

## Differences

No kind has a positive count, so none is classified as an ambiguity, a coding mistake, an author error, or a representation difference. The selector was not asked to reproduce a witness that the files do not contain.

## The controller against the reading

`src/krk/half.rs` was read against `reading.md`. The production path agrees with that reading on every paired state. The file still contains filters and safeguards the prose reading does not, and the reading contains determinations the production path does not. None of them changed a paired move, rule number, step, reply, or ending.

Shared structure, stated so the later items are the real gaps: phase zero is tried before a cage test; 1.1 uses the guard exception and later rook rules do not; a smaller cage is the minimum depth, not a one-rank nudge; both directions are returned when both cages exist and no direction is held yet; 2.R5 is preferred to the king approach and the waiting move; a remaining cage after the 2.R5 check resumes the same direction; loss of the cage starts the two-move trap. The internal cage depth is one less than the written depth, and the code compares those smaller numbers:

```rust
/// The written KRK half-board depth includes the rook line and is this value + 1.
```

`half_board_cage` stores `7 - piece_rank` in the north frame. Minimum and strict decrease match the written depth. This is a representation that changes no move.

### In the controller, and not in the reading

**Rank and file rules run only while that cage exists.** `reduce_moves_policy` calls `play_cage` only inside `if let Some((depth, orientation)) = cage(...)`. If the held direction's cage is gone, that axis adds no move.

The text says to keep the direction and continue with the rank or file instructions. It does not say to abandon them when the cage disappears. The reading still applies 2.R1–2.R7 from the remembered direction. On the paired graph every consultation of those rules still had the cage, except the trap phase, which both sides handle separately. The first-stage examples that apply 2.R3 or 2.R4 with no cage were not paired states.

**2.R2 includes a king standing two ranks straight ahead.** After a failed tighten, the controller fires rule 2 when the square one step toward Black, on the rook's file, is adjacent to Black:

```rust
if advance_tightens && adjacent(advance, black_in_frame) {
    return actions(/* along the rank to the far file */, cage_rule(axis, 2), Some(axis));
}
```

Adjacency here is a king's move, so the file gap may be 0 or 1. The text is: "If Black's king is a knight's move from the rook and there is one rank between them". The reading requires a knight's move, file gap 1 and rank gap 2. A same-file gap is one rank between the pieces and is not a knight's move. The paired rule counts for 2.R2 match at 3360, so this extra case was not emitted on the compared graph.

**The king-approach square is used without the adjacency precondition.** The text says the square "is defined only when Black's king is on a rank immediately next to the rook's rank." The controller, once rules 2–4 do not apply, always aims at one file off Black and one rank on the far side of the rook:

```rust
let target = square_at(
    file_of(black_in_frame) + if file_of(black_in_frame) <= 3 { 1 } else { -1 },
    rank_of(rook_in_frame) - 1,
);
```

The reading leaves 2.R6 inapplicable when Black is farther from the rook's rank, and uses 2.R7 instead. Every paired 2.R6 move agreed, 12984 on each side. Inside `play_cage` the cage test has already placed the White king strictly on the far side of the rook, so `rook_rank - 1` is on the board. The off-board approach case in the reading cannot occur in this function.

**The trap manoeuvre re-checks a stricter picture.** The text of the trap is the far-edge waiting move, then the rook onto Black's file. `refusal_moves` returns no move unless the north frame also shows the king on the c-file and Black on the a-file, or the king on the f-file and Black on the h-file, the rook two ranks above the king, and Black one rank above the king on the waiting step or on the king's rank on the mating step:

```rust
let flank = (file_of(k) == 2 && file_of(b) == 0) || (file_of(k) == 5 && file_of(b) == 7);
if !flank || rank_of(r) != rank_of(k) + 2 || rank_of(b) != rank_of(k) + if finish { 0 } else { 1 } {
    return Vec::new(); // No fallback outside the prescribed refusal geometry.
}
```

Black on the b-file or g-file satisfies 2.R5 in this file (`file_of(b) <= 1` or `>= 6`) and does not satisfy the trap. The reading plays the two trap sentences from the manoeuvre memory without that second test. Paired trap moves still matched, including steps.

**Phase zero accepts a step only inside the corner frame.** `trap_moves` searches eight orientations for one picture: Black on a1, the White king on a3, and the rook on the b-file at step 1, or the corresponding later squares. The comment in the file says the rank-sharing case is that picture mirrored. If no orientation matches, the result is empty. The waiting move is a single square, one rank away from the corner, or one rank back when the rook is on the frame's eighth rank:

```rust
Phase::TrapWait => vec![square_at(2, if rank == 7 { 6 } else { rank + 1 })],
```

The reading applies the numbered step from memory even if the kings have left that picture, and it returns both on-board neighbours when neither is farther. The compared graph had no step difference and no move with several continuations under one rule. The equal-distance position in `reading.md` was not a paired state.

**1.2 falls through when it has no square.** If the rook is off the edge and every edge square is attacked or illegal, `prepare` does not return. It continues to the corner filter. The text's condition "If the rook is off the edge" still holds. The reading stops with no move. No paired move set showed this split.

**1.1 keeps a destination that merely still has the smallest cage.** Safe squares are those with `rook_safe`: not next to Black, or next to the White king. For each axis the controller keeps every such destination whose cage depth equals the minimum. A rook move that does not change the rook's rank leaves the rank-cage depth unchanged, and it is kept when that depth is already the minimum. The reading counts a move as making a rank cage only when the rank changes, and a file cage only when the file changes. On a first entry, where no cage exists yet, a preserving move creates nothing and both sides omit it. The split appears when play resumes at 1.1 and a cage already exists. It did not appear as a paired move-set difference.

**Illegal positions are refused before the rules.** `legal_wtm` requires distinct squares, kings not adjacent, and the rook not already attacking Black. Failure yields no move. The reading gaps on wrong material or Black to move, and otherwise uses python-chess legal moves. The checker's starts were legal, so this guard was not a paired difference.

**2.R5 panics if its move is missing.** After the geometry test the controller asserts exactly one legal move:

```rust
assert_eq!(checking.len(), 1, "edge-push condition must supply its exact move");
```

The reading returns an empty option list and a note. Selector exceptions on the pairing are 0, and every author node was paired, so the assert did not fire.

**Experiments live in the same file and are off on this path.** `FR0` and `FF0` switch axis. `Play::optimized` and `SwitchPolicy::First` try them before the ordinary rules. `legacy_wait` offers every other rank on the waiting file. The file header says these are not part of the written instructions. `Play::new` sets `optimized: false`, and `Play::moves` passes `SwitchPolicy::Never`. `krk_daniel --half` uses that path. The reading does not contain a switch.

### In the reading, and not in the controller

**A missing direction is a gap.** If phase two is entered and neither half cage exists, the reading returns `{'gap': 'Select rank or file', ...}`. The text's third bullet says both cages exist and does not name a direction when neither does. The controller's `reduce_moves_policy` produces an empty vector. The pairing recorded no selector gap, so this state was not reached from a paired line. `1.1`'s token enters phase two only after Black's reply, and every such reply on the paired graph still had a cage.

**A 2.R4 or 2.F4 move that does not check is not given a continuation.** The text's mate sentence and the other-rank sentence both describe a check. The reading returns the geometric move and, on the next decision, a gap under that rule. `Play::advance` sends `FR4` and `FF4` to `Phase::Reduce` and keeps the direction, with no test that the move checked. Paired endings matched the selector's `expect` values: no reply-expecting move ended the game, and no stated mate failed. Those non-checking positions were not paired.

**`expect` and notes are part of the selector result.** Edge checks are `expect` `mate`. Other continuations are `expect` `reply`. A starred rule with several moves, a stated mate that is not mate, and a reply-expecting move that ends the game become notes. The controller has no `expect` field. The pairing checked the selector's field against the game and found no mismatch. That is a representation on the selector side. It changed no paired move.

**Empty determined sets stay empty.** Where the controller already returns a filtered list with no fall-through, the two programs agree: 2.R2 through 2.R4, the king step, and the waiting move. The reading also refuses to fall through for 1.2, 1.3, and a phase-zero step whose square is illegal. The controller falls through only in the 1.2 case above. Reporting an empty set as notes, rather than as a gap, is the selector interface. No paired state needed it.

## What the equivalence does not mean

The programs chose the same moves, rule numbers, steps, replies, and endings on every paired state, and the per-start longest lines compare equal in `by-board.json`. That is the complete-equivalence result this stage asks for.

It does not mean `half.rs` and `reading.md` state the same filters. The cage guard, the straight-ahead 2.R2 case, the ungated approach square, the stricter trap picture, the corner-frame gate, the 1.2 fall-through, and the preserving 1.1 destinations are in the controller and were not exercised as differences. The gap for a missing direction, the non-checking 2.R4 continuation, and `expect` are in the reading and were not exercised either. The first-stage text findings stay outside this pairing for the same reason: the walk never carried those memories onto those boards.
