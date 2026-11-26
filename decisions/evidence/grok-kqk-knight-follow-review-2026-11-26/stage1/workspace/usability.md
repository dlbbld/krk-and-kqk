# Usability predictions: KQK knight follow

Every statement below is a prediction about a person using the written rules over the board. The program’s games do not establish that a person can keep the same checks in mind. Wording proposals belong here and are not part of the method in `reading.md`.

The remembered fact is one pointer: enter a phase, or resume at a rule. The cage corner is worked out again from the queen, the two kings, and the corner. After a follow move the player has to know, before Black replies, whether that particular move put the queen on a lock square. Prediction: forgetting the pointer and starting again at phase zero will sometimes play a different rule, because phase zero is checked first and a corner mate there overrides a cage that is already present.

## Phase zero

Predicted checks: the Black king is on a1, a8, h1, or h8; the White king attacks the diagonally next square (b2, b7, g2, or g7); the queen has a legal move to that square.

Predicted difficulty: low. One square, and the move is mate.

Predicted mistakes: skipping the phase because a cage already exists; treating “guards” as the king standing on the mating square; missing a queen path blocked by the White king. In `k7/8/2K5/3Q4/8/8/8/8 w - - 0 1` the king on c6 guards b7 and blocks the queen on d5, so phase zero does not apply.

Predicted simpler wording: “If the Black king is on a8, your king attacks b7, and your queen can move to b7, play queen b7 mate. Use b2 for a1, g2 for h1, and g7 for h8. Do this before any cage rule.”

## Phase one

Predicted checks: for every legal queen move, the destination is next to the White king or is not next to the Black king, and the position after the move is a valid quarter cage. A valid cage means the closed rectangle from the queen to a corner contains the Black king off the queen’s rank and file, the White king is outside that rectangle, and the queen is not diagonally next to the corner and not a knight’s move from it. If no such move exists, test whether the queen is in a corner or already on rank 1, rank 8, the a-file, or the h-file with neither king on that line. If she is on none of those, move her to a square on such a line that is not next to the Black king, corners included. Otherwise move her to an empty corner that is not next to the Black king.

Predicted memory: after 1.1, next decision enters phase two. After 1.2, look for a valid cage after Black’s reply. After 1.3, resume at 1.1.

Predicted difficulty: high. The cage test is a four-corner rectangle check on many queen moves, and the safety rule changes: 1.1 allows a guarded square or an unattacked square, while 1.2 and 1.3 allow only an unattacked square. Ties are large. Game 5’s first move has six candidates.

Predicted mistakes: calling an edge king-free when a king stands on it; building the 2×2 or knight-from-corner rectangle the validity clause rejects; playing 1.3 while 1.2 still applies; allowing a guarded square in 1.2 or 1.3.

Predicted simpler wording: “A king-free edge is rank 1, rank 8, the a-file, or the h-file, and only if neither king stands on it.” A one-line cage test could sit next to the definition: “Black inside the queen-corner rectangle, off the queen’s rank and file; White outside; queen at least three squares from the corner by king-steps and not a knight’s move from it.”

## Phase two

Predicted checks: there is one cage corner. Try queen moves to a knight’s move from the Black king that keep that corner. If none, consider every square on the rank beside the Black king’s rank and every square on the file beside the Black king’s file, keep the guarded-or-unattacked test, and keep the same corner.

Predicted memory: 2.1 leads to phase three after Black. 2.2 leads to phase three only if the queen is then at knight distance; otherwise resume at 2.1.

Predicted difficulty: medium to high. Knight destinations are few. The adjacent ranks and files are long, and “keeping the corner” has to be retested on each of them.

Predicted mistakes: moving to a knight square that flips the corner or drops the cage; reading 2.2 as only the squares touching the king. On the played FEN `8/8/8/8/8/K7/6Q1/k7 w - - 4 3` the implemented reading has four queen moves on the second rank, none of them next to a1. A player who looks only at a2 and b2 finds no move.

Predicted simpler wording: “Move the queen to any square on the rank immediately beside Black’s king, or on the file immediately beside Black’s king.”

## Phase three

Predicted checks, in order: if the Black king is in a corner, move the queen to a lock square of that corner (both table squares); else if the queen is on rank 1 or 8 and a knight’s move from the Black king, slide along the file to the other knight square; else if she is on the a-file or h-file and a knight’s move from the Black king, slide along the rank; else if a knight-move destination keeps the same corner, play it, including when she is already a knight’s move away; else move the king one square to a square outside the rectangle.

Predicted memory: 3.1, 3.2, 3.3, and 3.5 resume at a fixed rule. For 3.4 the player must store, per move, whether the queen is on a lock square after that move. If she is, the next decision resumes at 4.1. If she is not, it resumes at 3.1. Prediction: this is the fact most likely to be dropped, because the other rules have one continuation for every candidate.

Predicted difficulty: the order is the hard part. The two follow squares are the knight jumps that stay in the same quadrant, not every knight jump on the board. An invert does not keep the corner. Game 5’s queen move from a6 to e6 changes the corner from h8 to a8. “Also if already at knight distance” is easy to miss and is not a pass. Rule 3.5 can offer many king moves. Game 4 has five, all of them outside the cage, and none of them ends the game in that position. Prediction: a player who adds “and do not stalemate” is following a check the text does not give.

Predicted mistakes: discarding a second lock move because of the (*); assuming the note’s “exactly one” without looking; null-moving because the queen is already at knight distance; playing the king wait while a follow exists; stepping into the rectangle.

Predicted simpler wording, as a memory card only: “After a follow move, if the queen is now on a lock square of this corner, next go to the king march. Otherwise start again at corner finish.” Also: “Edge rank means rank 1 or rank 8. Edge file means the a-file or the h-file.”

## Phase four

Predicted checks: from the corner, recall one support square and one mating square. a8 is c6 and b7, h8 is f6 and g7, a1 is c3 and b2, h1 is f3 and g2. If the king is not on the support square, step one square. Same rank or file: one step along it toward the support square. Otherwise one diagonal step toward it. If that diagonal square is inside the rectangle, take a rank step or a file step toward the support square that stays outside.

Predicted difficulty: the table is small. The diagonal exception is the step most likely to be miscounted. In every legal target-cage position checked, that exception left exactly one outside step, and a same-line step never landed inside the cage. Prediction: a person who meets only positions from that family will not feel the two-step choice, and a person who meets a position with two outside steps will not find a written tie-break.

Predicted mistakes: playing the mating square while 4.1 still applies; walking into the cage; treating both orthogonal steps as always allowed; moving the king to some other safe square. Once the king stands on the support square, 4.2 is one memorised queen move.

Predicted simpler wording: leave the two-step sentence as a real choice, and say so. The family check is not a reason to delete it from the rule. A diagram of the eight lock rows next to the board would replace the table lookup.

## Across the phases

Prediction: the method is playable as a checklist and hard as a calculation done in the head. The heavy steps are the phase-one cage scan, the phase-two long adjacent lines, the phase-three order, and the single bit of memory after a follow move. Phase zero and the last queen move are the easy ends.

Prediction: the plausible human result of a missed order is a queen move that drops the cage, or a king move inside it, after which the written rules no longer match the position the player thinks they are in. The text gives no repair for that position beyond starting again from phase zero if the player has abandoned the pointer.
