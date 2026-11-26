# Human Usability Review of `KQK knight follow` (`usability.md`)

> **Epistemic Notice:** Every evaluation of cognitive load, human error likelihood, and usability below is explicitly marked as a **Prediction**. Algorithmic or AI execution does not establish human over-the-board usability. All wording and rule-simplification proposals are placed in this document rather than in `reading.md`.

---

## 1. Cross-Phase Memory and Flow Demands

- **Prediction (Phase & referral state tracking):** Across turns, a human player does not merely evaluate the board from scratch (`Phase 0 -> 1 -> 2 -> 3 -> 4`); they must remember whether the previous rule instructed them to:
  1. **proceed to a phase** (`1.1`, `1.2` when a valid quarter cage exists, `2.1`, `2.2` when knight distance is reached), which requires checking the target phase's entry condition and cascading forward if it fails; or
  2. **continue with a specific rule** (`1.2` fallback -> `1.1`; `1.3` -> `1.1`; `2.2` fallback -> `2.1`; `3.1` -> `4.1`; `3.2/3.3/3.4/3.5` -> `3.1` or `4.1`; `4.1` -> `4.1`), which skips the phase entry check.
- **Prediction (Table memorization vs. geometric derivation):** The table ofFinishing squares (`Queen cage lock square`, `Support mating square`, `Mating square` for each of the four corners `a8, h8, a1, h1`) contains 8 rows. A human player will almost certainly remember these by symmetry (relative to the corner: mating square is $(1,1)$ diagonally inward; support mating square is $(2,2)$ diagonally inward; queen cage lock squares are $(3,1)$ and $(1,3)$ inward, i.e., a camel's move / one step beyond a knight's move along the second line from the edge) rather than memorizing 8 separate coordinate triples.

---

## 2. Phase-by-Phase Usability Analysis

### Phase zero: corner mate (`0.1`)

- **Demanded checks, calculations, and remembered facts:**
  - **Checks:** (1) Is Black's king currently in one of the four corners (`a8, h8, a1, h1`)? (2) Does White's king stand adjacent (including diagonally) to the square diagonally next to that corner (`b7, g7, b2, g2`)? (3) Can White's queen legally move to that square in one move?
  - **Calculations:** Verify the queen's ray to the mating square is unblocked by White's king.
  - **Remembered facts:** None (evaluated only at the start of the method on Move 1).
- **Prediction (Cognitive difficulty):** **Low.** Corner mate in one with king support is a basic visual pattern for any chess player.
- **Prediction (Plausible human mistakes):**
  - **Trying to re-enter Phase zero later in the game:** Because phases go forward only, if an opportunity for an immediate `b7/g7/b2/g2` mate arises mid-game during Phase 1, 2, or 3 (for instance, when White's king already happens to guard `b7` and Black steps into `a8`), a human player will naturally want to play `Qb7#` immediately, whereas the literal method forbids returning to Phase zero and forces locking the target cage (`3.1`) and marching the king specifically to the support mating square `c6` (`4.1`) before mating (`4.2`).
- **Simpler equivalent wording or rule (Proposal):**
  - *Proposal:* Make `0.1` an unconditional check at the start of *every* turn ("At any point in the game, if Black's king is in a corner and the queen can safely move to the square diagonally next to that corner to deliver checkmate, play it"), or state explicitly in Phase zero that it is checked only on Move 1.

---

### Phase one: build a valid quarter cage (`1.1`, `1.2`, `1.3`)

- **Demanded checks, calculations, and remembered facts:**
  - **Checks on Phase 1 entry:** Verify that *none* of the four corners currently forms a valid quarter cage with the queen's current square (i.e. either Black's king is on the queen's rank/file, or White's king lies inside/on the boundary of the rectangle `[queen, corner]`, or the queen is at offset $(1,1), (1,2), (2,1)$ from that corner).
  - **Calculations in `1.1`:** Scan all legal queen moves (up to 27 squares); for each destination square $s$:
    1. Check safety: is $s$ adjacent to White's king OR not adjacent to Black's king?
    2. Identify which quadrant of $s$ contains Black's king (if Black's king is not on $s$'s rank or file); let its corner be $c$.
    3. Check that White's king is strictly outside the rectangle $[s, c]$ (including its boundary ranks and files!).
    4. Check that $s$ is neither diagonally adjacent to $c$ nor a knight's move from $c$.
  - **Calculations in `1.2`:** If no move satisfies `1.1`, determine which of `{rank 1, rank 8, a-file, h-file}` have neither king standing on them ("king-free edge lines"). Check whether the queen is currently in a corner or on one of those king-free edge lines. If not, find a legal queen move to a square on a king-free edge line not adjacent to Black's king.
  - **Calculations in `1.3`:** If `1.1` and `1.2` do not apply, find a legal queen move to an unoccupied corner not adjacent to Black's king.
  - **Remembered facts:** After `1.1`, remember to proceed to Phase 2 after Black's reply. After `1.2`, remember to check *after Black's reply* whether a valid quarter cage exists (if so, proceed to Phase 2; otherwise return to `1.1`). After `1.3`, remember to return to `1.1`.
- **Prediction (Cognitive difficulty):** **Medium-High.** Checking the "valid quarter cage" conditions over all candidate queen moves requires visualizing variable-sized rectangles `[s, corner]` and verifying that White's king is not even on the boundary rank or file of `[s, corner]`.
- **Prediction (Plausible human mistakes):**
  1. **Boundary confusion on "our king is outside the whole block":** A human player frequently treats a king standing on the queen's rank or file (the fence line of the cage) as helping to guard the cage rather than violating "outside the whole block" (which includes both opposite corners and therefore the entire boundary).
  2. **Forgetting the knight-move exclusion from the corner:** When building a cage in `1.1`, a human may move the queen to `c7` or `b6` against a king near `a8`, forgetting that a $2 \times 3$ block is an *invalid* quarter cage (`Valid quarter cage` excludes knight distance from the corner to prevent immediate corner stalemate).
  3. **Choosing a suboptimal tied move in `1.1`:** Because `1.1` treats any valid quarter cage equally, a human (or untuned tie-breaker) can build a very wide cage or one where the queen is not at knight distance when a knight-distance cage move was simultaneously available in `1.1`.
  4. **Misidentifying "king-free edge line" in `1.2`:** A human may forget that *our own king* standing on an edge rank/file disqualifies that edge line from being "king-free", or may think a king on a corner only disqualifies one of the two edge lines through that corner.
- **Simpler equivalent wording or rule (Proposal):**
  - *Proposal for Quarter cage boundary:* Explicitly add: *"Our king may not stand inside the rectangle or on its boundary ranks and files."*
  - *Proposal for `1.1` tie-breaking:* Recommend preferring a valid quarter cage move that simultaneously places the queen at knight distance from Black's king (which immediately satisfies Phase 2's goal and enters Phase 3 on the next move).

---

### Phase two: establish knight distance (`2.1`, `2.2`)

- **Demanded checks, calculations, and remembered facts:**
  - **Checks on Phase 2 entry:** Verify that a valid quarter cage exists, that it is not yet a target cage (queen not on a lock square of that corner), and that the queen is not currently a knight's move from Black's king.
  - **Calculations in `2.1`:** Find the (up to 8) squares at knight distance from Black's king; check whether the queen can legally reach one of them while preserving a valid quarter cage *with the same corner* (White's king still outside the new rectangle, Black's king still inside and not on the queen's rank/file, and the new queen square not at offset $(1,1), (1,2), (2,1)$ from the corner).
  - **Calculations in `2.2`:** If no move satisfies `2.1`, scan legal queen moves to any rank or file adjacent to Black's king's rank or file, checking that the destination is guarded by White's king or not attacked by Black's king, and preserves a valid quarter cage with the same corner.
  - **Remembered facts:** Must remember **which corner** is the current valid quarter cage's corner ("keeping a valid quarter cage with the same quarter cage corner"). After `2.1`, proceed to Phase 3 after Black's reply. After `2.2`, check *after Black's reply* whether the queen is now at knight distance (if so, proceed to Phase 3; else resume at `2.1`).
- **Prediction (Cognitive difficulty):** **Medium.** Finding knight-distance squares from Black's king (`2.1`) is easy, but `2.2` requires filtering all four adjacent lines (two ranks and two files next to Black's king) against the cage preservation condition and king-safety condition.
- **Prediction (Plausible human mistakes):**
  1. **Confusion when Black's king is in the corner during Phase 2:** If White builds a valid quarter cage in `1.1` (e.g., `Qe6` with `Kb8`) and Black immediately steps into the corner (`...Ka8`), White enters Phase 2 with Black's king *in the corner*. A human player trying `2.1` (`Move to knight distance`) will find that the only knight-distance squares (`b6, c7`) are forbidden because they are a knight's move from the corner! The player must realize `2.1` fails and use `2.2` (moving to rank 7 or file b, e.g. `Qd7` or `Qe7`) to drive Black's king back out of the corner.
  2. **Forgetting to check Phase 3's entry condition when `2.1` or `2.2` lands directly on a lock square:** When `2.1` or `2.2` moves the queen directly to a lock square (like `d7` or `b5` for `a8`), the rule says `"proceed to phase three"`, which only reaches Phase 4 because the player remembers the general meta-rule on line 89 (`check its entry condition; if it does not hold, proceed to the next phase`). A human is very likely to enter Phase 3 (`3.1`) instead of skipping to Phase 4 (`4.1`).
- **Simpler equivalent wording or rule (Proposal):**
  - *Proposal:* In `2.1` and `2.2`, state explicitly: *"If there is now a target cage, proceed to phase four; otherwise proceed to phase three"* (matching the explicit style already used in `3.4`).

---

### Phase three: follow at knight distance until the target cage is reached (`3.1`, `3.2`, `3.3`, `3.4`, `3.5`)

- **Demanded checks, calculations, and remembered facts:**
  - **Checks & priority order:** On every turn in Phase 3, the player must check five rules in strict priority order:
    1. **`3.1 Corner finish`:** Is Black's king in a corner? If so, move the queen to a lock square of that corner (`d7/b5` for `a8`, `e7/g5` for `h8`, `d2/b4` for `a1`, `e2/g4` for `h1`).
    2. **`3.2 Invert from edge rank`:** Is the queen on rank 1 or rank 8 *and* currently at knight distance from Black's king? (This happens when Black's king just stepped from one knight-distance square to another!) If so, move the queen along its file to the other square at knight distance from Black's king.
    3. **`3.3 Invert from edge file`:** Is the queen on the a-file or h-file *and* currently at knight distance from Black's king? If so, move the queen along its rank to the other square at knight distance from Black's king.
    4. **`3.4 Follow`:** Can the queen move to a square at knight distance from Black's king while keeping a valid quarter cage with the *same* corner (even if the queen is already at knight distance)?
    5. **`3.5 King waiting move`:** Otherwise, move White's king to any legal square outside the valid quarter cage.
  - **Remembered facts:**
    - Which corner is the current valid quarter cage corner (and notice that after `3.2` or `3.3`, the quarter cage corner *inverts* to the opposite end of that file or rank!).
    - In `3.4`, check *immediately after White's move* whether a target cage was reached; if so, remember to continue with `4.1` after Black's move, else continue with `3.1`.
- **Prediction (Cognitive difficulty):** **High (the most error-prone phase for a human).** Specifically:
  - Rules `3.2` and `3.3` only trigger in the rare event that the queen landed on an outer edge line (`rank 1, rank 8, a-file, h-file`) *and* Black's king moved to a square that is *still* at knight distance from that edge-line queen.
  - In `3.4`, the clause `"(also if the queen is already at knight distance)"` requires the player to keep moving the queen between the two knight-distance squares when Black's king remains at knight distance, *unless* the other square is blocked/invalid (in which case `3.5` makes a king waiting move).
- **Prediction (Plausible human mistakes):**
  1. **Missing `3.2` / `3.3` or forgetting that `3.2` / `3.3` flips the quarter cage corner:** Because `3.2` and `3.3` do not say "keeping the same quarter cage corner" (in fact, they *invert* the cage corner from e.g. `a8` to `h8` or `a8` to `a1`!), a human player who thinks the target corner is fixed for the whole game will be shocked when `3.2` or `3.3` flips the cage toward the opposite corner.
  2. **Forgetting to move the queen in `3.4` when it is *already* at knight distance:** When Black's reply leaves Black's king still at knight distance from the queen (e.g. `Qd6` and Black moves `Kb7-c8`), a human player who thinks "my goal in Phase 3 is to stay at knight distance" may make a king waiting move (`3.5`) instead of moving the queen (`3.4` `Qd6-e7`, required by `"(also if the queen is already at knight distance)"`).
  3. **Moving White's king into the path of future cage progression in `3.5`:** Because `3.5` allows moving White's king to *any* square outside the valid quarter cage, a human might step the king adjacent to the cage boundary where it blocks the next `3.4` queen move, necessitating another waiting move.
- **Simpler equivalent wording or rule (Proposal):**
  - *Proposal for `3.1`:** Explicitly include `"keeping a valid quarter cage"` in `3.1` ("If Black's king is in a corner, move the queen to a queen cage lock square of that corner that forms a target cage") so the rule is self-contained without relying on the Note.
  - *Proposal for `3.2` / `3.3`:** Add a short note explaining that inverting from an edge rank or file switches the active quarter cage corner to the corner on the other side of Black's king.

---

### Phase four: mate (`4.1`, `4.2`)

- **Demanded checks, calculations, and remembered facts:**
  - **Checks & calculations in `4.1`:**
    1. Identify the target cage's corner and its support mating square (`c6` for `a8`, `f6` for `h8`, `c3` for `a1`, `f3` for `h1`) and mating square (`b7, g7, b2, g2`).
    2. Check if White's king is already on the support mating square.
    3. If not: does White's king share a rank or file with the support mating square?
       - If yes: step 1 square along that rank or file towards it.
       - If no: check the 1-square diagonal step towards the support mating square. Does that square lie inside (or on the boundary of) the target cage rectangle `[queen, corner]`? If not, play the diagonal step; if it would enter the cage (which happens only from `e8` for `[a8, d7]`, `a4` for `[a8, b5]`, and their corner symmetries), take the orthogonal 1-square step towards the support mating square that stays outside the cage.
  - **Calculations in `4.2`:** Once White's king is on the support mating square, move the queen to the mating square (`b7, g7, b2, g2`) for checkmate.
  - **Remembered facts:** Continue at `4.1` after each Black move until `4.2` delivers mate.
- **Prediction (Cognitive difficulty):** **Low.** Once the target cage (`d7` or `b5` for `a8`) is locked, Black's king is trapped in a 2-square or 3-square corner prison (`a8/b8` or `a8/a7`) while White's queen never moves again until `4.2`. Marching White's king to `c6/f6/c3/f3` while staying outside the rectangle is intuitive.
- **Prediction (Plausible human mistakes):**
  1. **Mating one move early from an adjacent square (`c7` or `b6`) instead of reaching `c6`:** If White's king approaches `c6` via `c7` (for `[a8, b5]`) or `b6` (for `[a8, d7]`), `b7` is *already* guarded by White's king! If Black's king happens to be on `a8` (or even `b8`/`a7`, since `Qb7#` mates both `a8` and `b8`/`a7` when supported!), a human player will be strongly tempted to play `Qb7#` one move early rather than taking one more king step to `c6` (`4.1`) as literally prescribed.
  2. **Stepping onto the boundary of the target cage from `e8` or `a4`:** From `e8` (with target cage `[a8, d7]`), the diagonal step towards `c6` is `d7` (occupied by the queen) and the horizontal step is `d8` (inside the target cage `[a8, d7]`, which leaves `d8` adjacent to `Kb8` or inside the rectangle); a careless player might try `Kd8` instead of `Ke7`.
- **Simpler equivalent wording or rule (Proposal):**
  - *Proposal for `4.1` / `4.2`:** Allow `4.2` whenever White's king *already guards* the mating square ("If our king guards the mating square, move the queen to the mating square. This is mate. Otherwise, move our king one step towards the support mating square, staying outside the target cage"), which saves 1 move whenever the king approaches via `b6` or `c7` and aligns Phase 4 with Phase 0.
