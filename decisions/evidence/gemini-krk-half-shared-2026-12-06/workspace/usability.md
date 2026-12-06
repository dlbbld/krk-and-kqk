# Human Usability Analysis: KRK Half-Board

> **Methodological notice.** AI reading, implementation, and simulated play do **not** establish human usability. Every statement in this document concerning human mental workload, memorability, error modes, or wording/rule simplification is an untested **prediction** and is explicitly marked **`[Prediction]`**.

---

## 1. Cross-phase control flow and memory overhead

- **[Prediction]** **Checks and remembered facts:** Across the whole game, a human player must remember (a) whether the game is on its very first move, inside a 2- or 3-move manoeuvre (`0.1`, `0.2`, or trap mate `2.R5`/`2.F5`), in Phase one (`1.1`), just entering Phase two, or in Phase two with a locked playing direction (`rank play` vs `file play`), and (b) that rule referrals (`continue with 1.1`, `continue with 2.R1`/`2.F1`) skip phase-entry checks and scan top-down from rule 1 of that list on every turn.
- **[Prediction]** **Difficulty to keep in mind:** Low-to-moderate once Phase two is entered (only one persistent bit — *rank play* vs *file play* — plus a 2-step counter during the final trap mate), because Phase zero and Phase one last at most two to three moves.
- **[Prediction]** **Plausible human mistakes:**
  1. **[Prediction]** Starting at `"Phase one"` when reading `"Start with the first phase"`, overlooking `"Phase zero: rare corner start"` because of zero-based numbering.
  2. **[Prediction]** Switching from rank play to file play mid-game when Black's king walks near the `a`- or `h`-file and a file cage suddenly looks much shallower than the current rank cage (violating `"Keep the chosen playing direction for the rest of the game"`).
- **[Prediction]** **Simpler equivalent wording:** Number the three phases **Phase 1**, **Phase 2**, and **Phase 3** (renumbering rules accordingly) so `"Start with the first phase"` matches `"Phase 1"` without a zero-indexing mismatch.

---

## 2. Phase zero: rare corner start (`0.1` and `0.2`)

- **[Prediction]** **Checks, calculations, and remembered facts:**
  - **[Prediction]** Before White's first move only, check three simultaneous conditions: (i) Black's king stands in a corner (`a1`, `h1`, `a8`, `h8`), (ii) the kings stand in direct orthogonal opposition (`2` squares apart on an edge rank or edge file), and (iii) White's rook stands on the adjacent inner file (`b` or `g`) when the kings share a file, or adjacent inner rank (`2` or `7`) when the kings share a rank.
  - **[Prediction]** Once entered, remember which step (`1`, `2`, or `3`) of the 3-move manoeuvre is next, map `a -> c` / `h -> f` (in `0.1`) or `1 -> 3` / `8 -> 6` (in `0.2`), step 1 square along the rook's line away from Black's king's rank/file (bouncing 1 square inward if on the board edge), and then move onto Black's king's rank/file for checkmate.
- **[Prediction]** **Difficulty to keep in mind:** Easy during execution (3 forced rook moves, zero branching), but moderately hard to *remember to check at move 1* because the trigger occurs in only a tiny fraction of starting positions.
- **[Prediction]** **Plausible human mistakes:**
  1. **[Prediction]** Forgetting Phase zero at the start of a game and applying `1.1` (`Rb7` or `Bg7`-equivalent rook move `Rg2`, etc.), immediately stalemating Black's cornered king on a square guarded by White's king.
  2. **[Prediction]** Confusing the target line in step 1 (e.g., moving the rook to file `d` or `e` instead of `c`/`f`), or in step 2 stepping one square *along the wrong axis* (changing file instead of rank in `0.1`) or *towards* Black's king's rank instead of farther from it.
  3. **[Prediction]** Applying Phase zero when the rook stands on the *same* edge file/rank as the kings (e.g. `Ka6, Ra2, Ka8`), where Phase zero does not apply and `a2c2` would allow Black's king out or waste moves instead of `1.3` (`Ra1`).
- **[Prediction]** **Simpler equivalent wording or rule:**
  - **[Prediction]** In `0.1` step 1 and `0.2` step 1, because the entry condition already guarantees the rook stands on file `b`/`g` (or rank `2`/`7`), `"Move the rook to file c if the kings are on file a, or to file f if the kings are on file h"` (and `"rank 3 ... or rank 6"`) is equivalent to: **"Move the rook one square away from the kings' file [rank]."** This eliminates four memorized coordinate constants (`c`, `f`, `3`, `6`).

---

## 3. Phase one: build a half cage (`1.1`–`1.4`)

- **[Prediction]** **Checks, calculations, and remembered facts:**
  - **[Prediction]** Check whether any half cage already exists (`r_W < r_R < r_B` or `r_B < r_R < r_W`, or the file analogue).
  - **[Prediction]** For `1.1`, scan all legal rook moves along its current rank and file; filter to squares either not adjacent to Black's king or adjacent to White's king; check which destinations place the rook's rank or file strictly between the two kings; and find the move minimizing rank-cage depth and/or file-cage depth.
  - **[Prediction]** If `1.1` yields none, check whether the rook is off the edge (`1.2`), on a non-corner edge (`1.3`), or in a corner (`1.4`), and pick an unattacked edge or corner square, remembering to recheck from `1.1` after Black's reply (`1.1` transitions to Phase two after Black's reply).
- **[Prediction]** **Difficulty to keep in mind:** Low-to-moderate; usually lasts 1–2 moves, though mentally computing `"Depth"` by counting ranks/files all the way to the board edge is slightly indirect compared with looking at the gap to Black's king.
- **[Prediction]** **Plausible human mistakes:**
  1. **[Prediction]** Treating a position where White's king stands *on* the rook's rank or file (e.g. `WK c5, WR c2, BK g7`) as already having a file cage, when `"opposite sides"` requires strict separation.
  2. **[Prediction]** Forgetting the guard exception in `1.1` (`"or that our king guards"`), or conversely assuming `"or that our king guards"` also applies in `1.2` or `2.R1` where it is absent.
  3. **[Prediction]** Minimizing cage depth towards the *nearest* board edge rather than *"the edge rank [file] on Black's king's side"*.
- **[Prediction]** **Simpler equivalent wording or rule:**
  - **[Prediction]** Instead of calculating numerical cage `Depth` to the far edge in `1.1` (and `2.R1`/`2.F1`), a human player can use the equivalent rule: **"Among safe rook moves that place the rook's rank [file] strictly between the two kings, move as close to Black's king's rank [file] as possible."** Moving the rook's rank/file as close as possible to Black's king while remaining strictly between the kings always minimizes cage depth without counting squares to rank `1`/`8` or file `a`/`h`.

---

## 4. Phase two: shrink the half cage and mate (`2.R1`–`2.R7`, `2.F1`–`2.F7`, and trap mates)

- **[Prediction]** **Checks, calculations, and remembered facts:**
  - **[Prediction]** On entering Phase two, inspect which cages exist, choose and lock in *rank play* or *file play* for the rest of the game.
  - **[Prediction]** On every subsequent White move (unless inside the 2-step trap-mate manoeuvre), evaluate up to **seven ordered rules** in strict priority order:
    1. `2.R1`/`2.F1`: Can the rook safely step closer to Black's king's rank/file while staying between the kings?
    2. `2.R2`/`2.F2`: Is Black's king at knight's distance with one rank [file] between it and the rook?
    3. `2.R3`/`2.F3`: Is Black's king adjacent (even diagonally, even if guarded by our king) to the rook?
    4. `2.R4`/`2.F4`: Are the kings in direct opposition?
    5. `2.R5`/`2.F5`: Are king, rook, and Black's king on three consecutive ranks [files] with Black's king off the back edge and our king on `c`/`f` [rank `3`/`6`] while Black's king is on `a–b`/`g–h` [rank `1–2`/`7–8`]?
    6. `2.R6`/`2.F6`: Compute the two-step *King approach square* anew from Black's king's square and, if our king is not already there, step one square towards it (orthogonally if sharing a line, diagonally otherwise).
    7. `2.R7`/`2.F7`: Move the rook to the farthest edge file [rank] from Black's king, or one square inward off that edge if already on it.
  - **[Prediction]** After `2.R5`/`2.F5` checks, check after Black's reply whether the rank [file] cage still exists; if not, remember and execute the 2-move trap-mate manoeuvre (`step 1` waiting move, `step 2` mate).
- **[Prediction]** **Difficulty to keep in mind:** Moderate-to-high for an unassisted human player at the board. While each individual move is simple, strictly ordering 7 rules every turn without skipping `2.R2`/`2.R3` or `2.R5`, mentally translating rank rules to file rules (`c/f` $\leftrightarrow$ `3/6`, `a–b/g–h` $\leftrightarrow$ `1–2/7–8`), and recalculating the two-step *King approach square* every turn impose significant working-memory load.
- **[Prediction]** **Plausible human mistakes:**
  1. **[Prediction]** **Skipping `2.R3`/`2.F3` when our king guards the rook:** Chess players instinctively view a king-defended rook as safe and may play `2.R6` (moving the king away and hanging the rook!) or `2.R4` (`Rb8+?? Kxb8`) instead of evading to the far edge first; the parenthetical warning in `2.R3` helps, but habit is strong.
  2. **[Prediction]** **Tightening onto an attacked square in `2.R1`/`2.F1`:** Seeing that `2.R1` applies because a 1-square tightening is safe, then sliding the rook all the way to the rank next to Black's king (`"tighten as much as possible"`) onto a diagonally attacked square.
  3. **[Prediction]** **Reversing Step 2 of `King approach square` (`2.R6`/`2.F6`):** Confusing `"towards file h if Black's king is on files a-d, or towards file a if Black's king is on files e-h"` and offsetting the king towards the *near* flank instead of towards the centre of the board (putting White's king on the wrong side to herd Black's king into the `2.R5` trap).
  4. **[Prediction]** **Overlooking `2.R5`/`2.F5` (`Check with mate trap`):** Forgetting the specific file pairs `(WK c, BK a/b)` and `(WK f, BK g/h)` (or their file-play analogues `(WK rank 3, BK rank 1/2)` and `(WK rank 6, BK rank 7/8)`), especially in file play where ranks `3` and `6` are less visually salient than files `c` and `f`.
  5. **[Prediction]** **Misinterpreting `"one square inward"` in `2.R7`/`2.F7` or trap-mate step 1:** Moving a rook on `h6` to `h5` ("towards the middle of the board") instead of `g6` (away from the `h`-file), breaking or loosening the rank cage.
  6. **[Prediction]** **Resuming `2.R1` after `2.R5` when the cage was broken:** After Black steps onto the rook's old rank (`Ka7` in Game 3), forgetting that the rank cage just vanished and trying to resume `2.R1` instead of executing the 2-move trap mate.
- **[Prediction]** **Simpler equivalent wording or rules:**
  1. **[Prediction]** **Unify Step 2 of `King approach square` via board centre:** Replace `"towards file h if Black's king is on files a-d, or towards file a if Black's king is on files e-h"` (and the rank `1–4` / `5–8` counterpart) with the single orientation-free rule: **"From that square, step one square along that rank [file] towards the centre of the board (files d–e [ranks 4–5])."** On all 8 files/ranks this produces the exact same square with half the coordinate lookup.
  2. **[Prediction]** **Make the safe-move scope explicit in `2.R1`/`2.F1`:** Change `"tighten as much as possible"` to **"tighten as much as possible by such a move"** (matching `1.1`).
  3. **[Prediction]** **Clarify `"inward"` directly in `2.R7`, `2.F7`, and trap-mate step 1:** Replace `"move it one square inward instead"` with **"move it one square off that edge file [rank] (to file b or g [rank 2 or 7]) instead"**, removing any risk of stepping along the edge instead of away from it.
  4. **[Prediction]** **Visual mnemonic for `2.R5`/`2.F5` (`Check with mate trap`):** State `2.R5` and `2.F5` symmetrically as: **"Our king, the rook, and Black's king stand on three consecutive ranks [files] with the rook in the middle; Black's king is not on the target mating edge (rank 1/8 [file a/h]); our king stands two lines in from a side edge (file c or f [rank 3 or 6]); and Black's king is trapped between our king's line and that side edge (files a–b or g–h [ranks 1–2 or 7–8])."**
