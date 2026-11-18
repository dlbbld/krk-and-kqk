# Reading of the KRK half-board instructions

This is an account of `instructions.md` as implemented in `krk_half.py`. Ordinary chess legality and terminal detection come from python-chess. The library does not choose method moves. No engine and no tablebase is used.

The sample below is the games in `games.md` plus a few individual positions. It is not a survey of every legal king-and-rook position. Nothing here is a claim of success on every start.

Where the text allows more than one move, the program returns every one. A transcript policy then picks one line so a game can be written down. That pick is not a rule of the method.

## Rule account

### How a move is chosen

Start at phase zero. Enter a phase only when its entry condition holds; otherwise go to the next phase. Recheck entry whenever a rule says to proceed to a phase.

> Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check.

A referral to a rule does not recheck the phase entry. Resume at that rule and take the first rule that supplies a candidate.

> When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. ... From there, check the rules in order and use the first one that supplies a move.

Several candidates may all be played.

> If it supplies several candidates, any may be chosen.

A manoeuvre is played out in order, with a Black reply between the numbered White moves, before the normal rule scan resumes.

> A **manoeuvre** is a sequence of numbered White moves, with a Black reply between successive moves. Perform its steps in order before resuming the rule checks as instructed.

Bold headings add nothing. Text introduced by **Note** is outside the playing instructions. There is no phase three. The note that phases go forward only is followed: the program never sends play back to an earlier phase.

The mark (*) is a claim about positions the method reaches, not a device that discards extra moves or invents a missing one.

> An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player.

The instructions also say that a rule whose condition holds supplies at least one move, and that one pass on entry or on a referral supplies a move. Those sentences are claims. When a condition holds and the wording names no legal move, or a lookup the rule requires is undefined, the program returns an instruction gap for that rule and does not continue to a later rule.

### Memory

The facts carried between White moves are:

| Mode | When it is set |
| --- | --- |
| `start` | Before any method move. |
| `p0:0.1:2`, `p0:0.1:3`, `p0:0.2:2`, `p0:0.2:3` | Inside a phase-zero manoeuvre, naming the next step. |
| `resume:1.1` | After 1.2, 1.3, or 1.4. The next White move resumes at 1.1. |
| `enter:2` | After 1.1. The next White move checks phase-two entry and, on entry, chooses a direction if none is stored. |
| `from:2.R1` or `from:2.F1` | After a normal phase-two rule. Direction is rank or file for the rest of the game. |
| `cond:2.R5` or `cond:2.F5` | After the mate-trap check. After Black's reply, a cage of that orientation resumes at 2.R1 or 2.F1; otherwise the manoeuvre starts. |
| `man:2.R5:2` or `man:2.F5:2` | The second manoeuvre step is due. |
| `claimed-end:<rule>` | The rule's text ended on the word mate. |

Direction is chosen once, before the first phase-two move, and then kept.

> Keep the chosen playing direction for the rest of the game.

### Definitions the rules rely on

**Opposition.** The kings share a rank or a file with one square between them.

**Inward.** Away from the named edge, toward the interior. In the waiting moves this is one square along the rook's current line: a to b, h to g, rank 1 to rank 2, or rank 8 to rank 7.

**Rank cage.** The kings stand on opposite sides of the rook's rank. The cage is the ranks on Black's side of that rank, including the rook's rank.

**File cage.** The same statement with files.

**Half cage.** A rank cage or a file cage.

**Depth.** The number of ranks in a rank cage, or files in a file cage. Smaller depth is a smaller cage. See wording point 1 for how far that count runs.

**Tightening.** Reducing that depth.

**King-free edge line.** Rank 1, rank 8, the a-file, or the h-file, with neither king on it. Each line includes its two corners. A king on the other edge, through a corner, does not spoil the line. That last sentence is a Note and matches the definition's "neither king standing on it."

**King approach square.** Defined only in the case the definition states. Rank play requires Black on a rank next to the rook. The square is then the square on Black's file, on the rank next to the rook on the side away from Black, shifted one file toward h when Black is on a–d and toward a when Black is on e–h. File play swaps rank and file, and shifts toward rank 8 when Black is on ranks 1–4 and toward rank 1 when Black is on ranks 5–8. The Note that this square is a knight move from Black is not a playing instruction.

**Moving the king toward a square.** Along the shared rank or file. If neither is shared, one diagonal step that reduces both coordinate differences.

**Our king guards a square.** The words are not given a separate definition. The program treats them as: the White king attacks the square (one king's move away). The rook's attack does not count. Rule 1.1 is the only rule that accepts an attacked square because the king guards it. Rules 2.R3 and 2.F3 say the guard does not matter.

### Phase zero

**Entry.** Black's king is in a corner, the kings are in opposition, and either the kings share a file and the rook stands on the neighbouring file, or the kings share a rank and the rook stands on the neighbouring rank.

This test is first, including when a half cage already exists. Game 1 is that case: Black is on a8, the kings are in file opposition, the rook is on the neighbouring b-file, and a rank cage of depth 2 also exists. The selected rule is 0.1, not a phase-two rule.

"Neighbouring" is not defined. It is read as the adjacent file, or the adjacent rank. A corner king plus a shared file puts both kings on the a-file or the h-file, so only one neighbouring file exists. A shared rank likewise forces rank 1 or rank 8.

**Exit state:** checkmate. The authorizing sentences are the step-3 lines that end with "mate." The phase exit does not by itself authorize an earlier step to finish the game.

**0.1, kings share a file.** Three-move manoeuvre. Each step is marked (*). The candidate is the one named square, if that rook move is legal.

1. Move the rook along its rank one square further from the kings' file. Memory becomes `p0:0.1:2`. The text then requires Black's reply. Quote: "After Black's reply, move the rook one square along its file farther from Black's king's rank."
2. That farther step. If it would leave the board, one square the other way. Memory becomes `p0:0.1:3`.
3. Move the rook along its file onto Black's rank: mate. Memory becomes `claimed-end:0.1`. This step is allowed to end the game.

If step 1 would leave the board, the text gives no alternative. That is a gap at 0.1 step 1. It did not occur in the games below. If the rook and Black already share a rank at step 2, "farther from Black's king's rank" does not name a direction. That is a gap, not a free choice of direction. It did not occur in the games below.

**0.2, kings share a rank.** The mirror. Step 1 moves the rook along its file one square further from the kings' rank. Step 2 moves one square along the rank farther from Black's file, or the other way if that leaves the board. Step 3 moves along the rank onto Black's file: mate. The rule text does not repeat "if the kings share a rank"; the entry condition's second clause and rule 0.1's file test leave this manoeuvre as the rank case. Game 2 uses the off-board alternative in step 2.

### Phase one

**Entry:** there is no half cage.

**Exit state:** a half cage. The exit is the position after Black's reply to the phase's last White move. Rule 1.1 is the rule that builds the cage and then says to proceed to phase two. Rules 1.2, 1.3, and 1.4 continue with 1.1, so they are not the phase's last move.

**1.1 Half cage now.** Not marked (*). Choice.

> If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ — Then after any Black move, proceed to phase two.

Candidate set: every legal rook move to a square Black does not attack, or that the White king guards, after which a rank cage or a file cage exists, and which achieves the smallest rank depth available from those moves or the smallest file depth available from those moves. A move that does both is one candidate. Memory becomes `enter:2`.

If the rook cannot make any such cage, 1.1 does not apply and the pass continues at 1.2. That is the word "can" in the condition, not a gap.

On a fresh entry there is no cage yet, so every candidate creates one. Two orientations can both be available. `8/8/4k3/8/8/8/8/2K2R2 w - - 0 1` offers Rd1, file depth 5, and Rf4, rank depth 5. `4K3/8/8/1k6/5R2/8/8/8 w - - 0 1` offers Rd4, file depth 4, and Rf6, rank depth 6.

On a referral back to 1.1 a cage may already exist. The same wording then keeps every safe move of the minimum remaining depth, including moves that only preserve that depth. See wording point 3. Those moves are a choice, not a (*) mismatch, because 1.1 is not starred.

**1.2 Reach a king-free edge line.** Not starred. Choice.

> If the rook is not on a king-free edge line and can move to a king-free edge line where Black's king does not attack it, move it to any such square, including a corner — Then after any Black move, continue with 1.1.

Every legal rook move to an unattacked square on a king-free edge line is a candidate, corners included. The king-guard exception is not in this rule. If the rook is already on such a line, or no such move exists, 1.2 does not apply. Memory becomes `resume:1.1`.

**1.3 Go to a corner.** Not starred. Choice.

> If the rook is not in a corner, move it to a corner where Black's king does not attack it — Then after any Black move, continue with 1.1.

If the rook is already in a corner, 1.3 does not apply. Otherwise every legal move to a corner Black does not attack is a candidate. If the condition holds and no such move exists, the result is an instruction gap at 1.3. Rule 1.4 is not tried. See Findings. Memory on a successful move is `resume:1.1`.

**1.4 Go to another corner.** Not starred. Choice.

> Move the rook to another corner where Black's king does not attack it — Then after any Black move, continue with 1.1.

Every legal move to a different corner Black does not attack. If none exists, the result is a gap at 1.4. While the rook is not itself in a corner, "a corner" and "another corner" name the same squares, so a successful 1.3 and a successful 1.4 would list the same moves. The difference matters when the set is empty: the gap is labelled 1.3 because that rule's condition already holds.

### Phase two

**Entry:** there is a half cage.

**Exit state:** checkmate. This sentence does not authorize a rule to finish the game unless that rule's own text says the move is mate. A rule that says "after any Black move, continue ..." still requires a reply.

**Direction, before the first move of the phase.**

> If only a rank cage exists, the playing direction is rank play. Otherwise, if only a file cage exists, it is file play. Otherwise, both half cages exist: choose either direction.

If both exist, the program returns the candidates of both directions. Each candidate's memory stores the direction it belongs to. A direction whose own pass is an instruction gap is reported beside the moves and does not delete the other direction. If every direction gaps, the result is a hard gap and no move is chosen. In `8/7k/8/8/3R4/8/K7/8 w - - 0 1` the two candidates are Rd6 (2.R1, rank) and Rg4 (2.F1, file).

After this choice, rank play resumes at 2.R1 and file play at 2.F1, including after the directed cage has disappeared.

The file rules are the rank rules with rank and file swapped. They are listed after the rank rules because a few sentences differ. Each phase-two rule below is marked (*). The program still returns every square the wording names. For these rules the geometry usually names one square: a rook move that tightens a rank cage keeps its file, so each depth is one square, and on this board one of the two edges is strictly farther from any file or rank.

**2.R1 Tighten the rank cage.** If the rook can move along its file to a square Black does not attack and the rank-cage depth becomes smaller, move to a square of the smallest such depth. Guard is not an exception. Then, after any Black move, continue with 2.R1. If no such move exists, 2.R1 does not apply.

**2.R2 Tightening square attacked.** If one square along the file toward Black would tighten the rank cage, and Black attacks that square, move the rook along its rank to the edge file farthest from Black. Then continue with 2.R1. This is reached only when 2.R1 supplied nothing. From `3k4/8/4R3/8/4K3/8/8/8 w - - 0 1` (Kd8, Ke4, Re6) the selected move is Rh6.

**2.R3 Evade rook.** If Black attacks the rook, the same edge-file move. The text says it does not matter whether the White king guards the rook. Then continue with 2.R1.

**2.R4 Check in king opposition.** If the kings are in opposition, move the rook along its file onto Black's rank to check.

> A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1.

An outer-rank destination is stored as a mate claim (`claimed-end:2.R4`). That is the only reading under which this sentence ends the variation. A destination on rank 2 through 7 claims a check and then resumes at 2.R1. If the named square is illegal, or is the rook's own square, the condition still holds and the result is a gap at 2.R4. Later rules are not tried. Findings below show outer-rank destinations whose chess result is not mate.

**2.R5 Check with mate trap.** If the rank cage has depth greater than two, Black is two ranks from the White king, the rook is on the rank between them, and either the White king is on the c-file with Black on the a- or b-file, or the White king is on the f-file with Black on the g- or h-file, move the rook along its file onto Black's rank to check. The check itself asks for a reply. It is not authorized to end the game.

> Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise continue with this two-move manoeuvre:

"Still have a rank cage" is read as: after Black's reply, some rank cage exists. It is not a requirement that the old rook rank be unchanged. The check has already left that rank.

The manoeuvre, used only when the rank cage is gone:

1. (*) Move the rook along its rank to the edge file farthest from Black, or one square inward if it is already there.
2. (*) After Black's reply, move the rook along its rank onto Black's file: mate.

Step 2 is authorized to end the game. Game 5 is this branch.

**2.R6 King approach.** Determine the king approach square from the current position. If the White king is not on it, move the king one step toward it. Then, after any Black move, continue with 2.R1.

If the king is already on the square, this condition does not hold and the pass continues at 2.R7. That is arrival already completed, and it is the sentence "if our king is not on it." Game 4, White's tenth move, is the file version of this case.

If the square is not defined, the rule has told the player to determine it and the definition gives no square. The result is a gap at 2.R6. The pass does not continue at 2.R7. See wording point 2.

If the one king step is illegal, the result is a gap at 2.R6. That case did not appear in the played games.

**2.R7 Rook waiting move.** Move the rook along its rank to the edge file farthest from Black, or one square inward if it is already on that file. Then continue with 2.R1. If the two edges were equally far, farthest would be undefined and this would be a gap. On an eight-wide board every file and rank is strictly closer to one edge. The gap remains in the code for a board where that failed.

**2.F1 through 2.F7.** Same conditions, candidate rule, memory, and continuation, with the axes swapped. Continuations resume at 2.F1. Differences of wording:

- 2.F1 tightens the file cage by a rook move along its rank, to a square Black does not attack.
- 2.F2 and 2.F3 use the edge rank farthest from Black.
- 2.F4: "A check on the a-file or h-file is mate. If the check is on another file, then after any Black move, continue with 2.F1."
- 2.F5 requires file-cage depth greater than two, Black two files from the White king with the rook on the file between them, and either the White king on rank 3 with Black on rank 1 or 2, or the White king on rank 6 with Black on rank 7 or 8. The manoeuvre's second step is a rank mate: the rook moves along its file onto Black's rank.
- 2.F6 uses the file-play approach square.
- 2.F7 waits on the edge rank, or one square inward.

### Authorized mates

The program treats a move as allowed to end the game only where the move text says mate:

- 0.1 step 3 and 0.2 step 3
- 2.R4 when the destination is rank 1 or rank 8
- 2.F4 when the destination is the a-file or the h-file
- 2.R5 step 2 and 2.F5 step 2

In the five games, and in the extra lines named under Local checks, every mate was one of these moves, and the position was checkmate. No played legal move both ended the game and asked for a Black reply.

## Terms

These terms are undefined, defined only in part, or used in a way the definition does not settle.

- **Neighbouring file / neighbouring rank.** Undefined. Read as the adjacent line. In the phase-zero geometry only one such line exists.
- **Further and farther.** Undefined. Both are read as one square of greater distance. Step 2 adds the off-board alternative. The two English words are not given different jobs.
- **Edge file farthest / edge rank farthest.** Undefined beyond ordinary distance to a and h, or to rank 1 and rank 8.
- **Inward**, as "one square inward." The general definition says away from the edge toward the interior. The square is the next square along the line the waiting move already uses.
- **Make a half cage.** Undefined as between creating a cage and moving to a square that still has one. Wording point 3.
- **We still have a rank cage / file cage.** Undefined as between "the same cage" and "a cage of that orientation exists now." Read as the latter, tested after Black's reply.
- **Our king guards.** No definition. Used as a permission in 1.1 and cancelled in so many words by 2.R3 and 2.F3.
- **King approach square** outside the case "defined only when." The definition withholds the square. Rules 2.R6 and 2.F6 still say to determine it. Wording point 2.
- **Depth**, as how far "the ranks on Black's king's side" extend. The side includes the edge. Wording point 1.
- **Check and mate** in 2.R4, 2.F4, and the manoeuvre mates. These are ordinary chess results, and the sentences also assert those results of a named square.
- **Within 50 White moves.** A guarantee about following the instructions, not a selection rule. The program does not prefer a shorter move because of it.
- **(\*).** Defined as a claim about positions reached by the method. It does not say what to do when the wording names zero moves or several.

Opposition, half cage, tightening, king-free edge line, and the approach square inside its stated case are defined once and used in that sense. "Any may be chosen" is defined and is how ties are kept.

## Inferences

Each item is something the text does not spell out. Method choices are marked as such. Ordinary chess is marked as such.

1. **Depth runs through the edge on Black's side, including the rook's line.** Method reading, wording point 1. Ranks and files are the board's ranks and files, so the count uses the board edge. A count that stopped at Black's king is not stated.
2. **An undefined approach square is an instruction gap, not a skip to 2.R7 or 2.F7.** Method choice between two readings. Wording point 2. The other reading was not implemented.
3. **Rule 1.1's candidates are every safe minimum-depth move, including a preserving move when a cage is already present.** Method reading. Wording point 3.
4. **An empty 1.3 is a gap at 1.3.** Method choice. Falling through to 1.4 would name the same squares whenever any safe corner exists, and would matter when none exists. No position in the checked set produced that empty result, so the choice did not change a played move.
5. **"Guards" is the White king's attack, one square away.** Reading of those words. It is not "any White piece attacks," which would let the rook guard a square it has just left or a square it attacks along a ray.
6. **Illegal moves are excluded by chess, not by a method filter.** A square occupied by the White king, a blocked ray, and a move off the board are not candidates. When a rule's condition holds and the named square is illegal, that is a gap, not a signal to try the next rule.
7. **No extra safety filter.** The program does not reject stalemate, a hanging rook, or a non-mate except by the words of the rule. Phase zero is the instruction's own answer to the corner opposition, not a general stalemate test.
8. **Phase-zero step 2, same line as Black.** "Farther" would not name a side. Implemented as a gap. Not observed in the played lines.
9. **Farthest edge, equal distance.** Implemented as a gap. Not observed. On this board the distances differ.
10. **Direction survives the loss of its cage.** The keep-direction sentence plus "continue with 2.R1" is read as: keep scanning the rank rules even when the rank cage is gone. Those later rules do not all repeat "if a rank cage exists." 2.R1 itself fails its "if you can" test when there is no rank cage and so does not apply.
11. **Both directions are returned together.** "Choose either" is a tie. An optional gap in one direction is kept visible and does not delete the other direction's moves.
12. **Failed phase-two entry has nowhere to go.** The general sentence says to proceed to the next phase. No phase is named after phase two. Implemented as a gap labelled phase two. Not observed: every "proceed to phase two" in the played games still had a half cage.
13. **The halfmove clock is the clock in the FEN.** The instructions say to assume it is zero at the start. The sample games use zero. The program does not rewrite a nonzero clock.
14. **Terminal detection is ordinary chess.** python-chess reports check, checkmate, stalemate, and, with claims enabled, a fifty-move claim and a threefold claim. None of these chooses the method move. A repeated FEN together with the same memory, three times, also stops the driver. That stop is a program guard, not a method rule. Neither guard arose in the played lines.
15. **Transcript policies are not the method.** Alpha, central, escape, corner, and a hand-chosen reply only pick among moves the wording already returned, or among Black's legal replies.
16. **The engine will accept an illegal FEN.** The instructions say any legal position. Rejecting illegal input is not a written rule. One illegal FEN is recorded under Findings and is not treated as a result about the method.
17. **2.R4 / 2.F4 store an edge destination as a mate claim even when the move is not check.** The mate sentence is attached to a check on that line. The program uses the destination's line. The other reading — the mate sentence applies only to an actual check, and a non-check on the edge is a failed claim with no written continuation — was not given a different memory. Both readings leave the next White move uninstructed when the edge move is not mate.

Unresolved on the evidence of these positions, and left unresolved:

- Whether a full method game, rather than a forced `from:2.R1` or `from:2.F1` memory, reaches a 2.R4 or 2.F4 edge move that is not mate.
- Whether such a game reaches 2.R6 or 2.F6 while the approach square is undefined.
- Whether Black can answer a 1.1 move by destroying the new half cage before phase two is entered. None of the played 1.1 replies did so. The program would then gap at phase two, because no later phase is named.
- Whether any starred rule produces two legal squares in a position the method actually reaches. None of the starred moves in the played lines did.

## Findings

### Result mismatch: an edge "mate" that is not mate

These three positions were given forced memory `mode=from:2.R1, phase=2, direction=rank`. The same FENs from `mode=start` select different rules, listed in each item. The false claim is what the rank rules do once that memory is already in force. The candidate is returned. No substitute move is invented. The next White instruction is missing because the text ended on "mate."

The deep-red pattern in the task is a move that demands a Black reply and nevertheless ends the game. That pattern did not occur in any legal line played for this reading. The mismatch here is the opposite shape: the text ends the variation, and the position has not ended. Chess result and instruction compliance are separate. The positions are not mates, so they are not chess successes either.

**Capture.** FEN `8/8/8/8/8/KR6/8/k7 w - - 0 1`. White Ka3, Black Ka1, rook b3. No half cage. From `mode=start` this is phase zero, and the selected move is Rc3, rule 0.1 step 1.

Forced rank memory selects Rb1+, rule 2.R4. Quotation: "A check on rank 1 or rank 8 is mate." Also: "move the rook along its file onto Black's king's rank to check." After Rb1+ the FEN is `8/8/8/8/8/K7/8/kR6 b - - 1 1`. It is check. It is not mate. Kxb1 is legal: the White king on a3 does not attack b1. Black takes the rook and the game continues. The rule gives no reply and no later White move.

**Flight.** FEN `8/8/8/8/8/1R6/8/k1K5 w - - 0 1`. White Kc1, Black Ka1, rook b3. There is a file cage of depth 2 and no rank cage. From `mode=start` the direction is file play and the selected move is Ra3#, rule 2.F4, which is checkmate on the a-file.

Forced rank memory selects Rb1+, rule 2.R4, with the same mate quotation. After the move the FEN is `8/8/8/8/8/8/8/kRK5 b - - 1 1`. It is check. Ka2 is legal, because the kings stand on the same rank and the White king does not cover a2. The game continues. No continuation is written for a non-mate on rank 1.

**Not a check.** FEN `8/8/8/8/8/8/3R4/k1K5 w - - 0 1`. White Kc1, Black Ka1, rook d2. From `mode=start` this is phase zero: the kings share rank 1, the rook is on the neighbouring rank, and the selected move is Rd3, rule 0.2 step 1.

Forced rank memory selects Rd1, rule 2.R4. The destination is rank 1, so the program stores the mate claim. The move is legal and is not check: the White king on c1 blocks the first rank between d1 and a1. It is not mate. Quotations: "move the rook along its file onto Black's king's rank to check" and "A check on rank 1 or rank 8 is mate." Both claims fail. The text still supplies no other continuation. A non-check cannot be saved by the sentence "if the check is on another rank," because that sentence is about another rank.

### Instruction gap: 2.R4 names an illegal square

FEN `8/8/8/8/8/8/3R4/1k1K4 w - - 0 1`. White Kd1, Black Kb1, rook d2. The kings are in opposition. Forced memory `from:2.R1`. Rules 2.R1, 2.R2, and 2.R3 do not supply a move. Rule 2.R4 then names d1, which the White king occupies. Quotation: "If the kings stand in opposition, move the rook along its file onto Black's king's rank to check." The starred rule applies and supplies no move. The program gaps at 2.R4 and does not continue at 2.R5.

From `mode=start` this FEN has no half cage. The selected moves are not this gap: 1.1 plays Rc2.

### Instruction gap: the king approach square is undefined

Two forced resumes. Neither FEN selects the gapped rule from `mode=start`.

**Black is not next to the rook.** FEN `8/2R5/1K6/8/8/3k4/8/8 w - - 0 1`. White Kb6, Black Kd3, rook c7. Memory `from:2.R1`. Quotation: "Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square." Definition: "For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank." Black is on rank 3 and the rook is on rank 7. Gap at 2.R6. From `mode=start` there is a file cage and the selected move is Kb5, rule 2.F6.

**The opposite line is off the board.** FEN `8/6k1/8/8/8/8/3K4/7R w - - 0 1`. White Kd2, Black Kg7, rook h1. Memory `from:2.F1`. Black is on the g-file, next to the rook's h-file. The construction then asks for the file on the other side of the h-file. Gap at 2.F6, detail that the opposite line is off the board. The same quotation as 2.R6, under file play. From `mode=start` there is no half cage. Rule 1.1 offers Rf1, file depth 3, and Rh5, rank depth 4.

The competing reading, not implemented, is that "defined only when" is the condition of 2.R6 and 2.F6, so an undefined square makes the rule inapplicable and the waiting move applies.

No played game in this stage reached an undefined approach square. The games did reach the other branch: the king was already on the square, the rule did not apply, and the waiting move was played (Game 4, move 10).

### Reading difference: empty 1.3

Implemented reading: if the rook is not in a corner and no unattacked corner is a legal move, gap at 1.3, with quotation "If the rook is not in a corner, move it to a corner where Black's king does not attack it." The other reading continues at 1.4. While the rook is not in a corner those two rules ask for the same corners, so they differ only in the empty case. No checked position produced that empty case. Game 3's second move is a non-empty 1.3: Ra8 and Ra1.

### 1.1 can name many squares

Not a (*) failure: 1.1 is a choice. It is recorded because a reading that kept a single tightening square would drop legal wording.

Forced memory `resume:1.1` on `7K/8/4R3/8/5k2/8/8/8 w - - 0 1` returns seven moves of rank depth 6: Ra6, Rb6, Rc6, Rd6, Rf6+, Rg6, Rh6. Rg6 is also the smallest file cage, depth 7.

Forced memory `resume:1.1` on `8/1k6/3R4/7K/8/8/8/8 w - - 0 1` returns eleven moves: Rd1, Rd2, Rd3, Rd4, Rd5, Rd7+, Rd8 at file depth 4, and Re6, Rf6, Rg6, Rh6 at rank depth 3.

### Excluded: an illegal position whose first manoeuvre move is mate

FEN `k1K5/R7/8/8/8/8/8/8 w - - 0 1` is not a legal position. Black's king on a8 is in check from the rook on a7, and it is White to move. python-chess reports the position invalid. The selector still emits Ra6#, rule 0.2 step 1, and the assessment flags a deep-red mismatch: the step asks for a Black reply, and the move is mate. The method is stated for a legal position. This line is not retained as a method finding, and it is not one of the games.

### What the played legal lines did not show

Across the five games and the extra legal lines under Local checks: no instruction gap, no starred rule with two moves, no false mate claim, no stalemate, and no move that ended the game while still asking for a reply. That is a statement about those lines only.

## Main wording points

These three are the phrases that most affected the implementation. Each one had to be resolved in order to return a candidate set. The mate sentence in 2.R4 is not in this list: its wording is clear, and the finding is that the claim is false in the forced positions above.

### 1. How far a cage extends

Quote: "we call the ranks on Black's king's side, including the rook's rank, the rank cage" and "The number of ranks in a rank cage or files in a file cage."

Chosen reading: Black's side runs from the rook's line through the edge. With the rook on e4, the White king on e2, and the Black king on e6, the rank depth is 5, ranks 4 through 8.

The other reading counts only the ranks from the rook through Black. That reading looks possible if "Black's king's side" is taken to mean the ranks up to the king. It was rejected because it is an extra cutoff, and because it makes rule 2.R5's depth test impossible. Rule 2.R5 also requires the rook to stand on the rank between two kings who are two ranks apart, so Black is exactly one rank from the rook. A count that stops at Black is then 2, and "depth greater than two" never holds. The trap in Game 5 would not be selected. Under the edge count that position has depth 7, and the selected move is Rc3+, rule 2.R5.

### 2. What 2.R6 does when the approach square is not defined

Quotes: "For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank." And: "Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square."

Chosen reading: the rule tells the player to determine the square. When the definition provides none, the required lookup fails and the result is an instruction gap. The waiting rule is not reached.

The other reading treats "defined only when" as the condition of 2.R6, so the rule simply does not apply and 2.R7 is next. That reading was a real alternative. It was not implemented, because the rule does not say "if the square is defined," and a missing lookup is not permission to fall through.

A third situation is written clearly and was not uncertain: when the king is already on the defined square, the "if" fails and the pass continues. That is Game 4, move 10.

### 3. Which moves "make the smallest" cage

Quote: "make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ."

Chosen reading: among safe cage-producing rook moves, keep every move that achieves the best rank depth and every move that achieves the best file depth. "Either" covers the two orientations, including different depths. Several squares of one depth are also kept, because the rule is not starred and the wording does not pick a square inside a depth. A move that leaves an existing cage at that same depth counts: after the move, a cage of that depth has been made.

The other reading keeps only a strictly new cage, or only one square. On a first entry the two sample positions have no cage, and each orientation contributes one square, so "one square per orientation" and "every minimum move" agree. They separate on a resume. The seven-move and eleven-move positions under `resume:1.1` would shrink to a single invented choice. That filter was not added.

## Local checks

`python3 krk_half.py selftest` passed. It checks opposition, the depth-5 example, the approach squares d3 and f5, two waiting squares, a 1.1 tie of both orientations, the phase-zero Rc7 selection, the mate-trap predicate, and that an eight-wide board never ties the farthest edge.

The five games in `games.md` all ended in the stated mate, with no findings. Extra single lines, same driver, also ended in the stated mate with no findings:

- Both cages, rank direction kept, Black policy central: 10 White moves, rules 2.R1, then 2.R6 five times, 2.R4, 2.R6 twice, 2.R4. Start `8/7k/8/8/3R4/8/K7/8 w - - 0 1`. First-move candidates Rd6 and Rg4.
- The same start, file direction kept, Black policy escape: 7 White moves, rules 2.F1, 2.F6 five times, 2.F4.
- Equal depths, Black central, White alpha plays Rd1: 14 White moves, all file play after 1.1. Start `8/8/4k3/8/8/8/8/2K2R2 w - - 0 1`.
- Unequal depths, alpha plays Rd4: 12 White moves. Start `4K3/8/8/1k6/5R2/8/8/8 w - - 0 1`. Rules begin 1.1, 2.F3, then file approach and 2.F4.
- Rule 2.R2 from the start, Black central: Rh6, then 10 White moves to mate. Rules 2.R2, 2.R6, 2.R6, 2.R3, 2.R7, 2.R6, 2.R4, 2.R6, 2.R6, 2.R4. Start `3k4/8/4R3/8/4K3/8/8/8 w - - 0 1`.

Rule 2.F2 and rule 2.F5 were not the selected rule in any of these lines. Their implementation is the axis swap of 2.R2 and 2.R5.
