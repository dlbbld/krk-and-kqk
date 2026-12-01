# Human Usability Predictions (`usability.md`)

> **Scope note:** AI execution and `selector.py` runs do **not** establish human usability. Every assessment, error mode, and simplification below is an explicit **[Prediction]** about human over-the-board or mental play. Wording and rule proposals are recorded only in this file, not in `reading.md`.

---

## Phase One: Connect King and Rook (`1.1`–`1.4`)

- **Checks, calculations, and remembered facts:**
  - **[Prediction]** Before entering, the player must check whether the rook is currently adjacent (including diagonally) to White's king.
  - **[Prediction]** At `1.1`, the player must check both whether Black's king is on one of the four corner squares and whether the two kings stand in orthogonal opposition (shared rank or file with one square between them).
  - **[Prediction]** At `1.2`, for every reachable square adjacent to White's king, the player must mentally place the rook there, visualize the closed rectangle to the board corner in Black's king's quadrant, verify Black's king is strictly off the rook's new rank and file, verify White's king is strictly outside the entire closed rectangle (including its boundary edges), and verify the rectangle is not `2 x 2`.
  - **[Prediction]** At `1.3` and `1.4`, the player checks simpler rook moves (adjacent to White's king, or into the 3-file / 3-rank cross around White's king while avoiding squares adjacent to Black's king) and must remember whether to proceed to Phase 3 (`1.2`), proceed to Phase 2 (`1.3`), or loop back to `1.1` (`1.4`).
- **Difficulty keeping in mind:**
  - **[Prediction]** Low for `1.1`, `1.3`, and `1.4`, but **moderate-to-high** for `1.2`, because testing *"our king is outside the whole block"* and *"not two times two"* on candidate post-move squares requires visualizing hypothetical rectangles before moving.
- **Plausible human mistakes:**
  - **[Prediction]** Counting a square where White's king lies on the *boundary edge* of the rook-to-corner rectangle as "outside" the quarter cage, falsely triggering `1.2` instead of `1.3`.
  - **[Prediction]** Overlooking the `2 x 2` exclusion in `1.2` when Black's king is in a corner (e.g., playing `Rb7` with `BK=a8, WK=c6` and stalemating Black).
  - **[Prediction]** Misreading *"opposition"* in `1.1` to include diagonal distance-2 ("diagonal opposition") when Black's king is in a corner.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Reword *Quarter cage*'s king condition from *"our king is outside the whole block"* to *"our king is on the far side of the rook's rank, or on the far side of the rook's file, away from Black's king's corner"* — humans check half-planes ("behind the rook's rank or behind the rook's file") much faster than closed-rectangle membership.

---

## Phase Two: Build a Valid Quarter Cage (`2.1`–`2.3`)

- **Checks, calculations, and remembered facts:**
  - **[Prediction]** On entry, the player checks whether a valid quarter cage already exists (important when arriving from `1.3` after Black's reply).
  - **[Prediction]** At `2.1` and `2.2`, the player repeats the corner-opposition test and the post-move valid-quarter-cage scan over rook moves adjacent to White's king.
  - **[Prediction]** At `2.3`, the player moves the rook to a square diagonally next to White's king and must remember a **conditional post-reply transition**: recheck after Black's reply whether a valid quarter cage now exists (proceeding to Phase 3 if so, or returning to `2.1` if not).
- **Difficulty keeping in mind:**
  - **[Prediction]** Moderate: only three short rules, and `2.3` is played at most once, but `2.3` is the only single-move rule whose next target (`Phase 3` vs. `2.1`) depends on evaluating Black's reply rather than being fixed when White moves.
- **Plausible human mistakes:**
  - **[Prediction]** After `2.3`, forgetting to check `2.1` (*Rare corner start*) when Black replies into a corner in opposition to White's king.
  - **[Prediction]** Treating `2.3`'s bold heading (*Step the rook off the shared line*) as a precondition rather than checking `2.1` and `2.2` exhaustively first.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Replace `2.3`'s special conditional continuation (*"if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1"*) with *"Then after any Black move, proceed to phase two"*: because `"proceed to phase two"` already checks Phase 2's entry condition (*"there is no valid quarter cage"*) and automatically advances to Phase 3 when a valid quarter cage exists, this removes the conditional memory branch with identical behaviour.

---

## Phase Three: Reduce the Quarter Cage to One Line (`3.1`–`3.4`)

- **Checks, calculations, and remembered facts:**
  - **[Prediction]** On entry, the player checks that the current valid quarter cage spans at least 3 ranks and at least 3 files (not yet a one-line cage).
  - **[Prediction]** At `3.1`, the player scans rook moves guarded by White's king that keep the same cage corner, keep Black's king strictly off the rook's rank/file, are not `2 x 2`, and minimize total rectangle area (`files x ranks`); immediately after moving the rook, the player checks whether the new cage has only 2 ranks or 2 files to decide between Phase 4 and `3.1`.
  - **[Prediction]** Before `3.2` and `3.3`, the player identifies the two *king shrink targets* (the two squares orthogonally adjacent to the rook *towards* the cage corner).
  - **[Prediction]** During `3.2`, the player must remember being on step 2 of a two-move manoeuvre across Black's reply (especially because step 1 places White's king *inside* the former cage block, temporarily destroying the quarter cage on the board!).
  - **[Prediction]** At `3.3`, the player computes Chebyshev (*king*) distance from White's king to *both* shrink targets (`== 2` for both). At `3.4`, the player checks orthogonal opposition and finds the king step breaking or entering opposition.
- **Difficulty keeping in mind:**
  - **[Prediction]** **High** — this is the most calculation-dense phase for a human: multiplying `width x height` to compare cage sizes in `3.1`, tracking two imaginary *king shrink targets* in `3.2`/`3.3`, and remembering mid-manoeuvre state in `3.2` when the board temporarily has no quarter cage.
- **Plausible human mistakes:**
  - **[Prediction]** Forgetting mid-manoeuvre state after `3.2` step 1 (`King to shrink target`), noticing White's king is now blocking/inside the cage, and mistakenly trying to re-apply Phase 2 or `3.1` instead of completing `3.2` step 2 (`Shrink with rook`).
  - **[Prediction]** Confusing Chebyshev distance (`max(|df|, |dr|) == 2`) in `3.3` with Manhattan/king-walk intuition when checking distance to *both* shrink targets, instead of simply recognizing that White's king is *diagonally adjacent to the rook outside the cage*.
  - **[Prediction]** In `3.4` (`Otherwise, move our king into opposition`), forgetting which king move enters orthogonal opposition without stepping away from the rook if the player loses track of earlier rule checks.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Replace `3.3`'s condition (*"If our king is at king distance two from both king shrink targets"*) with the visually immediate equivalent *"If our king is diagonally next to the rook (outside the quarter cage)"*: for any valid quarter cage, the unique square connected to the rook at Chebyshev distance 2 from both shrink targets is the outer diagonal neighbour of the rook, eliminating two Chebyshev-distance calculations per turn.
  - **[Prediction]** State `"and keeps the rook guarded"` explicitly in `3.4`'s `Otherwise` sentence as well (*"Otherwise, move our king into opposition, keeping the rook guarded"*), matching the first sentence of `3.4` and sparing human players doubt.

---

## Phase Four: Build the Target Cage (`4.R1`–`4.R4`, `4.F1`–`4.F4`)

- **Checks, calculations, and remembered facts:**
  - **[Prediction]** Before entering, the player must identify the two knight's-move squares from the cage corner, classify which lies inside the one-line cage (*rook cage lock square*, e.g. `c7`) and which lies outside (*king cage lock square*, e.g. `b6`), check whether both pieces already occupy them, and **remember both lock squares and Rank (`R`) vs. File (`F`) orientation** throughout Phase 4.
  - **[Prediction]** On each turn, the player checks in strict order: (`4.R1`/`4.F1`) rook shrink toward/onto `rook_lock` if not already on `rook_lock`; (`4.R2`/`4.F2`) king step onto `king_lock` once rook is on `rook_lock`; (`4.R3`/`4.F3`) king backward step onto the rook's file/rank when the kings are 2 squares apart on a shared file (`R`) or shared rank (`F`); (`4.R4`/`4.F4`) three-case king routing toward `king_lock`.
- **Difficulty keeping in mind:**
  - **[Prediction]** **Moderate-to-high**: mentally holding two knight-offset target squares (`c7` and `b6`, rotated/reflected for any of the four corners and two orientations = 8 symmetries) while distinguishing rank vs. file axes in `4.R3`/`4.R4` vs. `4.F3`/`4.F4` demands sustained spatial attention.
- **Plausible human mistakes:**
  - **[Prediction]** Swapping the *rook cage lock square* and *king cage lock square* (both are a knight's move from the corner; e.g., aiming the rook for `b6` instead of `c7` in a rank-7/8 cage).
  - **[Prediction]** Missing `4.R3` / `4.F3` (*King backward step*) and applying `4.R4` / `4.F4` bullet 1 instead (e.g., with `BK=c8, WR=d7, WK=c6`, stepping `Kc6-b6` prematurely instead of `Kc6-d6`, which disconnects king and rook and stalls progress).
  - **[Prediction]** Mixing up rank and file axes when transposing between `4.R` and `4.F` (especially in `4.R3`/`4.F3`, which checks only file-opposition in `4.R3` and only rank-opposition in `4.F3`).
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Describe the two lock squares concretely by edge coordinates rather than knight jumps from the corner: e.g., *"On the two-line strip along an edge, the rook's lock square is on the inner line, third square from the corner (`c7`/`f7`/`c2`/`f2` or `b6`/`b3`/`g6`/`g3`), and the king's lock square is diagonally outside it, second square from the corner"* — reducing 8 knight-jump visualizations to a fixed local L-shape between king, rook, and corner.

---

## Phase Five: Mate (`5.R1`–`5.R2`, `5.F1`–`5.F2`)

- **Checks, calculations, and remembered facts:**
  - **[Prediction]** Check whether Black's king currently stands in the quarter cage's corner (`5.R1` / `5.F1` immediate mate on the edge rank/file); if not, execute the two-move waiting manoeuvre (`5.R2` / `5.F2`: step the rook 1 square onto the orthogonal square guarded by White's king, then mate on the edge after Black's forced corner reply), remembering step 2 across Black's reply.
- **Difficulty keeping in mind:**
  - **[Prediction]** **Very low** once the target cage is reached; Black has only two squares (`a8` and `b8`, or symmetric equivalents), and the waiting move (`Rc7-c6` with `WK=b6`) is visually natural.
- **Plausible human mistakes:**
  - **[Prediction]** In `5.R2` step 1, moving the rook *along the cage line* (`Rc7-b7`, causing stalemate or losing the rook!) instead of perpendicular to the edge (`Rc7-c6`, along its file to the square guarded by `b6`).
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Add *"away from Black's king's rank [or file]"* to `5.R2` / `5.F2` step 1 (*"Move the rook one square away from the edge, next to our king"*), reinforcing visually that the waiting move pulls back from the edge rather than narrowing into the `2 x 2` corner.

---

## Delegated Task: Rare Corner Start Mate (from `1.1` and `2.1`)

- **Checks, calculations, and remembered facts:**
  - **[Prediction]** Identify whether the kings share a file (`A`) or a rank (`B`); check whether the rook currently stands on the kings' line or an adjacent line; if not, deliver immediate edge mate (`Otherwise`); if so, execute the 3-move manoeuvre (move rook to file `c`/`f` or rank `3`/`6`; wait 1 square along that line farther from Black's king, reversing direction if on the board edge; then deliver edge mate), remembering which step (`1`, `2`, `3`) is active.
- **Difficulty keeping in mind:**
  - **[Prediction]** **Low-to-moderate**: rare in practice, deterministic (Black's replies are forced), and only 3 moves long, though remembering the exact preparation line (`file c/f`, `rank 3/6`) and the edge-reversal rule in step 2 requires precision.
- **Plausible human mistakes:**
  - **[Prediction]** In step 1, moving the rook only 1 file/rank away (`file b`/`g` or `rank 2`/`7`) instead of `file c`/`f` or `rank 3`/`6`, which stalemates Black immediately!
  - **[Prediction]** In step 2, moving 1 square *along the rank toward/away from the corner* (leaving file `c`/`f`!) instead of moving 1 square *along file `c`/`f`* (`"along its file"` / `"along its rank"`), allowing Black's king to escape past `c8`/`a6`.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Unify A and B into a single symmetry-independent rule: *"If the rook is within one line of the kings' shared edge, move the rook to the third line from that edge (`file c/f` or `rank 3/6`), wait one square along that third line without leaving it, and mate on the edge; otherwise mate on the edge immediately."*
