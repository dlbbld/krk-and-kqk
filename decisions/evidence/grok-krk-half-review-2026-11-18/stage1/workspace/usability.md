# Usability predictions

Every statement below is a prediction about a person playing from the written instructions with a board. The games in `games.md` were played by the program. They do not show that a person can keep the same state, and they do not show that a person will choose the same tied move. Wording changes suggested here are proposals only. They are not part of the method and they are not in `reading.md`.

## Phase zero

Predicted work for the player:

- See that Black is in a corner, that the kings are one square apart on a line, and that the rook is on the next file or the next rank.
- Remember which of the three manoeuvre steps is next. The position after step 1 does not itself say "this is step 2"; the player has to remember the manoeuvre.
- Compare "one square further from the kings' line" with "one square farther from Black," and apply the off-board exception only on the second step.

Predicted difficulty: low once the pattern is recognized, because each step names a single rook move and Black's reply in the corner shape is often the only legal move. The memory is three steps long.

Predicted mistakes:

- Treating the position as an ordinary cage shrink. Game 1 also has a rank cage. A player who starts at phase two because "a half cage exists" has skipped the entry order.
- Playing the mating slide on step 2, or moving toward Black on step 1.
- Forgetting the off-board sentence and trying to move from the a-file one square away from Black when that square does not exist, as in Game 2.
- In the near-stalemate shape, moving the rook off the seventh rank without check. The instructions do not ask the player to test stalemate; they ask for a specific square. A nearby square can leave Black with no move.

Simpler wording, as a prediction of what would be easier: name the destination relative to the kings ("one file farther out," "one rank toward the centre, or the other way if the board ends") and number the three positions the player must remember. Say explicitly that this phase is used even when the rook already cuts Black off.

## Phase one

Predicted work:

- Confirm phase zero does not apply, then confirm that the kings are not on opposite sides of the rook's rank and not on opposite sides of the rook's file.
- For 1.1, list rook moves to squares Black does not attack, plus squares the White king attacks even if Black attacks them. For each such move, count the cage depth of each orientation and keep the minimum of each.
- Accept two answers when the best rank cage and the best file cage are different moves, including when the depths differ.
- If 1.1 cannot be done, find any safe square on a king-free edge, corners included. The king-guard permission is not repeated here.
- Otherwise find a safe corner, and remember to come back to 1.1 after Black's reply rather than starting the phase test again.
- Remember a direction only once phase two has been entered.

Predicted difficulty: moderate. The depth comparison is a real calculation, and the guard exception is easy to apply to every rule because it appears in the first rule of the phase. Ties are genuine: Game 3 starts with three legal edge squares.

Predicted mistakes:

- Building the smallest cage while the corner manoeuvre of phase zero was required.
- Dropping the second orientation because its depth is worse. The text allows either.
- On a return to 1.1, hunting for a unique "tightening" square when several squares share the minimum depth. The seven-move and eleven-move examples in `reading.md` are the predicted overload.
- Using the king's protection in 1.2 or 1.3. Those rules only say that Black does not attack the square.
- Walking the rook to a corner that is safe from Black and still stalemating, or leaving the rook where Black takes it. No rule in this phase says to test those results.

Simpler wording: split 1.1 into "the shallowest rank cage you can make in one safe move" and "the shallowest file cage you can make in one safe move," and say that every square of that depth is allowed. Say in 1.2 and 1.3 that the White king does not make an attacked square legal. Say what to do when no corner is available, which the present 1.3 sentence does not say.

## Phase two

Predicted work:

- Before the first move, store one direction. If both cages exist, either store is allowed, and it must be kept after the cage is gone. Two different games can leave move 1 of `8/7k/8/8/3R4/8/K7/8 w - - 0 1` with different memories.
- On later moves, walk seven tests in order and stop at the first that applies. Rank play and file play use different edges, different approach shifts, and different mate lines.
- Count depth to the edge when deciding whether a rook step shrinks the cage, and again for the trap's "greater than two."
- For the trap, also see the c/f file pair or the 3/6 rank pair, and after Black's reply decide whether a cage of the chosen orientation still exists.
- Rebuild the approach square from scratch each time: opposite side of the rook, then one line toward h or a, or toward rank 8 or rank 1, depending on the half of the board Black is on. Then take one king step, not a knight jump.
- If the king is already on that square, skip to the waiting move. If the rook is already on the far edge, step one square inward.
- Remember that a protected rook is still "attacked" for 2.R3 and 2.F3.

Predicted difficulty: high. The direction is a piece of hidden state. The approach square is a two-step construction with a flip in the middle. The seven rules are easy to apply out of order, and file play is the same text with the words swapped, which is a likely place to move along the wrong line.

Predicted mistakes:

- Playing the file rules during rank play, or changing direction after Black steps out of the cage.
- Counting depth only as far as Black, and therefore never attempting the trap. Game 5's position is "depth 2" under that count and "depth 7" under the edge count.
- Treating a king-guarded rook as safe and skipping 2.R3. Game 4's ninth move is the file version: the rook on f8 is taken to be attacked even with the king on e5.
- Assuming every check on rank 1, rank 8, the a-file, or the h-file is mate. The sentence is easy to remember and, without a cage of the active direction, it is not always true. The forced-memory positions in `reading.md` are the predicted surprise.
- Moving the king by a knight jump onto the approach square instead of one step.
- When the approach square is undefined, either stopping with no idea what the instruction wants, or quietly playing the waiting move. Both are predictable. The text supports the stop more than the quiet continuation.
- Meeting 2.R5's first check as if it were already mate. The text asks for Black's reply and only then, sometimes, a two-move mate.

Simpler wording, predicted to carry the same calculated moves with less memory:

- One sentence that the chosen line, rank or file, is written down and kept until mate.
- A picture or a fixed phrase for the approach square: "the knight's move from Black that lands just beyond the rook, toward the centre files or ranks." The present Note already says it is a knight move; the playing text still makes the player reconstruct it.
- For the waiting move, "the edge farther from Black, else one square in."
- For 2.R4 and 2.F4, separate "give check along Black's line" from "this is mate when Black is on the edge and the cage still holds," if that is the intended condition. As written, the mate sentence does not mention the cage, and a player who trusts it will stop in positions where Black still has a move.
- For 2.R6, one line on the undefined case. The prediction is that players will not agree what to play when Black is not next to the rook.

## Across the whole method

Predicted memory load: the manoeuvre step, the referral back to 1.1, the phase-two direction, and whether a trap manoeuvre is on its second move. A person who writes those four things down has a fair chance of following a single game. A person who keeps them in mind while also counting depths is the predicted failure point, especially after move 10 of a defence like Game 4.

Predicted overall difficulty: phase zero is a short script, phase one is a small search with real ties, and phase two is where the method stops being something a person can replay reliably from the prose alone. That is a prediction. The program's mates do not confirm it or refute it.
