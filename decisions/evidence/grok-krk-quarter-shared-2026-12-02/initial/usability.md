# Usability

Every statement below is a prediction about a person playing from the written instructions with a board in front of them. The sample games were played by the selector. They do not show that a person can keep this method in mind, and they do not show that a person would choose among tied moves as the sample games did.

## What a player has to hold

Prediction: the board shows the three pieces. The player also has to remember three kinds of fact.

- Which phase is in force, or which rule to resume. "Continue with 1.1" is not the same as looking again at "are we connected?"
- Whether a manoeuvre is unfinished: rare-corner step 2 or 3 and which of A or B, 3.2 step 2, or 5.R2 / 5.F2 step 2.
- After phase four has been entered, the two lock squares and whether the track is rank or file. Those stay fixed while the rook moves.

Prediction: the manoeuvre steps are short and tied to a visible pattern, so they are the easy memory. The lock squares are the hard memory, because nothing on the board reprints "c2 and b3, rank track" after the rook has moved. A player who recomputes them from the current rook will usually get the same squares while the corner is unchanged, and will drift if the corner has changed.

## Phase one

Prediction: the checks are local. Connected means the king stands next to the rook, diagonally included. The rare corner is a picture: Black in a corner, one square between the kings on a rank or a file. The connecting moves are the rook's moves onto the king's neighbourhood. For each such arrival the player traces the rectangle to the corner Black sits toward and asks whether the White king is outside it and whether the rectangle is bigger than 2×2.

Prediction: 1.4 is the heavy search. The legal rook moves on the king's file, the two neighbouring files, the king's rank, and the two neighbouring ranks, excluding squares next to Black's king, can be half a rook's mobility. The instruction allows any of them. A careful player can follow it. A player who wants "the" preparing move will invent a shortest step the text does not name.

Prediction: plausible mistakes are treating a diagonal king-pair as opposition, counting a 2×2 box as a success, missing that the White king landed inside the new rectangle, and "starting phase one over" after 1.4 when the resume is specifically 1.1.

Prediction: a shorter way to say the phase, if one were wanted, is: if Black is in a corner and the kings stand in opposition, play the rare-corner mate; otherwise move the rook next to your king, and if you can do that and also leave Black in a rectangle bigger than 2×2 with your king outside it, do so and go to phase three after the reply; otherwise go to phase two; if the rook cannot reach your king, move it onto your king's rank or file or a neighbouring one, not next to Black's king, and return to rule 1.1.

## Phase two

Prediction: the cage test is the same rectangle as in phase one, now with the king already beside the rook. 2.2 asks for another square next to the king that creates a valid cage. 2.3 asks for a diagonally neighbouring square of the king. That last sentence is easy to misread as "move the rook diagonally," which a rook cannot do, and then to freeze. The destination is diagonal; the rook's path is straight.

Prediction: the note that 2.3 happens once will tempt a player to keep a private "already played 2.3" flag. The playing sentence does not say that. Forgetting the flag is the instruction; remembering it is a house rule.

Prediction: a shorter wording, if one were wanted: move the rook to another square next to your king if that builds a valid cage, and go to phase three; otherwise move the rook to a diagonal neighbour of your king, and after the reply go to phase three if a valid cage exists, and otherwise return to 2.1.

## Phase three

Prediction: this is the hard phase to do by eye. Before 3.2 and 3.3 the player names the corner and the two orthogonal neighbours of the rook toward that corner. 3.1 then compares areas. The rook only moves to a square next to the king, so the candidate list is short, often one or two squares, but each one needs a new rectangle and a square count. "Smallest" is a comparison, and a tie is a real choice the star does not acknowledge in the wording.

Prediction: 3.3 is a distance check against both targets, then one of two king steps. 3.2 is "step next to the rook on the way into the box," and after the reply a single rook step toward Black on the other axis. 3.4 is ordinary opposition, plus "stay next to the rook" in the opposition branch. People who already know opposition will find 3.4 the familiar part and 3.1 the new part.

Prediction: plausible mistakes are shrinking toward the wrong corner, counting Chebyshev as the sum of file and rank, stepping to the inside diagonal between the two targets instead of onto a target, forgetting the one-line test after the rook move, and treating "the only king move" as permission to pick when two squares qualify.

Prediction: a shorter wording, if one were wanted: if the rook can move next to your king and cut the same corner's rectangle down, play a smallest such cut, and if that cut is one line deep go to phase four after the reply, otherwise repeat 3.1. If your king can step onto the square next to the rook toward the corner, do that, then after the reply slide the rook one square toward Black on the other axis, and apply the same one-line test. If your king is two squares from both of those neighbours, step onto the rook's file or the rook's rank, your choice, and return to 3.1. Otherwise make the king move into opposition, or out of it if you are already there, without leaving the rook, and return to 3.1.

## Phase four

Prediction: the geometry is repetitive once the two locks are written down. The load is remembering them. Rank track and file track are mirrors; mixing them puts the king on the wrong lock. The first bullet is a one-square walk along the lock's line and is easy to repeat. The third bullet is one square onto the rook's line and is easy only while the king is already beside that line. The second bullet, the diagonal step to a square outside the box and next to the rook, is the sentence a player will reread.

Prediction: plausible mistakes are redrawing the locks after every rook move, switching R and F when the box looks square, walking the king the long way along the lock line away from the rook, and treating "the square" outside the cage as whichever neighbour feels safe.

Prediction: a shorter wording, if one were wanted: write down the corner when the box first becomes two ranks or two files deep. The rook's mark is the knight-move from that corner that lies inside the box; the king's mark is the knight-move that lies just outside. Keep those two marks. If the rook is not on its mark and can move next to the king into a smaller box of the same corner, play a smallest such move and repeat. If the rook is on its mark and the king can step onto its mark, do that and go to the mate rules. If the kings stand with one square between them on the file (rank track) or the rank (file track), step the king onto the rook's line beside the rook and repeat. Otherwise walk one square toward the king's mark when you already share its rank or file; if you share the rook's line instead, step diagonally outside the box to a square next to the rook; otherwise step one square onto the rook's line. Then repeat.

## Phase five

Prediction: this is the part a player can remember as a picture. In the target cage Black has two squares, the corner and the neighbour. If Black is on the corner, the rook steps onto that rank (rank cage) or file (file cage) and it is mate. If Black is on the neighbour, the rook steps one square beside its own king, Black's only reply is the corner, and the same mate follows. The waiting square is "away from the edge, next to my king."

Prediction: plausible mistakes are mating on the file in a rank cage, or stepping the waiting move toward Black onto a square the king does not guard. Both are visible after one look at the target picture, which is why this phase is the light one.

Prediction: a shorter wording, if one were wanted: corner, put the rook on Black's line; otherwise park the rook one square beside your king, away from Black, and after the reply put it on Black's line.

## Across the whole method

Prediction: a player who has learned ordinary king-and-rook mate already has opposition, "rook on the edge, king opposite," and the final two-move wait. This method replaces the usual search with rectangles and two remembered squares. The gain is a named move in positions where the usual method says "improve the king." The cost is the cage arithmetic in phase three and the lock memory in phase four.

Prediction: the mistakes that actually lose, as opposed to the ones that merely pick another permitted move, are an illegal rectangle (king inside, or 2×2), a rook move that leaves the rook next to Black without the White king beside it, and a phase-four walk that uses the other corner's locks. Tied moves under 1.4 and 3.3 are allowed by the text, so picking either is not a mistake. A player who believes a star means "I may quietly choose one of several" will hide a tie the instructions claimed would not happen.

Prediction: nothing here was measured with a person at the board.
