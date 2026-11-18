# Usability predictions

Every statement below is a prediction about a person playing from the text, with a board and no program. The five games in `games.md` were played by the program. They do not show that a person can keep the method. Wording proposals belong here.

## Phase one

Predicted checks: whether the rook is next to the king, including diagonally; whether Black is in a corner; whether the kings are in opposition (same rank or file, one square between). Those three are easy to see.

The corner task is a moderate memory load. The player has to remember which of the three moves comes next, and that the waiting step goes away from Black unless that square is off the board. A plausible mistake is to mate at once when the rook is on the adjacent file, or to wait when the rook is farther away and the text says to mate at once.

Rule 1.2 asks the player to picture up to eight squares next to the king and, for each rook move onto one of them, the rectangle to a corner. Rule 1.3 is the same picture without the rectangle. Prediction: "move the rook to a square next to your king" is a usable stand-in for 1.3. It is not a stand-in for 1.2, because 1.2 also requires a valid cage.

Rule 1.4 allows every safe square on the three files and three ranks nearest the king. Prediction: a person will either freeze at the number of squares or pick one that stays far from the king, then have to prepare again. A plausible mistake is to step onto a square next to the Black king and miss the "not attacked" filter. A shorter wording, as a prediction of what the rule already allows, is: move the rook onto one of the three files or three ranks nearest your king, not next to the Black king.

## Phase two

Predicted checks: the same cage picture as 1.2, plus "is the cage 2×2?" The invalid cage is easy once "two times two" is the test. The hard part predicted for 2.2 is seeing which neighbour of the king creates a valid cage, not moving the rook once that square is known.

Rule 2.3, when the rook shares a rank or a file, is one step off that line, often in two directions. Prediction: that step is easy, and a person may worry about which direction is better even though either is allowed.

When the rook is only diagonally next to the king, the sentence "Otherwise the rook is on our king's file" does not say what to do. Prediction: a person who cannot build a cage will move the rook somewhere else or move the king. The text says neither. In the positions checked for the reading, a building move was available, so the practical difficulty predicted here is seeing that building move, not surviving a case with no building move.

## Phase three

Predicted load: the corner, the two shrink squares, and width times height for every guarded rook move that keeps that corner. This is the heaviest calculation. A plausible mistake is to shrink toward the wrong corner, to count squares wrong on a long rectangle, or to accept a cage that puts the White king inside the block.

Rule 3.2 adds a remembered step: king first, rook second, and the rook step is toward Black rather than toward the corner. Prediction: the king step is easy once the shrink squares are marked, and the rook step is where the direction gets reversed.

Rule 3.3's four-bullet cascade is the hardest text in the method. Prediction: a person reads "onto Black's file" as "toward Black's file" and stops one or more squares short. The shorter wording that matches that predicted reading is "one square toward that line." The reading that was implemented keeps "onto" only for arrival on the named square. That proposal is a prediction about human reading. It is not part of the method.

Rule 3.4 is an easy fork when both squares are free: the text says either may be chosen. Prediction: it is confusing when the king is orthogonally next to the rook, because the named square is then the rook's square or the king's own square, and neither is a legal king move. In the connected positions checked for the reading, an earlier rule applied, so that empty case did not appear. A person who has lost the order and jumped to 3.4 would have nothing legal to play and no next sentence.

## Phase four

Predicted memory: two squares, the rook lock and the king lock, written down on entry and not recomputed. Prediction: the likely human error is to recalculate them after the cage shrinks. The text forbids that. In the played games the corner never changed, so a fresh calculation would have named the same squares. The error would show up if the corner changed, which the note says does not happen while the one-line cage keeps its corner. A person who changes corner anyway would be off the text.

A shorter picture of the locks, as a prediction of the definition: the knight move from the corner that stays on the two-rank strip is the rook's square, and the other knight move is the king's square. For a two-file strip, swap the pieces.

Once the lock rank is known, 4.R4's first bullet is a walk along that rank. Prediction: that walk is playable. 4.R3's heading says "Backward," and the heading adds no instruction. Prediction: a person steps away from the rook instead of onto the rook's file next to the rook.

4.R1 has priority over the king walk whenever a guarded shrink exists. Prediction: a person moves the king first and then finds the rook unguarded, or shrinks past the square that keeps the same corner.

## Phase five

Predicted action: if Black is in the corner, one rook step to Black's edge. If not, one waiting step onto a square next to the king, then the mate. Prediction: this is the easiest phase to play, and the plausible mistakes are to mate one move early, while Black still has the neighbouring square, or to push the rook away from the king on the waiting move.

The waiting move can leave a position that is no longer the target cage. Prediction: a person who has been using the cage as a picture will think the method has broken, and will look for a new plan, while the stored second step is still the mate along the file or rank.

## Across the phases

Prediction: phases one and five are playable over the board. Phase four is playable if the two lock squares are written down. Phase three's size comparisons, and the cascade in 3.3, are what a person will misapply.

A further prediction, not a repair of the text: say in 2.3 what to do when the rook is diagonal, or say that a diagonal rook always has a 2.2 move when one exists. Say what a player should do when a sentence demands a Black reply and the White move has already ended the game. Keep "onto" for a square the king must reach, and use "one square toward" when arrival is not required. Those sentences are proposals for a person. They are not the method that was implemented.
