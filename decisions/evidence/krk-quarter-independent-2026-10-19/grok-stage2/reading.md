# Reading of the KRK quarter-board instructions

This is a first reading of the two supplied files. No project memory was loaded, and no earlier implementation of these rules was used. Ordinary chess knowledge was used for legality, checkmate, and the meaning of opposition. The program does not establish that a person can keep these rules at the board.

## Remembered state

Play starts at phase zero. A later turn does not return there.

The position is remembered only through the FEN. The method's own memory is:

- Where to resume: start at phase zero, proceed to a phase, continue at a named rule, resolve the B4 test, or continue the mating task.
- The mating budget still left, counting every White move of that task. The budget starts at three.
- Whether a cage existed after the previous White move. That is the test for "the cage was lost".
- The target corner, the cage kind, the final rook target, the final king target, and the two edge squares, once they have been fixed.

Targets are fixed at the first position in which the king and rook are connected and the cage is a rank cage or a file cage. They then stay as they are. A rectangle from the rook to a board corner confines Black to one line only when that line is rank 1, rank 8, the a-file, or the h-file, so every one-line cage is a rank cage, a file cage, or both.

The half-move clock is the one in the FEN. The instructions assume it is zero at the start.

## How a move is chosen

On a proceed, the phase entry is checked and a failed entry skips to the next phase. On a continue, entry is not checked and the named rule is the first rule considered. The first rule that has at least one legal candidate is the selecting rule. Every such candidate is returned. Nothing later in the phase is considered.

Phase entry, as written:

- Phase one: the king and rook are not connected.
- Phase two: there is no cage.
- Phase three: there is no one-line cage. A position with no cage at all meets this test.
- Phase four: there is no final cage.
- Phase five: the final cage exists.

Q1, Q2, and Q3 are different. When one applies, the mating task has started. An empty search does not fall through to the next Q rule or to phase one. C1 and B1 do the same with Q1.

## What a player calculates

Each turn the player needs:

- King distance between the pieces, whether the king and rook are connected, and which squares the king guards.
- The cage, if there is one: the single rectangle from the rook to a board corner that contains the black king off the rook's rank and file, with the white king outside it. Its size is the number of squares in the rectangle. It is one line when it is two ranks tall or two files wide.
- The two shrink targets: one step from the rook toward Black's rank, and one step toward Black's file. They are undefined when Black shares the rook's rank or file.
- The fixed finishing squares, once a rank cage or a file cage has been seen with the pieces connected.
- Legal moves only. A guarded rook square is attacked by the white king, so the black king cannot move there. The rules do not add a further safety filter.
- In the mating task, a search of every defence. A candidate is any legal White move that forces checkmate within the budget still left. The search is part of this program. It is not an engine and not a tablebase. Checkmate counts. Stalemate, a half-move clock of 100, and a threefold repetition do not. The fastest mate is not preferred over a slower mate that is still inside the budget. The next turn searches again with one fewer White move, so any Black reply stays inside the original limit.

## Arrival, a square already occupied, ties, and a goal reached by Black

Arrival on a square and already standing there are different. "Move to" and "move onto" describe a move. A piece that already occupies the square does not satisfy them.

- The rook may land on the final rook target. "Without passing" allows that arrival. The continuation is still FR1 or FF1. On the next turn that rule sees the rook is already there.
- If the king already stands on the final king target, FR2 and FF2 do not apply, and they do not proceed to phase five. This is a gap. With the targets fixed and play continued at FR1, from White Kb3, Rd2, Black Ka1, the rule plays Rd2-c2. Black then has Ka1-b1. The final cage exists, but the remembered rule is FR1, so phase five is not entered. FR2 has no move. FR3 does, and plays Kb3-c3, leaving the final king target. No repair was added.
- A king that already stands on a shrink target is not an R3 move to that square.

Ties are returned whole. The rules already break some of them: R1 keeps only the smallest resulting cage, FR4 and FF4 keep only the squares nearest the final king target by king distance, and FR1 and FF1 keep only the farthest legal shrink. What remains is all returned. UCI order in the output is a listing order, not a choice. R5 is one of the broad rules: every orthogonal king step onto a square next to the rook is a candidate. In the checked position White Ke5, Rd4, Black Kb2, that is Kd5 and Ke4.

"Proceed to phase N" is decided after Black's reply, and the phase entry is checked then. If Black's move has produced a one-line cage, phase three is skipped. If Black's move has produced the final cage, phase four is skipped and phase five is entered.

"Continue with" a named rule does not look at entry again. A final cage that is already present, or that Black has just preserved, does not redirect play to phase five. The Kb3-c3 line above is that case.

Phase zero is only the opening turn. Q2's knight posts and Q3's opposition squares are the same squares as the final king targets. A fresh start on a finished final cage therefore takes the mating task. Phase five is reached only by proceeding there. From White Kb3, Rc2, Black Ka1, a fresh start is Q2 and includes Rc1 mate. The same position with a remembered proceed to phase five is MR1, also Rc1.

## Three wording points that had to be settled

These three were genuine uncertainties. The other decisions below were readable from the sentence in front of me.

### 1. R4's "other square"

> move to the other square that guards the rook and is also at king distance one from this target

The sentence also requires the king to be at king distance one from that shrink target, and the reason the king cannot step on it to be that Black attacks it.

Chosen reading: the king already guards the rook. For each attacked shrink target at distance one, every other legal king move that guards the rook and is at distance one from that same target is a candidate. In the checked position White Kc5, Rd4, Black Kb3, the shrink target c4 is attacked and the move is Kc5-d5.

Under the other reading the destination is specifically the other shrink target. That square is often two king steps away. In the same position the other shrink target is d3, and R4 would supply no move.

A wider reading drops the requirement that the king already guards the rook. R4 would then apply from squares that do not guard the rook, before R5, and would add those destinations.

### 2. A block that is both a rank cage and a file cage

> For a rank cage, follow FR1–FR4.
>
> For a file cage, follow FF1–FF4.

A 2×2 block in the corner meets both definitions. White Kc3, Rb2, Black Ka1 is a cage of four squares, a rank cage along rank 1, and a file cage along the a-file.

Chosen reading: use the rank-cage rules and the rank-cage targets. For corner a1 those are rook c2 and king b3, with edge squares a1 and b1. The output marks `ambiguous_both` when this choice is made.

Under the file-cage reading the targets swap: rook b3 and king c2, edge squares a1 and a2. The rook shrinks along the file, and the mate is delivered on the a-file. The instructions do not say which branch wins.

### 3. "Without crossing Black's rank or file"

> without crossing Black's rank or file

Chosen reading: a horizontal rook move crosses Black's file when the destination is on that file or on the far side of it. Leaving a file the rook already stands on is not crossing. A horizontal move that travels on Black's rank crosses that rank. A vertical move is judged the same way against Black's rank and file. Landing on Black's line is crossing. R1 uses both. FR1 names only Black's file, and FF1 names only Black's rank, so each of those uses only the line it names.

Under the other reading, only a destination strictly beyond the line is crossing, and landing on Black's rank or file is allowed. Shrink candidates would then include moves that put the rook on the black king's line.

## Readings that were clear

- Connected means king distance one, diagonal included. A guarded square is a square next to the white king.
- The white king on the edge of the rectangle is inside the cage, so the position is not a cage.
- At most one cage exists. Off the rook's lines, the four corner rectangles do not overlap.
- Skip means try the next phase. Otherwise a connected starting position could not reach phase two.
- B4's cage test is after Black's move. The word order says so. R1 and R2 test for a rank cage or a file cage in the position after White's move, and the next turn then goes where that test pointed. The word order says that too.
- "Orthogonally" in R5 modifies the king move. The destination may touch the rook diagonally.
- FR1 and FF1 move toward the black king, do not pass the final rook target, and among the moves that also guard, shrink, and avoid the named line, play the farthest. Landing on the final rook target is allowed. In the checked position White Kd3, Re2, Black Kb1, the move is Re2-c2, not the shorter Re2-d2.
- C4's "one rook move away" is geometric: same rank or file and a clear path. If any guarded square is one rook move away, C4 supplies nothing even when that move is illegal. The two-move route is file-then-rank or rank-then-file. The first square must be empty, clear, and not attacked by the black king, and the first move must be legal. The second move is not played. The next turn continues at C1.
- R2 applies when the previous White move left a cage and the current position has none. A rook move to a guarded square that creates a cage re-establishes it. The text calls that move "the only" one. Every move that meets the test is still returned. The same-corner alternative, restoring the lost rectangle's corner rather than any cage, was not required to make the sentence usable. It was not implemented.
- B4 has both perpendicular directions when the king and rook share a rank or a file. When they share neither, B4 supplies no move. No diagonal step was added.
- FR4 and FF4 need a cage. With no cage, "outside the cage" has no written meaning, so those rules supply no move.
- MR1 and MF1 play the named square. If that move is legal and is not checkmate, the output says so and stores no invented continuation.

## Gaps left open

These follow from the words above. They are not repairs.

- The king already on the final king target, with play continued at FR1 or FF1, is not sent to phase five. FR3 or FF3, or FR4 or FF4, may move the king away. The example is Kb3-c3 after Rd2-c2 and Ka1-b1.
- A mating task that finds no mate stops. It does not continue with another rule.
- B4 supplies nothing when the king and rook are on different ranks and files and B1–B3 also supply nothing.
- Phase four supplies nothing when no targets have been fixed.
