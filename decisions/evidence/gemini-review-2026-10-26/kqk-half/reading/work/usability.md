# Human Usability Predictions and Boundary Wording Audit (`usability.md`)

> **Important Note:** AI execution does not establish human usability. Every human-usability assessment, cognitive-burden estimate, plausible error mode, and wording proposal below is explicitly marked as a **Prediction**.

---

## 1. Phase-by-Phase Audit of Human Player Burden

### General Execution Model (*How to perform the instructions*)
- **Demanded checks, calculations, and remembered facts:**
  - Track whether the method is starting on Turn 1, proceeding to a phase (rechecking entry conditions forward), or continuing at a named rule (`ZB3`, `ZB5`, `B1`, `FR1`, `FF1`, or `B2`'s conditional transition) without rechecking phase entry.
  - Remember that phases go forward only (`ZA -> ZB -> Phase 1 -> Phase 2`) and are never re-entered once skipped or left.
- **Difficulty to keep in mind (Prediction):**
  - **Prediction:** Low-to-moderate in Phase One and Phase Two (where almost every rule loops back to `B1`, `FR1`, or `FF1`), but higher in Phase Zero B (which has a two-loop state machine: `ZB1/ZB2 -> ZB3/ZB4 -> ZB5/ZB6`) and after `B2` (which branches on whether Black's reply created a half cage).
- **Plausible human mistakes (Prediction):**
  - **Prediction:** If Black's king steps into a corner in opposition to White's king during Phase One (e.g., after `B2` or `B3`) or steps to knight distance from the queen during a later phase, a human player may forgets the forward-only rule and jump back to `ZA1` or `ZB1`.

---

### Phase Zero A: Corner Opposition (`ZA1`)
- **Demanded checks, calculations, and remembered facts:**
  - Entry check: Verify Black's king is on `a1`, `a8`, `h1`, or `h8` and White's king shares a rank or file with one square between them (`a6`/`c8` for `a8`, etc.).
  - Calculation (`ZA1`): Scan legal queen moves to find any checkmate in one.
  - Remembered facts: None (game ends immediately).
- **Difficulty to keep in mind (Prediction):**
  - **Prediction:** Very low when the queen has a direct unblocked rank/file check (`Qb7#`, `Qb8#`), and low-to-moderate when White's king blocks the edge rank or file (e.g., `BK = a8, WK = c8, Q = h8`, where `Qb8#` is blocked by `c8` and the human must spot the long diagonal sweep `Qa1#`).
- **Plausible human mistakes (Prediction):**
  - **Prediction:** Attempting to move the queen along the rank/file blocked by White's own king, or playing a check that leaves the adjacent square unguarded instead of mate.
- **Simpler equivalent wording or rule (Prediction):**
  - **Prediction:** Current wording (*"Play any mate in one"*) is already minimal and clear.

---

### Phase Zero B: Corner Finish (`ZB1`–`ZB6`)
- **Demanded checks, calculations, and remembered facts:**
  - Entry check: Verify Black's king is in a corner and the queen is at knight distance from Black (`b6`/`c7` for `a8`, etc.), and Phase Zero A did not apply.
  - Remembered facts:
    1. **Black's starting corner** (`a8`, `h8`, `a1`, or `h1`) throughout the entire phase.
    2. Which rule to continue at (`ZB3` after `ZB2` or `ZB4`; `ZB5` after `ZB1`, `ZB3`, or `ZB5`).
    3. The **Finishing squares table** mapping each corner to its two cage lock squares (`d7`/`b5` for `a8`), and each cage lock square to its support mating square (`b6` for `d7`, `c7` for `b5`) and mating square (`b7` for `a8`).
  - Calculations:
    - In `ZB1`/`ZB3`: Check whether moving the queen to one of the two cage lock squares for `starting_corner` is legal **and** forms a valid *final cage* (Black's king inside the block not on the queen's rank or file; White's king strictly outside the whole block).
    - In `ZB2`: Locate the square two diagonal steps inward from `starting_corner` (`c6`, `f6`, `c3`, `f3`).
    - In `ZB4`: Move White's king one step orthogonally along its file towards the queen's rank, or along its rank towards the queen's file.
    - In `ZB5`: Identify the support mating square from the table row of the queen's current cage lock square; if White's king is not already on it, evaluate all legal king moves that stay **strictly outside** the `[queen, corner]` rectangle and pick one with minimum Chebyshev (`king`) distance to the support mating square.
    - In `ZB6`: Move the queen to the mating square (`b7`, `g7`, `b2`, `g2`).
- **Difficulty to keep in mind (Prediction):**
  - **Prediction:** High—this is the most memory- and lookup-intensive phase in the document for a human player. Memorizing 8 table rows across 4 corners (or mentally reflecting `d7 -> b6 -> b7` and `b5 -> c7 -> b7` across board symmetries) and remembering the three sub-conditions of *Queen quarter cage* when checking `ZB1`/`ZB3` imposes a substantial mental load.
- **Plausible human mistakes (Prediction):**
  - **Prediction 1:** In `ZB1` or `ZB3`, moving the queen to a cage lock square without checking that White's king is outside the resulting rectangular block (e.g., playing `1. Qb5` when `WK` is on `a5`) or moving `Qc6-d7+` in `ZB3` when Black's king has stepped to `a7` (on rank 7).
  - **Prediction 2:** Swapping the two support mating squares in the table (walking the king to `b6` when the queen is on `b5`, instead of `c7`, which blocks the queen or fails to guard the corner escape square).
  - **Prediction 3:** In `ZB5`, stepping the king *into* the queen quarter cage (e.g., onto `c8` or `b6` when the block is `[a8, d7]`) on the way to the support mating square.
- **Simpler equivalent wording or rule (Prediction):**
  - **Prediction:** Replace the 8-row coordinate lookup table and unused *one-line / one-rank / one-file cage* definitions with a single geometric rule relative to the corner:
    - A **cage lock square** is 3 squares from the corner along one edge and 1 square inward (`d7` or `b5` for `a8`).
    - Once the queen is on a cage lock square (say 3 along the rank, 1 from the edge rank, like `d7`), the **support mating square** is the knight-distance square on the *other* side (`b6`, guarding the corner's rank/file escape), and the **mating square** is one step diagonally inward from the corner (`b7`).
    - In `ZB1`/`ZB3`, state the check explicitly in-line: *"If the queen can legally move to a cage lock square of Black's starting corner so that Black's king is not on the queen's new rank or file and our king is outside the corner–queen rectangle, do so."*

---

### Phase One: Build a Half Cage (`B1`–`B4`)
- **Demanded checks, calculations, and remembered facts:**
  - Entry check: Verify there is no rank cage (kings on opposite sides of the queen's rank) and no file cage (kings on opposite sides of the queen's file).
  - Calculations:
    - In `B1`:
      1. Check whether Black's king is in a corner or at Chebyshev distance 1 from a corner; if so, mentally mask out the two knight-move squares from that corner.
      2. Scan all remaining legal queen destinations that are either not adjacent to Black's king or adjacent to White's king.
      3. Among those destinations, find all that place the queen's rank strictly between the two kings' ranks (rank cages) and compute their depths (number of ranks on Black's side); find all that place the queen's file strictly between the two kings' files (file cages) and compute their depths.
      4. Select a move achieving the minimum rank-cage depth or the minimum file-cage depth.
    - In `B2`: Identify which of the 4 outer edges (`rank 1, rank 8, file a, file h`) have neither king standing on them (`empty edge lines`). If the queen is not currently on any empty edge line, move to any unattacked square on an empty edge line; after Black's reply, check whether a half cage now exists.
    - In `B3` / `B4`: Move the queen to an unattacked corner (`B3` if not in a corner, `B4` if already in a corner).
  - Remembered facts: Whether the last move was `B1` (`proceed to phase two`), `B2` (check for half cage after Black's move, else `continue with B1`), or `B3`/`B4` (`continue with B1`).
- **Difficulty to keep in mind (Prediction):**
  - **Prediction:** Moderate. `B1`'s corner-knight exclusion (`if Black's king is in that corner or at king distance one from it`) requires checking 8 knight-from-corner squares whenever Black is in a $2 \times 2$ corner zone, and `B2`'s definition of *empty edge line* (*"with neither king standing on it"*) is easy to misremember as "no piece standing on it" or "Black's king not standing on it."
- **Plausible human mistakes (Prediction):**
  - **Prediction 1:** Forgetting the corner-knight exclusion in `B1` when Black's king is at distance 1 from a corner (e.g., `BK = a7` or `b8`) and playing `Qb6` or `Qc7`, allowing Black to step into the corner or causing immediate stalemate (as in Game 3, `k7/2K5/7Q/8/8/8/8/8 w - - 0 1`, where `1. Qb6` stalemates Black on `a8`).
  - **Prediction 2:** After `B2`, forgetting to check whether Black's reply itself created a half cage (as in Game 2, where `1. Qc1+ Kd8` creates a file cage on Black's turn).
- **Simpler equivalent wording or rule (Prediction):**
  - **Prediction:** In `B2`, clarify corner membership explicitly: *"If the queen does not currently stand on any empty edge line..."* so a player with a queen in a corner does not wonder whether the occupied perpendicular edge invalidates the empty edge.

---

### Phase Two: Shrink the Half Cage and Mate (`FR1`–`FR6`, `FF1`–`FF6`)
- **Demanded checks, calculations, and remembered facts:**
  - Entry check & remembered fact: On entering Phase Two, check whether a rank cage, a file cage, or both exist; choose `rank play` or `file play` and **remember that playing direction for the rest of the game**.
  - Calculations on every turn (`FR1`–`FR6` in rank play; transpose for file play):
    - `FR1`: Check all legal vertical and diagonal queen moves to unattacked squares that keep the queen's rank strictly between the two kings' ranks, reduce rank-cage depth as much as possible, and do not land at knight distance from Black when Black is in a corner.
    - `FR2`: Check whether stepping the queen one square along its current file towards Black's rank would reduce rank-cage depth (i.e., Black is at least 2 ranks away) **and** is attacked by Black's king; if so, slide the queen along its rank to the farthest edge file (`a` or `h`).
    - `FR3`: Check the 3-part corner-opposition diagonal-check pattern (kings in opposition on an edge file, Black's king one square from a corner, queen two diagonal steps inward from that corner); if so, step the queen one square diagonally onto Black's rank away from Black's file.
    - `FR4`: Check whether the kings stand in rank-play opposition (same file, one rank between them); if so, step the queen one square along its file onto Black's rank to give check.
    - `FR5`: When Black is on the rank immediately next to the queen's rank, compute the **king approach square** (on the rank next to the queen's rank on our king's side, a knight's move from Black's king, towards the wider side of the board: towards `h` if Black is on `a–d`, towards `a` if Black is on `e–h`) and step White's king one square towards it.
    - `FR6`: Slide the queen along its rank to the edge file farthest from Black's king (or one square inward to `b`/`g` if already there).
- **Difficulty to keep in mind (Prediction):**
  - **Prediction:** Moderate overall, with one high-friction calculation: computing the **king approach square** in `FR5`/`FF5`. Because the king approach square shifts dynamically every time Black's king moves along the back rank/file, and its direction depends on which half of the board (`a–d` vs. `e–h`, or `1–4` vs. `5–8`) Black's king occupies, human players must recompute a knight-offset target square on every turn when depth is 1.
- **Plausible human mistakes (Prediction):**
  - **Prediction 1:** Confusing rank play and file play mid-phase (e.g., switching from shrinking ranks to shrinking files when a diagonal move in `FR1` also creates a small file cage).
  - **Prediction 2:** In `FR4` / `FF4`, checking for *general* opposition (sharing a rank *or* a file) instead of direction-specific opposition (*"In rank play the kings share a file; in file play they share a rank"*).
  - **Prediction 3:** In `FR5` / `FF5`, stepping White's king directly toward Black's king (into direct opposition too early) instead of toward the knight-offset king approach square, or miscomputing the `a–d` / `e–h` inward knight direction.
- **Simpler equivalent wording or rule (Prediction):**
  - **Prediction:** Describe the **king approach square** in `FR5`/`FF5` as: *"The square on our king's side of the queen's line that is a knight's move from Black's king towards the center files (d/e) [or center ranks (4/5)]."* Saying *"towards the center"* is much easier for a human to visualize over the board than *"towards file h if Black is on files a–d, or towards file a if Black is on files e–h"*.

---

## 2. Boundary Wording Audit: Focus Cases

### A. Arrival on a Target vs. Already Occupying It
1. **Already occupying a target:**
   - Explicit negative guards exist in `ZB5` (*"If our king is not on the support mating square"*), `B2` (*"If the queen is not on an empty edge line"*), `B3` (*"The queen is not in a corner"*), `FR5`/`FF5` (*"If our king is not on the king approach square"*), and `FR6`/`FF6` (*"If already there, move it one square inward instead"*).
   - In `ZB1`/`ZB3`, if White's king **already occupies** the target cage lock square (e.g., `WK = b5` in Game 1, `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1`), the queen cannot legally move onto `b5` (and `WK` is inside `[a8, b5]`), so `ZB1`/`ZB3` cleanly fail and delegate to `ZB2`/`ZB4` to vacate the square.
   - In `FR5`/`FF5`, when White's king **already occupies** the king approach square on entry to Phase Two or after Black's move (e.g., Game 3 Move 4, `1k6/1QK5/8/8/8/8/8/8 w - - 4 3` where `BK = b8` and `Q = b7` no—in Game 3 Move 5, `k7/2K5/8/8/8/8/1Q6/8 w - - 6 5`, `BK = a8`, `Q = b2`, and `WK = c7` already occupies the king approach square `c7`), `FF5` is skipped and `FF6 Wait` (`5. Qb1`) avoids stalemate while forcing Black out of the corner (`5... Ka7`) into opposition (`6. Qa1#`).
2. **Arrival on a target:**
   - When White's king **arrives** on the support mating square in `ZB5` (e.g., Game 1 Move 4, `4. Kc7` arriving on `c7`) or **arrives** on the king approach square in `FR5`/`FF5`, the rule's continuation still loops back to `ZB5` (or `FR1`/`FF1`) after Black's reply rather than jumping immediately to `ZB6` (or `FR4`). This works because on the next White turn the `"if not on the square"` guard evaluates to false (`ZB5` falls through to `ZB6`; or in Phase Two, Black's reply either steps into opposition for `FR4` or moves the king approach square so `FR5`/`FR6` acts).

### B. Tied Choices
- Rules `ZA1`, `ZB5`, `B1`, `B2`, `B3`, `B4`, `FR1`, and `FF1` (plus Phase Two direction selection when both cages exist) permit tied choices, and the general instruction *"If it supplies several candidates, any may be chosen"* leaves all ties unresolved as free player choices.
- **Prediction:** For a human player, tied choices are beneficial in `ZA1`, `B2`, `B3`, `B4`, and `FR1`/`FF1` (where orthogonal and diagonal queen moves to the same target rank/file are equally effective), whereas in `B1` when both a depth-1 cage in one direction and a depth-5 cage in the other direction exist, allowing the player to pick either the smallest rank cage or the smallest file cage can lengthen play by several moves if the deeper direction is chosen.

### C. Zero-Candidate Cases (False Condition vs. True Condition with No Legal Move)
- In our implementation and testing across all phases in `reading.md` and `games.md`:
  - Every rule failure encountered in legal play was a **`false_condition`** (the rule's `"If ..."` precondition did not hold, so execution advanced to the next rule in order), never a **`true_condition_no_legal_move`** or an unhandled phase pass returning zero candidates.
  - Specifically, unconditional rules `ZB2`, `ZB4`, `ZB6`, `B4`, `FR6`, and `FF6` always had at least one legal move whenever reached in order.

### D. Goal Reached by Black's Reply
- **Phase One (`B2`):** When `B2` moves the queen to an empty edge line giving check (or restricting Black's king), Black's reply can step across the queen's interior rank/file and **create the half cage on Black's turn** (demonstrated in Game 2 Move 1: `2k5/8/1K6/8/8/8/3Q4/8 w - - 0 1` -> `1. Qc1+ Kd8`, creating a file cage along the `c`-file). `B2` explicitly anticipates this with: *"Then after Black's move, if there is a half cage, proceed to phase two. Otherwise, continue with B1."*
- **Phase One -> Corner Opposition Created by Black's Reply:** When Black's reply in Phase One puts Black's king into a corner in opposition to White's king (e.g., `2KQ4/k7/8/8/8/8/8/8 w - - 0 1` -> `1. Qh8 Ka8`), the entry condition of Phase Zero A is reached by Black's reply, but the forward-only rule prevents returning to Phase Zero A and continues with `B1` (`2. Qb2`).
- **Phase Two (`FR5`/`FR6`, `FF5`/`FF6`):** Opposition is almost always reached **by Black's reply** after White's king steps onto the king approach square (`FR5`/`FF5`) or after the queen plays a waiting move (`FR6`/`FF6`), which then triggers `FR3`/`FF3` or `FR4`/`FF4` on White's next turn.

---

## 3. Ranked Primary Wording Points (At Most Three)

### Rank 1 (Actual Uncertainty Resolved During Implementation): Restrictive vs. Descriptive Reading of *"creating the final cage"* in `ZB1` and `ZB3`
- **Quote:** *"**ZB1 Create the final cage.** * If the queen can move to a cage lock square for Black's starting corner, creating the final cage, do so - Then after any Black move, continue with ZB5."* (Same in `ZB3`.)
- **Nature of point:** **Actual wording uncertainty encountered and resolved during reading/implementation.**
- **Analysis & Prediction:** In English, a trailing participial phrase (*", creating the final cage,"*) can be read either as a restrictive condition (*"such that the move creates a valid final cage"*) or as a non-restrictive description of moving to a cage lock square. Only by cross-referencing the definition of **Final cage** -> **Queen quarter cage** (*"when Black's king occupies a square of the block that is not on the queen's rank or file, our king is outside the whole block..."*) does the reader see that `ZB1` and `ZB3` must reject moves where White's king is inside the block (as in Game 1 Move 1, `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1`) or where Black's king stands on the cage lock square's rank/file (as in Game 1 Move 2 after `1. Qc6+ Ka7`, where `Qd7+` is legal but on rank 7).
- **Wording proposal (Prediction):** Rewrite `ZB1` and `ZB3` as: *"If the queen can move to a cage lock square for Black's starting corner so that the final cage is formed (with Black's king not on the queen's rank or file, and our king outside the corner–queen block), do so."*

### Rank 2 (Alternative Listed for Completeness): Unused and Overlapping *One-Line / One-Rank / One-File Cage* Definitions in *The words*
- **Quote:**
  - *"**One-line cage.** A queen quarter cage with exactly one interior rank or exactly one interior file. The queen's rank and file are not counted."*
  - *"**One-rank cage.** A one-line cage with exactly one interior rank."*
  - *"**One-file cage.** A one-line cage with exactly one interior file."*
  - *"**Cage lock square of a one-line cage.** For a one-rank cage, the cage lock square of its corner on the queen's rank. For a one-file cage, the one on the queen's file."*
- **Nature of point:** **Listed for completeness (bypassed by the actual playing rules `ZB1`–`ZB6`).**
- **Analysis & Prediction:** None of the playing rules ever use these four definitions, and when the queen is on `c6` after `ZB2` (with corner `a8`), the block `a8..c6` has *both* one interior rank (rank 7) and one interior file (file b). **Prediction:** Including four unused definitions in *The words* increases a human learner's reading burden and creates confusion about where they are supposed to be applied; removing them and stating `Support mating square` directly as *"The square in the table row of the cage lock square our queen stands on"* simplifies the glossary without changing any rule.

### Rank 3 (Alternative Listed for Completeness): Corner Squares in `B2` (*"on an empty edge line"*) vs. `B4`
- **Quote:**
  - *"**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it."*
  - *"**B2 Enter an empty edge line.** If the queen is not on an empty edge line and can move to an empty edge line where the black king does not attack it, move it to any such square"*
- **Nature of point:** **Alternative listed for completeness (standard geometric reading is clear).**
- **Analysis & Prediction:** When the queen stands in a corner (e.g., `a8` in Game 5, `QK6/3k4/8/8/8/8/8/8 w - - 0 1`), it lies on two outer lines simultaneously (rank 8, which contains `WK = b8`, and the `a`-file, which contains neither king). Under standard set membership, `a8` lies on the empty `a`-file, so `B2` is skipped and `B4` (*"Go to another corner"*) executes. **Prediction:** A human player looking at `WK = b8` next to `Q = a8` might focus on occupied rank 8 and overlook that `Q = a8` already stands on the empty `a`-file; adding *(A corner square is on an empty edge line if either of its two edge lines is empty)* prevents this hesitation.
