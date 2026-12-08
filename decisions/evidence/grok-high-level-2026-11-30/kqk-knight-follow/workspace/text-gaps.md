# Text gaps

The definitions, "How to follow the instructions", and the playing instructions were used to choose moves. Explanations, examples and the companion were used to understand them and to check the result. They were not used to add or remove a permitted move.

## Needed help

The definitions and playing instructions were enough to decide the permitted moves in every position the method reaches. No explanation, example or companion passage was required to settle a rule.

In particular, the instructions themselves settle these points:

- A square is in a quarter cage only when Black's king is on neither the queen's rank nor the queen's file, and the White king is outside the rectangle. A knight's move from the corner, or the diagonal neighbour of the corner, makes that rectangle invalid.
- Rule 1.1 allows a destination guarded by the White king or a destination Black's king does not attack. Rules 1.2, 1.3 and 1.4 require a destination Black's king does not attack.
- "Continue with" a rule resumes at that rule. "Proceed to" a phase checks the phase's entry condition.
- Rules 3.2 and 3.3 name the queen's file or rank and knight distance. They do not ask the player to keep the current corner.
- A rule marked (*) is played by its wording. If that wording fits more than one legal move, every such move is permitted. In the exhaustive run each starred rule that applied had exactly one legal move.

## Contradictions

One explanation attributes to rule 3.4 a position that the instructions, as a new game, play under rule 2.1.

Explanation, phase three:

> When 3.4 does offer two moves, their continuations can differ. With our king on a1 and queen on c4 against Black's king on a7, **Qb5** builds the target cage. **Qc6** also follows at knight distance and keeps play in phase three.

Phase two's entry and rule 2.1:

> **Enter if:** there is no target cage and the queen is not at knight distance.
>
> **2.1 Move to knight distance.** If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then after any Black move, proceed to phase three.

Position: White king a1, queen c4, Black king a7. FEN `8/k7/8/8/2Q5/8/8/K7 w - - 0 1`. The queen is not at knight distance from a7. There is a valid quarter cage with corner a8, and it is not a target cage. From the start the instructions enter phase two. Rule 2.1 permits c4b5 and c4c6. Qb5 builds the target cage; Qc6 does not.

The same board also occurs with the remembered instruction "continue with 3.1". There, 3.1, 3.2 and 3.3 do not apply, and 3.4 permits the same two moves. Qb5 then resumes at 4.1 after Black's reply. Qc6 resumes at 3.1. The explanation is accurate for that remembered state. It gives the pieces and no earlier move, so it also reads as a starting position, and there the rule is 2.1.

The implementation follows the instructions. At the start it returns 2.1. With "continue with 3.1" it returns 3.4. Both pairs are recorded for this board in `reached.tsv`.

No other explanation, example or companion claim that was checked contradicts a playing instruction. The notes that phase one takes at most three White moves, that 1.3 and 1.4 occur at most once and are followed by a successful 1.1, and that phase two takes at most three White moves of which at most two are 2.2, all hold on the permitted graph. So does the note that 3.5 is reached only when the queen is already at knight distance, and the note that 3.1 reaches exactly one lock square and creates the target cage. The companion's 31-move defence matches the measured maximum.

## Open gaps

Rule 4.3 does not say which edge to leave when the king is on a corner.

> **4.3 Walk around the queen.** * If our king is on the edge of the board and diagonally next to our queen, move our king one square orthogonally off that edge.

A corner lies on two edges. "That edge" does not choose one of them.

Position: White king a1, queen b2, Black king h8. FEN `7k/8/8/8/8/8/1Q6/K7 w - - 0 1`. The king is diagonally next to the queen. One orthogonal step off the a-file is b1. One orthogonal step off the first rank is a2. Both squares are free and not next to the Black king.

The exhaustive run never checks 4.3 with the king on a corner. No instruction-gap result occurs in any permitted game, and this wording does not affect the measured mates. If a corner position were reached while 4.3 was the rule being checked, the program would return an instruction-gap for 4.3 and would not choose between the two steps.

Every reached visit to phase four has a target cage, so the support mating square and the mating square are defined there. Every reached visit to 2.2 or 3.5 has a valid quarter cage. Those references are not open in the games the method actually plays.

## Undefined or inconsistent terms

No term in the definitions or playing instructions is undefined or used inconsistently in a way that changes a move. "Off the edge" in rule 1.2 matches the edge ranks and edge files named in rules 3.2 and 3.3: the a-file, the h-file, rank 1 and rank 8. "Diagonally next", "one square orthogonally", and "closer to both the support mating square's rank and its file" each name one king or queen step on the positions where those rules apply. The corner case of rule 4.3 is the open gap above, not a second meaning of "edge".

## Wording proposals

These are proposals only. They are not extra rules and were not used in the measurement.

- In 4.3, add: "If the king is on a corner, this rule does not apply."
- In the phase-three explanation, name the memory: "When play has already resumed at 3.1, with the king on a1, the queen on c4 and Black's king on a7, 3.4 offers Qb5 and Qc6."
