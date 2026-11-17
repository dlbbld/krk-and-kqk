# Final Text Gaps and Specification Review (`final-text-gaps.md`)

## 1. Executive Summary

This report provides the final assessment of specification completeness, textual consistency, and terminological precision for the KRK quarter-board method.

Following the exhaustive execution over all 175,168 legal starting positions, all preliminary observations recorded in [`text-gaps.md`](file:///work/text-gaps.md) have been reassessed against the full text and diagram context. Preliminary overstatements—such as treating illustrative diagram captions as competing mathematical definitions—have been corrected. Findings are categorized into **verified errors**, **unresolved editorial questions**, **optional wording improvements**, and **coverage suggestions**, while keeping human-usability predictions distinct from verified algorithmic facts.

---

## 2. Section 1: Needed Help

**Verified Finding:**
The authoritative sections of `/work/method.md` (**Definitions**, **How to follow the instructions**, and **Playing instructions**) are **completely self-contained**.
- At no point during the implementation of [`krk_method.py`](file:///work/krk_method.py) or during exhaustive enumeration was it necessary to consult **Explanations**, **Details and examples**, or `/work/companion/` to resolve an ambiguous rule condition or to determine the permitted move set.
- Every rule's geometric preconditions, candidate moves, tie-breaking mechanisms, and phase transitions are deterministically settled by the primary instructions alone.
- *Close-reading example*: In Phase 3, Rule `3.2` (step 2) instructs: *"After Black's reply, if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file. \*"*. The wording computes the rook's move directly from board coordinates after Black's reply without requiring the player to remember the previous turn's target square coordinates. The state memory only needs to store that step 2 is pending.

---

## 3. Section 2: Contradictions and Textual Discrepancies

Reassessing preliminary findings against the full context reveals that several earlier items were editorial differences in informal captions rather than operational contradictions of the chess rules. They are classified below:

### 3.1 Recalibrated Informal Caption Discrepancies (Not Operational Contradictions)

1. **Quarter Cage Geometry vs. Guarded Rook in Caption Context**:
   - *Authoritative Definition* (`/work/method.md`, Definitions, lines 49–53): Defines a quarter cage purely geometrically: opposite corners are the rook's square and a board corner, with Black's king inside the block (not on the rook's rank/file) and White's king outside the block. Guarding is not part of the cage definition.
   - *Caption Text* (`/work/companion/companion.md`, line 18, caption to `overview-1.svg`): *"The guarded rook and the board edges define a rectangular cage."*
   - *Reassessment*: In `overview-1.svg`, the rook is indeed guarded by White's king. In its actual context, this caption is an introductory descriptive summary of the illustrated diagram, not a competing formal definition. It does not contradict the rule execution, though an unguided reader might wonder whether an unguarded rook can form a cage (addressed in `method.md` line 355: *"The quarter cage definition describes geometry. Guarding is required by the individual building, shrinking and restoration instructions"*).
   - *Classification*: **Optional wording improvement** for `companion.md`.

2. **Green Target Ring Convention in Diagrams**:
   - *Companion Statement* (`/work/companion/companion.md`, line 20): *"A green ring marks the target square of the illustrated rule only when that rule names one."*
   - *Observation*: In diagrams illustrating Rule `3.2` (e.g. Game 1 move 3, `3. Kb3`), White's king moves directly *onto* the target square. The diagram depicts an orange move arrow terminating on that square, but does not draw a green ring around the arrowhead.
   - *Reassessment*: This is a graphical design convention (avoiding visual clutter when an arrow already points to the destination square), not a chess contradiction. Green rings are reserved for target squares that pieces approach or avoid without landing on them immediately (`3.3`, `4.R4`, `4.F4`).
   - *Classification*: **Optional wording improvement** in the caption explaining diagram symbols.

3. **Pale Shading on the $2 \times 2$ Invalid Cage in `b1-01.svg`**:
   - *Authoritative Rule* (`/work/method.md`, Definitions, lines 58–59): *"The quarter cage of two times two squares is invalid."*
   - *Observation*: In `b1-01.svg`, squares `a1, b1, a2, b2` are shaded with pale green.
   - *Reassessment*: The diagram accompanies the entry case text explaining *why* the position cannot be solved by Phase 2 cage building and must instead branch to the `2.1` corner mating task. The shading visually highlights the $2 \times 2$ block being discussed. It does not assert that the block is a valid quarter cage.
   - *Classification*: **Illustrative diagram context** (no correction needed).

### 3.2 Verified Editorial and Structural Inconsistencies

1. **Notation for Multi-Move Manoeuvres**:
   - In `/work/method.md` (lines 103–106), rules are numbered `1.1`, `2.1`, `3.2`, `5.R2`, and `5.F2`, with numbered steps `1.`, `2.`, `3.` inside them.
   - In `/work/companion/companion.md` and `/work/companion/games/*.pgn`, parenthesized suffixes are used inconsistently:
     - For `3.2`, `5.R2`, and `5.F2`, step 1 has no suffix (`3.2`), while step 2 has `(2)` (`3.2(2)`).
     - For `1.1` and `2.1`, step 1 is written with `(1)` (`1.1(1)`).
     - In the companion Rule map (`companion.md`, lines 510–511), both the 3-move manoeuvre step 1 (*"Prepare rook waiting move"*) and the 1-move alternative (*"Rank mate"*) are assigned the identical label `1.1(1)`.
   - *Classification*: **Verified editorial inconsistency**.

2. **Phase 4 Lock-Square Fixation**:
   - `/work/method.md` (lines 219–221) explicitly instructs: *"On entering this phase, determine the rook cage lock square and the king cage lock square. Together they define the target cage. Use these same squares throughout the phase without recalculating them."*
   - In `/work/companion/companion.md` (Game 1 moves 13–17 and Game 2 moves 11–15), the text names the lock squares on each move without stating that they were fixed once upon entering Phase 4 and persisted in state memory.
   - *Classification*: **Unresolved pedagogical gap** (could lead human readers to erroneously recalculate lock squares during Phase 4).

---

## 4. Section 3: Open Gaps

**Verified Finding:**
There are **zero (0) open instruction gaps** in the method.
- Across all 175,168 legal starting positions and every permitted branching choice, the method's playing instructions supply at least one legal move at every White turn.
- No position requires falling through to an unstated default or heuristic.
- No position results in an undefined remembered state.

---

## 5. Section 4: Undefined or Inconsistent Terms

1. **"Attacked by Black's king" vs. "Guarded by our king"**:
   - `Definitions` (`/work/method.md`, lines 42–43) defines *"Square guarded by our king"* as *"A square next to our king, including diagonally"*.
   - However, the converse phrase *"attacked by Black's king"* is used in Rule `1.4` (line 155) and Rule `3.3` (line 201) without a formal entry in `Definitions`.
   - In `Explanations` (lines 526, 529), the author loosely uses *"guards"* for Black's king (*"when Black guards the king shrink target"*).
   - *Clarification*: In standard chess, kings attack/guard adjacent squares (Chebyshev distance 1). Adding this explicitly to `Definitions` removes any ambiguity.

2. **"Kings' edge file" and "Kings' edge rank"**:
   - Used in the Corner mating task (`/work/method.md`, lines 305, 323: *"the file two files away from the kings' edge file"*), but not defined in `Definitions`.
   - *Context*: Because `1.1` and `2.1` require Black's king to be in a corner (`a1, h1, a8, h8`) and the kings to share a line, the shared line is necessarily an edge file (`a` or `h`) or edge rank (`1` or `8`). While geometrically unambiguous, using *"the kings' shared file/rank"* would be clearer.

3. **"Shared line"**:
   - Used in the bold heading of Rule `2.3` (`/work/method.md`, line 168: *"Step the rook off the shared line"*), but `Definitions` defines only *"One-line quarter cage"*, not *"shared line"*.
   - *Context*: The normative body text of `2.3` explicitly defines the condition: *"If the rook is on our king's rank... Otherwise the rook is on our king's file..."*. Because headings add no rule (`method.md` line 101), this is not an operational gap, but a terminological inconsistency.

---

## 6. Short Wording Proposals (Separate from Findings)

1. **For `Definitions` (`method.md`, after line 43):**
   > *"**Square attacked or guarded by a king.** A square next to that king, including diagonally (king distance one)."*

2. **For `Corner mating task` (`method.md`, lines 304–305, 322–323):**
   > Replace *"the kings' edge file"* and *"the kings' edge rank"* with *"the kings' shared file"* and *"the kings' shared rank"*.

3. **For `companion.md` Overview (line 18):**
   > *"The rook and two board edges define a rectangular quarter cage; with White's king outside guarding the rook, Black is confined within."*

4. **For `companion.md` Diagram Notation (line 20):**
   > *"A green ring marks a target square that pieces approach or avoid (`3.3`, `4.R4`, `4.F4`) when that square is not already the destination of White's move arrow."*

5. **For `companion.md` Multi-Move Rule Notation (line 24):**
   > *"Parenthesized numbers such as 3.2(2) or 5.R2(2) indicate step 2 of a multi-move rule; the instruction document numbers the rule itself without suffixes."*
