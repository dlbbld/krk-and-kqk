# Usability

Every statement below is a prediction. The five sample games were played by the program. They do not show what a person can keep in mind over the board.

## Phase zero

Prediction. The player checks three facts: Black is on a1, a8, h1 or h8; the White king stands next to b7, g7, b2 or g2, the one diagonal neighbour of that corner; the queen can move to that square. The move is that queen move, and it is mate.

Remembered fact: play started at phase zero. Nothing else.

Difficulty: low. The square is fixed by the corner.

Plausible mistakes: mating on the other diagonal; playing the move when the king only attacks the Black king and does not attack the mating square; calling the same position rule 4.1 during a fresh start. At a fresh start the corner mate is 0.1. Rule 4.1 is the same queen move only after play has already reached phase four.

Simpler wording, prediction: "If Black is in a corner and your king attacks the square diagonally in front of that corner (b7, g7, b2 or g2) and the queen can move there, move the queen there. That is mate."

## Phase one

Prediction. This is the heavy phase. There is no valid quarter cage yet. The player looks at queen moves and asks whether the landing square builds one: Black ends off the queen's rank and file and inside the rectangle, the White king ends outside it, and the queen is not a king's step from the corner and not a knight's leap from it. Many moves can qualify. Any of them is allowed. The next memory is phase two after any reply.

If the queen is off the a-file, h-file, rank 1 and rank 8, and 1.1 offered nothing, 1.2 is every queen move to one of those edge squares that the Black king does not attack. A friendly guard does not make an attacked edge square legal for this rule. The move might be mate. If it is not, the player looks again after the reply: cage, then phase two; no cage, then 1.1.

1.3 and 1.4 are corner hops to a corner the Black king does not attack. The note that they occur at most once is explanation. A player who treats it as a rule must remember a count the playing instructions never tell them to store. Prediction: people will either ignore the note or refuse a second corner hop that the rules still allow.

Difficulty: high for 1.1, moderate for 1.2, low for a corner hop once the cage test is understood.

Plausible mistakes: accepting a 2×2 or 2×3 block as a cage; leaving the White king inside the rectangle; using the "guarded or not attacked" test on 1.2, 1.3 or 1.4; forgetting, after 1.2, to see whether the reply left a cage; assuming the first UCI, or the longest queen move, is the prescribed one. The text allows any building move.

Simpler wording, prediction: "A block is valid when both sides are at least three squares. That is the note's rejection of the 2×2 block and the 2×3 block. Black is inside, off the queen's rank and file. Your king is outside. Move the queen to a square next to your king, or not next to the Black king, that creates such a block." State the edge as "a-file, h-file, rank 1 or rank 8" inside 1.2, not only later in 3.2 and 3.3.

## Phase two

Prediction. The player must know the current corner and must not change it. 2.1 is a queen move to a knight leap from the Black king that keeps that corner. 2.2 is a queen move onto the rank above Black, the rank below, the file to the left or the file to the right, again keeping the corner, onto a square next to the White king or not next to the Black king. Diagonals count. See the proposal below.

After 2.1 the next memory is phase three no matter what Black does. After 2.2 the player looks at the reply and asks only whether the queen is now a knight leap from Black. If it is, phase three. If it is not, back to 2.1. The player does not also ask whether a target cage appeared. If one did, and the reply left a knight leap, phase three's entry fails and phase four starts by itself.

Remembered facts: the corner, which is visible from the board, and, after a 2.2 move, that the next choice depends on knight distance.

Difficulty: high. Preserving the corner means rechecking the rectangle after every candidate. The neighbouring ranks and files are easy to name and easy to misread as "slide like a rook."

Plausible mistakes: dropping diagonal 2.2 moves; changing the corner; adding a safety test to 2.1 that the rule does not have; treating "skip phase three" as a second job on top of 2.2, and therefore going to phase four when the reply was not a knight leap; forgetting the corner after the reply and starting phase one again. Phases do not go backward.

Simpler wording, prediction: "Move the queen onto the rank directly above or below the Black king, or onto the file directly beside the Black king. Any direction, including a diagonal. The square must be next to your king or not next to the Black king, and Black's corner of the cage must stay the same." Keep the knight-distance test after the reply as the only branch.

## Phase three

Prediction. There is a cage, it is not yet a target, and the queen is at knight distance, or phase two was skipped because the queen was already at knight distance.

3.1, when Black is in a corner, is a queen move to d7 or b5, e7 or g5, d2 or b4, e2 or g4, whichever pair belongs to that corner, and only the ones the queen can legally reach. The `*` says exactly one. Prediction: a person will look up one square from the table and stop, even if the other is also legal. The program returns both. The note that exactly one is legal, and that the move creates the target, is explanation. It is false of some positions that are not the ones phase zero sends here. A person who trusts the note will not notice a second legal lock.

3.2 and 3.3 are one invert: from rank 1 or 8, the other knight-leap square on the same file; from the a-file or h-file, the other knight-leap square on the same rank. Then resume at 3.1. Prediction: these are the easiest queen moves in the method, and they are easy to play one rank too far.

3.4 repeats the knight-leap move that keeps the corner, including when the queen is already at knight distance. Immediately after the move, before Black replies, the player looks at the table. Queen on a lock of this corner: after the reply, go to 4.1. Otherwise, after the reply, go to 3.1. Different candidate moves can take different branches. Prediction: this is the memory error. People will wait until Black has moved, see that the king stepped off the lock's knight leap, and throw away a target they had already earned. The text fixes the branch at the moment the queen lands.

3.5 is any king step that ends outside the rectangle, then 3.1. Prediction: moderate, once the rectangle is drawn. The cramped start in game 4 (Ka7, Qb5, kc7) has two such steps, `a7a6` and `a7a8`.

Difficulty: moderate for the invert and the king step, high for 3.4's bookkeeping, moderate for 3.1 if the table is in view.

Plausible mistakes: inverting when the queen is not on the named edge; inverting toward the Black king instead of to the other knight-leap square; moving the king inside the cage; continuing with 3.1 after a move that already stands on a lock; assuming the `*` means "pick the first lock you see."

Simpler wording, prediction: put the eight lines of the table on one card, each line "corner / queen must stand on / king must go to / queen mates on". For 3.4: "Look at the board the moment the queen has moved. If she stands on the lock for this corner, your next thought after Black's reply is 4.1. Do not look again after the reply."

## Phase four

Prediction. This is the light phase. The target cage names one support square and one mating square. If the king is on the support square, the queen goes to the mating square and that is mate. Otherwise the king takes one step: orthogonally when it already shares the rank or the file, diagonally when it shares neither, and one step off the edge when it is on the edge and diagonally beside the queen. After each king move, look at 4.1 again.

The support squares are c6, f6, c3 and f3. The mating squares are b7, g7, b2 and g2. Prediction: the usual mistake is walking toward the mating square, or toward the corner, instead of toward the support square. Game 5's king goes e8–e7–d6–c6 and only then does the queen play d7–b7. A player who heads for b7 with the king leaves the method.

Another plausible mistake: on the final corner position, restarting mentally at phase zero. The queen move coincides. The remembered rule does not. During the game the memory is 4.1. A new game on that board is 0.1.

4.3's "off that edge" could be read as two steps when the king is in a corner. Prediction: a person will pause there. Inside a target cage the queen is on a lock, and none of the eight locks is diagonally beside a corner, so the king is not in a corner when 4.3 applies. The pause should not come up in a real target cage.

Difficulty: low if the card from phase three is still in view. The walk is one prescribed step.

Remembered fact: after every king move, resume at 4.1. The corner's support and mating squares stay the ones of the cage the queen is holding.

Simpler wording, prediction: "Bring your king to c6, f6, c3 or f3, the square two diagonal steps from the cage's corner. Step diagonally toward it until you share a rank or a file, then straight. When you stand there, put the queen on b7, g7, b2 or g2. If your king is on the edge, diagonally beside the queen, step one square straight off that edge first."

## What a person must remember across moves

Prediction. The only hidden state is the resume point.

- Start: phase zero.
- After 1.1: phase two.
- After 1.2: look for a cage, then phase two or else 1.1.
- After 1.3 or 1.4: 1.1.
- After 2.1: phase three.
- After 2.2: knight distance, then phase three or else 2.1.
- After 3.1, and after a 3.4 move that landed on a lock: 4.1.
- After 3.2, 3.3, 3.5, and after a 3.4 move that did not land on a lock: 3.1.
- After each phase-four king move: 4.1.

The corner, the lock, the support square and the mating square are on the board and the card. Prediction: players who store "I am in phase three" and then recheck the phase entry after every move will skip a 3.1 continuation once a target exists, and they will accidentally do the right thing. Players who store "continue with 3.1" and recheck nothing will, if they are ever sent to 3.1 while a target already exists and Black is in the corner, move the queen to the other lock. On `8/8/8/8/1Q6/8/8/k1K5` that move is stalemate (`b4d2`), while a fresh start is mate (`b4b2`). I did not show that the written start reaches that memory. The prediction is still that the two memories feel alike to a person and do not play alike.

Prediction of the overall load: phases zero and four are playable from a card. Phases one and two are a search through queen moves with a rectangle test, which is where a person will drop a legal candidate or keep an illegal block. Phase three is playable if the "look immediately" sentence of 3.4 is treated as the memory, not as advice.
