# Comparison: KQK knight follow

The frozen `selector.py` was not changed. Its SHA-256 is still `be415946e32125a606132b8a464446b0f8509a8a58a3abdd3c6b7d08ddffc8c7`, the same digest `comparison/paired.json` records. The author's controller is `src/kqk/knight_follow.rs` in `03-author-source.zip`. It was read, not built. `differences.jsonl` is empty.

## Verdict

Complete equivalence, on the test this stage defines.

`comparison/paired.json` has every difference count at 0. Every flag under `established` is true. `comparison/by-board.json` has `"passed": true` and `"differences": []`, so the per-board comparison of starts, longest lines and permitted moves found no mismatch. The matching maximum and mean agree with that result. They are not the proof. Equal aggregates would not be enough on their own.

Counts:

| Record | Value |
| --- | --- |
| Starts paired | 144508 |
| Expected starts missing from the graph | 0 |
| Graph starts that are not expected | 0 |
| Paired states | 288280 |
| Author nodes | 195148, of which 0 were left unpaired |
| Selector states paired | 285496 |
| White move sets compared | 288280, differing 0 |
| Shared moves compared for rule number | 670784, differing 0 |
| Shared moves compared for manoeuvre step | 670784, differing 0 |
| Continuations of one move under one rule that differ | 0 |
| Moves with several continuations under one rule | 0 |
| Black reply sets compared | 670784, differing 0 |
| Successors paired | 2082040 |
| Selector gaps, exceptions, unreadable results | 0 |
| Game ends where the selector expects a reply | 0 |
| Selector mates where the game continues, or mates at stalemate | 0 |
| Reply without a successor | 0 |
| `no difference on any paired state` | true |
| `at least one start paired` | true |
| `every node of the author graph paired` | true |
| `starts of the graph equal the expected starts` | true |
| By-board `passed` | true |
| By-board `differences` | empty |
| By-board rule-number differences | 0 |
| Author and review mating starts | 144508 and 144508 |
| Author and review maximum L(s) | 31 and 31 |
| Author and review mean L(s) | 14.381792012 and 14.381792012 |
| By-board move–rule pairs, each rule 0.1 through 4.4 | equal on every rule |

The author graph has fewer nodes than the selector has states (195148 against 285496). Paired states are 288280. That is a difference of how a state is stored: the controller keeps one `Phase` enum, and the selector keeps `('phase', n)` or `('rule', 'X.Y')`. The comparison still paired every author node and found the same moves, rule numbers, steps, replies and endings. No difference kind in `paired.json` counts the size of the graph.

There is no example to replay. No kind has a positive count, and `examples` is empty.

## Where the controller and the reading differ

These are in the source. None of them appears as a paired-state difference, a rule-number difference, or a by-board difference. They are not repaired here.

### The author uses corner confinement where the text uses a target cage

Text: "Target cage. A valid quarter cage with our queen on a queen cage lock square of its quarter cage corner."

Phase four: "Use the support mating square and mating square of the target cage." Rule 3.4: "Immediately after moving the queen, check whether there is a target cage."

The controller does not test that the queen stands on a lock square, except as the destination list of rule 3.1. Entry to the mating walk, and the early branch after 2.1, 3.1 and 3.4, call `final_squares`. That function requires `geometry::final_squares`: a valid cage, and `corner_pair`.

```rust
fn corner_pair(king: u8, queen: u8, black: u8) -> Option<(u8, u8)> {
    // Black has exactly one legal reply, one orthogonal step,
    // and from the other square the only reply is back.
    // One of the two squares is a corner.
}
```

The support square is then overwritten to the square two diagonal steps from that corner, which is the table's support square. The lock square is not consulted.

```rust
pub fn final_squares(...) -> Option<FinishSquares> {
    let mut squares = super::geometry::final_squares(king, queen, black)?;
    squares.support_mating_square = square_at(file + inward(file), rank + inward(rank));
    Some(squares)
}
```

A queen on d7 with Black free inside the a8 cage is a target cage in the reading and is not `final_squares` unless Black has that single reply. A valid cage in which Black is confined to a corner and one neighbour is `final_squares` even when the queen is not on d7 or b5. The reading gates phase four on the lock. The controller gates it on the confinement. On the paired graph the selected moves and rule numbers still match, so the two gates were not separated by any reached state.

`geometry::valid_cage`, which only this confinement test uses, also rejects a block when the queen is adjacent to Black and the White king is not adjacent to the queen:

```rust
if cage.contains(king) || (adjacent(queen, black) && !adjacent(queen, king)) {
    return None;
}
```

The playing function `cage` does not contain that test. A legal White-to-move position cannot have the queen already attacking Black, so the extra test does not change a legal start. The reading has no such clause.

### A condition with no legal square stops the controller

Text, as read in `reading.md`: use the first rule that supplies a candidate. An empty legal set does not supply one, so the next rule is checked. A name that cannot be resolved is a gap.

The controller chooses one rule and returns its list, including when the list is empty.

- Phase one, after 1.1 has failed: the rule is 1.2, 1.3 or 1.4 according to where the queen stands, and that rule's list is returned even if nothing is legal. The text of 1.2 is "If the queen is off the edge, move it to any edge square...". The controller treats that condition as selecting 1.2 for good.
- Phase three: if Black is in a corner, it returns 3.1 even when no lock square is legal, and does not continue to 3.2. The same for an empty invert under 3.2 or 3.3. If `cage` is missing it returns rule 3.4 with an empty list, before 3.1.
- Phase four: an illegal 4.2 step or a discarded 4.3 step does not continue to 4.4. If the phase is `Mate` and `final_squares` is absent, the result is an empty list.

The reading would check the next rule, attach a note when a starred rule supplied none or several, and gap when "the" cage or "the" support square is not there. The checker recorded no gap and no note on the frozen selector, and this comparison recorded no move-set difference, so no reached state took the empty branch.

### Rule 4.3 drops a corner

Text: "If our king is on the edge of the board and diagonally next to our queen, move our king one square orthogonally off that edge." The rule is marked `*`. The reading returns every legal step and treats the star as a claim. A corner lies on two edges, so two steps can exist.

The controller clears both steps unless the count is exactly one:

```rust
// The rule is marked as allowing exactly one move, so a corner supplies none.
if off.len() != 1 {
    off.clear();
}
```

That is the star used as a filter. No paired state produced two 4.3 moves or an empty 4.3 against a non-empty one.

### Phase one is re-entered after 1.3 and 1.4

Text, 1.3 and 1.4: "Then after any Black move, continue with 1.1." Continuing at a rule does not recheck the phase entry.

After those rules the controller leaves the phase at `BuildCage`. The next decision calls `starting_phase`. If a cage exists, that can send the position to phase two, three or four instead of rule 1.1. After 1.2 the same call is how "proceed to phase two if there is a valid quarter cage" is done, and a later phase entry can still skip ahead. The 1.2 path matches the reading. The 1.3 and 1.4 path does not, if a cage is already there. No reached move differed, which is consistent with the note that 1.1 is what comes next, but the note is not what the code implements.

### 2.1 and 3.1 commit to phase four before Black replies

Text, 2.1: "Then after any Black move, proceed to phase three." Text, 3.1: "Then after any Black move, continue with 4.1." The reading does those things. Phase three's entry, checked after the reply, is what skips to phase four when a target cage remains.

The controller, for rules 2.1, 3.1 and 3.4 only, sets the next phase to `Mate` when `final_squares` is true on the position just after the White move, Black not yet having replied:

```rust
if matches!(rule, Rule::A1 | Rule::F1 | Rule::F4)
    && final_squares(action.movement.0, action.movement.1, black).is_some()
{
    action.next_phase = Phase::Mate;
}
```

For 3.4 the text does ask for an immediate check, but of a target cage, not of `final_squares`. For 2.1 and 3.1 the immediate `Mate` commit is not the sentence. If the reply then destroyed the confinement, the stored `Mate` phase would find `final_squares` empty and return no move. The reading would still be at phase three or at rule 4.1 and would decide from the position after the reply. No paired line did that.

### What both sides implement

These were checked against `reading.md` and are the same playing conditions. The comparison's zero rule-number count is what shows they were not split in the tree.

- Phase zero only at a fresh start: Black in a corner, the White king adjacent to the one diagonal square (b7, g7, b2 or g2), queen move to that square, rule 0.1. The controller then stores `Mate` and does not play 0.1 again.
- A quarter cage is the block from the queen to the corner on Black's side of both axes, Black off the queen's rank and file, the White king outside. Valid means the block is not 2×2 and not 2×3. The code writes that as `size` not equal to 4 or 6.
- Rule 1.1 may build a cage on any corner. Rules 2.1, 2.2 and 3.4 must keep the side of Black (`same_side`), which is the same corner.
- 1.1 and 2.2 use "guarded by our king or not attacked by Black's king". 1.2, 1.3 and 1.4 use "not attacked" only.
- 2.2 is any queen move onto a rank or file next to Black, diagonal included:

```rust
(rank_of(c.square) - rank_of(black)).abs() == 1
    || (file_of(c.square) - file_of(black)).abs() == 1
```

- Knight distance is a (1,2) or (2,1) leap.
- Phase order is 0, then 1, then 2 if there is no confinement and no knight distance, then 3 if there is no confinement, then 4. After 2.2 the controller stores `ContinueDistance` and does not recheck phase two; knight distance on the next decision enters phase three, and `final_squares` on that same decision plays phase four. That is the reading's 2.2 token, with the author's confinement predicate in place of a target cage.
- 3.2 before 3.3 before 3.4 before 3.5. A queen on a corner is an edge rank, so 3.2 wins. 3.5 is a king step outside the block.
- Phase four, when the controller's confinement holds: 4.1 if the king is on the support square, else 4.2 along a shared rank or file, else 4.3 one step off a single edge, else 4.4 one diagonal step toward the support square. The step field is absent on both sides.
- Neither program reads the halfmove clock. Neither turns the notes under 1.3, 1.4 and 3.1 into filters, except the controller's use of the star on 4.3.

## What this does not show

The empty difference list does not prove that corner confinement and a target cage are the same predicate off the paired graph. It shows no reached state made them select different moves. The same holds for empty-rule fall-through, for the 4.3 corner, and for resuming at 1.1 after 1.3 or 1.4.

The forced rule-3.1 stalemate from stage one, `b4d2` on `8/8/8/8/1Q6/8/8/k1K5` with memory `('rule', '3.1')`, is still outside both graphs. The controller never stores "resume at 3.1". When `final_squares` is true it plays phase four instead of 3.1. The selector plays 3.1 only if that rule memory is supplied. The comparison did not supply it.

No author line was re-searched with a new program. One reading of the Rust is the whole of the code comparison.
