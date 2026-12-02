# Reading

`selector.py` is the only reading. No second file was saved.

This account follows `instructions.md` as supplied in this workspace. The implementation was already in the workspace when this write-up was finished; see `access.md`. Nothing here is a claim that every legal position mates.

Print the permitted moves for one position:

```text
python3 selector.py "8/8/8/8/8/K7/2R5/k7 w - - 0 1"
python3 selector.py "FEN" "('p2', 'rank', '2.R1')"
```

Omit the second argument to use `start_memory`. The memory argument is a Python literal.

## Rule account

### How a move is chosen

Start at phase zero. Enter a phase only when its entry holds; otherwise go to the next phase. The same check is made whenever a rule sends play to a phase.

> Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check.

Phase two's entry holds whenever play arrives there, so a missing cage does not skip phase two. There is no later phase.

> Enter this phase whenever you reach it.

On entry, rules run in order. A reference to a rule resumes at that rule and does not recheck the phase entry. The first rule that applies is the one used. If it supplies several moves, every one is returned.

> When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. ... From there, check the rules in order and use the first one that supplies a candidate.
>
> On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen.

An "If you can" or "If the rook can" that is false is a rule that does not apply, and the next rule is tried. A positional "If" that is true, or a rule with no "If", is a rule that applies. If the move it names is illegal or absent, the result is no move. Later rules are not tried. See wording point 2.

Headings add no instruction. The fifty-move sentence is a claim about the method, not a rule that rejects moves. The halfmove clock is not read.

A manoeuvre's numbered steps are played in order, with Black's reply between them.

> A manoeuvre is a sequence of numbered White moves, with a Black reply between successive moves. Perform its steps in order before resuming the rule checks as instructed.

`(*)` is recorded as `one_move: True` and is not used to drop a move.

> An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player.

`start_memory` returns `None`. Nothing has been chosen yet; the phase is computed from the position. `('start',)` is treated the same way.

Memory after a reply is the move's token, except for the three cases in the table below.

| Token | Memory after Black's reply |
| --- | --- |
| `('r5-branch',)` | `('p2', 'rank', '2.R1')` if a rank cage still exists, otherwise `('man', '2.R5', 1)` |
| `('f5-branch',)` | `('p2', 'file', '2.F1')` if a file cage still exists, otherwise `('man', '2.F5', 1)` |
| `('mate',)` | `('over',)` |
| anything else | the token itself |

`('over',)` returns no moves. It records that the previous instruction already ended the game.

UCI order is a stable printing order. It is not a preference among tied moves.

### Shared geometry

Opposition: the kings share a rank or a file with one square between them.

> The kings share a rank or file with one square between them.

Guarded by our king, and attacked by Black: a neighbouring square, diagonally included.

> A square next to our king, including diagonally.
>
> A square next to Black's king, including diagonally.

A rank cage exists when the kings are strictly on opposite sides of the rook's rank. Depth is the number of ranks from the rook's rank through Black's edge rank, both included. File cages are the same with files, and Black's edge is the a-file or the h-file.

> A rank cage exists when the kings are on opposite sides of the rook's rank. It consists of all ranks from the rook's rank to the edge rank on Black's king's side (rank 1 or 8), including both.
>
> Depth. The number of ranks in a rank cage or files in a file cage. A smaller half cage has a smaller depth.
>
> Tightening. Reducing the depth of a half cage.

A king on the rook's rank or file is not on either side of it, so no cage of that kind exists.

Inward, when a waiting rule asks for one square inward from an edge file, is one step along the rook's rank toward the centre: from the a-file to the b-file, from the h-file to the g-file. From an edge rank, the step is along the rook's file. The definition is "Away from the specified board edge or edges, towards the board's interior."

The far edge file, or rank, is unique on eight squares. Files a–d and ranks 1–4 use h or rank 8. Files e–h and ranks 5–8 use a or rank 1.

King approach, rank play, exists only when Black is on a rank next to the rook. The square is one step off Black's file from the square on Black's file on the far side of the rook: toward h when Black is on a–d, toward a when Black is on e–h. File play swaps the axes: toward rank 8 when Black is on ranks 1–4, toward rank 1 when Black is on ranks 5–8.

> For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank.

Moving the king toward a square: one step along a shared rank or file, or one diagonal step that reduces both differences.

> Step towards it along the shared rank or file. If neither is shared, step diagonally, reducing both coordinate differences.

"Move the rook to file c", or onto Black's rank, names one square: the rook keeps the other coordinate. That is how a rook moves, not a choice among squares.

### Phase zero

Entry, all three required:

> Black's king is in a corner, the kings are in opposition, and either the kings share a file and the rook stands on the neighbouring file, or the kings share a rank and the rook stands on the neighbouring rank.

Exit: checkmate. The phase says so, and steps 3 say mate.

Corners are a1, a8, h1, and h8. The neighbouring file of the a-file is the b-file, and of the h-file is the g-file. The neighbouring rank of rank 1 is rank 2, and of rank 8 is rank 7. Those words are not in the definitions; see Terms.

If the kings share a file and the rook is on the neighbouring file, the rule is 0.1. Otherwise the entry's rank clause is 0.2. The kings cannot share a rank and a file at once.

#### 0.1 Kings sharing a file

Choice or one move: each step is marked `*`. One destination is named, except the waiting step when both directions are the same distance (wording point 3).

> If the kings share a file, perform this three-move manoeuvre:

1. Prepare. "Move the rook to file c if the kings are on file a, or to file f if the kings are on file h." The rook stays on its rank.
   - `rule` `0.1`, `step` 1, `one_move` True, `expect` `reply`
   - The `*` on that step is `one_move`. "After Black's reply" on the next step is `reply`.
   - Token `('man', '0.1', 2)`.

2. Waiting. "After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead."
   - `rule` `0.1`, `step` 2, `one_move` True, `expect` `reply`
   - Token `('man', '0.1', 3)`.
   - Memory read: `('man', '0.1', 2)`.

3. Mate. "After Black's reply, move the rook onto Black's king's rank: mate."
   - `rule` `0.1`, `step` 3, `one_move` True, `expect` `mate`
   - The word "mate" is `expect`. Token `('mate',)`.

If the named square is illegal, that step supplies no move.

#### 0.2 Kings sharing a rank

The body has no "If". The heading adds none. It is the entry's other clause, used when 0.1's "If the kings share a file" is false.

> Perform this three-move manoeuvre:
>
> 1. Move the rook to rank 3 if the kings are on rank 1, or to rank 6 if the kings are on rank 8.
> 2. After Black's reply, move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead.
> 3. After Black's reply, move the rook onto Black's king's file: mate.

Each step is marked `*`.

- Step 1: `rule` `0.2`, `step` 1, `one_move` True, `expect` `reply`, token `('man', '0.2', 2)`.
- Step 2: `step` 2, `expect` `reply`, token `('man', '0.2', 3)`. The farther-step sentence is the same tie as 0.1.
- Step 3: `step` 3, `expect` `mate`, token `('mate',)`. The word "mate" is `expect`.

### Phase one

Entry:

> there is no half cage.

Exit:

> a half cage.

Phase one does not say checkmate. A move that ends the game is a continuation mismatch. Findings A1 and A2.

Rules are tried from 1.1, or from 1.1 again when the memory is `('p1', '1.1')`. None of these rules is marked `*`, so `one_move` is False and `step` is None.

#### 1.1 Half cage now

Choice. This is the rule that builds the cage.

> If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ - Then after any Black move, proceed to phase two.

A move makes a rank cage when the rook changes rank and the destination has a rank cage. A move makes a file cage when the rook changes file and the destination has a file cage. The smallest depth of each kind is kept. Both kinds are returned when both exist. Depths are not compared across kinds. Wording point 1. A rook reaches at most one square of a given rank and one square of a given file, so each kind contributes at most one move.

The safety test is the one written here: Black does not attack the square, or our king guards it. "If the rook can" is false when no such move exists, and 1.2 is tried.

- `rule` `1.1`, `step` None, `one_move` False, `expect` `reply`
- `reply` rests on "Then after any Black move, proceed to phase two."
- Token `('p2',)`. The next decision enters phase two and selects a direction.
- No `*` is why `one_move` is False.

#### 1.2 Reach the edge

Choice: every safe edge square.

> If the rook is off the edge, move it to any edge square that Black's king does not attack - Then after any Black move, continue with 1.1.

There is no guard exception in this sentence. "Any" is why every such square is returned. If the rook is already on an edge, the "If" is false and 1.3 is tried. If the rook is off the edge and no safe edge square is legal, 1.2 applies and supplies none.

- `rule` `1.2`, `step` None, `one_move` False, `expect` `reply`
- `reply` rests on "Then after any Black move, continue with 1.1."
- Token `('p1', '1.1')`.

#### 1.3 Go to a corner

Choice: every safe corner.

> If the rook is not in a corner, move it to a corner where Black's king does not attack it - Then after any Black move, continue with 1.1.

If the rook is already in a corner, 1.4 is tried. If it is not, and no safe corner is legal, 1.3 applies and supplies none.

- `rule` `1.3`, `step` None, `one_move` False, `expect` `reply`, token `('p1', '1.1')`.
- The continuation sentence is the same one as 1.2.

#### 1.4 Go to another corner

Choice: every other safe corner. The rule has no "If". It applies when play reaches it.

> Move the rook to another corner where Black's king does not attack it - Then after any Black move, continue with 1.1.

"Another" excludes the rook's current square. If no such corner is legal, the rule supplies none. There is no later phase-one rule.

- `rule` `1.4`, `step` None, `one_move` False, `expect` `reply`, token `('p1', '1.1')`.

### Phase two

Entry holds on arrival. Exit: checkmate. Rules that expect a reply do not themselves authorize that exit.

Before the first move, a direction is selected and then kept.

> If only a rank cage exists, the playing direction is rank play.
> Otherwise, if only a file cage exists, it is file play.
> Otherwise, both half cages exist: choose either direction.
>
> Keep the chosen playing direction for the rest of the game. Continue immediately with the corresponding rank or file instructions below and make a move.

Both directions are returned when both cages exist. Each entry carries the direction in its token. Later moves use that token's direction and do not select again.

If neither cage exists, the three bullets do not name a direction. The result is a gap, rule `Select rank or file`. Finding D1.

Rank rules then run from 2.R1, or from the remembered rule. File rules run from 2.F1. Every rank and file rule below is marked `*`, so `one_move` is True and `step` is None, except the trap manoeuvres, which have their own step numbers.

The usual continuation token is `('p2', 'rank', '2.R1')` or `('p2', 'file', '2.F1')`.

> Then after any Black move, continue with 2.R1.

That sentence is `expect` `reply`. The file rules say "continue with 2.F1" instead.

#### 2.R1 Tighten the rank cage

One move by the wording "tighten as much as possible", and by rook geometry at most one square has that depth. All squares of that depth would be returned.

> If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible - Then after any Black move, continue with 2.R1.

No guard exception. A move along the rook's current rank does not change the cage. If no safe tighter rank exists, including when no rank cage exists, "If you can" is false and 2.R2 is tried.

- `rule` `2.R1`, `step` None, `one_move` True, `expect` `reply`, token `('p2', 'rank', '2.R1')`.

#### 2.R2 Tightening square attacked

One named edge file.

> If Black's king is a knight's move from the rook and there is one rank between them, move the rook to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1.

"One rank between" together with a knight's move is two ranks and one file apart. If that is false, 2.R3 is tried. If it is true and the edge square is illegal, 2.R2 supplies none.

- `rule` `2.R2`, `step` None, `one_move` True, `expect` `reply`, token `('p2', 'rank', '2.R1')`.

#### 2.R3 Evade rook

One named edge file. Our king's guard does not cancel the condition.

> If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1.

- `rule` `2.R3`, `step` None, `one_move` True, `expect` `reply`, token `('p2', 'rank', '2.R1')`.
- If this move ends the game, the reply sentence cannot be played. Finding A3.

#### 2.R4 Check in king opposition

One square: the rook's file on Black's rank. The result depends on what that move does.

> If the kings stand in opposition, move the rook onto Black's king's rank to check. A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1.

- Opposition false: 2.R5 is tried.
- Legal check on rank 1 or rank 8: `expect` `mate`, token `('mate',)`. The mate sentence is `expect`.
- Legal check on another rank: `expect` `reply`, token `('p2', 'rank', '2.R1')`. The "another rank" sentence is `expect`.
- `rule` `2.R4`, `step` None, `one_move` True in every case that returns a move.
- Already on Black's rank, or the square illegal: the condition holds and the rule supplies none. Finding C2.
- Legal move that does not give check: neither the mate sentence nor the other-rank sentence applies. The move is still returned, `expect` `reply`, token `('unspecified', '2.R4', ...)`. The next decision is a gap. Finding D2.

The mate sentence is applied literally. It is false in some positions. Finding B1.

#### 2.R5 Check with mate trap

One square: the rook's file on Black's rank. The condition is the whole geometry.

> If our king, the rook and Black's king stand on three consecutive ranks with the rook on the middle one, Black's king is not on rank 1 or rank 8, and either our king is on file c with Black's king on file a or b, or our king is on file f with Black's king on file g or h, move the rook onto Black's king's rank to check - Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise perform the trap mate in rank play.

Three consecutive ranks means three distinct ranks spanning two, with the rook's rank the middle one.

- `rule` `2.R5`, `step` None, `one_move` True, `expect` `reply`
- `reply` rests on "Then after Black's reply". The branch is not `either`: the text asks for a reply, then a test.
- Token `('r5-branch',)`. After the reply, a remaining rank cage resumes 2.R1. No rank cage starts trap step 1.
- The condition true and the square illegal: supplies none.
- A legal move that does not give check is still returned with this token. A note says it does not check. This is a choice; see Inferences. The sample trap in game 4 does check.

#### 2.R6 King approach

One king step, when the square exists and the king is not on it.

> Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square - Then after any Black move, continue with 2.R1.

The square is computed again every time this rule is reached. "If our king is elsewhere" is false when the king is already on the square, and 2.R7 is tried. If the location steps leave the board, no square is located and the rule does not apply. If the square exists, the king is elsewhere, and the step is illegal, the rule supplies none.

- `rule` `2.R6`, `step` None, `one_move` True, `expect` `reply`, token `('p2', 'rank', '2.R1')`.

#### 2.R7 Rook waiting move

No "If". One square.

> Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead - Then after any Black move, continue with 2.R1.

Already standing on the far file is the inward case, not a skip. If that square is illegal, the rule supplies none. Finding C3.

- `rule` `2.R7`, `step` None, `one_move` True, `expect` `reply`, token `('p2', 'rank', '2.R1')`.

#### 2.F1 through 2.F7

Each file rule is the rank rule with the axes swapped. The selector fields match, with `2.F*` and token `('p2', 'file', '2.F1')`, except the branches below.

2.F1: "If you can tighten the file cage by moving the rook to a square Black's king does not attack, tighten as much as possible - Then after any Black move, continue with 2.F1."

2.F2: "If Black's king is a knight's move from the rook and there is one file between them, move the rook to the edge rank farthest from Black's king's rank."

2.F3: "If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge rank farthest from Black's king's rank - Then after any Black move, continue with 2.F1." Finding A3, file mirrors.

2.F4: "If the kings stand in opposition, move the rook onto Black's king's file to check. A check on the a-file or h-file is mate. If the check is on another file, then after any Black move, continue with 2.F1."

- Check on the a-file or h-file: `expect` `mate`, token `('mate',)`.
- Check on another file: `expect` `reply`, token `('p2', 'file', '2.F1')`.
- Finding B2 for a false mate. Finding D2's pattern uses the unspecified token when the move does not check.

2.F5: three consecutive files, rook in the middle, Black not on the a-file or h-file, and either our king on rank 3 with Black on rank 1 or 2, or our king on rank 6 with Black on rank 7 or 8. "Move the rook onto Black's king's file to check - Then after Black's reply, if we still have a file cage, continue with 2.F1. Otherwise perform the trap mate in file play."

- `expect` `reply`, token `('f5-branch',)`.

2.F6 uses the file-play approach square and continues with 2.F1.

2.F7: "Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead."

### Trap mate in rank play (2.R5)

Played from memory `('man', '2.R5', 1)`, not by rechecking 2.R1.

> 1. Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead.
> 2. After Black's reply, move the rook onto Black's king's file: mate.

Both steps are marked `*`.

- Step 1: `rule` `2.R5`, `step` 1, `one_move` True, `expect` `reply`, token `('man', '2.R5', 2)`. The next numbered step's "After Black's reply" is `expect`.
- Step 2: `rule` `2.R5`, `step` 2, `one_move` True, `expect` `mate`, token `('mate',)`. The word "mate" is `expect`.

`step` separates these from the 2.R5 check, which has `step` None.

### Trap mate in file play (2.F5)

> 1. Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead.
> 2. After Black's reply, move the rook onto Black's king's rank: mate.

- Step 1: `rule` `2.F5`, `step` 1, `one_move` True, `expect` `reply`, token `('man', '2.F5', 2)`.
- Step 2: `rule` `2.F5`, `step` 2, `one_move` True, `expect` `mate`, token `('mate',)`.

### Arrival, already there, ties, and a goal after Black's reply

Arrival. A rook sent to a file, rank, or edge arrives in that one move. The king approach rule takes one step toward the square. Reaching the square can take several visits to 2.R6 or 2.F6.

Already there. 2.R7 and 2.F7, and both trap waiting steps, say to move one square inward when the rook is already on the far edge. 2.R6 and 2.F6 apply only when "our king is elsewhere"; the king already on the approach square makes the rule not apply. 2.R4 and 2.F4 name a move onto Black's line and say nothing about already standing on it. That case supplies no move (finding C2).

Ties. 1.1 returns both cage kinds. Phase two returns both directions when both cages exist. 1.2, 1.3, and 1.4 return every safe square they name. The phase-zero waiting step returns both squares when the distances are equal. The far edge does not tie.

After Black's reply. 2.R5 and 2.F5 test the cage on the position after the reply. Phase two's direction is selected on the position at the moment phase two is entered, which for a 1.1 move is after the reply. A prescribed mate ends at White's move. The exit sentence allows that only where the exit state says checkmate: phase zero, phase two, and the trap mates.

## Terms

These words are used by the rules and are not in the definitions.

- Edge, off the edge. Read as the a-file, the h-file, rank 1, and rank 8. A corner square is on the edge.
- Corner. Read as a1, a8, h1, and h8.
- Neighbouring file, neighbouring rank. Read as the single adjacent file of the a-file or h-file, and the single adjacent rank of rank 1 or rank 8. Phase zero's corners are the only places the entry needs this.
- Knight's move. Ordinary chess: two by one. The note that the approach square is a knight's move is outside the playing instructions. Rule 2.R2 also says "one rank between them", which keeps the two-by-one shape with the two on the rank axis. 2.F2 keeps the two on the file axis.
- Make a half cage. Not defined. Wording point 1.
- Farther, when the two distances are equal. Wording point 3.
- One square inward, in a corner. The waiting sentence has already named an edge file or an edge rank. The step stays on the rook's rank or file. A diagonal step would also leave that edge; it is not used.
- Playing direction, for the rest of the game. Stored in memory. The instructions do not say what happens if the chosen cage later disappears. The remembered direction is still used.
- Halfmove clock. An assumption about the start, not a term the rules test.

These are defined once and used as defined: opposition, guarded, attacked, rank cage, file cage, half cage, depth, tightening, king approach square, moving toward a square.

"Opposite sides" is read strictly. A king on the rook's line is not on a side of that line.

"Our king guards" in 1.1 matches "Square guarded by our king". Later rules that omit the guard exception do not get one.

## Inferences

Each of these is used by `selector.py` and is not a sentence of the instructions.

1. Making a cage. A rook move makes a rank cage only by changing rank, and a file cage only by changing file, and only when that cage exists afterwards. Method choice. Wording point 1. Consequence: resuming 1.1 does not treat a shuffle along the current line as building that cage.

2. "If you can" is false when the described move does not exist, and later rules run. A condition that is already true, with an illegal named square, does not fall through. This follows the task prompt. The instruction sentence "use the first one that supplies a candidate" can be read the other way. Wording point 2.

3. Equal waiting distance. Both on-board squares are candidates. Method choice. Wording point 3.

4. Approach procedure off the board. The square is not located, so 2.R6 or 2.F6 does not apply. This happens when Black is beside the rook but the far side of the rook is off the board, for example the rook on rank 1 and Black on rank 2. Competing reading: the rule applies and the procedure has no square, so the position is a gap. Not implemented. The second location step, the sideways step, stays on the board for every file and rank.

5. 2.R4 and 2.F4 when the geometric move is legal and does not give check. The move is returned. The next decision gaps under rule 2.R4 or 2.F4. Inventing "continue with 2.R1" would complete a missing sentence. Method choice, and a gap rather than a fallback.

6. 2.R5 and 2.F5 when the geometric move does not give check. The move is still returned with the cage-branch token. The continuation after the dash is followed whenever the move is legal. This differs from inference 5. The check rules split their continuation into a mate sentence and another-rank sentence, both about a check. The trap rules have one continuation after the move. No sample position is cited for a non-checking 2.R5.

7. Inward is orthogonal along the waiting axis. Method choice. See Terms.

8. Check, checkmate, and stalemate of the commanded move come from python-chess. They classify the sentence that applies. They do not search for a different move. Legality of a named square is python-chess as well.

9. A stated mate that is not checkmate is still returned, with a note, and `expect` stays `mate`. A move with `expect` `reply` that checkmates or stalemates is still returned, with a DEEP RED note. The candidate is the one the wording names.

10. `one_move` True with several moves: all are returned, with a note. `one_move` True with no move: `options` empty and a note. That is the interface's report for a determined but empty set. A gap is used when the text does not determine the set.

11. Both phase-two directions are separate results, then merged. A gap is returned only when every alternative gaps. If one side ever gaped and the other had moves, the gap would be kept as a note, because one return cannot be both a gap and a move list. In the current rules 2.R7 and 2.F7 always apply, so a direction ends in moves or in an empty option list, not in that merge. No position is cited for the merge note.

12. Start memory is `None`. The first phase is recomputed from the board. Ordinary reading of "Start with the first phase."

13. The fifty-move claim and the halfmove clock do not add or remove moves. Castling rights, if a caller left them on despite the stated domain, are ignored. No rule refers to them, and no generated king move is a two-square castling move.

14. Wrong material, or Black to move, is outside the instructions. `decide` returns a gap named `material` or `turn`. Unrecognized memory is a gap named `memory`.

15. The far-edge map has no tie, as arithmetic on eight squares. Not a method choice.

16. Sorting UCI strings is presentation. The set of entries is the result.

## Findings

Instruction compliance is incomplete. The findings below are unresolved. The five games in `games.md` do reach checkmate. That is a separate fact about those lines. It is not success over all positions, and it does not close the findings.

On several positions below, `start_memory` selects a different rule from the rule that misbehaves. The bad line is the line under the memory the finding names. That memory is one the instructions tell the player to keep: a direction for the rest of the game, or a resume at 1.1. The sentences are not limited to positions that still have the matching cage.

The candidate in each line is returned. It is not replaced.

### A. Continuation mismatch (DEEP RED)

The reply sentence cannot be played, and the rule does not authorize the ending.

#### A1. 1.1 stalemates

- FEN: `8/8/8/8/8/8/2R5/k1K5 w - - 0 1`
- Memory: `('p1', '1.1')`
- Rule: 1.1
- Quote: "If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. ... Then after any Black move, proceed to phase two."
- Line: White king c1, rook c2, Black king a1. The permitted move is `c2b2`. Square b2 is next to Black and next to White, so the guard sentence allows it. The move builds a file cage of depth 2. It is stalemate. Black has no move, and phase two is not entered. Phase one's exit state is "a half cage", not checkmate, so the ending is not authorized there either.
- With memory `None` this position is phase zero and the permitted move is `c2c3`, rule 0.2, step 1.

#### A2. 1.2 checkmates

- FEN: `8/8/8/8/8/1R6/8/k1K5 w - - 0 1`
- Memory: `('p1', '1.1')`
- Rule: 1.2
- Quote: "If the rook is off the edge, move it to any edge square that Black's king does not attack - Then after any Black move, continue with 1.1."
- Line: White king c1, rook b3, Black king a1. Permitted moves are `b3a3`, `b3b8`, and `b3h3`. `b3a3` is checkmate. The reply required by 1.2 cannot be played. `b3b8` and `b3h3` leave Black a move. Phase one does not say checkmate in its exit state. A win does not supply the missing reply.
- With memory `None` the same position has a file cage. The permitted move is `b3a3` under 2.F4, with `expect` `mate`, and that mate is checkmate. The continuation failure is the 1.2 reading of the move.

The same resume also stalemates on `8/8/8/8/8/8/1R6/k1K5 w - - 0 1`, memory `('p1', '1.1')`. Rule 1.2 returns `b2b8` and `b2h2`. `b2h2` is stalemate. The quote is the same 1.2 sentence.

#### A3. 2.R3 and 2.F3 stalemate

- FEN: `8/8/8/8/8/8/1R6/k1K5 w - - 0 1`
- Memory: `('p2', 'rank', '2.R1')`
- Rule: 2.R3
- Quote: "If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1."
- Line: White king c1, rook b2, Black king a1. Black attacks the rook. The far edge file from the a-file is the h-file. `b2h2` is stalemate. There is no Black move after which to continue with 2.R1. Phase two's exit is checkmate, and this ending is stalemate, so the exit state does not authorize it.

The same quote, with the file or rank mirrors, gives the same stalemate:

| FEN | Memory | Move | Rule |
| --- | --- | --- | --- |
| `8/8/8/8/8/8/6R1/5K1k w - - 0 1` | `('p2', 'rank', '2.R1')` | `g2a2` | 2.R3 |
| `k1K5/1R6/8/8/8/8/8/8 w - - 0 1` | `('p2', 'rank', '2.R1')` | `b7h7` | 2.R3 |
| `5K1k/6R1/8/8/8/8/8/8 w - - 0 1` | `('p2', 'rank', '2.R1')` | `g7a7` | 2.R3 |
| `8/8/8/8/8/K7/1R6/k7 w - - 0 1` | `('p2', 'file', '2.F1')` | `b2b8` | 2.F3 |
| `8/8/8/8/8/7K/6R1/7k w - - 0 1` | `('p2', 'file', '2.F1')` | `g2g8` | 2.F3 |
| `k7/1R6/K7/8/8/8/8/8 w - - 0 1` | `('p2', 'file', '2.F1')` | `b7b1` | 2.F3 |
| `7k/6R1/7K/8/8/8/8/8 w - - 0 1` | `('p2', 'file', '2.F1')` | `g7g1` | 2.F3 |

2.F3's quote is: "If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge rank farthest from Black's king's rank - Then after any Black move, continue with 2.F1."

With memory `None`, the first of the rank positions is phase zero (`b2b3`, rule 0.2). The first of the file positions is phase zero (`b2c2`, rule 0.1). The stalemate is what the remembered direction plays.

### B. Stated mate that is not checkmate

#### B1. "A check on rank 1 or rank 8 is mate."

- FEN: `8/8/8/8/1R6/8/8/k1K5 w - - 0 1`
- Memory: `('p2', 'rank', '2.R1')`
- Rule: 2.R4
- Quote: "If the kings stand in opposition, move the rook onto Black's king's rank to check. A check on rank 1 or rank 8 is mate."
- Line: White king c1, rook b4, Black king a1. The kings stand in opposition on rank 1. `b4b1` checks. Square a2 is legal for Black. The result is check. `expect` remains `mate`, and the move is kept.
- There is no rank cage. With memory `None` a file cage exists, and the permitted move is `b4a4` under 2.F4, which is checkmate. The false claim is the rank-play reading of the edge sentence.
- A position where the same sentence is true: `8/8/8/8/8/K7/2R5/k7 w - - 0 1`, memory `None`. Rule 2.R4 plays `c2c1`. White king a3, rook c2, Black king a1. That is checkmate. The sentence is not true in every position it describes.

#### B2. "A check on the a-file or h-file is mate."

- FEN: `8/8/8/8/8/K7/3R4/k7 w - - 0 1`
- Memory: `('p2', 'file', '2.F1')`
- Rule: 2.F4
- Quote: "If the kings stand in opposition, move the rook onto Black's king's file to check. A check on the a-file or h-file is mate."
- Line: White king a3, rook d2, Black king a1. The kings stand in opposition on the a-file. `d2a2` checks. Square b1 is legal for Black. The result is check.
- There is no file cage. A rank cage does exist, so memory `None` selects rank play rather than this move.

### C. A starred rule supplies none, or several

#### C1. 0.1 step 2 supplies two moves

- FEN: `8/8/8/8/2RK1k2/8/8/8 w - - 0 1`
- Memory: `('man', '0.1', 2)`
- Rule: 0.1, step 2
- Quote: "After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead."
- Line: White king d4, rook c4, Black king f4. The rook and Black are on the same rank, so c5 and c3 are equally far. Both stay on the board. The selector returns `c4c5` and `c4c3`, each with `one_move` True. The `*` claim is false for this position. Both moves are legal; the White king on d4 blocks the c4–f4 line, so the position is legal. Wording point 3.

#### C2. 2.R4 applies and supplies no move

- FEN: `8/8/8/8/8/8/8/k1KR4 w - - 0 1`
- Memory: `('p2', 'rank', '2.R1')`
- Rule: 2.R4
- Quote: "If the kings stand in opposition, move the rook onto Black's king's rank to check."
- Line: White king c1, rook d1, Black king a1. The kings stand in opposition. The rook is already on Black's rank, so the named move does not exist. 2.R5 is not tried. The result is `options` empty.
- With memory `None` the permitted move is `d1h1`, rule 1.3.

#### C3. 2.R7 applies and supplies no move

- FEN: `8/8/8/8/8/8/8/k5KR w - - 0 1`
- Memory: `('p2', 'rank', '2.R1')`
- Rule: 2.R7
- Quote: "Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead."
- Line: White king g1, rook h1, Black king a1. The far file from the a-file is the h-file. The rook is already there. One square inward is g1, which holds the White king. The move is illegal. The result is `options` empty. The guarantee that a rule whose condition holds supplies a move is false here. 2.R7 has no "If", and it was reached, so its condition holds.
- With memory `None` the permitted move is `h1h8`, rule 1.4.

### D. Missing instruction

#### D1. Phase two with neither cage

- FEN: `8/8/8/8/3R4/4k3/8/4K3 w - - 0 1`
- Memory: `('p2',)`
- Rule: `Select rank or file`
- Quote: "Otherwise, both half cages exist: choose either direction."
- Line: White king e1, rook d4, Black king e3. The kings are on the same side of the rook's rank and on the same side of the rook's file. The three direction bullets do not say what to do when neither cage exists. The result is `{'gap': 'Select rank or file', ...}`. No direction was invented.
- With memory `None` there is no half cage, so phase one applies and the permitted move is `d4d2`, rule 1.1. The gap is what happens if phase two is entered anyway. Rule 1.1 does tell White to proceed to phase two after Black's reply. If that reply ever left neither cage, the next decision would be this gap. The games below do not contain that reply.

#### D2. 2.R4's move does not give check

- FEN: `R7/8/8/8/2K1k3/8/8/8 w - - 0 1`
- Memory: `('p2', 'rank', '2.R1')`
- Rule: 2.R4
- Quote: "If the kings stand in opposition, move the rook onto Black's king's rank to check. A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."
- Line: White king d4, rook a8, Black king f4. The kings stand in opposition. `a8a4` is legal. The White king on d4 stands between the rook and Black, so the move does not check. Rank 4 is not a mate rank, and the continue sentence is about a check on another rank. Neither sentence applies. The selector returns `a8a4` with an unspecified token. After Black plays `e4f5`, the memory is that token and the next decision is a gap named `2.R4`. Continuing with 2.R1 was not added.
- With memory `None` the permitted move is `a8d8`, rule 1.1.

### E. Competing readings that were not implemented

- Fall through whenever a rule has no legal move, including when its "If" is true. Rejected. Wording point 2. Findings C2 and C3 are where it would have changed the result.
- A shuffle along an existing cage counts as making that cage. Rejected. Wording point 1.
- When the waiting distances are equal, return a gap instead of both moves. Not implemented. Both moves are candidates. Finding C1.
- When the approach square's first step leaves the board, return a gap at 2.R6 or 2.F6. Not implemented. Inference 4.
- Compare rank-cage depth with file-cage depth and keep only the smaller kind. The words "even when their depths differ" say either kind may be chosen. Both are returned.

## Main wording points

Three points changed the candidate set or forced a gap. The mate sentences in findings B1 and B2 were clear. They are claims about the position, and they are sometimes false. They are not a third reading of an unclear phrase.

### 1. What it is to make a half cage

Quote: "make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ."

Chosen reading: the rook makes a rank cage by changing rank onto a square where a rank cage exists, and makes a file cage by changing file onto a square where a file cage exists. The smallest depth of each kind is a candidate. Both kinds are returned, including when the depths differ.

Another reading would also keep a move that stays on the rook's current rank or file and leaves an existing cage in place. Resuming 1.1 would then list many shuffles whenever a cage was already there. The singular "the smallest rank cage" fits one destination rank, and rook geometry gives one square on that rank. It does not by itself say that a non-move along the rank creates the cage.

A further reading, one move overall, the smaller depth of either kind, is set aside by "even when their depths differ."

### 2. A condition that holds, and a move that is not legal

Quote from the instructions: "use the first one that supplies a candidate."

Quote from the task prompt: do not fall through when a rule's condition holds but supplies no move.

Chosen reading: "If you can" and "If the rook can" are false when no described move exists, and the next rule runs. Any other rule that has been reached, and whose "If" is true, has applied. An empty legal set stops there. This is why 2.R4 already on Black's rank, and 2.R7 with the inward square occupied, return no move.

The other reading treats "supplies a candidate" as permission to skip those rules and play 2.R5 or whatever comes next. That would hide the empty starred rules and would invent a later move the earlier rule already commanded. The two supplied documents disagree. The task prompt is the one that forbids the fallback, so the empty result stands.

On positions that still have the cage the commanded square was usually legal in the games below. The two readings come apart when the remembered direction is used without that cage, as in findings C2 and C3.

### 3. "Farther", when the distances are equal

Quote: "move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead."

The off-board flip is clear when one direction is farther and that square is off the board. When the rook is already on Black's rank, each neighbour is one square away. Neither is farther. The flip sentence does not choose between them.

Chosen reading: both on-board squares are the moves the distance comparison allows, so both are returned. The `*` mark is then wrong for that position. Finding C1.

Another reading: the instruction does not determine a move, and the result should be a gap. That was not implemented. "If it supplies several candidates, any may be chosen" fits two equal squares better than a gap does. A player who picks one of them is doing what that sentence allows. A program that drops one of them is not.
