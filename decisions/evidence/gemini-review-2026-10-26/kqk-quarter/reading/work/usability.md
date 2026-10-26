# Human Usability Audit and Wording Predictions (`usability.md`)

> **Methodological Note:** AI execution does not establish human usability. Every assessment below regarding human cognitive burden, error likelihood, and wording clarity is explicitly marked as a **Prediction**.

---

## 1. Phase-by-Phase Human Player Burden Audit

### Phase zero A: corner opposition (`ZA1`)
- **Checks & Calculations Demanded:**
  - Check whether Black's king occupies one of the four corners (`a8, h8, a1, h1`).
  - Check whether the kings are in orthogonal opposition (same rank or file with one square between them).
  - Scan legal queen moves for a mate in one (`ZA1`).
- **Remembered Facts:** None.
- **Cognitive Difficulty (Prediction):** **Prediction:** Low. Corner occupancy and 1-square king opposition are standard, visually immediate patterns, and finding mate in one when the kings are in corner opposition requires checking at most two or three queen lines.
- **Plausible Human Mistakes (Prediction):** **Prediction:** A human player might play a check on the back rank/file that is blocked by their own king or leaves an escape square if the queen was previously screening that square and vacates it.
- **Simpler Equivalent Wording / Rule Proposal (Prediction):** **Prediction:** No change needed to `ZA1`, though noting *"Move the queen to the corner's edge line (or mating square) to give mate"* would reduce search if a player does not spot which line is unblocked.

---

### Phase zero B: corner finish (`ZB1`–`ZB5`)
- **Checks & Calculations Demanded:**
  - Entry check: Black's king is in a corner AND our queen is at knight distance from Black.
  - Identify the two `Cage lock squares` of Black's corner from the table (e.g., `d7, b5` for `a8`), select the one on the queen's current rank or file, and locate its orthogonal neighbour on the board edge (`d8` or `a5`).
  - Check whether both squares are unoccupied (`ZB1`) or occupied by our king (`ZB2`).
  - In `ZB2`: identify the nearer board edge to the queen and move 1 square perpendicularly away from it.
  - In `ZB3`: move diagonally to *the other* cage lock square of `Black's starting corner`.
  - In `ZB4`–`ZB5`: look up the `support mating square` and `mating square` for the active final cage, walk our king outside the cage minimizing Chebyshev distance to the support mating square, then move the queen to the mating square.
- **Remembered Facts:**
  - Must remember `Black's starting corner` throughout Phase zero B (especially across `ZB2 -> ZB3`, because `1. Qc6+` forces Black's king *out* of the corner on `1... Kb8` or `1... Ka7`, so by `ZB3` Black's king is no longer on the corner square!).
  - Must also remember which rule (`ZB3` or `ZB4`) to continue at after Black's reply.
- **Cognitive Difficulty (Prediction):** **Prediction:** Moderate to High. While `ZB1` (stepping 1 square away from the corner to prevent stalemate) is intuitive, `ZB2 -> ZB3` requires consulting or memorizing an 8-row coordinate table, identifying an "orthogonal neighbour on the board edge", determining "perpendicularly away from the nearer board edge", and remembering the cornerBlack vacated.
- **Plausible Human Mistakes (Prediction):**
  - **Prediction 1:** Forgetting Phase zero B's entry condition and stalemating Black in the corner, or forgetting which square is "the other cage lock square" on `ZB3` and moving back to the blocked cage lock square (`d7` instead of `b5` when our king is on `d8`).
  - **Prediction 2:** Misinterpreting "perpendicularly away from the nearer board edge" in `ZB2` as moving *along* the edge or away from the corner along the longer dimension.
- **Simpler Equivalent Wording / Rule Proposal (Prediction):**
  - **Prediction:** Replace the table lookup in `ZB1`–`ZB3` with a direct geometric description:
    - *ZB1:* "If neither square just beyond the queen away from the corner (on its rank/file and on the adjacent edge) is occupied by our king, move the queen one square directly away from the corner."
    - *ZB2–ZB3:* "Otherwise, our king blocks that 2-by-4 edge strip: step the queen one square diagonally/orthogonally to the corner's other 2-by-4 lock square (3 squares from the corner along the unblocked edge, 1 square inward) in two steps (`c7 -> c6 -> b5`)."

---

### Phase one: build the queen quarter cage (`B1`–`B4`)
- **Checks & Calculations Demanded:**
  - Entry check: Verify that *no* corner currently forms a `Queen quarter cage` (requires checking the 4 corner rectangles `[corner, Q]` for: BK strictly inside not on Q's rank/file, WK strictly outside, and Q not at knight distance from the corner).
  - `B1`: Search all legal queen moves to a square guarded by WK or unattacked by BK that create a valid `Queen quarter cage` with any of the 4 corners.
  - `B2`: Identify all `Empty edge lines` (outer lines with neither king on them); if Q is not on one, check if Q can move to an unattacked square on one.
  - `B3` / `B4`: Move Q to an unattacked corner.
- **Remembered Facts:**
  - After `B1`: remember to "proceed to phase two".
  - After `B2`: remember the conditional continuation ("if there is a queen quarter cage, proceed to phase two. Otherwise, continue with B1").
  - After `B3` / `B4`: remember to "continue with B1".
- **Cognitive Difficulty (Prediction):** **Prediction:** Moderate. Testing whether a candidate queen square creates a `Queen quarter cage` requires simultaneously checking 4 geometric conditions (rectangle inclusion of BK, exclusion of Q's rank/file, exclusion of WK from the entire rectangle, and non-knight-distance of Q from the corner).
- **Plausible Human Mistakes (Prediction):**
  - **Prediction 1:** Forming a cage where White's own king is on the boundary or corner of the rectangle (violating "our king is outside the whole block").
  - **Prediction 2:** Moving the queen to a knight-distance square from the corner (e.g., `c7` with BK on `a8`), thinking it is a valid small cage (violating "the queen is not a knight's move from the block's corner" and risking stalemate).
  - **Prediction 3:** In `B2`, overlooking that *neither* king may stand on an "empty edge line" (e.g., moving Q to an edge line occupied by White's own king).
- **Simpler Equivalent Wording / Rule Proposal (Prediction):**
  - **Prediction:** Explicitly call the queen's rank and file the *"fence lines"* and state: *"Fence Black's king into a corner box that does not contain our king (and is not a 2x3 knight-distance box)."*

---

### Phase two: shrink the queen quarter cage as much as possible (`A1`)
- **Checks & Calculations Demanded:**
  - Entry check & `A1`: Given the current cage and its corner, examine all legal queen moves along its rank, file, or diagonal to a square guarded by WK or unattacked by BK that preserve a valid cage with the *same corner*, and compute the area (`Quarter cage size` = files $\times$ ranks) of each resulting rectangle to pick the minimum-area one.
- **Remembered Facts:** Current cage's corner; after Black's move, proceed to Phase three (unless `A1` gave mate).
- **Cognitive Difficulty (Prediction):** **Prediction:** Moderate to High. A human player must enumerate all reachable squares along 4 queen lines, filter out any square where WK would end up inside the new box or BK would be on the queen's new rank/file or outside the box, and multiply `width * height` to compare areas (e.g., comparing $3 \times 3 = 9$ vs. $4 \times 2 = 8$).
- **Plausible Human Mistakes (Prediction):**
  - **Prediction 1:** Shrinking along one dimension while forgetting that moving diagonally (e.g., from `d5` to `d7` or from `c6` to `b5`/`d7`) actually gives a smaller area ($4 \times 2 = 8 < 3 \times 3 = 9$).
  - **Prediction 2:** Switching corners accidentally when Black's king is near the middle of the board and a move creates a smaller box with a *different* corner (forbidden by "with the same corner").
- **Simpler Equivalent Wording / Rule Proposal (Prediction):**
  - **Prediction:** State the area formula explicitly: *"Count the box's files times its ranks (including the corner and the queen's square); move the queen to minimize this product while keeping Black's king fenced toward the same corner and our king outside."*

---

### Phase three: reduce the queen quarter cage to one line (`R1`–`R4`)
- **Checks & Calculations Demanded:**
  - Entry check: Current cage has more than 1 interior rank AND more than 1 interior file.
  - `R1`: Check all 8 adjacent squares around the queen (1 step along rank, file, or diagonal) to see if any safe move creates a `One-line cage` (rank 2/7 or file b/g relative to the corner), and pick the smallest.
  - `R2`: Check the 2 orthogonal adjacent squares (`towards Black` along rank or file) to see if either is safe and retains the cage with the same corner.
  - `R3`: Identify the one or two `Queen shrink targets` (the orthogonal squares next to Q towards Black along dimensions $>1$), compute Chebyshev king distance from WK to each target, pick the nearest target(s), and if distance $>1$, move WK outside the cage to reduce distance to a nearest target.
  - `R4`: If WK is at distance 1 from the nearest shrink target (and neither `R1` nor `R2` could use it because BK is either on the target's line or attacking the other target), play a waiting king move outside the cage that continues to guard that same shrink target.
- **Remembered Facts:** Current cage corner; after `R2`/`R3`/`R4` always return to `R1`; after `R1`, branch to `M1` if the resulting cage is already a `Final cage`, else to `L1`.
- **Cognitive Difficulty (Prediction):** **Prediction:** High. Phase three is the most cognitively demanding phase for a human player because:
  1. `R1` allows 1-step *diagonal* queen moves (including moves like `c6 -> d7` or `c6 -> b5` that step *away* from the corner in one coordinate while stepping to the 2nd rank/file in the other!), whereas `R2` only allows 1-step *orthogonal* moves towards Black.
  2. Understanding why `R2` fails when WK is already guarding a shrink target (`R4` waiting move) requires recognizing that moving Q to the guarded shrink target would put BK *on* the queen's new rank/file (breaking the cage), so WK must mark time (`R4`) to force BK off that line.
- **Plausible Human Mistakes (Prediction):**
  - **Prediction 1 (The `R2`/`R4` trap):** When WK reaches distance 1 from a shrink target (e.g., `d7`), a human player will naturally think *"Now `d7` is guarded by my king, so I can play `Qd7`!"* — overlooking that Black's king on `b7` is standing on rank 7, so `Qd7` destroys the cage and lets Black's king escape!
  - **Prediction 2 (Missing diagonal `R1` moves):** In `R1`, a human player looking at a $3 \times 3$ cage (`Qc6` with corner `a8` and `Ka7`) is likely to check only squares *inside* the $3 \times 3$ box (`b7, b6, c7`) and miss that stepping outward-diagonally to `b5` (`2. Qb5`) is a 1-step diagonal move that creates a $2 \times 4$ one-line cage!
  - **Prediction 3 (Miscounting "interior" lines):** Reading "one interior rank" as having 1 empty rank *between* the queen and the edge rank (rank 6 instead of rank 7).
- **Simpler Equivalent Wording / Rule Proposal (Prediction):**
  - **Prediction:** Replace "one interior rank / file (the queen's rank and file are not counted)" with: *"A two-rank cage (queen on rank 2 or 7) or two-file cage (queen on the b- or g-file)."* And in `R4`, add a parenthetical cue: *"(This happens when Black's king stands on the guarded shrink target's line, preventing the queen from stepping there until Black moves)."*

---

### Phase four: reach the final cage (`L1`–`L3`)
- **Checks & Calculations Demanded:**
  - Entry check: Cage is a one-line cage (queen on rank 2/7 or file b/g) but not yet on the `Cage lock square` (4th square from the corner along the edge).
  - `L1`: Check if Q can move directly to the `Cage lock square` safely while keeping BK in the cage.
  - `L2`: Check if Q can slide along the cage's line closer to the `Cage lock square` safely while keeping BK in the cage.
  - `L3`: Move WK outside the cage to minimize distance to the `Support mating square`; if already on the `Support mating square`, step to an adjacent square outside the cage at distance 1 from it.
- **Remembered Facts:** Always continue at `L1` after `L2` or `L3`; continue at `M1` after `L1`.
- **Cognitive Difficulty (Prediction):** **Prediction:** Low to Moderate. Sliding the queen along the 2nd rank/file toward the 4th square from the corner (`d7`/`b5` etc.) while bringing the king toward the knight-distance support square (`b6`/`c7` etc.) is visually clear.
- **Plausible Human Mistakes (Prediction):**
  - **Prediction 1:** Sliding the queen *past* Black's king or onto Black's king's perpendicular file/rank in `L2` (letting Black escape the one-line cage).
  - **Prediction 2:** Forgetting the second sentence of `L3` when WK arrives on the support mating square early while BK still prevents `L1`, and not realizing WK must oscillate on and off the support mating square to pass the move to Black.
- **Simpler Equivalent Wording / Rule Proposal (Prediction):**
  - **Prediction:** Describe the `Cage lock square` geometrically without a table: *"Slide the queen along its 2nd rank/file until it is 4 squares from the corner (stopping short of Black's king's file/rank), while walking our king outside the cage to the knight-move square (`b6/c7` etc.) that guards the mating square (`b7` etc.)."*

---

### Phase five: mate (`M1`–`M2`)
- **Checks & Calculations Demanded:**
  - `M1`: If WK is not on the `Support mating square`, move WK outside the cage to minimize Chebyshev distance to the `Support mating square`.
  - `M2`: When WK is on the `Support mating square`, move Q to the `Mating square` (`b7, g7, b2, g2`).
- **Remembered Facts:** Continue at `M1` until WK is on the support mating square.
- **Cognitive Difficulty (Prediction):** **Prediction:** Very Low. Once the final 2-by-4 cage is locked, Black's king only oscillates between the corner and its edge neighbour while White's king walks unimpeded to the support square and the queen mates on `b7`/`g7`/`b2`/`g2`.
- **Plausible Human Mistakes (Prediction):** **Prediction:** Stepping the king *into* the 2-by-4 cage (e.g., onto the queen's rank/file) if taking a diagonal shortcut, which could block the queen or stalemate Black.
- **Simpler Equivalent Wording / Rule Proposal (Prediction):** **Prediction:** None needed; `M1` and `M2` are already concise and clear.

---

## 2. Boundary Conditions and Special Cases Audit

### A. Arrival on a Target vs. Already Occupying It
1. **King arriving on vs. already occupying a `Queen shrink target` (`R3` / `R4`):**
   - `R3` checks `distance > 1` and moves to reduce distance (which stops at distance 1, *guarding* the shrink target without stepping onto it, because both queen shrink targets lie on the boundary of the `Queen quarter cage` and `R3` requires moving *outside* the cage!).
   - Thus our king can **never** legally occupy a `Queen shrink target` under `R3`/`R4` (since occupying it would place our king inside the cage's block `[corner, Q]`). Instead, "arrival" for our king in Phase three means reaching distance 1 (`R3` transitions cleanly to `R4`).
2. **King arriving on vs. already occupying the `Support mating square` (`L3`, `ZB4`, `M1`):**
   - In `ZB4` and `M1`: The final cage is already locked, so when our king already occupies the `Support mating square`, `ZB4`/`M1`'s condition ("If our king is not on the support mating square") is false, and the method immediately falls through to `ZB5`/`M2` (`Mate`) on that very turn!
   - In `L3`: The final cage is *not* yet locked (because Black's king is preventing `L1`/`L2`). Here the text explicitly handles already occupying the target: *"If our king is already on the support mating square, move it to an available square outside the queen quarter cage at king distance one from the support mating square"*. As noted in `reading.md` (Finding F5), because distance 1 is the smallest possible Chebyshev distance of any legal king move from a square to a distinct square, the first sentence of `L3` ("smallest king distance to the support mating square") and the second sentence produce the exact same candidate moves when our king is on the support mating square.
3. **Queen already occupying a `Cage lock square` or `Empty edge line`:**
   - If the queen already occupies a `Cage lock square` (forming a `Final cage`), Phase three (`R1`) branches directly to `M1` (skipping Phase four), or on initial entry Phases one–four are skipped and Phase five (`M1`) is entered directly.
   - In `B2`, "If the queen is not on an empty edge line..." explicitly skips `B2` when the queen already occupies an empty edge line, falling through to `B3` (if not in a corner) or `B4` (if already in a corner).

### B. Tied Choices
- **How the text handles ties:** Line 112 states globally: *"If it supplies several candidates, any may be chosen."*
- **Where ties arise in practice (verified in `games.md`):**
  - `ZA1`: Multiple mates in one (e.g., Game 1: `Qd8#` and `Qb7#` in `k1K5/8/8/3Q4/8/8/8/8 w - - 0 1`).
  - `B1`, `B2`, `B3`, `B4`: Multiple queen moves creating a cage (`B1`, e.g., 12 moves in Game 4 move 1), entering an empty edge line (`B2`), or moving to an unattacked corner (`B3`/`B4`, e.g., `Qa8` and `Qh8` in Game 5 move 1).
  - `A1`: Tied minimum-area cages (e.g., when a $2 \times 4 = 8$ cage and a $4 \times 2 = 8$ cage are both reachable in 1 move).
  - `R2`, `R3`, `R4`: Two orthogonal 1-step shrinks (`R2`), multiple king moves reducing distance to a nearest shrink target or approaching two equidistant shrink targets (`R3`, e.g., Game 4 move 4 and Game 5 moves 5–6), or multiple king moves continuing to guard the nearest shrink target (`R4`, e.g., Game 5 move 9).
  - `ZB4`, `L3`, `M1`: Multiple king moves achieving the same minimum Chebyshev distance to the support mating square (e.g., Game 3 move 3, Game 4 moves 6–8, Game 5 moves 14–15).
- **Rules marked `*` (single-move claim):**
  - Rules `ZB1`, `ZB2`, `ZB3`, `ZB5`, `R1`, `L1`, `L2`, and `M2` carry `*`. In all legal positions tested in `games.md`, each of these rules supplied a unique move once chess legality (that Black's king cannot already be in check on White's turn, as shown in Game 3 / Preserved Trial for `R1`) and the meaning of "the other cage lock square" (`ZB3`) are respected.

### C. Zero-Candidate Cases
- Every rule in `kqk.py` separates:
  1. `condition_false`: The rule's guard fails (e.g., `B1` cannot build a cage, `R1` cannot make a one-line cage in 1 step, `R2` cannot shrink orthogonally by 1 square, `M1` finds our king already on the support mating square). The method advances to the next rule in the phase.
  2. `condition_true_no_move`: The rule's guard holds (or the rule is unconditional), yet zero legal moves satisfy the move directive. In all 5 complete games and local checks on legal positions, no legal reachable position produced a `condition_true_no_move` or `PHASE_EXHAUSTED_NO_CANDIDATE` instruction gap.

### D. Goal Reached by Black's Reply
1. **In Phase one (`B2`):**
   - When White plays `B2` (moving the queen to an empty edge line), there is not yet a queen quarter cage (otherwise `B1` would have applied). However, Black's king must then reply, and if Black's king steps *off* the queen's rank/file into a corner block where White's king is outside, **Black's reply itself creates the queen quarter cage!**
   - The instructions explicitly anticipate this in `B2`: *"Then after Black's move, if there is a queen quarter cage, proceed to phase two. Otherwise, continue with B1."*
2. **In Phase three / Phase four (Black's reply moving deeper into the corner):**
   - What if after `R2`, `R3`, or `R4`, Black's reply moves away from the queen's adjacent lines, allowing `R1` (to create a one-line cage) or `L1` (to lock the final cage)? Because `R2`, `R3`, and `R4` all continue with `R1` (and `L2`, `L3` continue with `L1`), the method immediately checks `R1` (or `L1`) on the very next turn and capitalizes on Black's reply.
   - Note that a queen quarter cage's size and one-line/final status depend only on the **queen's square** and the **corner** (provided Black's king remains strictly inside the cage). Since Black's king can never legally cross the queen's rank or file to leave the cage, Black's reply can never change a non-one-line cage into a one-line cage or a non-final cage into a final cage on Black's own turn; only a queen move (`A1`, `R1`, `R2`, `L1`, `L2`) changes the cage's dimensions.

---

## 3. Ranked Primary Wording Points (At Most Three)

We distinguish below between **actual wording uncertainties we had to resolve for implementation** and **wording points that were clear upon cross-checking but listed for completeness / human usability**:

### Rank 1 (Actual Wording Uncertainty Resolved): Target Selection in `R3` ("from a nearest queen shrink target ... to that target")
- **Quoted Text:** `"If our king is at king distance greater than one from a nearest queen shrink target, move our king to a square outside the queen quarter cage that reduces its king distance to that target"` (`instructions.md`, lines 213–216).
- **Uncertainty Encountered:** When a cage has two `Queen shrink targets` $T_1, T_2$, does "a nearest queen shrink target" mean (a) any target among $\arg\min_{T} \text{dist}(WK, T)$ (so if $\text{dist}(WK, T_1) = 1$ and $\text{dist}(WK, T_2) = 2$, the minimum distance is $1 \not> 1$ and `R3` is false, falling through to `R4`), or (b) any shrink target that is at distance $>1$?
- **Resolution & Consequence:** Reading (a) strictly respects the word "nearest" and is essential for `R4` ("If our king is at king distance one from the nearest queen shrink target...") to ever be reachable when two shrink targets exist (as occurs repeatedly in Games 4 and 5 when WK guards one shrink target at distance 1 while the other shrink target is at distance 2).

### Rank 2 (Actual Wording Uncertainty Resolved): Identifying "the other cage lock square of Black's starting corner" in `ZB3`
- **Quoted Text:** `"Move diagonally to the other cage lock square of Black's starting corner"` (`instructions.md`, lines 153–154).
- **Uncertainty Encountered:** In Phase zero B, the memory definition (lines 59–60) and `ZB2` (lines 151–152) explicitly instruct the player to remember `Black's starting corner`, but do *not* explicitly state to remember which of that corner's two cage lock squares was the blocked one in `ZB2`. Furthermore, from the intermediate square reached by `ZB2` (e.g., `c6` for corner `a8`), *both* cage lock squares of `a8` (`d7` and `b5`) lie 1 step diagonally from `c6`!
- **Resolution & Consequence:** In `kqk.py` (`eval_ZB3`), "the other cage lock square of Black's starting corner" is resolved as the cage lock square of `Black's starting corner` other than the one from `ZB2` whose lock square or orthogonal board-edge neighbour is occupied by our king (which remains occupied by our king on `ZB3` since our king did not move in `ZB2`). Without excluding the blocked cage lock square, `ZB3` on `1k1K4/8/2Q5/8/8/8/8/8 w - - 2 2` (Game 2 move 2) would allow moving to `d7` (where `Kd8` is inside the `a8..d7` block, failing to form a final cage!).

### Rank 3 (Clear After Cross-Check, High Human Impact — Prediction): Definition of "interior rank" and "interior file" in `One-line cage`
- **Quoted Text:** `"**One-line cage.** A queen quarter cage with exactly one interior rank or exactly one interior file. The queen's rank and file are not counted."` (`instructions.md`, lines 41–43).
- **Status:** Clear for implementation because the second sentence ("The queen's rank and file are not counted") and the `Cage lock squares` table (`d7, b5` for `a8`) specify that the board-edge rank and file *are* counted among the "interior" ranks/files of the cage (i.e., "interior to the queen's fence").
- **Human Usability Consequence (Prediction):** **Prediction:** High risk of human misreading on first encounter because "interior" in everyday usage excludes outer board edges; calling them *"ranks/files inside the cage (excluding the queen's rank and file)"* removes the ambiguity immediately.
