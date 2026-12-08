# Usability

Every statement in this file is a prediction. The games in `games.md` were played by the program. They do not show what a person can keep in mind. Wording proposals belong here and are not part of the method in `reading.md`.

## Phase zero

Prediction: a person looks at one picture. Black is in a corner, the kings have one square between them, and the rook is on the next file or the next rank. The rest is three rook moves, with a reply between them.

Prediction: the checks are easy to see and hard to forget once the picture is recognized. The player remembers which step is next, and nothing else. There is no direction and no cage depth.

Prediction: plausible mistakes are playing the mate before the waiting move, stepping the waiting rook toward Black, and missing the flip when the farther square is off the board. On the a1 pattern the farther waiting step is away from rank 1, so the flip is the unusual case, not the usual one.

Prediction: a simpler wording would spell the a1 file pattern as three squares, then say the h-file and the rank patterns are the mirror. For the a1 file pattern the squares are: rook to the c-file, one rank farther from Black, then onto Black's rank. That is a proposal, not the instruction.

## Phase one

Prediction: before any move, the player decides whether a half cage already exists. That means comparing each king's rank with the rook's rank, and each king's file with the rook's file, and noticing the sign. A king standing on the rook's line counts as neither side. This comparison is the entry test for the whole phase, and it comes back at the start of phase two.

Prediction: if no cage exists, the player searches rook moves for a square Black does not attack, or a square next to the White king, and imagines the cage that move would build. Depth is the number of ranks or files from the rook through Black's edge. The smallest rank cage and the smallest file cage are both acceptable. Prediction: comparing two depths is moderate arithmetic. Searching every rook square for the guard exception is the part most likely to be skipped under time pressure.

Prediction: if no such move exists, the fallback is a chain of locations: any safe edge, then a safe corner, then another safe corner, then try the cage again. Prediction: a person who has just moved to the edge must remember to look for the cage again, rather than treating "go to a corner" as the new plan. The remembered fact is only "next look starts at 1.1."

Prediction: plausible mistakes are counting a king on the rook's rank as already caged, using the guard exception again in phase two where it is absent, walking the rook to a corner when a one-move cage was available, and choosing an edge square that stalemates a king already boxed on the first rank. The corner chain has several legal squares. Prediction: a person picks one that looks remote and does not check whether Black can take it.

Prediction: a simpler wording would replace the corner chain with one sentence: if any safe rook move puts the kings on opposite sides of the rook, play a move that makes the shortest such cage, and either kind is allowed. Look again after Black moves. The corner chain would remain only for the position where no safe cage move exists. That is a proposal.

## Phase two

Prediction: this is the phase a person has to remember. The direction, rank or file, is chosen once and kept until mate. Everything after that is a scan of seven tests, in order, on every move.

Prediction: the remembered facts are the direction, and whether a manoeuvre step is pending. The trap is two further rook moves and must not be interrupted by a fresh scan of 2.R1. The approach square is computed again from scratch whenever 2.R6 or 2.F6 is reached. It is not a target the player stores from an earlier move. Prediction: storing it, and then walking to a stale square after Black moves, is a likely mistake.

Prediction: difficulty is high relative to the other phases, because the tests look alike. Tightening asks for a safe rook move to a smaller cage and forbids attacked squares even when the White king guards them. The next tests are a knight's move with one rank between, then any attack on the rook, then opposition, then the three-rank trap shape with the White king on the c-file or the f-file, then one king step, then the far-edge waiting move. Prediction: under fatigue the player runs the tests out of order, or stops at the first rook move that reduces the cage without checking that Black attacks the square.

Prediction: the trap shape is the easiest test to mis-see. It needs three consecutive ranks, the rook in the middle, Black off the edge rank, and the White king on a specific file pair. Prediction: a person who remembers only "rook between the kings" will play 2.R5 when the file condition is absent, or miss it when the file condition is present.

Prediction: the mate sentence "a check on rank 1 or rank 8 is mate" is short enough to remember and too wide for the positions it describes. Prediction: a person plays the edge check with the kings side by side and calls it mate, then notices that Black still has a flight square. The mating picture that matches the true cases in the sample is narrower: the kings share a file, the White king is one rank farther from the edge than Black, and the rook checks along the edge rank. The file-play picture is the mirror. That narrower picture is a proposal. The written sentence is the one the selector follows.

Prediction: stalemate sits next to the waiting move and the evasion move. In game 3, with Black on a8, the White king on c6, and the rook on g7, `g7b7` is stalemate, and the selected rule moves the king instead. Prediction: a person who has been told "put the rook on the far file" will play that stalemate when the far-file move happens to be the one that takes Black's last square. Checking "does Black have a move?" is not one of the written tests. A person who adds it is leaving the method.

Prediction: already standing on the far file means one step inward, along the rank, not a diagonal step out of the corner. Prediction: diagonal inward is the natural king-like reading and the wrong rook move.

Prediction: a simpler wording would keep the direction and replace the seven tests with a short priority list in plain sentences: shrink the cage onto a square Black does not attack; if Black stands a knight's move off the rook with one rank between, or attacks the rook, go to the far file; if the kings are in opposition, check along Black's rank; if the trap shape is present, check and then use the two-move mate when the cage has gone; otherwise step the king toward the approach square; otherwise play the far-file waiting move. Same behaviour, less cross-reference. That is a proposal.

## Across phases

Prediction: the facts a person carries between moves are few: the step number inside a manoeuvre, the resume at 1.1, the phase-two direction, and the trap branch after 2.R5 or 2.F5. Prediction: the hard part is not the memory load. It is re-running the geometry on every position without borrowing a test from the wrong phase, in particular the guard exception and the edge-equals-mate sentence.

Prediction: phase zero is something a club player can play from the sheet. Phase one is playable with a minute of looking. Phase two is playable as a checklist and unreliable as a memory. These are predictions.
