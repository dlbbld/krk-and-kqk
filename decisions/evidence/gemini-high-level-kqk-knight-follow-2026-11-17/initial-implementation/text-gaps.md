# Text Gaps and Ambiguities Report

This document records all points where the method text required external clarification, contradictions among project documents, open gaps, and undefined or inconsistent terms.

---

## 1. Needed Help

### Finding 1.1: Straight Step Selection in Rule 4.1 When Diagonal Step Enters the Cage
- **Instructions Text:**
  > "Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage." (`method.md` lines 223–226)
- **Problem in Playing Instructions Alone:**
  When a diagonal step towards the support mating square enters the cage, there are two geometrically distinct straight steps towards that target (one along the rank, and one along the file). The playing instructions do not specify a tie-breaking rule if both straight steps were to stay outside the valid quarter cage.
- **Clarification in Explanations / Worked Examples / Companion:**
  `method.md` lines 416–419 and `companion.md` lines 302–310 provide the concrete worked example with position `Ke8, Qd7, Ka8` (support mating square `b6`):
  > "The support mating square is b6. The diagonal Kd7 enters the wall of the valid quarter cage, so 4.1 supplies Ke7. From there the king can step diagonally to d6." (`method.md` lines 417–419)
  > "The diagonal step to d7 enters the cage. Of the two straight steps towards b6, d8 also enters the cage. Play Ke7, which stays outside it." (`companion.md` lines 308–309)
  Mathematical enumeration of all possible White king positions across all target cages confirms that because the support mating square $S$ is adjacent to the cage boundary, exactly one straight step enters the cage wall/span and exactly one straight step stays outside. Thus, no tie-break between two valid outside steps ever arises on a chessboard. The worked example settled that "along a rank or file" means choosing the unique straight step that stays outside.

### Finding 1.2: Continuation Evaluation Timing in Rule 1.2
- **Instructions Text:**
  > "1.2 Reach a king-free edge line... Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1." (`method.md` lines 161–165)
- **Problem in Playing Instructions Alone:**
  Rule 1.2 directs play to a king-free edge line. But whether a valid quarter cage exists after White's move depends on Black's reply. The phrasing "after Black's move, if there is a valid quarter cage" requires the player to defer the cage check until Black moves, unlike Rule 3.4/3.5 where the target cage is checked "after White's move".
- **Clarification in Explanations / Companion:**
  `method.md` lines 240–243 and `companion.md` lines 326–334 confirm this deferred transition:
  > "Black's reply to 1.2 can itself complete a valid quarter cage. With White Kb1/Qd7 against Kc3, 1.2 permits Qh3+; after Kb4 the queen's rank and file form a valid quarter cage. 1.2's continuation then proceeds to phase two." (`method.md` lines 240–243)
  This confirmed that between White's turn and Black's turn, the active directive is a deferred check (`AFTER_1_2`) that evaluates the resulting board *after* Black's move to select `PROCEED_PHASE_2` or `CONTINUE_1_1`.

---

## 2. Contradictions

### Finding 2.1: Target Cage Priority vs. Phase 2 Shrinking
- **Playing Instructions Text:**
  In "How to follow the instructions" (`method.md` lines 120–123):
  > "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."
  And Phase 2 entry condition (`method.md` lines 172–174):
  > "Enter if: there is a valid quarter cage and a queen move to a square guarded by our king or a square not attacked by Black's king can make a smaller valid quarter cage with the same quarter cage corner."
  And Phase 3 entry condition (`method.md` line 185):
  > "Enter if: there is no target cage."
- **Potential Contradiction with Informal Overview:**
  In "Plan of play" (`method.md` line 25):
  > "1. Build a valid quarter cage, then make it as small as possible in one move, if it can be made smaller.
  > 2. Follow Black's king with queen moves to knight distance until Black is confined to two neighbouring edge squares.
  > 3. Bring our king to support the mate, then mate."
  An informal reading might suggest that if the target cage is already reached (confinement to two neighbouring edge squares), White would immediately enter the mating phase.
- **Resolution in Document:**
  `method.md` lines 269–273 and `companion.md` lines 314–324 explicitly resolve this apparent tension:
  > "After phase two has been played or skipped, a target cage already present skips phase three and enters phase four. Phase two still comes first: with White Kb6/Qd7 against Ka8 the target cage is on the board, and 2.1's Qb7 mates at once."
  Because Phase 2 is checked before Phase 3, if a shrink (delivering mate) is available, Phase 2 takes strict priority over Phase 4.

---

## 3. Open Gaps

### Finding 3.1: Handling of Moves Ending the Game Under Rules Requiring a Black Reply
- **Observation:**
  Rules 1.2, 1.3, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, and 4.1 all end with the clause:
  > "Then after any Black move, continue with X.Y."
  Only Rules 1.1 and 2.1 include the explicit clause:
  > "Then if this move produces mate, we are finished. Otherwise, after any Black move..."
  If an instructed move under Rules 1.2, 3.1, 3.2, 3.3, 3.4, 3.5, or 4.1 happens to deliver checkmate, standard chess rules end the game immediately, rendering the text's continuation clause ("Then after any Black move...") physically impossible to execute.
- **Implementation Status:**
  The implementation correctly identifies checkmate under standard chess rules at every ply. Any move delivering checkmate terminates the game with success; our audit engine tracks and logs any move that ends the game under rules whose text assumed a continuation.

---

## 4. Undefined or Inconsistent Terms

### Finding 4.1: "One-Rank Quarter Cage" and "One-File Quarter Cage" Terminology
- **Definitions Text:**
  > "One-rank quarter cage. A valid quarter cage whose squares are contained on exactly two ranks." (`method.md` line 65)
  > "One-file quarter cage. A valid quarter cage whose squares are contained on exactly two files." (`method.md` line 68)
- **Terminology Inconsistency:**
  The term names use "One-rank" and "One-file", but the definitions require the cage squares to span **exactly two ranks** or **exactly two files**.
- **Explanation:**
  The prefix "One-" refers to the confinement of the *Black king*, which is restricted to a single rank or single file outside the queen's line (the queen occupying the second rank or file of the 2-line block). The formal definition ("contained on exactly two ranks / files") is unambiguous and was used directly in the implementation.

### Finding 4.2: Scope of "Wall Ends on the Board Edges"
- **Explanations Text:**
  > "Our king stays outside the valid quarter cage because standing on a wall can block the queen's control and let Black through. Our king must also stay off the wall ends on the board edges." (`method.md` lines 251–253)
- **Status:**
  The definition of `Quarter cage` (`method.md` lines 45–49) defines the block as the rectangular block whose opposite corners are the queen's square and a board corner, including both. Because the rectangular block includes the boundary coordinates $\min \le x \le \max$ and $\min \le y \le \max$, the "walls" and "wall ends" are geometrically interior to or on the perimeter of the block. Requiring the White king to be strictly outside the rectangular block covers both requirements without ambiguity.
