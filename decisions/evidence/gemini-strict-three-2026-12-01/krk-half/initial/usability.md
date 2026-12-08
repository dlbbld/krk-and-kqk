# Human Usability Analysis and Wording Proposals (`usability.md`)

> **Epistemic notice:** AI reading and programmatic move selection do **not** establish human usability ([prompt.md](file:///work/prompt.md#L109-L110)). Every statement below regarding human cognitive load, difficulty, error likelihood, or the effect of alternative wording is an empirical **prediction** marked **`[Prediction]`**, not a measured human-factors result. All wording and rule-simplification proposals are placed in this file rather than in [reading.md](file:///work/reading.md).

---

## 1. Cross-Phase / Global Control Obligations

### Player Obligations (Checks, Calculations, Remembered Facts)
- **Initial phase progression:** Begin at the first listed phase (Phase zero), test its entry condition, and advance forward until an entry condition holds.
- **Referral vs. phase entry distinction:** Distinguish `"proceed to phase two"` (which executes Phase two's entry and `Select rank or file` step) from `"continue with 1.1 / 2.R1 / 2.F1"` (which jumps directly to that rule without retesting phase entry).
- **Manoeuvre state tracking:** Whenever a multi-move manoeuvre begins (`0.1`, `0.2`, `2.R5` trap mate, `2.F5` trap mate), suspend normal rule checking and remember which numbered step (`1`, `2`, or `3`) comes next after Black's reply.

### Cognitive Load and Plausible Mistakes
- **`[Prediction]` Difficulty:** Low-to-moderate overall state overhead (at most two items in working memory at once: current phase/manoeuvre step and, in Phase two, `rank` vs. `file` direction), provided the player does not lose track during repetitive king-approach sequences.
- **`[Prediction]` Mistake — Phase-name off-by-one:** Because line 89 says *"Start with the first phase"* while the second section is titled *"Phase one"*, a human reader skimming under time pressure may start at *"Phase one"* instead of *"Phase zero"*.
- **`[Prediction]` Mistake — Resuming normal rules mid-manoeuvre:** On step 2 of `0.1`, `0.2`, or the `2.R5`/`2.F5` trap mate, a human player may forget they are inside a committed manoeuvre and re-run `2.R1`/`2.F1` instead of playing the waiting move or mate.

### Simpler Equivalent Wording Proposals
- Replace *"Start with the first phase"* ([instructions.md](file:///work/instructions.md#L89)) with **"Start with Phase zero."** **`[Prediction]`** Eliminates the ordinal-vs.-title clash between *"first phase"* and *"Phase one"*.

---

## 2. Phase Zero: Rare Corner Start (`0.1`, `0.2`)

### Player Obligations (Checks, Calculations, Remembered Facts)
- **Checks (on move 1 only):**
  1. Is Black's king on `a1`, `h1`, `a8`, or `h8`?
  2. Do the kings share a rank or file with exactly one square between them?
  3. Do the kings share a file while the rook stands on the adjacent file (`b` or `g`), **or** share a rank while the rook stands on the adjacent rank (`2` or `7`)?
- **Calculations:**
  - Step 1 (`0.1.1` / `0.2.1`): Map shared file `a -> c`, `h -> f` (or shared rank `1 -> 3`, `8 -> 6`) and slide the rook there.
  - Step 2 (`0.1.2` / `0.2.2`): Compare the rook's rank/file to Black's king's current rank/file; step 1 square *farther* away, or 1 square *closer* if stepping farther would leave the board.
  - Step 3 (`0.1.3` / `0.2.3`): Move the rook onto Black's king's rank (`0.1.3`) or file (`0.2.3`) for checkmate.
- **Remembered facts:** Active manoeuvre (`0.1` vs. `0.2`) and current step number (`2` or `3`).

### Cognitive Load and Plausible Mistakes
- **`[Prediction]` Difficulty:** Low execution difficulty once entered (3 deterministic rook moves), but **moderate-to-high omission risk** at game start because the entry condition is a 4-part conjunction that rarely holds, tempting players to stop checking it habitually.
- **`[Prediction]` Mistake — Skipping Phase zero into stalemate:** In `k1K5/3R4/8/8/8/8/8/8 w - - 0 1` (Game 1 of [games.md](file:///work/games.md)), forgetting Phase zero leads the player into Phase one `1.1`, where `1. Rb7` (guarded by `Kc8`) builds a depth-2 file cage that **immediately stalemates** `ka8`.
- **`[Prediction]` Mistake — Sign reversal in Step 2:** In `0.1.2` / `0.2.2`, stepping 1 square *towards* Black's king's rank/file instead of *farther* from it (e.g. `Rc7-c8+` giving premature check instead of `Rc7-c6`), or overlooking the off-board bounce when the rook started on `b1`/`g8`.

### Simpler Equivalent Wording Proposals
1. **Explicit guard on `0.2`:** Change `0.2` from *"Perform this three-move manoeuvre:"* to **"If the kings share a rank, perform this three-move manoeuvre:"** so the player does not rely on a non-instructional bold heading (`Kings sharing a rank`). **`[Prediction]`** Reduces misapplication if `0.2` is read in isolation.
2. **Visual phrasing for `0.1.1`/`0.2.1` and `0.1.2`/`0.2.2`:**
   - Step 1: **"Move the rook one square away from the kings' edge (from file b to c, g to f, rank 2 to 3, or rank 7 to 6)."**
   - Step 2: **"Step the rook one square along that line away from Black's king's edge (or one square towards it if the rook is on the opposite board edge)."** (Because Black's king on move 1 of Phase zero can only move along its starting edge rank/file, *"Black's king's rank [file]"* in `0.1.2` [`0.2.2`] is always the starting edge rank `1`/`8` [or edge file `a`/`h`]!) **`[Prediction]`** Removes having to re-evaluate Black's king's coordinate after Black's first reply.

---

## 3. Phase One: Build a Half Cage (`1.1`–`1.4`)

### Player Obligations (Checks, Calculations, Remembered Facts)
- **Checks (phase entry):** Verify that the kings are **not** strictly on opposite sides of the rook's rank and **not** strictly on opposite sides of the rook's file.
- **Checks and calculations per turn (`1.1` -> `1.4`):**
  1. Scan all legal rook moves along its current rank and current file.
  2. For `1.1`, test each destination square for safety: `not adjacent to BK` **or** `adjacent to WK`. Test whether that square puts the rook's rank (or file) strictly between the two kings' ranks (or files). Among safe rank-cage moves, find the one minimizing depth to Black's king's edge; among safe file-cage moves, find the one minimizing depth to Black's king's edge; choose either if both exist.
  3. If none (`1.2`–`1.4`): check if the rook is interior (`1.2` -> move to any edge square **not** adjacent to BK), else on a non-corner edge (`1.3` -> move to a corner **not** adjacent to BK), else in a corner (`1.4` -> move to another corner **not** adjacent to BK). Notice king-guarding is **not** allowed in `1.2`–`1.4`.
- **Remembered facts:** Only that play is at `1.1` (after `1.2`–`1.4`) or proceeding to `Phase two` (after `1.1`).

### Cognitive Load and Plausible Mistakes
- **`[Prediction]` Difficulty:** Low memory burden, moderate visual-scanning burden on `1.1` (evaluating up to 14 rook destinations for strict betweenness, king adjacency, and cage depth).
- **`[Prediction]` Mistake — Collinearity misread as a half cage:** Treating a position where White's king stands *on* the rook's rank or file (e.g., `Kc7, Rd7, ka8`) as already having a half cage.
- **`[Prediction]` Mistake — Guarded-square rule bleed:** Remembering `"or that our king guards"` from `1.1` and mistakenly applying it in `1.2`–`1.4` (or conversely forgetting `"or that our king guards"` in `1.1` when the only between-kings square is next to both kings).
- **`[Prediction]` Mistake — Unnecessary comparison of rank vs. file depth in `1.1`:** Computing numerical depths for both the best rank cage and best file cage under the false impression that the smaller of the two must be chosen, when `1.1` explicitly allows either (*"even when their depths differ"*).

### Simpler Equivalent Wording Proposals
- **Eliminate edge-depth counting in `1.1`:** Along a rook's current file (changing rank) or current rank (changing file), minimizing half-cage depth to Black's king's board edge is 100% equivalent to moving **as close as safely possible to Black's king's rank (or file) while placing the rook's rank (or file) strictly between the two kings**.
  - Equivalent wording for `1.1`: **"If the rook can move to a square not attacked by Black's king (or guarded by our king) so that its rank or file lies strictly between the two kings, make such a move placing that rank as close as possible to Black's king's rank, or that file as close as possible to Black's king's file (if both exist, choose either)."**
  - **`[Prediction]`** Removes the intermediate concept of counting ranks/files all the way to rank `1`/`8` or file `a`/`h`.

---

## 4. Phase Two: Shrink the Half Cage and Mate (`2.R1`–`2.R7`, `2.F1`–`2.F7`, and Trap Mates)

### Player Obligations (Checks, Calculations, Remembered Facts)
- **Remembered facts (highest memory demand in the method):**
  1. **Permanent `playing_direction` (`rank` or `file`):** Chosen once on Phase two entry and retained for the entire rest of the game, even when a tighter orthogonal half cage later appears.
  2. **Post-`2.R5` / `2.F5` conditional branch:** After giving a `2.R5`/`2.F5` trap check, remember on the next turn to test whether the rank/file cage still exists; if lost, enter the 2-move trap-mate manoeuvre and remember step `1` -> step `2`.
- **Ordered 7-step check cascade on every normal Phase-two turn:**
  1. **`2.R1` / `2.F1`:** Can the rook step closer to Black's king's rank/file (staying strictly between the kings) onto a square **not** adjacent to Black's king? (Unlike `1.1`, our king guarding the square does **not** permit tightening!)
  2. **`2.R2` / `2.F2`:** Is Black's king a knight's move from the rook with one rank (`2.R2`: `|df|=1, |dr|=2`) or one file (`2.F2`: `|df|=2, |dr|=1`) between them? If so, slide the rook to the farthest edge (`a`/`h` or `1`/`8`).
  3. **`2.R3` / `2.F3`:** Is Black's king adjacent to the rook (even if guarded by our king)? If so, slide the rook to the farthest edge.
  4. **`2.R4` / `2.F4`:** Are the kings in opposition? If so, check on Black's king's rank/file (mate on `1`/`8` or `a`/`h`, else continue).
  5. **`2.R5` / `2.F5`:** Are WK, WR, BK on three consecutive ranks [files] with WR in the middle, BK not on `1`/`8` [`a`/`h`], and `(WK on c & BK on a/b) or (WK on f & BK on g/h)` [`(WK on 3 & BK on 1/2) or (WK on 6 & BK on 7/8)`]? If so, check on BK's rank [file].
  6. **`2.R6` / `2.F6`:** Construct the `king approach square` in two steps (square on BK's file [rank] across WR's line from BK; then 1 square towards `h` if BK on `a–d` or towards `a` if `e–h` [towards `8` if `1–4` or `1` if `5–8`]). If WK is not on that square, step WK 1 square towards it (orthogonally if sharing rank/file, else diagonally).
  7. **`2.R7` / `2.F7`:** Slide WR to the farthest edge file [rank], or 1 square inward (`b`/`g` [`2`/`7`]) if already on that edge.

### Cognitive Load and Plausible Mistakes
- **`[Prediction]` Difficulty:** Moderate-to-high for an unassisted human player over a 15–25 move game: not because any arithmetic is deep, but because **five distinct coordinate-lookup / orientation rules** must be kept straight without transposition errors (`rank` vs. `file` axis, two knight orientations in `2.R2`/`2.F2`, asymmetric file/rank lists in `2.R5`/`2.F5`, inward-vs.-outward sign in `King approach square` step 2, and guarded-rook prohibition in `2.R1`/`2.R3`).
- **`[Prediction]` Mistake 1 — Axis drift (mixing `rank` and `file` play):** Midway through shrinking a rank cage, Black's king steps near `a8` and the player switches spontaneously to file-tightening or file-opposition checks, violating *"Keep the chosen playing direction for the rest of the game"* and risking stalemate or losing the cage.
- **`[Prediction]` Mistake 2 — Keeping a king-guarded rook next to Black's king (omitting `2.R3` or misapplying `1.1` to `2.R1`):** Human chess players instinctively leave a defended rook on `c6` when `Kd5` protects it against `kd7`, or tighten `Rb6 -> Rb7` when `Kc6` protects `b7` against `ka8`. In `Kc6, Rb6, ka8`, tightening to king-guarded `Rb7` **stalemates** Black, and failing to evade via `2.R3` blocks our own king/waiting-move geometry.
- **`[Prediction]` Mistake 3 — Reversing Step 2 of `King approach square`:** Misremembering `"towards file h if a-d, towards file a if e-h"` as `"towards file a if a-d, towards file h if e-h"` (matching `a` with `a–d` and `h` with `e–h` by surface association!). Against `ka8` with rook on rank `7`, that error sends White's king off the board or onto `a6` instead of `b6`, breaking corner zugzwang.
- **`[Prediction]` Mistake 4 — Swapping the two knight orientations in `2.R2` vs. `2.F2`:** Triggering `2.R2` when `|df|=2, |dr|=1` (e.g., `Re6` vs. `kc7`), wasting a rook move to `h6` when `2.R6` king approach should have advanced White's king.
- **`[Prediction]` Mistake 5 — Forgetting the `2.R5`/`2.F5` coordinate filter or post-check cage test:** Either overlooking a `2.R5` check opportunity because `c with a/b, f with g/h` is hard to recall, or checking with `2.R5` and then resuming `2.R1` even after Black stepped *out* of the cage (`9... Kh6` in Game 2), where the rank cage is gone and `2.R6`'s king approach square can become undefined.

### Simpler Equivalent Rules and Wording Proposals

1. **Merge `2.R2` and `2.R3` (and `2.F2` and `2.F3`) into a single rule (100% equivalent on all valid cage positions):**
   - **Mathematical equivalence:** In rank play with an active rank cage (`(r_WK - r_R) * (r_BK - r_R) < 0`), `f_BK == f_R` is impossible when `|r_BK - r_R| >= 2` (Black would already be in check). Once `2.R1` cannot tighten:
     - If `|r_BK - r_R| >= 3`, `2.R1` always applied (never reached).
     - If `|r_BK - r_R| == 2`, `2.R1` failed if and only if `|f_BK - f_R| == 1` (exactly `2.R2`).
     - If `|r_BK - r_R| == 1`, `2.R3` holds if and only if `|f_BK - f_R| <= 1`.
     - Both `2.R2` and `2.R3` prescribe the **identical** move and continuation (*"move the rook to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1"*).
   - **Equivalent single rule replacing both `2.R2` and `2.R3`:**
     > **"2.R2 Keep rook clear of Black's king's file.** \* If Black's king stands on the rook's file or an adjacent file, move the rook to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1."
     (And symmetrically in file play: **"If Black's king stands on the rook's rank or an adjacent rank, move the rook to the edge rank farthest from Black's king's rank..."**)
   - **`[Prediction]` Usability gain:** Cuts the Phase-two rule list from 7 rules to 6 in both directions and **completely eliminates knight-distance and `"one rank/file between them"` checks**.

2. **Replace coordinate-half tables in `King approach square` Step 2 with `"towards the centre"` (100% equivalent):**
   - Counting 1 square towards `h` from `a–d` and towards `a` from `e–h` is identical on all 8 files to stepping 1 square **towards the central files (`d`/`e`)**; likewise `1–4 -> towards 8` and `5–8 -> towards 1` is identical on all 8 ranks to stepping 1 square **towards the central ranks (`4`/`5`)**.
   - **Equivalent wording for Step 2 (unified for both rank and file play):**
     > **"2. From that square, step one square along that rank [file] towards the centre of the board (files d–e [ranks 4–5])."**
   - **`[Prediction]` Usability gain:** Eliminates the associative-inversion trap (`a–d` paired with `h`) and unifies rank and file play under one geometric image.

3. **Unify `2.R5` and `2.F5` edge-band coordinates visually (100% equivalent):**
   - `WK on c with BK on a/b`, `WK on f with BK on g/h`, `WK on 3 with BK on 1/2`, and `WK on 6 with BK on 7/8` all express the same single geometric configuration along the cross-cage edge!
   - **Equivalent wording for `2.R5` [and `2.F5`]:**
     > **"If our king, the rook and Black's king stand on three consecutive ranks [files] with the rook in the middle, Black's king is not on rank 1 or 8 [file a or h], and our king stands two squares in from a side edge (file c or f [rank 3 or 6]) with Black's king closer to that same side edge (files a–b or g–h [ranks 1–2 or 7–8]), move the rook onto Black's king's rank [file] to check..."**
   - **`[Prediction]` Usability gain:** Replaces four separate coordinate pairs (`c/ab`, `f/gh`, `3/12`, `6/78`) with one symmetric spatial pattern ("our king two lines from the side edge, trapping Black's king in the two-line side strip").
