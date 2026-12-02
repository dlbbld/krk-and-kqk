# Comparison: KRK quarter-board

The frozen selector and the author's quarter-board controller are completely equivalent on the coordinator's pairing. `selector.py` was not changed. No author move was repaired, and the Rust program was not built.

The controller is `src/krk/quarter.rs` in `03-author-source.zip`, package `krk-and-kqk` 0.8.0, command `krk_daniel --quarter`. Its build id, computed from the zip by the function in `src/lib.rs`, is `443117dacc17f82e`, the same id `comparison/paired.json` records as the graph source. The frozen selector SHA-256 is `9909c060fba0c04ff8d6a44703265b8a3e9c09821dbf90a1bd5e5292fd948433`, the same value the pairing records.

## Verdict

Complete equivalence of the compared play.

`comparison/paired.json`:

| Count | Result |
| --- | --- |
| Comparison complete | true |
| Starts paired | 175168 |
| Paired states | 288928 |
| Author nodes | 176672 |
| Author nodes not reached by pairing | 0 |
| Selector states paired | 288928 |
| White move sets compared | 288928 |
| Shared moves compared for rule number | 671760 |
| Shared moves compared for manoeuvre step | 671760 |
| Black reply sets compared | 671760 |
| Successors paired | 3407248 |
| Moves with several continuations under one rule | 0 |
| Complete equivalence on every paired state | true |

Every difference kind is 0: expected starts missing from the graph, starts of the graph that are not expected, selector exception, selector reports a gap, selector result that cannot be read, White move sets that differ, rule numbers that differ on a shared move, continuations of one move under one rule that differ, manoeuvre steps that differ, Black reply sets or game endings that differ, game ends where the selector expects a reply, selector states mate where the game continues, selector states mate at stalemate, reply without a successor. `examples` is empty.

Every `established` entry is true: no difference on any paired state, at least one start paired, every node of the author graph paired, starts of the graph equal the expected starts, expected starts 175168.

`comparison/by-board.json` has `"passed": true`, `"rule_numbers_agree": true`, and `"differences": []`. Author and review each have 175168 starts, 175168 mating starts, maximum 36, mean 24.908864633, 175168 boards, and 508056 board-move pairs. The per-rule board-move counts agree for every rule from 1.1 through 5.F2. `rule_number_differences.count` is 0. The file does not print a length for each of the 175168 starts; it records that the per-board comparison found no difference, including the longest lines. The equal maximum and mean are the same aggregates already measured in stage two. The verdict uses the zero per-board difference list together with the pairing counts above.

The author graph has fewer nodes (176672) than the selector has states (288928). The pairing still covered every author node and every selector state. The extra selector states are the same boards under more than one method memory. The pairing compares moves, rule numbers, steps, replies, and successors, whatever each side remembers.

## Differences

`comparison/differences.jsonl` is empty. There is no FEN, no pair of memories, and no witness line to reproduce. None of the four classifications (prose ambiguity, a mistake in this selector, an error in the author's program, a representation difference) is attached to a reported difference, because no difference kind has a count above zero.

## Controller against the reading

Ordinary turns in `Play::rule_moves` do not store a phase. After the three manoeuvre flags, the position is classified again:

```rust
if !adjacent(king, rook) {
    return connect_moves(king, rook, black, &legal);
}
if let Some(finish) = finish_moves(king, rook, black, &legal, false) {
    return finish;
}
let Some(size) = cage_size(king, rook, black) else {
    return build_moves(king, rook, black, &legal);
};
// ...
if width > 1 && height > 1 {
    // 3.1, then 3.2, 3.3, 3.4
} 
push_moves(king, rook, black, height == 1, &legal)
```

`width > 1 && height > 1` is a cage that is at least three files by three ranks. Otherwise a valid cage is one-line, and `height == 1` selects the rank rules. `finish_moves` recognises the target pattern by trying eight reflections and a file-rank swap (`corner_frame` in `src/core.rs`) and returns the first match. The reading instead follows "resume checking at the rule you are referred to, without rechecking the phase's entry condition," and phase four's sentence "use the same two lock squares and the target cage they define throughout the phase." Those stored facts are what the selector's 6-tuple holds. The controller keeps only `quick_task`, `quick_remaining`, `quick_from_b1`, `r2_rook_pending`, and `finish_pending`. On the paired graph the two memories selected the same moves, the same rule numbers, and the same steps.

The items below are procedures on which the controller and the reading differ. The pairing found no reached state where the resulting move set differed.

**2.3.** The text is: "Move the rook to a square diagonally next to our king." The reading returns every legal rook move to such a square. `build_moves` returns rule `B4` (label `2.3`) for a different set: if the king and rook share a rank, one square along the rook's file; if they share a file, one square along the rook's rank.

```rust
(rank_of(king) == rank_of(rook)
    && file_of(next_rook) == file_of(rook)
    && (rank_of(next_rook) - rank_of(rook)).abs() == 1)
|| (file_of(king) == file_of(rook)
    && rank_of(next_rook) == rank_of(rook)
    && (file_of(next_rook) - file_of(rook)).abs() == 1)
```

While the rook is orthogonally adjacent to the king, those steps are the diagonal neighbours a rook can reach. `build_moves` runs only after `adjacent`, so that is the connected case. A rook that is only diagonally adjacent matches neither clause, and `result` still returns rule 2.3 with an empty list. The reading would keep any other diagonal neighbour the rook can reach. Both sides recorded 2392 board-move pairs for 2.3, and no move set differed.

**3.2 step 2.** The text is: "if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file." The same paragraph says: "Immediately after moving the rook, check whether there is a one-line quarter cage. If so, proceed to phase four after Black's reply. Otherwise, continue with 3.1 after Black's reply." The reading plays that one square and stores the one-line result. The controller's pending branch keeps every legal rook move onto a king-adjacent square that leaves a valid cage of the same corner:

```rust
next_king == king
    && adjacent(king, next_rook)
    && cage_size(king, next_rook, black).is_some()
    && corner.is_some()
    && corner_beyond_black(next_rook, black) == corner
```

There is no one-square test and no stored one-line flag. The next turn classifies the position again. Rule label `3.2(2)` agreed with the selector's step 2 wherever this branch was compared.

**3.1's one-line test.** The text says to check "Immediately after moving the rook" and then proceed to phase four, or continue with 3.1, after Black's reply. The reading stores that choice and does not classify the cage again after the reply. The controller has no such flag. A reply that removed the one-line cage would be classified from the resulting position. No paired state produced different moves from that timing.

**4.R1 and 4.F1.** The text is: "If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage." The reading takes the minimum area over every such guarded move. `push_moves` only considers moves that stay on the cage line (`rank_of(next_rook) == rank_of(rook)` in rank play), keep a cage and the same corner, and move toward the lock without passing it. Landing on the lock is returned first, as internal rule `FR1`. Any shorter step is internal rule `FR2`, and the moves nearest the lock are kept. Both internal rules use the public label `4.R1`. File play is the same function with the axes swapped (`FF1`, `FF2`, label `4.F1`). The reading does not contain the along-line restriction. The controller does not contain an off-line shrink under 4.R1. The shared label is why the pairing can report one rule number. The counts are 160 board-move pairs each for 4.R1 and for 4.F1.

**4.R3 and 4.F3.** The text is: "If the kings share a file with one square between them, move our king onto the rook's file, guarding the rook." The reading, where that condition holds and no legal arrival exists, returns a gap for 4.R3 and does not continue. The controller builds `onto_rook_line` and, when that vector is empty, falls through into the 4.R4 block. File play does the same for 4.F3. No paired state took that fall-through: the move sets still matched, with 20 board-move pairs on each side for each of 4.R3 and 4.F3.

**4.R4 and 4.F4.** The text gives three exclusive bullets: one square along the lock's rank toward the lock; otherwise a diagonal king move to the square that guards the rook and is outside the valid quarter cage; otherwise one square along the king's file onto the rook's rank. The reading plays those bullets and returns a gap when the named square does not exist or is illegal. The controller's block for `FR5` / `FF5` (labels `4.R4` and `4.F4`) is different. If the king is already on the king lock it returns that rule with an empty list. Otherwise it keeps king moves to a square adjacent to the rook and outside the cage rectangle, and among them the moves of minimum king distance to the king lock:

```rust
next_rook == rook
    && next_king != king
    && adjacent(next_king, rook)
    && !cage_rectangle_contains(next_king, rook, black)
```

`push_moves` is reached only while the king and rook are adjacent, so the king is already one step from the rook whenever this block runs. The three bullets and this nearest-square filter selected the same moves on every paired state (260 board-move pairs each for 4.R4 and for 4.F4).

**Phase-four locks.** The text says to identify the two lock squares before deciding whether to enter phase four, and then to use those same squares throughout the phase. The note under that paragraph says they do not change while the cage keeps its corner. The reading freezes the squares and the rank-or-file track. `push_moves` recomputes the corner, both locks, and the track from the current rook and Black on every call.

**Empty list and a gap.** `result` returns `Some(rule)` together with whatever moves remain, including none. That happens for an empty 2.3, 3.3, 3.4, 4.R4, and finish pattern. The reading returns `{'gap': rule, 'reason': ...}` when the rule that applies names no legal move, and it does not fill the hole from a later rule. The instructions say: "The instructions guarantee that a rule whose condition holds supplies at least one move." No paired state was a gap, and no paired state was an empty author move list. Selector-gap count 0.

**Rare-corner waiting step.** The text says: "Move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead." The reading also says that if both on-board steps increase the distance, both are returned. `corner_mate_moves` always tries the direction away from the corner edge, and the opposite direction only when that step leaves the board. With Black in a corner, a rook on Black's edge rank has only one on-board step, and a rook off that rank has only one step that increases the distance. The reading's two-move branch names no second move in that pattern. Manoeuvre-step differences are 0. The same function's first step (called with step 3) prepares file c or f, or rank 3 or 6, only when the rook is already within one file or rank of the king, and otherwise mates at once. That is the text's split between the three-move manoeuvre and the immediate mate. The comment that 2.1 never reaches the immediate mate is an observation about a connected rook; the branch remains in `corner_mate_moves`. Both sides have 80 board-move pairs for 2.1 and 432 for 1.1.

**Finish checked before the other connected phases.** A connected position that matches the target frame is returned by `finish_moves` before `build_moves` or the shrink rules. The waiting mate (`MR2Mate` / `MF2Mate`) is added only when `finish_pending` is set, which `rule_moves` sets after 5.R2 or 5.F2 step 1. The reading reaches phase five by the phase walk, or by the referral "continue with 5.R1" / "5.F1", and plays step 2 from manoeuvre memory. Rule numbers and steps for 5.R1, 5.R2, 5.F1, and 5.F2 agreed (4, 8, 4, and 8 board-move pairs).

**Not a playing rule.** `QuickRule`, `quick_rule`, and `quick_shape` are marked as a historical phase-zero classifier and are not called from `rule_moves`. `Play::new` ignores the three squares and starts an ordinary turn. The reading has no phase zero.

`cage_size` rejects a cage of four squares and a White king inside the rectangle. The same-corner test is the sign product that keeps the rook on Black's side of both lines. Shrink targets step one square toward Black on the rook's file and rank. Those match the reading's valid cage, corner, and shrink targets. `legal_wtm` and `white_moves` in `src/core.rs` are ordinary king-and-rook legality: distinct squares, kings not adjacent, the rook not already checking Black, and generated moves that do not move the king next to Black or through a piece. The reading uses the same legality from python-chess.

## What this comparison does not show

- That the procedural differences above stay silent on a position neither graph reaches. The pairing covered every author node and every selector state. It does not generate positions outside those graphs. No separate search for an unreached counterexample was run.
- Any other program in the zip. `krk_daniel` also accepts `--half` and several `--quarter-...` variants. Those modules were not the paired controller and were not read.
- A claim about a person playing from the prose. This stage compares two programs.
- The author's own measurement comments beyond the source that was read.
