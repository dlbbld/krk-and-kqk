# Independent Reading of the KRK Half-Board Method and Companion

## 1. Document Structure and Authority
- `/work/method.md` defines the KRK half-board method in three authoritative sections:
  1. **Definitions** (lines 28–89)
  2. **How to follow the instructions** (lines 90–134)
  3. **Playing instructions** (lines 135–268)
- Text introduced by **Note**, the **Plan of play**, the **Explanations** section (lines 269–992), and `/work/companion/` (`companion.md`, `games/*.pgn`, `images/*.svg`) add no rules.

## 2. Core Definitions
- **Opposition:** The kings share a rank or file with one square between them (`|r_W - r_B| == 2 and f_W == f_B`, or `|f_W - f_B| == 2 and r_W == r_B`).
- **Inward:** Away from the specified board edge or edges, towards the board's interior (e.g., from file `a` to `b`, from file `h` to `g`, from rank `1` to `2`, or from rank `8` to `7`).
- **Rank cage:** Exists when Black's king and White's king are strictly on opposite sides of the rook's rank (`r_B < r_R < r_W` or `r_W < r_R < r_B`). Consists of the ranks on Black's king's side, including the rook's rank.
  - **Depth of rank cage:** If `r_B > r_R > r_W` (ranks 0..7 for 1..8), the ranks from `r_R` to `7` inclusive give depth `8 - r_R`. If `r_B < r_R < r_W`, the ranks from `0` to `r_R` inclusive give depth `r_R + 1`.
- **File cage:** Exists when Black's king and White's king are strictly on opposite sides of the rook's file (`f_B < f_R < f_W` or `f_W < f_R < f_B`). Consists of the files on Black's king's side, including the rook's file.
  - **Depth of file cage:** If `f_B > f_R > f_W` (files 0..7 for a..h), depth is `8 - f_R`. If `f_B < f_R < f_W`, depth is `f_R + 1`.
- **Half cage:** A rank cage or a file cage. Smaller half cage = smaller depth.
- **Tightening:** Reducing the depth of a half cage (in Phase 2 rank play, reducing the depth of the rank cage while maintaining a rank cage; in file play, reducing the depth of the file cage while maintaining a file cage).
- **King-free edge line:** One of rank 1, rank 8, the a-file, or the h-file with neither king standing on any square of that line (including its two corners).
- **King approach square:**
  - *Rank play:* Defined only when `|r_B - r_R| == 1`. Step 1: square `(f_B, r_R + (r_R - r_B))` (on Black's king's file, on the rank immediately next to the rook's rank on the opposite side from Black's king). Step 2: shift one file towards `h` (`f_B + 1`) if `f_B in {0,1,2,3}` (`a–d`), or one file towards `a` (`f_B - 1`) if `f_B in {4,5,6,7}` (`e–h`).
  - *File play:* Defined only when `|f_B - f_R| == 1`. Step 1: square `(f_R + (f_R - f_B), r_B)`. Step 2: shift one rank towards `8` (`r_B + 1`) if `r_B in {0,1,2,3}` (`1–4`), or one rank towards `1` (`r_B - 1`) if `r_B in {4,5,6,7}` (`5–8`).
- **Moving our king towards a square:** Step 1 square along the shared rank or file if one is shared; otherwise step 1 square diagonally, reducing both file and rank coordinate differences.

## 3. Control Flow and Remembered State
- **Initial phase entry:** Start at Phase 0. Check its entry condition; if false, proceed to Phase 1 and check its entry condition; if false, proceed to Phase 2 and check its entry condition.
- **Proceeding to a phase vs. continuing at a rule:**
  - "Proceed to phase two" (in `1.1`) checks Phase 2's entry condition and runs Phase 2 initialization ("Select rank or file").
  - "Continue with X" (`1.1`, `2.R1`, `2.F1`) resumes checking directly at rule `X` on the next White turn without rechecking the phase's entry condition.
- **Manoeuvres:** Multi-move sequences with Black replies between moves:
  - `0.1`: 3-move manoeuvre (`step 1 -> step 2 -> step 3`).
  - `0.2`: 3-move manoeuvre (`step 1 -> step 2 -> step 3`).
  - `2.R5`: initial check move; after Black's reply, if a rank cage still exists, continue with `2.R1`; otherwise execute a 2-move manoeuvre (`step 1 -> step 2`).
  - `2.F5`: initial check move; after Black's reply, if a file cage still exists, continue with `2.F1`; otherwise execute a 2-move manoeuvre (`step 1 -> step 2`).
- **Remembered State Required of the Player:**
  1. Where in the instructions control currently resides:
     - Initial start (before first move), or
     - Inside a manoeuvre (`0.1` step 2 or 3; `0.2` step 2 or 3; `2.R5` post-check branch or step 2; `2.F5` post-check branch or step 2), or
     - Waiting to enter Phase 2 (`proceed to phase two` after `1.1`), or
     - Continuing at `1.1`, `2.R1`, or `2.F1`.
  2. In Phase 2, the chosen **playing direction** (`rank` or `file`), chosen once upon entering Phase 2 and kept for the rest of the game.

## 4. Initial Observations on Text Clarity and Potential Edge Cases
1. **Wording of `1.1 Half cage now` ("make a half cage"):**
   - Rule `1.1` says: *"If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make."*
   - When Phase 1 is first entered, there is no half cage. However, if White plays `1.2`, `1.3`, or `1.4`, Black's king may reply by stepping across the rook's rank or file so that a half cage already exists on the board when White resumes at `1.1` (without rechecking Phase 1's entry condition). In such a position, does "make a half cage by moving to a square..." include any safe rook move whose destination square forms a half cage (including moves along the already-separating line or tightening it)? "Explanations" (lines 475–476) explicitly clarifies that `1.1` evaluates what half cages the eligible rook moves produce after the move, without classifying whether a half cage is already on the board.
2. **Wording of "attacked" in `2.R2` and `2.F2`:**
   - `2.R1` specifies *"a square Black's king does not attack"*, and `2.R2` immediately follows with *"but that square is attacked"*. From context and `2.R1`, "attacked" in `2.R2`/`2.F2` means attacked by Black's king.
3. **Moves that end the game under rules requiring a Black reply and continuation:**
   - Rules `1.1`–`1.4`, `2.R1`–`2.R3`, `2.R6`–`2.R7`, `2.F1`–`2.F3`, and `2.F6`–`2.F7` state *"Then after any Black move, ..."* without mentioning checkmate, whereas `0.1(3)`, `0.2(3)`, `2.R4`, `2.R5(2)`, `2.F4`, and `2.F5(2)` explicitly mention `mate`. Yet in starting positions such as `8/8/6K1/8/8/8/8/6R1 w - - 0 1` with Black's king on `h8` (`7k/8/6K1/8/8/8/8/6R1 w - - 0 1`), rule `1.3` permits `Rh1#` (immediate checkmate) even though `1.3`'s text requires a Black reply and continuation with `1.1`.
4. **Companion Review Initial Observations:**
   - All 9 PGN games and 42 SVG diagrams were inspected. We will programmatically verify every move, rule tag, phase tag, text claim, SVG piece placement, cage shading rectangle, target circle, and move arrow before the checkpoint.
