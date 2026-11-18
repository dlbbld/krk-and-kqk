# First reading: KRK quarter-board

The playing text is `instructions.md`. The implementation is `krk_quarter.py`. python-chess supplies piece placement, legal moves, and checkmate, stalemate, and insufficient material. It does not choose among method moves.

```text
python3 krk_quarter.py --games
python3 krk_quarter.py --explain "FEN"
python3 krk_quarter.py --self-test
```

Each White move is labelled with the rule that supplied it. Where a rule supplies several moves, the program returns all of them. The sample games print one of them, the first in UCI order. That order is a presentation choice.

This note is a reading of the wording and of a few chosen lines. It is not a claim that every legal king-and-rook position mates within 50 White moves, and it is not a claim of full instruction compliance. Three wording points are still open. They are stated at the end. The sentence "Following the instructions leads to checkmate within 50 White moves, whichever permitted moves White chooses and however Black replies" is the method's claim. The games below do not establish it.

## Control flow

Start at phase one. Enter a phase only when its entry condition holds; otherwise go to the next phase. The same check applies when a rule says to proceed to a phase.

> Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check.

> Note: Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it.

A referral to a rule does not recheck that phase's entry. Later rules are then tried in order. The first rule that supplies a candidate is the one used. Several candidates: any may be chosen.

> When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. ... From there, check the rules in order and use the first one that supplies a candidate.
>
> On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen.

A manoeuvre's numbered steps are played in order, with a Black reply between them, before the rule checks resume. Headings add no instruction. "R" and "F" mean rank play and file play.

The text says a rule whose condition holds supplies at least one move, and that one pass supplies a move. A mark (*) "allows exactly one move when it applies" and "adds no check for the player." The program treats (*) as a claim. It still returns every move the wording describes. Zero moves from a selected rule, or a lookup the wording does not define, is an instruction-gap. The program does not continue to a later rule, and it does not pick a convenient legal move. Several moves from a (*) rule are all returned, with a star-multi finding.

Exit state is the position after Black's reply to the phase's last White move, except where a rule's own sentence ends the game. "A phase that can end the game says so in its exit state."

Memory kept by the program:

| Field | What it stores |
| --- | --- |
| mode | `start`, `enter`, `resume`, `manoeuvre`, `cond23`, or `stop` |
| phase, rule | phase to enter, or rule at which to resume |
| manoeuvre, step | which numbered step comes next |
| track | `R` or `F`, or corner branch `A` or `B` |
| three_move, invoker | corner task is the three-move form; invoker is 1.1 or 2.1 |
| phase4, rook_lock, king_lock | lock squares fixed on entering phase four |

`cond23` is rule 2.3's branch, decided after Black has replied. `stop` means a sentence that says the move is mate has been played.

## Rule account

### Phase one: connect king and rook

Enter if "our king and rook are not connected." Exit state: "our king and rook connected, or checkmate."

**1.1 Stalemate prevention.** Exactly one move when the corner task's own (*) steps each name one move. The task itself is a choice of branch, not a free choice of square.

Condition: "If Black's king is in a corner and the kings are in opposition, perform the corner mating task." Otherwise the rule supplies nothing and 1.2 is next.

Memory: the task stores its step, branch A or B, and that 1.1 invoked it. Continuation: the task's own continuation, below. There is no separate "after any Black move" sentence on 1.1.

**1.2 Build the quarter cage.** Choice. Not starred.

> If the rook can move to a square guarded by our king so that there is a valid quarter cage, do so - Then after any Black move, proceed to phase three.

Every legal rook move to a king-guarded square after which some valid quarter cage exists. The rule does not require a cage before the move. Any of those moves may be chosen. Continuation: enter phase three, which rechecks phase three's entry. The sentence does not say the move is mate.

**1.3 Connect.** Choice. Not starred.

> If the rook can move to a square guarded by our king, do so - Then after any Black move, proceed to phase two.

Every legal rook move onto a king-guarded square. Continuation: enter phase two. The sentence does not say the move is mate.

**1.4 Prepare the connection.** Choice. Not starred. It is reached only when 1.1, 1.2, and 1.3 supply nothing.

> Move the rook to our king's file or an adjacent file, or to our king's rank or an adjacent rank, to a square not attacked by Black's king - Then after any Black move, continue with 1.1.

A legal rook move whose destination is at most one file from the White king, or at most one rank from the White king, and which the Black king does not attack. Many such squares are expected. Example, king e4, rook a1, black h8, `7k/8/8/8/4K3/8/8/R7 w - - 0 1`: Ra3, Ra4, Ra5, Rd1, Re1, Rf1. Continuation: resume at 1.1. No phase-entry check. If none of those rook moves is legal, the result is an instruction-gap at 1.4. There is no later phase-one rule.

### Phase two: build the quarter cage

Enter if "there is no quarter cage or there is an invalid quarter cage." Exit state: "a valid quarter cage, or checkmate."

**2.1 Stalemate prevention.** Same corner task as 1.1, invoked by 2.1, under the same condition.

**2.2 Build with the rook.** Choice. Not starred.

> If the rook can move to a square guarded by our king which builds a valid quarter cage, do so - Then after any Black move, proceed to phase three.

"Builds" is read as creating a valid quarter cage in a position that does not already have one. Candidates are the legal rook moves to king-guarded squares that leave some valid cage. Continuation: enter phase three. The sentence does not say the move is mate.

If a valid cage is already present, the program returns an instruction-gap at 2.2. Preserving that cage, or replacing it, is not what "builds" says, and the rule is not treated as simply inapplicable. Under phase two's entry condition this position does not arise: entry requires no cage or an invalid cage. The gap is there so a referral that reached 2.2 against a valid cage would not be rewritten.

**2.3 Step the rook off the shared line.** Choice of direction. Not starred. "In either direction" explicitly allows both legal directions.

> If the rook is on our king's rank, move it one square along its file, in either direction. Otherwise the rook is on our king's file: move it one square along its rank, in either direction - Then after Black's move, if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1.

On the king's rank: one square along the file, each legal on-board direction. On the king's file: one square along the rank, the same way. There is no "not attacked" filter. A direction that is off the board or illegal is omitted. If both fail, instruction-gap at 2.3.

Example of both directions: `8/8/8/8/8/8/RK6/3k4 w - - 0 1`, king b2, rook a2, black d1. Rule 2.3 returns Ra1+ and Ra3. Example of one direction: `8/8/8/8/8/8/8/RK1k4 w - - 0 1`, rook a1, king b1, black d1. Only Ra2 stays on the board.

Continuation: after Black, if there is a valid quarter cage, enter phase three; otherwise resume at 2.1. The program stores that test as mode `cond23` and evaluates it on the position after Black.

If the rook shares neither rank nor file with the king, the sentence "Otherwise the rook is on our king's file" is false. The program returns an instruction-gap at 2.3 and does not invent a diagonal step. See Findings.

### Phase three: reduce the quarter cage to one line

Enter if "there is no one-line quarter cage." That is also true when there is no cage at all, so a fresh start with no cage does not stop in phase three: phase two's entry holds first. A later "proceed to phase three" can still arrive with no cage, because only phase three's entry is rechecked. Exit state: "a one-line quarter cage." Checkmate is not listed.

> Before checking rules 3.2-3.4, determine the king shrink targets from the rook's current square.

Shrink targets exist only for a valid cage: one square from the rook toward the corner on the rook's file, then one on the rook's rank. With no valid cage the list is empty, so 3.2 and 3.3 do not apply. That is the definition, not a gap.

**3.1 Shrink.** (*)

> If the rook can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage - Then if after White's move there is a one-rank quarter cage or a one-file quarter cage, after any Black move, proceed to phase four. Otherwise, after any Black move, continue with 3.1.

Legal rook moves to king-guarded squares that leave a strictly smaller valid cage with the same corner. Among those, every move of the smallest size. An invalid current cage still has a corner. No valid cage is smaller than 2×2 and still valid (the smallest valid size is 6), so "smaller valid" is then empty and the rule does not apply.

If there is no current cage, "the same quarter cage corner" has no referent. The program returns an instruction-gap at 3.1. It does not treat the "if" as false, and it does not continue to 3.2. See Findings.

The one-line test is taken on the position after White's move and stored in the continuation. It is not taken again after Black. If the cage is one-line, the continuation is to enter phase four; otherwise resume at 3.1.

**3.2 Shrink with king and rook.** Two-move manoeuvre. Each step is (*).

Outer condition: "If our king can move to a king shrink target." Every legal king move to a shrink target is returned for step 1. The king cannot already be standing on a shrink target of the current valid cage: those squares lie in the block, and the White king has to be outside the block.

Step 2, after Black:

> if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file.

One direction only. If Black shares the rook's rank or, in the second arm, the rook's file, "towards" has no direction and the result is an instruction-gap. Off the board or illegal: instruction-gap. No alternate direction.

After the rook move, the same one-line test as 3.1 is stored from White's position. Then, after Black, enter phase four or resume at 3.1.

Step 2 does not look up a cage. In the sample games the king step sometimes leaves the king inside every block, so the cage disappears, and step 2 still has a defined direction. That does not break a sentence that is in force at step 2.

**3.3 King waiting move.** (*) One bullet of the cascade.

> If our king is at king distance one from a king shrink target but cannot move onto it because Black's king attacks it:

The outer condition is that some shrink target is one square away and attacked by the Black king. Then exactly one bullet:

1. King on the rook's file: "move our king along its rank onto Black's king's file."
2. Otherwise, kings share a file: "move our king along its rank onto the rook's file, guarding the rook."
3. Otherwise, king on the rook's rank: "move our king along its file onto Black's king's rank."
4. Otherwise: "move our king along its file onto the rook's rank, guarding the rook."

The destination implemented is that named intersection, and only when it is a legal one-square king move. If it is off the board or not a legal king move, instruction-gap at 3.3. The program does not continue to 3.4 and does not substitute a step toward the line. If a bullet says "guarding the rook" and the named square does not guard the rook, the named move is still returned, with a description-mismatch finding.

Continuation: "Then after any Black move, continue with 3.1."

**3.4 Approach.** Choice. Not starred. "Either move may be chosen."

> Move our king along its rank onto the rook's file, or along its file onto the rook's rank. Either move may be chosen. Then after any Black move, continue with 3.1.

The same "onto" reading as 3.3: the square where the king's rank meets the rook's file, and the square where the king's file meets the rook's rank, each only if it is a legal one-square king move and it is not the king's present square. Both may be legal. If neither is, instruction-gap at 3.4. There is no later phase-three rule.

In game 3, `8/8/7k/5R2/4K3/8/8/8 w - - 6 4`, both are legal: Ke5 and Kf4.

### Phase four: build the target cage

On entry, determine the two lock squares and keep them for the whole phase.

> On entering this phase, determine the rook cage lock square and the king cage lock square. Together they define the target cage. Use these same squares throughout the phase without recalculating them.
>
> Note: They do not change while the one-line quarter cage keeps its corner.

Enter if "there is no target cage." Exit state: "the target cage." Checkmate is not listed.

For a one-rank cage, follow 4.R1–4.R4. Otherwise follow 4.F1–4.F4. A one-line cage is one or the other, and entry has already required a one-line cage in order to name the locks. If phase four is entered with no one-line cage, the lock squares are undefined and the program gaps at phase four before either track.

The R track does not fall into the F rules. A referral to 5.R1 stays on the R track and does not recheck phase five's entry.

**4.R1 / 4.F1 Approach or reach the rook cage lock square.** (*)

> If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage - Then after any Black move, continue with 4.R1.

Same candidate set as 3.1, using the cage corner now on the board and the lock square remembered from entry. If the rook is already on the remembered lock, the "if" is false and the rule supplies nothing, without looking up a cage. If the rook is not on the lock and there is no cage, "the same quarter cage corner" is an instruction-gap, as in 3.1. Continuation is always resume at 4.R1 or 4.F1. Reaching one line does not change phase here. One line is already the setting of phase four.

**4.R2 / 4.F2 Build the target cage.** (*)

> If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so - Then after any Black move, continue with 5.R1.

The king must have a legal move onto the remembered king lock. The current cage is not consulted again. If the king is already on the lock, "can move onto" is false, and this rule does not apply. Continuation: resume at 5.R1 or 5.F1.

**4.R3 / 4.F3 King backward step to force shrinking.** (*)

4.R3: "If the kings share a file with one square between them, move our king onto the rook's file, guarding the rook." 4.F3 is the rank mirror: shared rank, distance 2, "onto the rook's rank, guarding the rook."

"Onto the rook's file, guarding the rook" is read as a legal king move to a square on the rook's file and next to the rook. Both sides of the rook are examined. Zero such legal moves: instruction-gap, and 4.R4 is not tried. Several: all returned, with star-multi. Continuation: resume at 4.R1 or 4.F1.

The heading "Backward" adds no instruction.

**4.R4 / 4.F4 Approach the king cage lock square.** (*) Cascade. 4.F4 swaps file and rank.

> If our king is on the king cage lock square's rank, move our king one square along that rank towards the king cage lock square.
> Otherwise, if our king is on the rook's rank, move our king diagonally to the square that guards the rook and is outside the valid quarter cage.
> Otherwise, move our king one square along its file onto the rook's rank.

First bullet: one square toward the lock file. Already on the lock square: "towards" has no direction, instruction-gap, and the later bullets are not used. Off the board or illegal: instruction-gap.

Second bullet: every legal diagonal king move that ends next to the rook and outside the current valid cage. No valid cage: "outside the valid quarter cage" has no referent, instruction-gap. Several such squares: all returned, with star-multi. The wording says "the square."

Third bullet: the square is on the rook's rank and on the king's file. That square is one king step away only when the ranks differ by one. Otherwise instruction-gap. It is not read as "any step toward the rook's rank."

Continuation: resume at 4.R1 or 4.F1.

### Phase five: mate

Enter if "there is the target cage." Exit state: "checkmate."

For a one-rank cage, follow 5.R1–5.R2. Otherwise, for a one-file cage, follow 5.F1–5.F2. A target cage is one-line, so it is one of those two. Phase five's entry fails when there is no target cage and there is no later phase: instruction-gap at phase five. A referral such as "continue with 5.R1" does not recheck that entry.

**5.R1 / 5.F1 Mate.** (*)

> If Black's king is in the quarter cage's corner, move the rook along its file onto Black's king's rank. That is mate.

5.F1 moves the rook along its rank onto Black's file, with the same "That is mate."

If there is no cage, "the quarter cage's corner" has no referent. Instruction-gap at 5.R1 or 5.F1. The program does not treat the "if" as false and does not start the waiting manoeuvre. See Findings.

If Black is in the corner, the mate move is the rook move along the file (5.R1) or rank (5.F1) onto Black's line. Illegal: instruction-gap. "That is mate" is read as authorization to end the game. If the position is not checkmate, the program stops with a mate-claim failure and does not invent another continuation.

**5.R2 / 5.F2 Wait and mate.** Two-move manoeuvre. Each step is (*). Used when 5.R1 or 5.F1 does not apply.

Step 1: "Move the rook one square along its file to the square guarded by our king." 5.F2 is the same along the rank. Every legal rook step of one square along that line which lands on a king-guarded square is returned. Zero: instruction-gap. The wording says "the square"; more than one would be star-multi.

Step 2: the same mate move as 5.R1 or 5.F1, "That is mate." It does not look up the cage again. In game 5 the waiting move leaves the White king inside the new rectangle, so the cage is gone before the mate move, and Rf8# is still checkmate. The confinement note describes the target cage, which is the position in which the manoeuvre starts, not the position after the waiting move.

### Corner mating task

Invoked only from 1.1 or 2.1, and only when Black is in a corner and the kings are in opposition.

> Follow A if the kings share a file; follow B if the kings share a rank.

Opposition already requires a shared rank or file, so one of the two branches applies. "The kings' edge file" or "edge rank" is that shared line. It has to be file a or h, or rank 1 or 8. Otherwise "edge" is undefined and the result is an instruction-gap. Two away from the edge is a→c, h→f, rank 1→3, rank 8→6. The other direction leaves the board, so there is one such line.

Three-move manoeuvre when the rook is on that edge line or the single adjacent line. Otherwise the immediate mate.

Branch A, three-move, each step (*):

1. "Move the rook along its rank to the file two files away from the kings' edge file."
2. "Move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead."
3. "Move the rook along its file onto Black's king's rank. This is mate."

Branch B swaps file and rank, and step 3 is the file mate. The immediate form is the same mate sentence without the wait: "This is mate."

"Farther" prefers the square away from Black. The other way is used only when the farther square is off the board. The text does not say to switch when the farther square is on the board but illegal. That case is an instruction-gap. If Black is already on the rook's rank (branch A) or file (branch B), "farther" has no direction: instruction-gap.

Steps 3 and the immediate mate are authorized terminals. The program checks that the position is checkmate.

The note says: "In either three-move manoeuvre, Black has exactly one legal reply after the first move and exactly one after the second. No mating search is required." In game 2 those two replies were each the only legal move (Ka2, then Ka1). An earlier local check of the corner-task positions described below also found no violation of that note. The note is outside the playing instructions.

## Terms

These terms are used as defined, or the departure is named.

**King distance.** The greater of the file difference and the rank difference. Equal differences use that value. This is Chebyshev distance.

**Opposition.** "The kings share a rank or file with one square between them." Distance exactly 2 on a rank or a file. King a1 and king c3 are not in opposition. The phrase is not used for a bare shared line, and it is not used for a diagonal.

**Square guarded by our king.** "A square next to our king, including diagonally." The king's own square is not included. **Connected** means the rook stands on such a square. "Guarding the rook" is the same relation, rook and king adjacent, including diagonally.

**Quarter cage.** The rectangle whose opposite corners are the rook's square and one of a1, a8, h1, h8, including both, and only when Black stands in that rectangle off the rook's rank and off the rook's file, and the White king is outside the whole rectangle. The board corner is the cage's corner. The rook's own square is not a second corner of a cage with itself.

The four rectangles have disjoint interiors, so at most one cage is the expected case. If two ever both meet the definition, the program gaps at "quarter-cage" rather than picking one. That did not occur in the games or the definition checks.

**Valid / invalid.** Valid: not 2×2. Invalid: 2×2. The note that a guarded rook, Black in the corner of an invalid cage, and Black to move is stalemate was checked for all four 2×2 corner placements and every king square adjacent to the rook outside the block. Each was stalemate. The note says the building and shrinking rules therefore require a valid cage. Rules 1.2, 2.2, 3.1, 4.R1, and 4.F1 ask for a valid cage in their own sentences.

**Size.** Width times height. Smaller means fewer squares.

**One-rank / one-file / one-line.** One-rank: valid and exactly two ranks. One-file: valid and exactly two files. One-line: either. A 2×2 cage is neither. A one-rank cage therefore uses ranks 1–2 or 7–8. A one-file cage uses files a–b or g–h.

**King shrink targets.** Only when there is a valid cage. The two squares next to the rook toward the corner, one on the rook's file and one on the rook's rank. Empty when there is no valid cage.

**Rook cage lock / king cage lock.** For a one-line cage, the two knight-move squares from the corner toward the interior. The one inside the rectangle is the rook lock. The one outside is the king lock. Corner a1, one-rank: rook c2, king b3. Corner a1, one-file: rook b3, king c2. The other three corners mirror this. If that split is not one inside and one outside, the program gaps at "lock-squares."

**Target cage.** A one-line cage with the rook on the rook lock and the king on the king lock. The king lock is a knight move from the corner and a king's move from the rook lock, so a target cage is connected.

The confinement note says that in the target cage Black has only the corner and the square next to it. Checked for all eight target cages (four one-rank, four one-file) and both Black squares: the only legal Black move was the other of those two squares.

**Kings' edge file / edge rank.** Used only in the corner task. Read as the shared file or rank, which the corner and the opposition put on the edge of the board.

**"Can move" / "the rook can move".** A move in the legal-move list. That includes the ordinary chess limits: the king moves one square, the rook's path is clear, and the mover does not step onto the other king or leave the White king in check.

**"Onto".** See the first wording point. In 3.3, 3.4, and the last bullet of 4.R4 and 4.F4, the implemented reading is the named intersection, and only as a one-square king move.

**"Builds".** In 2.2, read as creating a valid cage where the position does not already have one.

**"The same quarter cage corner" / "the quarter cage's corner".** These look up the current cage. With no cage they are undefined. See Findings.

**Exit state.** Defined as the position after Black's reply. Phase five, and the sentences "That is mate" and "This is mate," are the places where the playing text ends the game on White's move. Phase one and phase two also list checkmate as an exit, but 1.2, 1.3, 1.4, 2.2, and 2.3 still say that Black replies. A checkmate or stalemate from one of those rules is recorded as a deep-red continuation mismatch. The move is kept.

**Halfmove clock.** "We assume that the halfmove clock is zero in the starting position." The driver sets it to zero at the start. It is not read back as a method rule. Fifty-move draws, seventy-five-move draws, and repetition are not treated as terminals. The driver stops at checkmate, another terminal, an instruction-gap, or 50 White moves.

## Inferences

Ordinary chess, from the library, not from a method rule:

- A position is White king, White rook, and Black king, White to move, and legal. Anything else is an instruction-gap at "position" when a move is requested.
- Legal moves are the library's legal moves. King-one-square and rook-path are part of that.
- Checkmate, stalemate, and insufficient material are the library's detections.
- The sample games set the halfmove clock to 0 at the start.

Method choices that the text states:

- First matching rule. Several candidates may all be played. The sample line picks the first UCI string only so that a game has one continuation.
- Phases are not restarted at phase one after a "proceed."
- Lock squares are copied through every 4.x continuation and are not recomputed when the cage shrinks.
- 3.1 and 3.2 store the one-line bit from the position after White's move.
- 2.3 stores the cage test and applies it after Black.

Inferences the text does not spell out, and that the program uses:

- "Our king's file or an adjacent file, or our king's rank or an adjacent rank" is the union. File distance at most 1, or rank distance at most 1. This reading was plain. It is not one of the open points.
- 1.2's "so that there is a valid quarter cage" accepts any valid cage after the move, including one that did not exist before.
- 4.R3's destination is a square on the rook's file next to the rook, not merely a square on the rook's file. An alternate picture, the intersection of the king's rank and the rook's file, agreed with this on the 40 connected one-line non-target positions where 4.R3 or 4.F3 applied. Each of those had one move. The agreement is local to that set.
- Phase four's "Otherwise, follow 4.F" means the cage is one-file.
- "That is mate" and "This is mate" authorize the game to end on that move. Phase five's exit state is checkmate, and "a phase that can end the game says so in its exit state." Together those sentences authorize phase five's mate moves. They are not copied onto rules that still demand a Black reply. This is the continuation check required for this reading. It is not a filter on which move is chosen.
- If an authorized mate move is not checkmate, stop and report mate-claim-failed. If a move that still demands a Black reply checkmates, stalemates, or otherwise ends the game, keep the move and report deep-red. If a phase is left and the exit state fails after Black's reply, keep the written continuation and report exit-mismatch.
- At most one quarter cage. More than one is a gap rather than a silent choice.
- A shrink-target list is empty when there is no valid cage. Rules that say "if our king can move to a king shrink target" are then inapplicable.
- The king cannot already occupy a shrink target while that valid cage exists, because the target is inside the block.
- Presentation order, Black's reply policy, and the 50-White-move driver limit are not method rules. Black's policies are described in `games.md`.

Left unresolved, and implemented as gaps rather than as a fallback:

- King "onto" a line when the named square is not one step away. See the first wording point.
- Rule 2.3 when the rook is only diagonally connected. See the second wording point.
- "The same quarter cage corner" and "the quarter cage's corner" when no cage exists. See the third wording point.
- 2.2 when a valid cage is already present.
- 4.R4 or 4.F4 when the king is already on the lock square. The first bullet matches, and "towards" has no direction. Later bullets are not used.

## Findings

No deep-red line, unauthorized stalemate, exit mismatch, mate-claim failure, or starred zero-or-several result turned up in the five games in `games.md`. That is a statement about those lines. It is not a clearance of the wording points below.

The earlier local checks listed at the end of this section also found none of those events inside their stated sets. They were not repeated while writing this note, and they are not a census of legal positions.

### 1. "Onto" names a square the king may not reach in one move

Quotation, 3.3: "move our king along its rank onto Black's king's file." The other 3.3 bullets, 3.4's "onto the rook's file" and "onto the rook's rank," and 4.R4's "move our king one square along its file onto the rook's rank" (and the 4.F4 mirror) use the same pattern.

Chosen reading: the destination is the named intersection. If that square is not a legal one-square king move, instruction-gap at that rule. No step-toward substitute, and no fall-through.

Another reading: "along its rank onto X" means one step toward that line, even if the king does not arrive. Under that reading the program would play a different move in some positions, and it would not gap.

On the connected phase-three entries and the connected phase-four non-target entries in the local checks, whenever one of these rules applied the named square was a legal one-step move. The two readings did not diverge there. Game 3's 3.4 choice is a case where both named squares are one step away. The readings remain different for a king that is farther from the named square. The program still gaps if that position is the one a selected rule has to play. No such position appeared in the five games. No separate FEN is offered here as a played failure.

Already standing on a shrink target cannot occur for the current valid cage, as said under Inferences. Already standing on the king lock is finding 4.

### 2. Rule 2.3's "otherwise" when the rook is diagonal

Quotation: "If the rook is on our king's rank, move it one square along its file, in either direction. Otherwise the rook is on our king's file: move it one square along its rank, in either direction."

A diagonally connected rook shares neither line. The "otherwise" sentence does not describe it, and phase two has no 2.4.

Chosen reading: instruction-gap at 2.3. No diagonal step is invented.

Another reading: the rule is inapplicable, so the pass ends with no move and the failure is "no rule supplied a move" rather than a gap named 2.3. Both readings stop. They differ in the label. The second reading was not implemented. Falling through to an invented king move was rejected.

Concrete position, but only if checking is resumed at 2.3. FEN `8/8/8/5R2/4K3/8/8/k7 w - - 0 1` (king e4, rook f5, black a1). Memory: `mode=resume, phase=2, rule=2.3`. The rook is a diagonal king's move from the king. There is no quarter cage. The selector returns instruction-gap 2.3 with the quotation above.

On a fresh start the same FEN does not select 2.3. It is connected, so phase one is skipped. Phase two applies, and 2.2 returns Rd5 and Rf3. The earlier phase-two scan (domain below) likewise always had 2.1 or 2.2 available in the diagonal class, so 2.3 was not the selected rule there. The hole is in the sentence. It was not the move chosen on a fresh phase-two entry in that scan, and it was not reached in the five games.

### 3. A cage corner is named when no cage exists

Quotations:

- 3.1, 4.R1, 4.F1: "a smaller valid quarter cage with the same quarter cage corner."
- 5.R1: "If Black's king is in the quarter cage's corner." 5.F1 uses the same phrase.

Chosen reading: with no cage the corner is an undefined lookup. Instruction-gap at that rule. The "if" is not treated as false, and a later rule is not tried.

Another reading: "if the rook can" or "if Black's king is in the corner" is simply false when there is no cage, and the next rule applies. That reading was not implemented. It would hide a missing referent whenever a continuation resumed 3.1, 4.R1, 4.F1, 5.R1, or 5.F1 after the cage had vanished.

Concrete position under a forced resume. FEN `8/8/8/5R2/4K3/8/8/k7 w - - 0 1`. Memory `mode=resume, phase=3, rule=3.1`. No cage. Instruction-gap 3.1, quotation as above. The same FEN with memory `mode=resume, phase=5, rule=5.R1` (track R, and some remembered locks) is instruction-gap 5.R1: "the quarter cage's corner" has no referent. A fresh start on this FEN does not use either memory. It selects 2.2, as in finding 2.

The five games never selected 3.1, 4.R1, 4.F1, 5.R1, or 5.F1 with no cage. They did destroy a cage without selecting those rules. In games 3 and 5, 3.2's king step leaves no cage, and the stored continuation is step 2 of 3.2, which does not look up a corner. In game 5, 5.R2's waiting move leaves no cage, and the stored continuation is the mate step, which moves onto Black's rank and does not look up a corner. Those outcomes match the sentences then in force. They are not this finding.

A proceed-to-phase-three or proceed-to-phase-four after Black can still arrive with no cage, or with a cage that is not one-line. Phase four then cannot name its lock squares and gaps. That path was not taken in the five games. When those games entered phase four, a one-line cage was on the board.

### 4. Already on the king cage lock inside phase four

Quotation, 4.R4: "If our king is on the king cage lock square's rank, move our king one square along that rank towards the king cage lock square." 4.F4: the same along the lock's file. 4.R2's condition is separate: "our king can move onto the king cage lock square."

Standing on the lock makes 4.R2 false, because the king has no move onto its own square. The first bullet of 4.R4 still matches, and "towards" has no direction. The program gaps at 4.R4 and does not use the diagonal bullet or the "onto the rook's rank" bullet.

Concrete position under a forced phase-four resume. FEN `8/8/8/8/8/1K6/2R5/k7 w - - 0 1` (king b3, rook c2, black a1). This is the target cage: one-rank, corner a1, rook lock c2, king lock b3. Memory `mode=resume, phase=4, rule=4.R1, track=R, phase4=True, rook_lock=c2, king_lock=b3`. 4.R1 does not apply, because the rook is on the lock. 4.R2 does not apply, because the king is already on the lock. 4.R3 does not apply. 4.R4 gaps with the quotation above.

A fresh start on the same FEN does not use that memory. Phase four's entry fails because the target cage exists. Phase five plays 5.R1 Rc1#, which is checkmate. In the five games the king stepped onto the lock by 4.R2 or 4.F2, whose continuation is 5.R1 or 5.F1, so the next move was phase five. No game resumed 4.R1 after both pieces were already on the locks. A 4.R1 move that finished the target while the king was already on the lock, and then obeyed "continue with 4.R1," would hit this gap on the following turn. No such move was searched for beyond the games and the fresh phase-four entries.

### 5. Exit state after Black, decided in part after White

3.1 and 3.2 choose "proceed to phase four" or "continue with 3.1" from the position after White's move. The phase-three exit state is "a one-line quarter cage," and an exit state is after Black's reply. Black can undo the one-line cage. The program would keep the stored continuation, report exit-mismatch, and, if the continuation is to enter phase four with no one-line cage, then gap while naming the lock squares.

That split did not occur in the five games. Whenever phase three was left, the one-line cage was still there after Black's reply. Whenever 4.R2 or 4.F2 left phase four, the target cage was still there after Black's reply. No exit-mismatch was recorded.

Phase five is different on purpose. Its exit state is checkmate, and the mate sentences end the game on White's move. Games 1, 3, 4, and 5 end on such a sentence, and the position is checkmate. Game 2 ends on the corner task's "This is mate," and the position is checkmate. Chess result and instruction result for those moves agree. That agreement is local to these lines.

### 6. What was checked, and how far it reaches

These checks were made while implementing this reading. They were not all re-run for this write-up. None of them is the later measurement pass, and none of them says the method mates from every legal start.

Definition checks after the cage examples were corrected: no errors. The position king e4, rook f5, black a8 is a valid a8 cage. An earlier assertion that it was not a cage was a bad test. Stalemate note and confinement note held on the sets described under Terms.

Corner task, every legal rook square with Black in a corner and the kings in opposition on that corner's edge (432 positions): 336 immediate mates, all actually checkmate; the three-move branch on the rest; starred steps unique; the note's single Black reply held after step 1 and after step 2; gaps 0.

Rule 3.1's candidate count, over legal positions in which a guarded rook destination is possible, skipping a king more than one file and more than one rank from the rook: no tie for smallest size. This is a check of that candidate count only.

Connected positions that enter phase three (10,240) and connected one-line positions that enter phase four and are not already the target (896): no instruction-gap, no starred multiplicity, and in the phase-four set no terminal candidate. Phase-four rule counts on that set: 4.R4 260, 4.F4 260, 4.F1 160, 4.R1 160, 4.F3 20, 4.R3 20, 4.R2 8, 4.F2 8.

Connected positions with no valid cage (8,504), fresh phase two: a move was always supplied. Orthogonal: 2.1/A1 8, 2.1/B1 8, 2.2 4,704, 2.3 1,312. Diagonal: 2.1/A1 8, 2.1/B1 8, 2.2 2,456. Gaps 0. Of the 1,312 orthogonal 2.3 positions, 232 had one candidate and 1,080 had two.

Every legal position with Black on the edge and the White king within king-distance 3 (23,592), one call to the selector: no candidate that is not an authorized terminal was checkmate or stalemate.

The 40 connected positions that selected 4.R3 or 4.F3 matched the "next to the rook" reading, each with one move.

Outside those sets, a line can put the king farther from the rook than a fresh connected entry does. The (*) claim is about positions reached by the method. The program still returns every wording-legal move in other positions, and it still reports a star-multi finding if a (*) rule supplies several.

## Main wording points

These three are the points that most affected confidence. They are still open. Other readings listed in Findings that were not a close call are not repeated here.

### 1. King "onto" a named line

Phrase, from 3.3: "move our king along its rank onto Black's king's file." The same shape appears in the other 3.3 bullets, in 3.4, and in the last bullet of 4.R4 and 4.F4 ("one square along its file onto the rook's rank").

Chosen reading: play the named square if it is a legal one-square king move; otherwise instruction-gap. Practical consequence of the other reading: play one step toward that line even when the king does not arrive, so some positions would get a move where this program gaps, and the move would differ.

This had to be resolved in order to name 3.3's and 3.4's candidates. On the connected entries that were checked, the named square was one step away whenever the rule applied, so the choice did not change those positions. It can still change a position the method reaches after the king has stepped away.

### 2. "Otherwise the rook is on our king's file"

Phrase: "Otherwise the rook is on our king's file: move it one square along its rank, in either direction."

Chosen reading: a rook that shares neither line is an instruction-gap at 2.3. Practical consequence of treating the rule as inapplicable: the failure is no longer labelled 2.3, but a diagonal position in which 2.1 and 2.2 also fail still has no written move.

This had to be resolved because the sentence states the rook's file as a fact. On the fresh phase-two positions that were checked, a diagonal rook never reached 2.3, because 2.2 or 2.1 already supplied a move. The sentence is still false of that geometry.

### 3. "The same quarter cage corner" with no cage

Phrase, from 3.1: "a smaller valid quarter cage with the same quarter cage corner." 5.R1's "the quarter cage's corner" is the same kind of lookup.

Chosen reading: no cage means the lookup is undefined, so instruction-gap, and the next rule is not tried. Practical consequence of the other reading: the "if" is false, 3.1 falls through to 3.2, and 5.R1 falls through to the waiting manoeuvre, including in a position that has no corner to be in.

This had to be resolved because those rules name "the" corner. The five games did not present the lookup with no cage. Forcing a resume at 3.1 or 5.R1 on `8/8/8/5R2/4K3/8/8/k7 w - - 0 1` does, and the program gaps.
