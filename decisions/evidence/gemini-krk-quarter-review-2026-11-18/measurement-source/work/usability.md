# Human Usability Assessment (Predictions Only)

> **Important disclaimer:** **No human usability testing has been performed.** AI implementation and bounded sample games do **not** establish human usability. Every statement below about cognitive load, error modes, or wording clarity is marked **`[Prediction]`**. References to rule counts or move traces from our script runs are marked **`[Observed computation — not human testing]`**. All proposed wording simplifications are placed here rather than in `reading.md` or `reading-addendum.md`.

---

## Global Control Flow & Definitions

- **Checks & calculations demanded:**
  - `[Prediction]` Before move 1 (and after phase transitions), the player must check phase entry conditions in order (`1 -> 2 -> 3 -> 4 -> 5`) using four spatial concepts: `connected`, `quarter cage` (valid vs. 2×2 invalid), `one-line quarter cage`, and `target cage`.
  - `[Prediction]` During play, the player must distinguish between `"proceed to phase P"` (recheck P's entry condition and possibly skip P) and `"continue with rule X"` (jump straight to rule X without rechecking the phase entry condition).
- **Remembered facts demanded:**
  - `[Prediction]` Current phase/rule resume pointer, active manoeuvre step (`3.2`, `5.R2`, `5.F2`, `Corner A/B`), and (throughout Phase 4) the two fixed lock squares plus R vs. F orientation.
- **Predicted difficulty:**
  - `[Prediction]` Moderate-to-high initially. While the chess concept ("box Black's king into a corner with a king-protected rook") is intuitive, the formal distinction between `proceed to phase P` and `continue with rule X`, plus remembering that a `quarter cage` requires White's king to be *strictly outside the entire rectangle* (including the rook's rank and file boundary), creates real cognitive overhead at the board.
- **Plausible human mistakes:**
  - `[Prediction]` Treating a rook on the same rank/file as Black's king as forming a quarter cage (forgetting `"not on the rook's rank or file"`).
  - `[Prediction]` Treating a block that contains White's king on the rook's rank/file boundary as a quarter cage (forgetting `"outside the whole block"`).
  - `[Prediction]` Forgetting the 2×2 exclusion (`invalid quarter cage`) and accidentally stalemating Black's king in a corner when improvising.
- **Simpler wording proposal (untested):**
  - `[Prediction]` Add a 1-sentence visual summary (marked as a Note or definition aid) for **Quarter cage**: *"The rook splits the board into four quadrants around it; a quarter cage exists when Black's king is strictly inside one quadrant and White's king is not in that quadrant or on its two bordering rook segments."*

---

## Phase One: Connect King and Rook (`1.1`–`1.4`)

- **Checks & calculations demanded:**
  - Entry check: is R adjacent (including diagonally) to WK?
  - `1.1`: Is BK in a corner AND are the kings in opposition?
  - `1.2`: Does any legal rook move to a square adjacent to WK also form a *valid* (non-2×2) quarter cage?
  - `1.3`: Does any legal rook move land adjacent to WK?
  - `1.4`: Move R to WK's file/rank or an adjacent file/rank, avoiding squares next to BK.
- **Remembered facts demanded:**
  - `[Prediction]` Low (1 move look-back: after `1.4`, remember to resume at `1.1`; after `1.2`/`1.3`, remember whether to jump to Phase 3 or Phase 2).
- **Predicted difficulty:**
  - `[Prediction]` Low-to-moderate. `1.2` is the hardest check in Phase 1 because it asks the player to visualize *two* future conditions simultaneously (guarded by WK AND forming a valid non-2×2 quarter cage) across up to three candidate rook squares.
- **Plausible human mistakes:**
  - `[Prediction]` Playing `1.3` (connecting immediately) when `1.2` was available, or choosing a `1.2` square that actually builds a 2×2 invalid cage.
  - `[Prediction]` In `1.4`, placing the rook adjacent to Black's king (hanging the rook) by overlooking `"not attacked by Black's king"`.
  - `[Prediction]` Missing `1.1` after `1.4` when Black's reply steps into a corner in opposition.
- **Simpler wording proposal (untested):**
  - `[Prediction]` Because `1.2` and `1.3` both connect the rook and `"proceed to phase two"` automatically skips Phase 2 whenever a valid quarter cage exists, `1.2` and `1.3` could be unified visually for humans as: *"Connect the rook to a square guarded by our king, preferring one that builds a valid quarter cage if possible; then proceed to phase two (skipping straight to phase three if a valid quarter cage already exists)."* (Note: keeping `1.2` prioritized avoids an unnecessary Phase 2 step, as seen in `[Observed computation — not human testing]` Game 2 where `1.2` skipped Phase 2 directly.)

---

## Phase Two: Build the Quarter Cage (`2.1`–`2.3`)

- **Checks & calculations demanded:**
  - Entry check: no quarter cage, OR invalid 2×2 quarter cage.
  - `2.1`: BK in corner and opposition?
  - `2.2`: Can R move to a square guarded by WK that builds a valid quarter cage?
  - `2.3`: Is R on WK's rank (move R 1 square along file) or WK's file (move R 1 square along rank)? Then *after Black's reply*, check whether a valid quarter cage now exists.
- **Remembered facts demanded:**
  - `[Prediction]` Low, except `2.3` requires remembering to inspect the board *after Black's move* to decide between Phase 3 and `2.1`.
- **Predicted difficulty:**
  - `[Prediction]` Low-to-moderate. The geometric step in `2.3` ("step 1 square perpendicular off the shared line") is simple once understood.
- **Plausible human mistakes:**
  - `[Prediction]` In `2.2`, moving R to a square guarded by WK where WK lies *on the edge of the new rectangle* (so no quarter cage is actually formed).
  - `[Prediction]` In `2.3`, picking a suboptimal direction among `"in either direction"` — `[Observed computation — not human testing]` in Game 3 (`k7/2KR4/8/8/8/8/8/8 w - - 0 1`), both `d7d6` and `d7d8` are legal under `2.3`, yet `d7d6` mates in 3 moves whereas `d7d8` takes 14 moves. A human following `2.3` literally may feel puzzled why checking Black's king (`Rd8+`) lengthens the game so much.
  - `[Prediction]` Forgetting to check `2.1` on returning from `2.3` if Black's reply steps into a corner in opposition.
- **Simpler wording proposal (untested):**
  - `[Prediction]` In `2.3`, replace the assertion `"Otherwise the rook is on our king's file:"` with an explicit condition `"If the rook is on our king's file:"` (or note why diagonal connections are always resolved before `2.3`).

---

## Phase Three: Reduce the Quarter Cage to One Line (`3.1`–`3.4`)

- **Checks & calculations demanded:**
  - Entry check: no one-line quarter cage.
  - `3.1`: Among rook moves to squares guarded by WK keeping the same corner and yielding a smaller valid quarter cage, pick the smallest area. Also check *immediately after White's move* whether the cage is now one-line (2 ranks or 2 files).
  - Pre-`3.2` calculation: identify the two `king shrink targets` (squares next to R towards the cage's corner).
  - `3.2`: Two-move manoeuvre — step 1 moves WK to a shrink target; step 2 (after Black's reply) checks whether WK is on R's rank to pick R's axis, moves R 1 square towards BK's rank/file, and checks *after the rook move* whether the cage is now one-line.
  - `3.3`: Check if WK is at distance 1 from a shrink target blocked by BK; if so, evaluate a 4-way `if / else if / else if / else` decision tree involving `WK on R's file`, `kings share a file`, `WK on R's rank`, and `guarding the rook`.
  - `3.4`: Move WK orthogonally onto R's file or R's rank.
- **Remembered facts demanded:**
  - `[Prediction]` Medium-high during `3.2` (must remember you are mid-manoeuvre and execute `3.2` step 2 rather than restarting at `3.1` after Black's reply) and during the post-White-move vs. post-Black-reply phase-4 check in `3.1`/`3.2`.
- **Predicted difficulty:**
  - `[Prediction]` **Highest cognitive load in the entire method.** `[Observed computation — not human testing]` Phase 3 accounts for the largest share of moves in central starting positions (e.g., 10 of 23 moves in Game 2 and 7 of 15 moves in Game 1). In particular, Rule `3.3`'s four-branch nested text is much harder to recall verbatim than its underlying visual pattern.
- **Plausible human mistakes:**
  - `[Prediction]` Confusing the four branches of `3.3`, or stepping WK away from guarding the rook.
  - `[Prediction]` In `3.2` step 2, checking `3.1` after Black's reply instead of completing the two-move manoeuvre.
  - `[Prediction]` Forgetting `"with the same quarter cage corner"` in `3.1` and accidentally flipping the cage to an opposite corner (expanding the escape space).
  - `[Prediction]` Picking a `3.1` move that shrinks to a 2×2 *invalid* cage (though in Phase 3, a cage ≥3×3 shrunk by 1 square along one axis stays ≥2×3; moving 2 squares could theoretically tempt a human if misreading).
- **Simpler wording proposal (untested):**
  - `[Prediction]` Rule `3.3` can be expressed much more visually in two symmetric lines instead of four nested `if/else` clauses:
    - *"Consider the rook line (rank or file) separating our king from the blocked shrink target. If our king is on the rook's other line (file or rank), step one square towards Black's king (onto Black's king's file or rank). Otherwise, step one square back onto that rook line, guarding the rook."*
  - `[Prediction]` In `3.1` and `3.2`, simplify `"if after White's move there is a one-rank quarter cage or a one-file quarter cage"` to `"if after White's move there is a one-line quarter cage"` (using the already-defined term).

---

## Phase Four: Build the Target Cage (`4.R1`–`4.R4`, `4.F1`–`4.F4`)

- **Checks & calculations demanded:**
  - Entry check: not already in the target cage.
  - On entry: determine and **fix** two squares (`rook cage lock square` and `king cage lock square`, both a knight's move from the cage's corner, one inside and one outside the cage) and choose the R vs. F track.
  - `4.R1`/`4.F1`: If R is not on its lock square, shrink the cage to the smallest valid quarter cage guarded by WK with the same corner.
  - `4.R2`/`4.F2`: If R is on its lock square and WK can step onto its lock square, do so and jump directly to `5.R1`/`5.F1`.
  - `4.R3`/`4.F3`: If the kings are in vertical (4.R3) or horizontal (4.F3) opposition (`share a file/rank with one square between them`), step WK onto R's file/rank guarding R.
  - `4.R4`/`4.F4`: 3-branch king positioning towards `king cage lock square` (walk along lock rank/file; or step diagonally off R's rank/file outside the cage guarding R; or step onto R's rank/file).
- **Remembered facts demanded:**
  - `[Prediction]` Medium: must remember the two fixed lock squares (a knight's move from the corner) and whether the track is `R` or `F` across multiple turns (`[Observed computation — not human testing]` up to 10 consecutive moves in Game 2 and Game 3). However, because the Note observes that the lock squares do not change while the one-line cage keeps its corner, a human can also visually re-identify them from the corner in 1 second rather than holding them purely in working memory.
- **Predicted difficulty:**
  - `[Prediction]` Moderate. The duplication of `4.R1`–`4.R4` and `4.F1`–`4.F4` looks long on paper, but once a player grasps the "walk king ahead on the outer rank/file, drag rook behind, step back once if Black takes opposition" rhythm, it is predicted to feel simpler than Phase 3.
- **Plausible human mistakes:**
  - `[Prediction]` Swapping `rook cage lock square` and `king cage lock square` (both are a knight's move from the corner; e.g., for corner `a8` in a one-rank cage, `c7` vs. `b6`).
  - `[Prediction]` Applying `4.R` rules to a `4.F` cage (or vice versa) — mixing rank and file terminology under time pressure.
  - `[Prediction]` Missing `4.R3`/`4.F3` opposition and stepping past the opposition, allowing Black's king to stall or requiring an extra tempo.
  - `[Prediction]` Confusing the `4.R4` diagonal move (stepping *outside* the cage while guarding R) with stepping onto the rook's rank/file.
- **Simpler wording proposal (untested):**
  - `[Prediction]` In `4.R3`/`4.F3`, use the already-defined term **opposition** (`"If the kings are in opposition along a file [rank]..."`) and specify `"one square along its rank [file]"` if rank/file movement is intended, reducing scanning effort.
  - `[Prediction]` Present `4.R` and `4.F` as a single parameterized table (e.g., *"long axis"* vs. *"short axis"*) or side-by-side columns so humans recognize the exact symmetry rather than memorizing eight separate rules.

---

## Phase Five: Mate (`5.R1`–`5.R2`, `5.F1`–`5.F2`)

- **Checks & calculations demanded:**
  - Entry check (only if starting directly in Phase 5): is the target cage present? And is it one-rank or one-file?
  - `5.R1`/`5.F1`: Is BK in the corner? If so, slide R along its file/rank to BK's rank/file (mate).
  - `5.R2`/`5.F2`: Otherwise, step R 1 square along its file/rank to the square guarded by WK (waiting move); after Black's forced move to the corner, slide R along that same line onto BK's rank/file (mate).
- **Remembered facts demanded:**
  - `[Prediction]` Very low (just the 1-move waiting manoeuvre in `5.R2`/`5.F2`).
- **Predicted difficulty:**
  - `[Prediction]` Very low. This is the easiest phase of the method.
- **Plausible human mistakes:**
  - `[Prediction]` Moving the rook to the *corner's* rank/file immediately when Black is on the non-corner square (`b8` instead of `a8`), giving a non-mating check instead of playing the waiting move `5.R2.1`.
  - `[Prediction]` Playing the waiting move in the wrong direction (away from WK instead of to the square guarded by WK, or into the cage).
- **Simpler wording proposal (untested):**
  - `[Prediction]` Combine 5.R and 5.F in one brief visual instruction: *"If Black's king is in the corner, deliver mate on Black's king's edge line. Otherwise, pull the rook one square back along its mating line next to our king; after Black steps into the corner, deliver mate."*

---

## Corner Mating Task (`A` and `B`, called from `1.1` / `2.1`)

- **Checks & calculations demanded:**
  - Determine whether kings share a file (`A`) or a rank (`B`).
  - Check whether R is on the kings' line or an adjacent line:
    - If not: slide R to BK's edge line (1-move mate).
    - If yes: execute 3-move manoeuvre: (1) slide R to the line 2 away from the kings' edge line; (2) step R 1 square farther from BK's other edge line (or 1 square the other way if at the board edge); (3) slide R to BK's edge line (mate).
- **Remembered facts demanded:**
  - `[Prediction]` Low-to-moderate: must track step 1 → 2 → 3 of the 3-move manoeuvre and remember the direction flip if step 2 hits the board edge (`[Observed computation — not human testing]` exercised in Game 5 on `c1 -> c2`).
- **Predicted difficulty:**
  - `[Prediction]` Low-to-moderate. The 1-move mate is immediate; the 3-move manoeuvre is straightforward once practiced, though the phrasing `"two files away from the kings' edge file"` and `"farther from Black's king's rank"` requires brief coordinate orientation for corners like `h1` or `h8`.
- **Plausible human mistakes:**
  - `[Prediction]` Playing step 1 to the file *adjacent* to the kings' edge file (1 file away instead of 2), allowing Black's king to attack the rook after stepping out of the corner.
  - `[Prediction]` Playing step 2 *towards* Black's king when not on the board edge, or trying to give check on move 2 instead of waiting.
  - `[Prediction]` Overlooking the `1.1`/`2.1` trigger entirely and accidentally stalemating Black in Phase 1 or 2.
- **Simpler wording proposal (untested):**
  - `[Prediction]` In step 1, clarify `"two files away from the kings' edge file"` as `"to the c-file (if kings are on the a-file) or f-file (if kings are on the h-file)"` (and analogously 3rd/6th rank for Branch B), which eliminates mental subtraction across all four corners.
