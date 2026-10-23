# Reading

I had no stored rules or implementation of this method. General chess knowledge is the only background I used. The program in `cage_knight.py` follows the readings below. It lists every candidate of the first rule that supplies one. UCI order is only for a stable printout.

## Priorities and remembered state

Start at phase zero. Z1 either mates or sends the position on to phase one. A later instruction never returns to phase zero.

On a fresh start, or when an earlier move said to proceed to a phase, check that phase's entry condition. If it fails, skip forward to the next phase. Do not wrap back. Phase one enters when there is no valid cage. Phase two enters when there is no final cage and the queen is not at knight distance. Phase three enters when there is no final cage. Phase four enters when the final cage is present.

Inside the entered phase, play the first rule that supplies a legal move. If it supplies several, any of them may be played.

Two sentences fix what happens after a named rule. "Use the first rule in the phase that supplies a candidate." And: "When an instruction names a rule, continue at that rule, in the same or another phase, without rechecking the phase's entry condition." I read "continue with C1", "continue with K1", "continue with F1", and "continue with M1" as: start scanning at that rule, still inside its phase, and take the first later rule that supplies a move. That is how M2 is reached. The move that lands the king on the support square says to continue with M1. On the next turn M1's own condition is false, so the scan goes on to M2.

The player has to carry three kinds of memory.

- The next instruction: start, proceed to a phase, or continue at a rule.
- For C2, K2, and F3, a test that waits for Black's reply. C2 then proceeds to phase two if a cage exists, and otherwise continues at C1. K2 and F3 proceed to phase four if a final cage exists, and otherwise continue at K1 or F1.
- From the moment phase four is entered, the corner, the queen's lock square, the support square, the mating square, the two squares Black alternates between, and the cage rectangle. "The three finishing squares stay the same." M1 and M2 use that record. M1 also uses the recorded rectangle when it says "outside the cage."

The program does not rank tied moves, and it does not add a safety filter to a rule that does not state one. C1 and K2 do state one: the queen goes to a guarded square or to a square the black king does not attack. Guarded means attacked by our king. Knight-distance squares are two-and-one away, so the black king does not attack them.

The note that a pass always provides a move, and that mate arrives within 50 White moves from a zero half-move clock, is an assumption in the text. I did not turn it into a fallback or a cutoff. The program does not claim draws by the 50-move rule.

## What a player calculates

King distance is the larger of the file difference and the rank difference.

Queen knight distance is two squares on one axis and one on the other. A square two files and two ranks away is not at knight distance.

For the queen and each board corner, form the rectangle that has those two squares as opposite corners, including both. It is a cage when Black stands in that rectangle off the queen's rank and off the queen's file, and our king stands outside the whole rectangle. Cage size is the number of squares in the rectangle. A valid cage has size greater than six. Black off both of the queen's lines lies in one quadrant, so one corner is the candidate. I compared that rectangle with all four corners on a large set of placements. There was never a second cage, and the quadrant rectangle matched.

A final cage is a valid cage in which Black is confined to a corner and one neighbouring edge square. With the white pieces left where they are, a black king placed on either square has exactly one legal destination, the other square, and the real black king stands on one of them. The support mating square is the inward knight-distance square from that corner which is not on the queen's rank or file. The mating square is one diagonal step inward from the corner. The eight rows of the table match that geometry. The program computes the squares. It does not keep a second, conflicting list. If a final cage ever failed to mark exactly one of the two inward knight squares, the program would stop and say so. I did not guess a square.

"Without crossing Black's rank or file" means the move passes strictly over that board-long line. The line lying strictly between the queen's start square and her destination counts. Starting on the line and leaving it does not. Landing on the line does not, by this test. A rule that must also keep a valid cage still cannot land there, because Black would then stand on the queen's rank or file.

An empty edge line is a board-edge rank or file with neither king on it. The queen may stand on it. A corner square belongs to each edge line that contains it. C2 can use it when at least one of those lines is empty. C2 does not allow a square the black king attacks, even if our king guards it. C3 uses the same attack test for a free corner. Free means empty. A legal queen move to an empty corner is already that.

F2, the queen already on a board edge and already at knight distance, moves orthogonally inward to a square that is also at knight distance. A corner has two inward rays, one off each edge. The rule does not repeat the crossing test or the cage test, so I did not add them.

F4 moves the king to any legal square outside the current cage, of any size. If there is no cage, F4 supplies nothing.

M1, when the king is not already on the support square, moves him to a legal square outside the recorded cage. Among those squares, only the ones with smallest king distance to the support square are candidates. A square attacked by our own queen is still available. Only Black's attacks, and the other ordinary rules of king moves, remove a square.

## Arrival, already being there, ties, and Black's reply

A queen move "builds", "reaches", or "creates" on the position immediately after that move, before Black replies. The phase change waits until after Black's reply.

If the goal is already met at the start of a turn, entry does the work. An existing valid cage skips phase one. Knight distance or a final cage skips phase two. A final cage skips phase three and enters phase four. A king already on the support square makes M1's condition false, so M2 plays on that same turn.

Black's reply is part of the position the next decision sees. C1 always proceeds to phase two after that reply. If Black's move has produced a final cage, phase two and phase three fail their entry tests and phase four begins. C2, K2, and F3 store a test and apply it to the position after the reply. In one line I stepped, Qd5 left the queen short of knight distance and Black's move to e7 put her there, so phase two was skipped on entry and phase three played F3.

Ties I actually return together: every Z1 mating move, every queen move that meets a queen rule, every tied nearest edge in F1, and every M1 square that shares the minimum king distance. The text says any of them may be chosen. The program does not pick one.

F1's step is one square, orthogonal, toward the board edge nearest the queen. From d6, with Black on a8, rank 8 is nearer than the a-file, and the step is d7. That is the lock square in the first table row. From c5 the nearest edge is the a-file, and the step is b5, the lock square in the second row. If the queen is already on the nearest edge, there is no step and F1 supplies no candidate.

## Three wording points

These are the three places that most affected my confidence. Each one changed which moves the program could offer.

**1. "queen wall"**

The words say "If neither queen wall is next to Black's king" and, of the destination, "a valid cage with a wall next to Black". Nothing in the definitions says what a queen wall is.

I took a wall to be the queen's rank or the queen's file, because those are the two sides of the rectangle that move when the queen moves. "Next to" means Black is one square off that line. Standing on the line is not "next to". So K2's opening condition holds when both the file difference and the rank difference are something other than 1, including when the queen is checking along a rank or file.

Another reading is that the walls are the two board edges of the cage. Those edges do not move when the queen moves, so "move a wall next to Black" would not describe a queen move. Another reading of "next to" would count distance 0 as well as distance 1. K2 would then stay silent while the queen shares a rank or file with Black, which is exactly when a cage does not yet exist.

**2. "Then if there is a final cage, after any Black move"**

K2 says: "Then if there is a final cage, after any Black move, proceed to phase four. Otherwise, after any Black move, continue with K1." F3 uses the same shape and continues with F1. C2 is clearer and puts the test after the reply: "proceed to phase two if there is a cage".

I apply the K2 and F3 tests after Black's reply, when the stored branch is resolved. A final cage that appears only because of Black's move is then sent to phase four. The false branch continues at K1 or F1 and does not recheck phase entry, so the moment of the test matters.

The other reading obeys the comma order and locks the branch before Black replies. A final cage created only by the reply would stay on the K1 or F1 continuation, and that continuation does not look at phase entry. The queen could be moved away from a cage Black had just stepped into. A final cage White had just made would be sent to phase four even if Black's reply had already left it.

**3. "one square straight towards the nearest board edge"**

F1: "If Black is in a corner, move the queen one square straight towards the nearest board edge".

I measure distance from the queen to the four board edges and step one square orthogonally toward each edge that shares the minimum. A tie yields both steps. "Straight" means orthogonal. The queen being already on an edge at distance 0 means F1 has no step.

I did consider reading "nearest" as the edge of the corner Black occupies, even when some other edge is closer to the queen. From d6 against a king on a8 both readings play d7, so the table does not separate them. They separate when the queen is closer to a different edge. With the queen on d4 and Black on a8, the a-file and rank 1 are both three squares away, and rank 8 is four away. This reading steps to c4 or to d3. A reading that always steps toward the corner's nearer edge would not offer d3.

A tie between the two edges that meet at Black's corner is the corner's diagonal. On White's turn that diagonal checks the corner king, and no other piece can legally stand on the intervening square. That particular tie does not arise in a legal position on White's turn. Ties between two other edges do.

## Readings I settled with less doubt

"While keeping a valid cage" in K1 and F3 requires a valid cage before the move and after it. The verb is different from C1's "build" and from K2's "to a valid cage". K1 does not create the first valid cage. K2 can.

"Another square at knight distance" in F3 is any other square at knight distance. The queen does not have to stand on a knight-distance square already. After Black steps off, the same rule can move her back to knight distance, provided the cage is kept and the move does not cross.

"A cage" in C2's continuation is the defined cage, including size 6 or less. "A valid cage" is the separate term.

Z1's "mate in one" is every legal move that checkmates. It is not a search beyond that move, and it is not a named square. M2 is the opposite kind of mating task: the queen goes to the defined mating square. The rule says that this is mate. The program plays the move whenever it is legal and reports whether the resulting position is checkmate. It does not search for a different mate, and it does not cancel the move when the position is not checkmate.

"Available" in M1 is a legal king destination outside the recorded cage. I did not treat it as unclear once king-move legality was included.

## What I did not fill in

If Z1's king condition holds and no mating move exists, the "otherwise" clause does not fire. It belongs to the position test. I do not continue into phase one.

If a scan from the current phase or the current rule supplies no move, I do not restart the method and I do not invent a move.

F1 always schedules phase four after Black's reply. If the final cage is not there then, phase four's entry fails, and no later phase is written. I did not send the position back to F2.

Running the program, including lines that reached mate, is a check that this reading can be executed. It is not evidence that a person can follow the text over the board, and it is not a measurement of the 50-move sentence.
