# KQK Knight Follow Usability Prediction

## Inputs Used
- **Method specification:** `/review/instructions.md`
- **Frozen API documentation:** `/review/core-api.md` and `/review/implementation.md`
- **Standalone driver:** `/review/games.py` (imports `core`, `selector`, `chess`, and `chess.pgn` at runtime; runs 5 legal initial KQK positions covering entry into Phases 1–4, choosing the lexicographically first legal UCI move for White candidates and Black replies).

---

## Predicted Checks and Facts Needed by the Player per Phase

### Global Facts Tracked Across Turns
- Piece coordinates (`white_king`, `white_queen`, `black_king`).
- Resumption state (`START` / `PROCEED_PHASE` checking entry conditions vs. `CONTINUE_RULE` jumping directly to a numbered rule).
- Active quarter cage geometry: fixed board corner, queen–corner rectangle bounds, cage validity (queen not at knight distance from the corner), and cage area ($\text{width} \times \text{height}$).

### Phase 1: Build a Quarter Cage
- **Entry check:** Verify whether no quarter cage exists or the current quarter cage is invalid ($2 \times 3$ or $3 \times 2$).
- **Facts needed:** Squares guarded by White's king, squares attacked by Black's king, which outer edge lines (`rank 1`, `rank 8`, `a-file`, `h-file`) contain neither king (empty edge lines), and which board corners are unoccupied.
- **Rule checks:**
  - **1.1:** Scan legal queen moves to safe or king-guarded squares and test if any creates a valid quarter cage (Black's king inside the queen–corner rectangle off the queen's rank/file; White's king outside). Check if the move gives immediate checkmate.
  - **1.2:** Check that the queen is neither in a corner nor on an empty edge line; find a legal queen move to an empty edge line not attacked by Black's king (note: literal rule 1.2 omits the king-guard exception). After Black's reply, recheck whether a valid quarter cage now exists.
  - **1.3:** Find a legal queen move to a free corner not attacked by Black's king.

### Phase 2: Shrink the Quarter Cage as Much as Possible
- **Entry & Rule 2.1 check:** Holding the valid quarter cage's corner fixed, test all legal queen moves along its rank, file, or diagonal to safe or king-guarded squares that preserve a valid quarter cage with that same corner and strictly reduce its rectangle size.
- **Facts needed:** Area comparison across candidate cages to identify the minimum-size valid cage available, plus a check for immediate checkmate.

### Phase 3: Reach the Final Cage
- **Entry check:** Confirm that the current valid quarter cage is not yet a final cage (queen is not on one of the corner's two cage lock squares).
- **Facts needed:** Active corner's two cage lock squares (`a8: d7, b5`; `h8: e7, g5`; `a1: d2, b4`; `h1: e2, g4`), whether the queen is at knight distance from Black's king, and whether the queen stands on an outer rank or file.
- **Rule checks:**
  - **3.1:** Is Black's king in a corner? Move the queen to the reachable cage lock square of that corner.
  - **3.2 / 3.3:** Is the queen at knight distance from Black's king while standing on an edge rank (3.2) or edge file (3.3)? Invert along the file or rank to the mirrored knight-distance square.
  - **3.4 / 3.5:** Can the queen move to a knight-distance square (from non-knight distance in 3.4, or to another knight-distance square in 3.5) while keeping a valid quarter cage with the same corner? Then check if the post-move cage is a final cage (determining whether to continue at `4.1` or `3.1`).
  - **3.6:** Find any legal White king move that remains strictly outside the valid quarter cage.

### Phase 4: Mate
- **Entry check:** Confirm that the final cage is present.
- **Facts needed:** Lookup the finishing table row for `(corner, cage_lock_square)` to obtain the **support mating square** (knight's move from the corner) and **mating square** (diagonally adjacent to the corner).
- **Rule checks:**
  - **4.1:** Check if White's king is on the support mating square. If not: step along the shared rank/file toward it if aligned; otherwise test the diagonal step toward it and fall back to an orthogonal step toward it if the diagonal square lies inside the valid quarter cage.
  - **4.2:** Move the queen to the mating square and verify checkmate.
