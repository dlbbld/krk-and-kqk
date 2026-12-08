# Reading: KQK knight follow

This is a first reading of `instructions.md`. The playing method is implemented in `kqk_knight_follow.py`. python-chess supplies legal moves and terminal detection. It does not choose moves.

Run:

```
python3 kqk_knight_follow.py selftest
python3 kqk_knight_follow.py position '<FEN>' ['enter:0'|'resume:3.1']
python3 kqk_knight_follow.py play '<FEN>' --black flee --max 50
python3 kqk_knight_follow.py games
```

`selftest` passed in this task. The five games in `games.md` each ended in checkmate, and the audit on those lines recorded no finding. That is a chess result for five chosen lines and one White tie-break. It is not a result for every defence or every tied choice. The opening sentence of the instructions, “Following the instructions leads to checkmate within 50 White moves, whichever permitted moves White chooses and however Black replies,” is a claim. This stage does not test it over all positions.

Instruction compliance is separate. Full compliance is not claimed. Starred rules 3.1 and 3.2 supply several moves or no move in positions where their conditions hold. Competing readings remain for rule 2.2, for the straight step in rule 4.1, for the phase-two exit sentence, and for a missing cage on an “if you can keep” rule. The local checks below are partial.

## Rule account

### How a decision is made

Quoted control text:

- “Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check.”
- “When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate.”
- “On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen.”
- “The instructions guarantee that a rule whose condition holds supplies at least one move. They also guarantee that, whenever you enter a phase or resume checking at the rule you are referred to, one pass through the applicable rules supplies a move.”
- “An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player.”
- “Exit state describes the position in which a phase is left: after Black's reply to the phase's last White move, or immediately after that White move if it delivers the phase's prescribed checkmate. A phase that can end the game says so in its exit state. It adds no check for the player.”
- Note: “Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it.”
- “Each rule begins with a bold heading that describes its purpose. The heading adds no instruction.”
- “Text introduced by **Note** provides explanation outside the playing instructions.”

Memory is one pointer: enter phase N, or resume at a named rule. The cage corner, knight distance, and target cage are derived again from the position. They are not stored. A continuation that says “proceed to phase N” stores “enter phase N”. The next White turn then checks that entry and cascades forward. A continuation that says “continue with X.Y” stores “resume at X.Y” and does not recheck the phase entry.

“If you can …” is the rule’s condition. When that ability is absent, the rule does not apply and the next rule is checked. A condition that is true for another reason, or a rule with no “if”, and then zero legal moves of the kind the sentence describes, returns `instruction-gap:<rule>`. The game stops. A later rule is not played. The program can print what the next rule would have allowed. That preview is labelled as not played.

If several candidates match the wording, all are returned. The games use the lexicographically smallest UCI string as a harness tie-break. That tie-break is not a method rule.

Starred rules are 0.1, 3.1, 3.2, 3.3, 4.1, and 4.2. The mark is recorded and tested. It does not delete a second move the wording allows, and it does not invent a move when the wording allows none.

Only 0.1 and 4.2 say “This is mate.” Their continuation is terminal. Every other rule’s continuation requires a Black reply. A White move that ends the game under one of those other rules is a deep-red finding, and the candidate is kept. Checkmate on 0.1 or 4.2 matches the written sentence. A 0.1 or 4.2 move that is not checkmate is a mate-claim finding.

The exit sentence is checked when the next memory actually leaves the phase. It is not a filter on candidates.

Domain: the method is stated for a legal White-to-move position of White king, White queen, and Black king. Anything else returns `instruction-gap:position` before the phases.

### Definitions the rules use

Guarded by our king, and attacked by Black’s king: “A square next to our king, including diagonally,” and the same for Black’s king. Implemented as Chebyshev distance 1, excluding the square itself.

Free corner: “An unoccupied board corner.”

Knight distance: “Our queen is at knight distance from Black's king when a knight on our queen's square would attack Black's king.” A queen on such a square does not attack the enemy king, so those destinations are not adjacent to the Black king.

Quarter cage: the closed rectangle whose opposite corners are the queen and a board corner, when Black’s king is in that block and off the queen’s rank and file, and the White king is outside the whole block. The block’s board corner is the cage corner. A rectangle with the queen and the corner on the same rank or file has no interior square off both the queen’s rank and file, so it is not a cage. A queen in a corner makes the opposite corner the whole board, and the White king cannot be outside it, so a queen in a corner never yields a quarter cage.

The four open quadrants are disjoint, so a position has at most one quarter cage. The code still treats a count other than one as undetermined when a rule says “the” cage or “the same” corner.

Valid quarter cage: a quarter cage “in which the queen is neither diagonally next to its corner nor a knight's move from its corner.” The note about 2×3 stalemate and 2×2 check is outside the playing instructions and does not add a filter.

Queen cage lock squares, support mating square, and mating square are the table:

| Corner | Lock squares | Support | Mating |
| --- | --- | --- | --- |
| a8 | d7, b5 | c6 | b7 |
| h8 | e7, g5 | f6 | g7 |
| a1 | d2, b4 | c3 | b2 |
| h1 | e2, g4 | f3 | g2 |

Target cage: “A valid quarter cage with our queen on a queen cage lock square of its quarter cage corner.” Lock squares are distinct, so there is at most one target cage. The code still gaps if a phase-four rule sees a count other than one.

King-free edge line: “One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it. Each line includes its two corner squares.” A square is on a king-free edge line when at least one of those lines contains it. A corner belongs to two lines. The note says a king on the other edge through a corner does not affect the chosen line.

### Phase zero: corner mate

Entry: “Black's king is in a corner, our king guards the square diagonally next to that corner, and the queen can move to that square.”

Exit: “checkmate.”

This phase is checked first, including when a valid cage or a target cage is already present.

**0.1 Corner mate.** (*) Exactly-one claim.

“Move the queen to the square diagonally next to the corner of Black's king. This is mate.”

The square is the mating square of that corner: b7, g7, b2, or g2. One destination, so the wording yields one move when the queen can move there, and none when she cannot. Phase entry already requires that she can. Continuation: terminal. Choice: none.

### Phase one: build a valid quarter cage

Entry: “there is no valid quarter cage.”

Exit: “a valid quarter cage.”

**1.1 Build a valid quarter cage.** Choice.

“If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it - Then after any Black move, proceed to phase two.”

Candidates: every legal queen move to a guarded square or a square not attacked by Black’s king, after which at least one valid quarter cage exists. Ties: any may be chosen. If no such move exists, the “if” is false and the rule is skipped. Memory set: enter phase 2. Phase 2’s entry is checked at the next White turn.

**1.2 Reach a king-free edge line.** Choice.

“If the queen is neither in a corner nor on a king-free edge line, move it to any king-free edge line, to a square not attacked by Black's king, including a corner - Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1.”

The condition is the queen’s location. An outer line that contains a king is not king-free. In Game 2 the queen is on a4 and both kings are on the a-file, so 1.2 applies. Candidates: every legal queen move to a square on a king-free edge line, not attacked by Black’s king. Corners of those lines are included under that same attack filter. If the condition is true and no such move exists, the result is `instruction-gap:1.2`. Memory set after Black: enter phase 2 if a valid cage exists, otherwise resume at 1.1.

**1.3 Reach a corner.** Choice. Unconditional once reached.

“Move the queen to any free corner not attacked by Black's king - Then after any Black move, continue with 1.1.”

Candidates: every legal queen move to an empty corner not attacked by Black’s king. Zero such moves: `instruction-gap:1.3`. Memory set: resume at 1.1.

### Phase two: establish knight distance

Entry: “there is a valid quarter cage, there is no target cage, and the queen is not at knight distance.”

Exit: “a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance.”

The exit grammar is recorded under Findings. It does not change which moves are legal candidates.

**2.1 Move to knight distance.** Choice.

“If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then after any Black move, proceed to phase three.”

Candidates: every legal queen move to knight distance from the Black king that leaves a valid cage with the current corner. If there is no cage to keep, the “if you can” is false and the rule is skipped. A competing reading is recorded under Findings. If several cages exist, the corner is undetermined and the result is `instruction-gap:2.1`. Ties: any may be chosen. Memory set: enter phase 3.

**2.2 Move to an adjacent rank or file.** Choice. Unconditional once reached.

“Move the queen to a rank or file next to that of Black's king, to a square guarded by our king or a square not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner - Then after any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1.”

Implemented candidate set: every legal queen move to a square on a rank adjacent to the Black king’s rank, or on a file adjacent to the Black king’s file, that is guarded or not attacked, and that keeps the same corner. The whole lines are used, on the same pattern as 1.2’s “move it to any king-free edge line, to a square …”. Zero such moves, or a cage count other than one: `instruction-gap:2.2`. Memory set after Black: enter phase 3 if the queen is then at knight distance, otherwise resume at 2.1.

The narrow reading, only squares next to the king, is wording point 2.

### Phase three: follow at knight distance until the target cage is reached

Entry: “there is no target cage.”

Exit: “the target cage.”

The entry does not itself require a cage or knight distance. On a fresh start the earlier phases are skipped only when a valid cage exists and the queen is already at knight distance, because phase 1 fails when a valid cage exists and phase 2 fails when a target exists or the queen is at knight distance. A later “continue with 3.1” does not recheck that.

**3.1 Corner finish.** (*) Exactly-one claim.

“If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1.”

Candidates: every legal queen move to either table lock of that corner. The note is not a filter: “In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage.” If the king is in a corner and neither lock is a legal queen move, the result is `instruction-gap:3.1`. The next rule is not played. Memory set: resume at 4.1.

The five games reached 3.1 twice (Game 4 `c5b5`, Game 5 `d6d7`). Each of those decisions had one candidate, and the position after the move was a target cage. The note was not falsified on those two arrivals. It is false as a claim about every legal position with the Black king in a corner. Counts and the full list are under Findings.

**3.2 Invert from edge rank.** (*) Exactly-one claim.

“If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1.”

Edge rank is read as rank 1 or rank 8. For every queen square and every Black-king square at knight distance, with the queen on rank 1 or 8, there is exactly one other knight square on that file, and it is on the board. The candidate is that square when the queen can legally move there. If the condition holds and the move is illegal, the result is `instruction-gap:3.2`. Memory set: resume at 3.1. The move need not keep the cage corner.

A queen in a corner stands on an edge rank and on an edge file. Rule 3.2 is checked before 3.3.

**3.3 Invert from edge file.** (*) Exactly-one claim.

“If the queen stands on an edge file and the queen is at knight distance, move the queen along its rank to knight distance from Black's king - Then after any Black move, continue with 3.1.”

Edge file is read as the a-file or the h-file. The same geometry check gives exactly one other knight square on that rank. Zero legal moves under a true condition: `instruction-gap:3.3`. Memory set: resume at 3.1. Game 5’s `a6e6` changes the cage corner from h8 to a8. The rule does not say to keep the corner.

**3.4 Follow.** Choice.

“If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance) - Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1.”

“Also if the queen is already at knight distance” keeps the rule available. It does not allow a null move. Candidates: every legal queen move to knight distance that keeps the same corner. For corner a8 the squares that stay in that quadrant are the two knight offsets down and to the right of the Black king, and the other corners are symmetric, so the follow pulls the queen toward the cage. Each candidate carries its own continuation, fixed from the position after that White move and before Black replies: resume at 4.1 if a target cage exists after the move, otherwise resume at 3.1. No cage to keep: the “if you can” is false and the rule is skipped. Several cages: `instruction-gap:3.4`.

**3.5 King waiting move.** Choice. Unconditional once reached.

“Move our king to any square outside the valid quarter cage - Then after any Black move, continue with 3.1.”

Candidates: every legal king move, one square by the ordinary king move, whose destination is outside the closed cage rectangle. Zero cages or several cages: `instruction-gap:3.5`, because “the valid quarter cage” is undetermined. Zero legal outside squares: `instruction-gap:3.5`. Memory set: resume at 3.1.

### Phase four: mate

Entry: “the target cage is present.”

Intro: “Use the support mating square and mating square of the target cage.”

Exit: “checkmate.”

**4.1 Reach the support mating square.** (*) Exactly-one claim.

“If our king is not on the support mating square, move it one square. If our king shares the support mating square's rank or file, step along that line towards it. Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage. Then after any Black move, continue with 4.1.”

If the target-cage count is not one, the support square is undefined and the result is `instruction-gap:4.1` before the “if”. If the king is already on the support square, the rule does not apply. Otherwise the prescribed squares are:

- same rank or file as the support square: one step along that line toward it;
- otherwise the one-square diagonal step toward it;
- if that diagonal square lies in the closed cage rectangle: each one-square orthogonal step toward the support square that stays outside the rectangle.

The same-line bullet does not say “staying outside”, and that filter is not added. An illegal diagonal step that does not enter the cage is a gap. It is not replaced by an orthogonal step. If the condition is true and no prescribed step is legal, the result is `instruction-gap:4.1`. Both outside orthogonal steps are returned when both exist. Ties: any may be chosen. Memory set: resume at 4.1.

On the family of legal target cages checked below, both outside steps never occurred together, and 4.1 never returned two moves. The code still returns every prescribed step.

**4.2 Mate.** (*) Exactly-one claim.

“Move the queen to the mating square. This is mate.”

One table square of the target corner. Missing target: `instruction-gap:4.2`. Queen cannot move there: `instruction-gap:4.2`. Continuation: terminal.

### Arrival, occupation, ties, and Black’s reply

These are the cases the five games were chosen to show. Move-by-move FENs are in `games.md`.

- Already a cage at phase zero. Game 1 starts with a valid a8 cage (queen on b2, not a lock, not knight distance) and phase 0 still applies. `b2b7` is mate. There is no Black reply.
- Already a target cage when a referred phase’s entry fails. Game 2, White move 3, rule 2.2 plays `g2d2`. The queen lands on lock d2 of corner a1, so the target cage exists before Black moves. Black’s Kb1 creates knight distance and keeps the cage. The recorded memory for White move 4 is “enter phase 3”. Phase 3’s entry fails because a target cage is present, and the how-to cascade enters phase 4. The move played is 4.1 `a3b3`. Rule 2.2 does not itself name phase 4. Phase 3 is never entered, so its exit is not in play. Phase 2’s exit holds under the reading that both “in which” clauses still require a valid cage. The later 4.2 mate has the Black king on b1, not in a corner.
- Arrival on the target by the follow, not by 3.1. Game 3, White move 12, `d7e7` by 3.4. e7 is a lock of h8. That candidate’s continuation is resume at 4.1. The other follow squares in the previous tie, d7 and e6, are not h8 locks, and both of those candidates continue at 3.1.
- Arrival by 3.1 after Black steps into the corner. Game 4 starts with the Black king on b7. Black’s Ka8 is what makes 3.1 apply. `c5b5` is the only legal lock move and creates the target cage. The next king move, `d5c6`, lands on the support square.
- A goal reached by Black’s reply. Game 2: Kb1 makes the queen on d2 stand at knight distance, so 2.2’s conditional enters phase 3, which then cascades as above. Game 4: Ka8 is the corner 3.1 asks for.
- Tied choices returned in full. Game 2 move 1 has three 1.2 moves and move 3 has four 2.2 moves. Game 3 moves 1, 2, and 11 have two moves. Game 4 move 1 has five 3.5 moves. Game 5 move 1 has six 1.1 moves. The harness plays the smallest UCI string and lists the others.
- Corner change under 3.3. Game 5 `a6e6` leaves the h8 cage and the next position has an a8 cage. Follow and 3.1 then use a8.

## Terms

- **Build.** Not defined. Used in 1.1, “can build a valid quarter cage.” Read as: after the queen move, at least one valid quarter cage exists.
- **Keeping a valid quarter cage with the same quarter cage corner.** Not given a separate definition. Read as: after the move, a valid cage with that same corner exists.
- **Edge rank, edge file.** Those two names are not in the definitions. The edges section names rank 1, rank 8, the a-file, and the h-file. Edge rank is read as rank 1 or 8. Edge file is read as the a-file or the h-file. This was clear from that list. It is not one of the three wording points.
- **On a king-free edge line.** Defined for a line. Used of the queen and of a destination square. A square is on such a line when one of its outer lines is king-free. For a corner, either of its two lines is enough.
- **Guards.** The entry of phase zero uses the verb. The definition is “Square guarded by our king.” Read as the same relation.
- **At knight distance**, of a destination. The definition is about the queen and the Black king. Rules 2.1, 3.2, 3.3, and 3.4 use it of the square the queen moves to. Read the same way: a knight on the destination would attack the Black king.
- **Enter the cage.** Rule 4.1. Read as: the diagonal destination is in the closed rectangle, the block “including both” opposite corners.
- **After Black's move** (rule 1.2 only) and **after any Black move** (the other continuations). Both are implemented as: wait for Black’s reply, then take the stated branch. No difference in who may move, or in which reply counts, was taken from the wording. This was not a decision that changed candidates.
- **Free corner.** Defined, and used in 1.3 in that sense: unoccupied.
- **This is mate.** Used by 0.1 and 4.2. Read as a claim that the move is checkmate, with no Black continuation. Tested on the positions below. It does not cancel a non-mate, and it is not copied onto rules that ask for a Black reply.
- **The valid quarter cage, the same quarter cage corner, the target cage, the support mating square, the mating square.** These presuppose one cage. Zero or several is an undefined lookup when the rule has already been reached and is not an “if you can keep” skip. See Inferences.

## Inferences

Ordinary chess mechanics, through python-chess `legal_moves` and terminal tests:

- A queen move needs a clear path, must not land on the White king, and must not capture the Black king.
- A king move is one square and must not adjoin the Black king.
- The position must already be legal. Adjacent kings are rejected at the domain check.
- There is no pin against a lone king. The legal-move generator is still the filter.
- Checkmate, stalemate, and insufficient material are chess facts. The halfmove clock and threefold repetition are not used to choose a move. The sample harness stops at 50 White moves, or at the third repeat of the same piece placement and method memory, and records that the 50-move claim was not met on that line. It does not add an anti-draw rule.
- The queen may move to a square attacked by the Black king unless the rule itself forbids it. Rules 1.1 and 2.2 allow a guarded square or an unattacked square. Rules 1.2 and 1.3 allow only an unattacked square. Knight-distance destinations are not adjacent to the Black king. The two lock squares of a corner are not adjacent to that corner.

Method choices and non-inventions:

- “If you can” false means skip. A true condition, or an unconditional rule, with zero matching legal moves means `instruction-gap`, with no fall-through. This is wording point 3.
- Zero valid cages on 2.1 or 3.4 (“if you can … keeping”) is treated as “you cannot,” so the rule is skipped. Competing reading: the corner lookup is undefined, so gap immediately. Not implemented.
- Zero cages on unconditional 2.2, 3.5, 4.1, or 4.2, or more than one cage on any of those rules or on 2.1 and 3.4, is `instruction-gap`. The at-most-one argument is a reason to expect this gap to be rare. It is not a substitute for the gap.
- “Any square outside the valid quarter cage” for the king is a one-square king move. The king is not teleported to an arbitrary outside square.
- Rule 4.1’s same-line step does not add “stay outside.” The diagonal exception is the only place that sentence says to stay outside, and it applies only when the diagonal step would enter.
- Notes and the (*) mark do not add or remove candidates.
- No anti-stalemate filter, no “do not sacrifice the queen” filter, and no mate-only filter were added, except the terminal label on 0.1 and 4.2.
- No recapture rule was added. If a king move left the queen en prise and Black captured her, the next position would leave the KQ-versus-K domain and return `instruction-gap:position`. That capture was not seen in the five games, the 2,500 one-ply sample, or the target-cage family.
- The harness tie-break and the Black reply policies are not method rules. They are described in `games.md`.
- Phase-two exit check uses the reading that both “in which” clauses still require a valid quarter cage. The other attachment of “or” is unresolved as a description. It was not used to accept or reject a move.

## Findings

### Deep red

No deep-red continuation mismatch was found in the checks that were run.

The audit classifies every candidate of every decision, not only the move the harness plays. A candidate whose continuation requires a Black reply, and whose move is checkmate, stalemate, insufficient material, or a seventy-five-move draw, would be reported with FEN, memory, rule, quotation, and the line. None appeared in:

- the five games, at every visited decision;
- every legal target-cage position (896 positions);
- 400 random legal one-ply positions, seed 1;
- 2,500 random legal one-ply positions, seed 2 (4,293 attempts to obtain 2,500 legal positions).

In that same material, every 0.1 and 4.2 candidate that occurred was checkmate. Absence from these samples is not a proof that rules 1.1, 1.2, 1.3, 2.1, 2.2, 3.1, 3.2, 3.3, 3.4, or 3.5 can never end the game. Those rules still demand a Black reply, and a later exhaustive search could find one.

### Starred rules with several moves or none

**3.1, several moves.** The rule was applied by itself to every legal White-to-move KQ-versus-K position with the Black king in a corner. 444 positions return both lock squares. The (*) sentence says an instruction marked (*) “allows exactly one move when it applies,” and “adds no check for the player.” Both moves are kept.

Representative, memory `resume at 3.1`:

- FEN `k7/8/2K5/3Q4/8/8/8/8 w - - 0 1`
- Rule 3.1. Quote: “If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1.”
- Line: the wording returns `d5b5` and `d5d7`. After `d5b5` the position is `k7/8/2K5/1Q6/8/8/8/8 b - - 1 1` and it is a target cage. After `d5d7` the position is `k7/3Q4/2K5/8/8/8/8/8 b - - 1 1` and it is a target cage. Neither move ends the game, so the Black continuation can be carried out. The note’s “exactly one” is false here.
- The same FEN at phase entry is not 3.1. Phase 0 fails because the queen cannot move to b7 (the king on c6 blocks the diagonal). There is no valid quarter cage, because the White king is inside the would-be block. Rule 1.1 returns four moves: `d5b3`, `d5b5`, `d5d7`, `d5f7`. The two lock moves are among them. Their continuation is enter phase 2, and a target cage then fails phase 2 and phase 3 and reaches phase 4.

The other 443 positions are listed in `star-positions.md`.

**3.1, condition true and zero moves.** The same scan found 3,744 legal positions. Representative, memory `resume at 3.1`:

- FEN `k7/8/8/8/8/8/4K3/2Q5 w - - 0 1` (queen c1, White king e2, Black king a8)
- Rule 3.1. Same quotation as above.
- Line: neither d7 nor b5 is a legal queen move. Result: `instruction-gap:3.1`. A fall-through would use 3.5 and allow `e2d1`, `e2d2`, `e2d3`, `e2e1`, `e2e3`, `e2f1`, `e2f2`, `e2f3`. Those moves are not played.
- The same FEN at phase entry is rule 2.2, with `c1b1` and `c1b2`. Under the flee policy and under the corner policy the harness mates in 7 White moves by 4.2 (`Qb1`, `Qb5`, then `Kd3`, `Kc4`, `Kc5`, `Kc6`, `Qb7#`), with no finding and without resuming at 3.1. That line is a check, not one of the five games.

The other 3,743 positions are listed in `star-positions.md`. No count of “exactly one” 3.1 positions is stated, because that remainder was not the quantity stored. These 444 and 3,744 positions were not filtered by whether the method can reach them. Unreachability is not claimed.

**3.2, condition true and zero moves.** Geometry never produces two squares: for every edge queen at knight distance from a Black king there is exactly one other knight square on the file (3.2) or on the rank (3.3). Several legal invert moves therefore do not arise from the geometry.

A zero does arise when that square is illegal. Memory `resume at 3.2`:

- FEN `Q7/8/1k6/8/K7/8/8/8 w - - 0 1` (queen a8, Black king b6, White king a4)
- Rule 3.2. Quote: “If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1.”
- Line: the only other knight square on the a-file is a4, occupied by the White king. Result: `instruction-gap:3.2`. A fall-through would use 3.3 and allow `a8c8`. That move is not played.
- A fresh phase entry of this FEN is phase 1, not 3.2. The queen is in a corner, so there is no quarter cage. Rule 1.1 returns `a8a5` and `a8d5`.

The nearby FEN `8/8/1k6/8/K7/8/8/Q7 w - - 0 1` is the queen on a1, not a8. Resuming at 3.2 there skips 3.2 and 3.3 because the queen is not at knight distance, skips 3.4 because there is no cage, and gaps at 3.5 with zero cages. It is not a 3.2 example.

**0.1, 3.3, 4.1, 4.2.** 0.1 and 4.2 each name one square, so the wording cannot return two moves. 3.3 has the same one-square geometry as 3.2. In the legal target-cage family, 4.1 returned one legal move in all 864 positions it decided, and 4.2 returned one mating move in all 8 positions it decided. That family is not every KQK position. A 4.1 or 4.2 call with no target cage, or with more than one, gaps because the table square is undefined. No second target cage appeared in a 200-position random sample of piece placements (seed 0), which is consistent with the quadrant argument and is not a census.

### Phase four family

Every legal position that is a target cage was enumerated: queen on a lock square of a corner, Black king and White king on the other squares, position legal, and the target-cage test accepting that corner. 896 positions.

- 24 are decided by 0.1. All 24 are checkmate. Phase 0 is checked first, and its entry holds. Example: `k7/3Q4/2K5/8/8/8/8/8 w - - 0 1` (queen d7, king c6, Black king a8) plays `d7b7` by 0.1. Rule 4.2 names the same square. The position with the Black king on b8, `1k6/3Q4/2K5/8/8/8/8/8 w - - 0 1`, is not phase 0. The king is already on c6, and 4.2 plays `d7b7` mate.
- 864 are decided by 4.1. Gaps: 0. Several moves: 0. Candidates that end the game: 0.
- 8 are decided by 4.2. Each has one move, and each is checkmate.

Among legal target cages where the White king is not already on the support square: a same-line step that lands inside the cage occurred in 0 positions. The diagonal step lands inside the cage in 16 positions. In all 16, exactly one of the two orthogonal steps stays outside the block. Both-outside: 0. Zero-outside: 0. The reading that returns every outside straight step and a reading that asks the player to pick one step therefore give the same move on this family. The code does not hard-code that uniqueness.

### Other readings that stay open

**2.2, whole line or squares next to the king.** Implemented: the whole adjacent rank or the whole adjacent file. Recorded as wording point 2. On Game 2’s third move, FEN `8/8/8/8/8/K7/6Q1/k7 w - - 4 3`, the wide reading returns `g2d2`, `g2e2`, `g2f2`, and `g2h2`. None of those squares is next to a1. The narrow reading would return no move and stop with `instruction-gap:2.2`. The implemented line mates on White move 6.

**4.1, two outside straight steps.** Implemented: return both when both stay outside and both are legal. On the target-cage family the two readings do not diverge. The wording is still underdetermined for a position outside that family. Recorded as wording point 1.

**Phase-two exit.** “a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance.” Implemented check: both clauses still require a valid cage, and “the queen’s last move went to knight distance” is true only when the moved piece was the queen. The other reading attaches the second clause without a cage. No phase-two exit finding occurred in the five games. Move choice does not use this sentence.

**“If you can keep” with zero cages.** Implemented: skip 2.1 or 3.4. Competing reading: gap at once, as an undefined corner. The skip is what lets a fresh resume at 3.2 with no cage fall through the “if you can” rules and gap at unconditional 3.5, as in the a1 example above.

**Guarantee versus first candidate.** The how-to says to use the first rule that supplies a candidate, and also guarantees that a true condition supplies a move. When the guarantee fails, the implemented reading stops with a labelled gap. The competing reading treats “supplies a candidate” as permission to skip a rule that supplies none. Concrete divergence: the 3.1 and 3.2 gaps above. Recorded as wording point 3.

**Phase entry cascade.** This is the written how-to, not a repaired gap. Game 2 move 4 is the example. A reading that forced a phase-3 rule after “proceed to phase three” even though a target cage exists would ignore “If it does not hold, proceed to the next phase.”

### Partial one-ply sample

Seed 2, 2,500 legal positions, fresh entry, one White decision only:

| First rule | Count |
| --- | --- |
| 1.1 | 1316 |
| 2.1 | 781 |
| 2.2 | 185 |
| 3.4 | 145 |
| 3.2 | 19 |
| 3.3 | 17 |
| 4.1 | 14 |
| 3.5 | 10 |
| 1.3 | 6 |
| 1.2 | 4 |
| 0.1 | 3 |

Gaps: 0. Deep-red candidates: 0. False mate claims: 0. Starred rules with several moves: 0. No fresh start in this sample was decided by 3.1 or by 4.2. 3.1 does occur later in the games. This is not a census of KQK.

Opposite-corner kings (a1 with h8, h8 with a1, a8 with h1, h1 with a8), every legal queen square, phase entry: 0 instruction gaps. Two kings cover all four outer lines only from opposite corners. The feared 1.2 gap, condition true and no king-free edge, did not appear, because 1.1 supplied a move first in that family.

### What is not claimed

The five mated lines, the clean target-cage family, and the empty one-ply samples do not establish the 50-move claim, do not establish that every starred rule has one move on positions the method reaches, and do not establish that no continuation mismatch exists. Findings that remain: the 3.1 and 3.2 zero-move and several-move positions, and the open readings named above.

## Main wording points

Three points affected the candidate set enough that a reading had to be chosen before the games could be played. Other phrases were clear and are not listed here.

### 1. Rule 4.1, a straight step along a rank or a file

Quote: “If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage.”

Chosen reading: if the diagonal step enters the cage, return every legal one-square orthogonal step toward the support square that stays outside the cage. If both the rank step and the file step do that, both are candidates.

Another reading: the singular “a straight step” is underdetermined when both steps stay outside, so the position is an instruction gap, or the player must somehow pick one. Practical consequence: the size of the candidate set, and whether the method stops.

This had to be resolved before scanning the target cages. On every legal target cage the two readings select the same move, because both-outside occurred 0 times and the 16 diagonal-enters each left one outside step. The implementation still returns every prescribed step, so a later position with two outside steps would show both.

### 2. Rule 2.2, “a rank or file next to that of Black's king”

Quote: “Move the queen to a rank or file next to that of Black's king, to a square guarded by our king or a square not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner.”

Chosen reading, parallel to 1.2’s “move it to any king-free edge line, to a square not attacked by Black's king”: any square on a whole rank adjacent to the Black king’s rank, or on a whole file adjacent to the Black king’s file, subject to the safety clause and to keeping the corner.

Another reading: only squares next to the Black king. Practical consequence on a played position: Game 2, FEN `8/8/8/8/8/K7/6Q1/k7 w - - 4 3`, returns Qd2, Qe2, Qf2, and Qh2. None is adjacent to a1. The squares next to a1 on the neighbouring rank are a2 and b2. a2 is guarded by the king on a3, so the safety clause would allow it, and it does not keep corner a1. The narrow reading would stop with `instruction-gap:2.2`. The implemented line mates on White move 6.

A second check, not one of the five games: FEN `k7/8/8/8/8/8/4K3/2Q5 w - - 0 1` enters at 2.2 with Qb1 and Qb2, the whole b-file. Neither square is next to the Black king on a8. Flee and corner both mate in 7 by 4.2.

### 3. A true condition with no legal move of the stated kind

Quotes: “From there, check the rules in order and use the first one that supplies a candidate.” And: “The instructions guarantee that a rule whose condition holds supplies at least one move.”

Chosen reading: if the condition holds, or the rule is unconditional and has been reached, and no legal move fits the sentence, return `instruction-gap:<rule>` and do not play a later rule. “If you can …” false remains an ordinary skip, because the condition itself is the ability.

Another reading: “the first one that supplies a candidate” skips a rule that supplies none, and the guarantee is only a promise about positions the method reaches. Practical consequence: FEN `Q7/8/1k6/8/K7/8/8/8 w - - 0 1` resumed at 3.2 is `instruction-gap:3.2`. Fall-through would play 3.3 `a8c8`. FEN `k7/8/8/8/8/8/4K3/2Q5 w - - 0 1` resumed at 3.1 is `instruction-gap:3.1`. Fall-through would play a 3.5 king move. Those later moves are reported and not played.

The (*) mark and the notes were clear: they are claims and explanations, not candidate filters. “Also if the queen is already at knight distance” was clear: the follow stays available, and the queen still has to move. “Including a corner” was clear: a corner of a king-free line uses the same not-attacked filter. Rule 1.2’s location condition was clear once “king-free” is applied literally.
