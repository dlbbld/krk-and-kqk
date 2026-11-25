# Usability predictions

Every statement below is a prediction about a human following `instructions.md` over the board. The games in `games.md` were played by the interpreter. They do not establish that a person can keep the method in mind, and they do not measure how often a person would misapply it.

Wording proposals belong here. They are not part of the implemented method, and they are not repairs of the findings in `reading.md`.

## What a player has to hold

Prediction: the only fact the instructions ask the player to remember between turns is the continuation. Cages, knight distance, and king-free lines are meant to be seen again from the new position. That split is easy to state and easy to violate. A player who remembers "we are in a cage of size 36 aiming at a8" will mis-see the position after Black steps across a queen line and the corner changes, as it does in game 1 between the size-32 cage on a8 and the size-12 cage on a1.

Prediction: the hard visual objects are the rectangle, the knight-move test, and the eight-row table. The table itself is small. Deciding which rule is live is the part that will not fit in one glance.

Prediction: players will add checks the text does not contain. The likely ones are "do not hang the queen," "do not stalemate," "prefer the smallest cage already in phase 1," and "if I am unsure, start again from phase 1." Each of those changes the method. Phase 1's safety test is not the same test as rule 1.2's, and several later rules have no safety test at all.

## Phase one

Checks a player makes:

- For each of the four corners, look at the rectangle with the queen. Is the black king inside it and off the queen's rank and file? Is the white king outside the whole rectangle?
- If a rectangle qualifies, is the queen a knight's move from that corner? Two steps by one is invalid. Anything else that qualifies is valid.
- For 1.1, search queen moves that land next to the white king, or not next to the black king, and leave some valid rectangle. Count nothing. The rule accepts a large cage and a small one together.
- For 1.2, mark the four outer lines that contain neither king. The queen must be off those lines and off the corners. Destinations are any squares on the marked lines that are not next to the black king. A corner of a marked line is included even when the other line through that corner contains a king.
- For 1.3, the empty corners not next to the black king.

Prediction: 1.1 is the heaviest search in the method. Five or seven legal builds, as in games 1 and 3, will not all be obvious. A player will see one safe cage and stop. The instructions allow any of them, so stopping early is legal. The mistake that changes the method is rejecting a larger cage, or rejecting a move because it is check, or requiring the white king to guard a square that the black king does not attack.

Prediction: the two safety tests will be mixed. Rule 1.1 allows a square next to the black king when the white king guards it. Rule 1.2 does not. A player who has just used 1.1 will play an attacked square under 1.2, or will refuse a guarded mating square under 1.1.

Prediction: king-free lines are easy to misread at a corner. Game 4's `Qa1` is legal because rank 1 is empty of kings, while the white king stands on a6. A player who asks "is the a-file free?" will drop `Qa1`.

Memory: after 1.1, go to phase 2 next turn, unless the move was mate. After 1.3, resume at 1.1 and do not ask again whether phase 1's entry holds. After 1.2, remember a branch: cage, then phase 2; no cage, then 1.1. Prediction: the 1.2 branch is the item most likely to be forgotten. Restarting from phase 1 is often the same when there is still no cage, and it is a different computation when Black's reply has just created one. Games 4 and 5 take the no-cage branch. A player who rescans from phase 1 on that branch happens to do the same thing. The risk shows up on the other branch.

Simpler wording, as a proposal: say in 1.1 that every such queen move is allowed and that the smallest cage is not required. Say in 1.2 that a corner is eligible when either of its outer lines is free of both kings, and that "guarded by our king" is not enough. Say that the 1.2 branch is a remembered if, resolved after Black moves.

## Phase two

Checks: confirm one valid cage. Generate queen moves along ranks, files, and diagonals to a guarded square or a square not next to the black king. Keep the moves that leave a valid cage of the same corner. Play one of those with the fewest squares.

Prediction: size arithmetic is the part that fails. Width times height is mechanical and still easy to shortcut by "it looks tighter." A one-step shrink that is not the smallest violates 2.1. Changing corner violates it as well. Players who understood 1.1 as "make any cage" may not switch to "make the smallest" when the phase changes.

Prediction: the mate sentence will be read as a separate tactic rather than as a property of the shrink. On the scripted position with queen d7, black king a8, and white king b6, the smallest shrink is `Qb7` mate. A player who looks for mate first is doing something the rule happens to permit. A player who refuses the move because the queen lands next to the black king is adding a filter. The square is guarded, so 2.1 allows it, and the position is mate.

Memory: if the move is not mate, enter phase 3 after Black. Phase 3 may itself fail forward into phase 4 when the shrink landed on a target that Black could not destroy. Prediction: that forward skip is surprising but mechanically the same as the opening scan. The player who remembers "always play 3.1 next" will be wrong.

Simpler wording, as a proposal: "Among queen moves to a guarded square or a square not next to the black king, that keep this cage's corner and leave a valid cage, play any move with the fewest squares. If that move is checkmate, stop. Otherwise, after Black, go to phase 3 and check its entry."

## Phase three

Checks, in order, and prediction of the load:

- 3.1: is the black king on a1, a8, h1, or h8? If so, move the queen to either table square of that corner. The player must have the eight rows, or a pattern that regenerates them. Prediction: this is memorised as "two files over and one down from the corner, on the adjacent rank, or two ranks down and one over, on the adjacent file," which matches the table. The note says exactly one of those squares can be reached. A player who treats the note as a check will freeze if both are legal, or will search the board until a unique move appears. The playing rule does not say to do that. The (*) mark will be read as "I have made a mistake unless I see exactly one."
- 3.2 and 3.3: is the queen on rank 1 or 8, or on the a-file or h-file, and a knight's move from the black king? Then slide along the other axis to the other knight-distance square. Prediction: "edge" will be taken to mean the edge of the cage. That reading makes 3.2 true whenever the queen is at knight distance inside a cage, and 3.3 never runs. Knight distance itself is a skill of its own. Players will count one-and-two wrongly when the king and queen are far apart, and they will include squares next to the king.
- 3.4 and 3.5: list knight-distance squares around the black king, slide the queen to one of them, and reject any arrival that loses this corner or leaves an invalid or empty cage. There is no size limit. Prediction: players will refuse a move that enlarges the cage, because phase 2 has just trained them to shrink. They will also import 1.1's safety test. The text has neither requirement.
- 3.6: any king move to a square outside the rectangle. Prediction: "any" will be read as "a useful one." The five moves in game 3 are all permitted. Choosing a king move that looks idle is what the rule asks. Choosing a move inside the rectangle is the mistake.

Memory is the heaviest in this phase. After 3.2, 3.3, or 3.6, resume at 3.1, even if a shrink has become available and even if the black king has left the area where 3.1 applies. After 3.4 or 3.5, look at the position just created: target cage, resume at 4.1; otherwise resume at 3.1. Prediction: players will rescan from phase 1 or phase 2 at both of these moments. Rescanning is a different method. In the mating net it can still play `Qb7`, but it can also shrink, or rebuild, on a turn where the continuation said to wait with the king or to follow at knight distance.

Prediction: 3.1 is the rule a player expects on every corner and rarely gets from a fresh scan. With the black king already in the corner, a legal cage that is not the target is usually still shrinkable, and the target itself is phase 4 or a 2.1 mate. The corner finish is reached by being sent back to 3.1 after some earlier phase-3 move. A player who starts the phase at 3.2 whenever the queen is on the rim will skip 3.1 on the turn the black king has just arrived in the corner.

Simpler wording, as a proposal: publish the eight lock squares as a picture, and state that both squares of the occupied corner are candidates. Define edge rank as rank 1 or 8 and edge file as the a-file or h-file in the rules themselves. Say that 3.4 and 3.5 may enlarge the cage and do not ask whether the square is safe. Say "resume at 3.1" means "do not go back to phase 2."

## Phase four

Checks: read the support square and the mating square from the table row of this corner and this queen square. If the white king is not on the support square, take one king step that stays outside the rectangle:

- same rank or file as the support square: one step toward it along that line;
- otherwise one diagonal step toward it;
- if that diagonal square is inside the rectangle, one straight step toward it that stays outside.

Then, after Black, do this again. When the king is on the support square, move the queen to the mating square.

Prediction: the path is short and still easy to misread. "Stay outside" will be dropped when the diagonal looks like the direct route and the direct route is the queen's square, as from e8 toward b6 with the queen on d7. The straight step `Ke7` is the rule; moving onto d7 is not a legal king move anyway, but a player who then picks a different diagonal has left the text. The same-line sentence gives no second chance if the one step would enter the cage. Prediction: a player in that spot will invent a sideways step. The finite mating pattern checked with the interpreter did not contain such a spot. A player cannot know that from the text.

Prediction: (*) on 4.1 will be taken to mean the orthogonal exception has one square. The wording also allows each straight step that stays outside. On the checked mating pattern those two readings named the same move. A player who meets two legal steps has no written way to pick, and the star tells them that two steps are a mistake. That is a usability problem even though the checked pattern did not produce the pair.

Prediction: once the king stands next to the mating square, the urge to rescan is strongest, because `Qb7` is visibly the shrink from d7 and also the mate. Game 2 walks from g1 under "continue at 4.1" and only then plays the queen move as 4.2. A player who rescans at the end plays the same queen move, labelled 2.1, which is also authorized. A player who rescans in the middle of the walk can shrink, or follow, on a turn the continuation reserved for a king step. The two procedures coincide at the end of game 2 and are not the same procedure.

The mating square is diagonally next to the corner in every table row, and the support square is a knight's move from the corner. Prediction: players will use that pattern and never look back at the table. It matches the printed rows. It is still a memory substitute. The note states the knight's move; the diagonal is the mating-square definition. Using them is faithful. Misplacing the support square by one file is the expensive mistake, because every later king step aims at the wrong square and 4.2 then moves to the wrong mating square.

Simpler wording, as a proposal: "King step. On the same rank or file, one step toward the support square, and stop if that step would enter the cage. Otherwise one diagonal step toward it. If the diagonal square is inside the cage, step one square horizontally or vertically toward the support square, staying outside; if both such squares stay outside, either is allowed. Repeat after Black until the king stands on the support square, then move the queen to the mating square. Do not return to phase 2 during this walk."

## Across the whole method

Prediction: a player can learn the mating net, phase 4, in a few games. Phase 3's six rules, two of them starred and two of them a remembered branch, will remain a card-on-the-table procedure. Phase 1's candidate list is a search, legal to satisfy by any one find, and unpleasant to satisfy completely.

Prediction: the forward-only rule will be felt as a constraint exactly when it forbids a shrink the player can see. The text's note already says phases do not go back. The playing rule that causes the surprise is "resume at this rule without rechecking the phase entry," not the note.

Prediction: the fifty-move sentence will be trusted as a promise and will not be tracked. A player who can follow the rules still has no local test that the promise holds for the choices still in front of them. Nothing in the procedure says to count White moves. A player who starts counting will worry at move 30 with no mate and may abandon a legal tie in favour of a move the current rule did not return.

Prediction: stalemate fear will be strongest on the invalid 2×3 cage with the black king in the corner, which is game 3's start. The note says Black to move would have no move. White to move, the building rule has several queen moves, including checks. A player who freezes there is reacting to the note. A player who insists on `Qd7` because it is the target is adding a preference 1.1 does not have. Both are plausible. The tie-break used in game 3 plays `Qc6+` and mates later, without stalemate, under that one Black policy. That single game does not show that every permitted 1.1 choice avoids stalemate.

Proposed wording for the holes a player will fall into, collected in one place:

- Define edge rank and edge file as the board rim, in the rules, not only by a nearby name.
- Say what to do when 3.2 or 3.3 applies and the square on that line is occupied or off the board.
- Say whether 4.1's straight step means every outside square or one of them, and what to do if the same-line step would enter the cage.
- Say that a 2×2 block is not a case the one-line lock sentence has to decide, or name which sentence wins.
- If the author's intent is that checkmate, stalemate, and draws stop the method wherever they occur, say so in the continuation sentences that currently say "after any Black move."
