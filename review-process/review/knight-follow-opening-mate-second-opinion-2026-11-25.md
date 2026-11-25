# Knight Follow opening mate and cage wording

Reviewed commit `536adae4ecf5a4f4b43f23c0c78ecb7d34122614`, adopted runtime source identity `fc46cb6b5a29dbd7`. This is design feedback on [Claude's discussion](knight-follow-phase-two-discussion-2026-11-25.md). The figures for reading O come from Claude's patched experiment based on `70a9ac13`. No change has been adopted.

## KF-1. Give the opening mate its own purpose

**Method correction proposed!!!!!!**

Reading O takes the guarded corner mate as the first rule *inside* phase one. These two legal starts show what a player would experience. White moves in both.

| White king | White queen | Black king | What reading O asks the player to do |
| --- | --- | --- | --- |
| c1 | c2 | a1 | Play Qb2#. There is no valid cage at the start. |
| c1 | b5 | a1 | Enter phase two. A valid cage already exists, so the player passes up Qb2#. |

In both positions our king guards b2. From b2 the queen checks a1 on the diagonal and covers a2 and b1. The move has the same purpose in both positions. My recommendation is to present it once before phase selection.

> **Before the first move — mate in the corner.** If Black’s king is in a corner, look at the square diagonally next to it. If our king guards that square and our queen can move there, play the move. It is checkmate. Otherwise begin with phase one.

This is a proposed change of priority. It replaces O's special rule inside phase one and applies once per game, including starts with an existing cage. Ordinary construction then has one goal and one exit, a valid quarter cage. The usual phase-four finish still applies later. Simply removing the mating move from construction fails. In the first position above, the resulting edge-line rule permits Qh2, stalemate.

I enumerated the four corner/mating-square pairs with python-chess. For each pair I placed the white king on every square guarding the mating square and the queen on every other available square, required a legal White-to-move start and a legal queen move to the mating square, then played it and tested checkmate. All 192 qualifying starts mate. Using the repository document model to classify the starting cage gives 72 with no valid cage, 96 with a valid non-target cage and 24 with a target cage. The proposed placement therefore gives the same instruction in 120 additional starts. Claude's full graph for O guarantees mate from all 144,508 starts within 31 White moves. With a once-only opening check, every affected game ends on move one and every other start follows O. The upper bound follows from that argument. This review has not measured an exact maximum or mean for the proposed placement.

**Decision for Daniel.** Do you agree to check for this specific corner mate once before phase one, even when a cage already exists, and to reserve the mating square for mate during ordinary cage play?

## KF-2. Show the three squares at one corner

I would keep O's cage geometry and explain it in terms of squares a player can point to. For corner a8, **b7 is the mating square**. The queen stays off b7 during cage play. The two other excluded squares, **b6 and c7**, are a knight's move from a8. From either of them the queen would leave a king on a8 without a legal move or a check. The same picture turns with the board for the other corners.

The definition can stay short. *A quarter cage is valid when the queen is neither on its corner’s mating square nor a knight’s move from that corner.* The ordinary quarter-cage definition still supplies the positions of both kings. “Two by two” describes the rectangle including its walls. It is unnecessary as the name of a playing instruction.

## KF-3. Keep the reason for phase two and the timing of its exit visible

I favour *Establish knight distance*. In Daniel's game after 6. Qe4 Kb6, both 7. Qd5 and 7. Qc4 achieve that purpose. A player can see the knight's move in either case. Choosing between rectangles of 16 and 15 squares asks a different question. The agreed target-cage entry condition lets the player keep a lock already achieved, and proceeding to phase three invokes its entry condition without another target-cage clause in 2.1. *Follow Black’s king to the target cage* would be my phase-three heading.

Two details of the draft merit care. After 2.1 Black can immediately step away from knight distance. Describe **when it was reached** in the exit state. Also, “at most twice” in the experiment counts adjacent-line preparation moves. In the drafted numbering White Ka1, Qd1 against Black Kg7 can play 1. Qf3 Kh8 2. Qg4 Kh7 3. Qg5. The three White moves are 2.2, 2.2 and 2.1. The last move establishes knight distance and locks the cage. The older experiment counted that final move under following. Its statistic should not be quoted as a two-move limit for the drafted phase.
