# Companion Review (`companion-review.md`)

> **Checkpoint Status (Pre-Freeze Incremental Report):**
> All 10 PGN games in `/work/companion/games/`, all 47 SVG diagrams in `/work/companion/images/`, and all text and captions in `/work/companion/companion.md` have been replayed and audited against `/work/krk_method.py` and `/work/method.md`. The findings below on the companion files are **verified**. Confirmation of the companion's global 36-move maximum claim over all 175,168 legal starting positions is pending the post-freeze exhaustive enumeration (`python3 /work/verify_krk.py --full-run`).

---

## Part 1: Correctness

### 1.1 Scope of Verification (What Was Checked Completely, In Part, and Not Checked)
- **Checked completely:**
  1. **All 10 PGN games (`companion/games/*.pgn`):** Replayed move-by-move from `[FEN]` to checkmate using `krk_method.py` and `python-chess`. Verified at every White turn that the played move is permitted under the method's remembered state, that `[%rule ...]` and `[%phase ...]` match the selecting rule and phase, that every alternative White move named in the comments/captions is in the exact permitted set (and no permitted alternative is omitted when alternatives are listed), that every Black reply is legal, that every claim of a forced/unique Black reply holds, and that `[WhiteMoveCount]`, `[RulesCovered]`, and the final checkmate result match.
  2. **All 47 SVG diagrams (`companion/images/*.svg`):** Parsed XML (`<desc>`, `<use>`, `<rect>`, `<circle>`, `<line class="arrow">`, `<polygon class="arrow">`, `<g class="black-reply">`) across all 3 overview SVGs, 19 Game 1 SVGs, 17 Game 2 SVGs, and 8 entry-case SVGs. Verified piece coordinates, orange White-move arrows, blue Black-reply arrows (`data-uci` and geometry), pale cage shading (`#e3eeeb` / `#c0d7d2`), and green target rings (`#256d68`).
  3. **All text and captions in `companion/companion.md`:** Checked every statement about piece coordinates, attacked/guarded squares, quarter cages and their square counts, lock squares, shrink targets, rule descriptions, and the Rule map table.
- **Checked in part (at this pre-freeze checkpoint):**
  - The companion's claim in **The longest defence: 36 White moves** (`companion.md`, line 498; `krk-quarter-illustrated-longest.pgn`, move 1 comment) that 36 White moves is the global maximum across all starting positions and that each move in `longest.pgn` maximizes remaining length has been verified for legal replay and rule labels; the all-start maximum verification runs immediately after coordinator source freeze.
- **Could not check:**
  - Human usability (explicitly disclaimed by both documents), visual rendering in external PDF/browser engines beyond the exact SVG XML geometry, and external build provenance (`Production source commit` / `Runtime source identity` on `companion.md` line 542).

### 1.2 Replay Verification Summary
All 10 PGN games replay legally to checkmate with 100% agreement on every White move, phase number, and rule selection:
- `krk-quarter-illustrated-rank.pgn` (Game 1): 19 White moves, ends in checkmate (`19. Rf1#`, `5.R2(2)`).
- `krk-quarter-illustrated-file.pgn` (Game 2): 17 White moves, ends in checkmate (`17. Ra6#`, `5.F2(2)`).
- `krk-quarter-illustrated-c1.pgn`: 3 White moves, ends in checkmate (`3. Ra3#`, `1.1(3)`).
- `krk-quarter-illustrated-c1-mate.pgn`: 1 White move, ends in checkmate (`1. Rd1#`, `1.1(1)`).
- `krk-quarter-illustrated-b1.pgn`: 3 White moves, ends in checkmate (`3. Rc1#`, `2.1(3)`).
- `krk-quarter-illustrated-b3.pgn`: 14 White moves, ends in checkmate (`14. Ra6#`, `5.F2(2)`).
- `krk-quarter-illustrated-b4.pgn`: 6 White moves, ends in checkmate (`6. Rc1#`, `5.R1`).
- `krk-quarter-illustrated-mr1.pgn`: 1 White move, ends in checkmate (`1. Rc1#`, `5.R1`).
- `krk-quarter-illustrated-mf1.pgn`: 1 White move, ends in checkmate (`1. Ra3#`, `5.F1`).
- `krk-quarter-illustrated-longest.pgn`: 36 White moves, ends in checkmate (`36. Rf8#`, `5.R2(2)`).

### 1.3 Wrong, Inconsistent, or Misleading Items in the Companion (Verified)

1. **Green target ring rule contradicted by 7 diagrams (`companion.md`, line 20 vs. Game 1 moves 3, 5, 10, 17 and Game 2 moves 3, 8, 15)**
   - **Game / Move:** Overview (`companion.md`, line 20); Game 1 moves 3 (`3. Kb3`), 5 (`5. Kc3`), 10 (`10. Ke3`), 17 (`17. Kg3`); Game 2 moves 3 (`3. Kc3`), 8 (`8. Kc5`), 15 (`15. Kc7`).
   - **Quotation:** *"A green ring marks the target square of the illustrated rule only when that rule names one."* (`companion.md`, line 20).
   - **Correction:** Rules `3.2` (*"If our king can move to a king shrink target... 1. **King to shrink target.** Move our king to the king shrink target"*), `4.R2` (*"...our king can move onto the king cage lock square, do so"*), and `4.F2` (*"...our king can move onto the king cage lock square, do so"*) explicitly name a target square in the instructions and captions. Yet `krk-quarter-illustrated-rank-03.svg` (target `b3`), `-05.svg` (`c3`), `-10.svg` (`e3`), `-17.svg` (`g3`) and `krk-quarter-illustrated-file-03.svg` (`c3`), `-08.svg` (`c5`), `-15.svg` (`c7`) contain no `<circle>` element. Conversely, `krk-quarter-illustrated-rank-16.svg` (`4.R1`, `16. Rf2` onto `f2`) and `krk-quarter-illustrated-file-14.svg` (`4.F1`, `14. Rb6` onto `b6`) *do* draw a green ring on the destination of White's move arrow. Either the green ring should be added to the target squares in `3.2`, `4.R2`, and `4.F2`, or line 20 should state that the green ring is drawn only for `3.3`, `4.R1`, `4.R4`, `4.F1`, and `4.F4`.

2. **Guarded-rook cage statement vs. unguarded-rook cage shading in Game 1, move 2 (`companion.md`, lines 18, 20, 48–52 & `krk-quarter-illustrated-rank-02.svg`)**
   - **Game / Move:** Game 1, move 2 (`2. Rb4`, rule `1.2`, FEN `8/8/8/1R6/8/K7/2k5/8 w - - 2 2`).
   - **Quotation:**
     - Line 18: *"The guarded rook and the board edges define a rectangular cage."*
     - Line 20: *"Pale shading marks the current cage."*
     - Lines 48–52: *"Phase 1 - 1.2: Build the quarter cage. Move the rook to a square guarded by our king so that there is a valid quarter cage; Rb3 is also permitted."*
   - **Correction:** Before `2. Rb4` is played, White's rook on `b5` is *unguarded* (White's king is on `a3`). Under `method.md`'s geometric definition of a quarter cage (lines 49–53, 355–358), the 35-square block `b1–h5` is *already* a valid quarter cage before `2. Rb4`, which is why `krk-quarter-illustrated-rank-02.svg` shades all 35 squares (`b1–h5`). However, `companion.md` line 18 states that the *guarded* rook defines a cage, which contradicts the shading of an unguarded-rook cage in `rank-02.svg`.

3. **Shading of an invalid $2 \times 2$ quarter cage in `2.1` entry case (`companion.md`, lines 20, 22, 438 & `krk-quarter-illustrated-b1-01.svg`)**
   - **Game / Move:** Short entry case `2.1: the corner mating task after connection` (`krk-quarter-illustrated-b1.pgn`, move 1 `1. Rc2`, FEN `8/8/8/8/8/K7/1R6/k7 w - - 0 1`).
   - **Quotation:** *"Pale shading marks the current cage."* (line 20) and *"The quarter cage of two times two squares is invalid."* (line 438).
   - **Correction:** `krk-quarter-illustrated-b1-01.svg` shades the 4 squares `a1, b1, a2, b2` with the exact same pale shading (`#e3eeeb` / `#c0d7d2`) used for valid quarter cages, even though an invalid $2 \times 2$ quarter cage is rejected by Phase 2 (`Enter if: there is no quarter cage or there is an invalid quarter cage`) and abandoned in favour of the `2.1` corner mating task.

4. **Rule map table conflates both branches of `1.1` under `1.1(1)` and omits `(1)` on `3.2`, `5.R2`, `5.F2` (`companion.md`, lines 508–536)**
   - **Game / Move:** Rule map table (`companion.md`, lines 510–511); `krk-quarter-illustrated-c1.pgn` move 1 (`1. Rh3`) and `krk-quarter-illustrated-c1-mate.pgn` move 1 (`1. Rd1#`).
   - **Quotation:**
     ```markdown
     | 1.1(1) - Prepare rook waiting move | 1.1: the corner mating task before connection |
     | 1.1(1) - Rank mate | 1.1: the corner mating task's single mating move |
     ```
   - **Correction:** In `method.md`, the rule number is `1.1` (and for `reached.tsv`, `prompt.md` requires `:1.1`). In `companion.md`, the 3-move manoeuvre's step 1 and the 1-move immediate-mate branch are both labelled `1.1(1)`, and steps 2 and 3 of `1.1` and `2.1` (`1.1(2)`, `1.1(3)`, `2.1(2)`, `2.1(3)`)—which appear in `c1.pgn` and `b1.pgn` `[RulesCovered]` headers and move comments—are omitted from the Rule map table entirely, whereas `3.2(2)`, `5.R2(2)`, and `5.F2(2)` *are* listed in the Rule map table.

5. **Minor SAN check-sign (`+`) omissions in alternative-move prose (`companion.md`, lines 240, 498; `file.pgn` move 1, `longest.pgn` move 2)**
   - **Game / Move:**
     - Game 2 (`krk-quarter-illustrated-file.pgn`), move 1 (`8/8/8/8/3R4/k7/2K5/8 w - - 0 1`): `1. Rd3+` gives check to Black's king on `a3`.
     - Longest defence (`krk-quarter-illustrated-longest.pgn`), move 2 (`R7/8/8/8/8/8/3k4/1K6 w - - 2 2`): `2. Ra2+` gives check to Black's king on `d2`.
   - **Quotation:**
     - Game 2, move 1 (line 240): *"Rd1 connects the pieces; Rd2 and Rd3 are also permitted."*
     - Longest defence, move 2 (`longest.pgn`, line 17): *"Ra1 connects the pieces; Ra2 is also permitted."*
   - **Correction:** In standard algebraic notation (which the companion uses for `Rb5+` on line 42 and `Rd1+` on line 452), these checking moves are `Rd3+` and `Ra2+`.

---

## Part 2: Coverage

### 2.1 What the Companion Shows
- **Phases:** All 5 phases (Phase 1 to Phase 5) plus the Corner mating task.
- **Rules:**
  - Walkthrough diagrams in Games 1 & 2 cover: `1.2`, `1.3`, `1.4`, `2.2`, `3.1`, `3.2` (steps 1 & 2), `3.3`, `3.4`, `4.R1`–`4.R4`, `4.F1`–`4.F4`, `5.R2` (steps 1 & 2), `5.F2` (steps 1 & 2).
  - Short entry cases cover: `1.1` (3-move branch B in `c1`, 1-move branch A in `c1-mate`), `2.1` (3-move branch A in `b1`), `2.3` (`b3` and `b4`), `5.R1` (`mr1`), `5.F1` (`mf1`).
  - Longest defence (`longest`) covers a 36-move line through `1.4`, `1.3`, `2.2`, `3.3`, `3.1`, `3.4`, `3.2`, `4.R4`, `4.R2`, `5.R2`.
- **Remembered facts & continuations shown:**
  - Pending step 2 of `3.2` across Black's reply (Games 1 & 2, `longest`).
  - Fixed Phase 4 rook/king cage lock squares across `4.R1`–`4.R4` and `4.F1`–`4.F4` (Games 1 & 2, `b3`, `b4`, `longest`).
  - Pending step 2 of `5.R2` and `5.F2` (Games 1 & 2, `b3`, `longest`).
  - Pending steps 2 and 3 of the Corner mating task (`c1`, `b1` PGNs).
  - Skipping Phase 3 when `2.2` builds a one-line quarter cage (`b3`, `b4` PGNs).

### 2.2 What Is Missing or Shown Too Briefly (Most Important First, with Verified Games)

1. **Both outcomes of `2.3` after Black's reply (`proceed to phase three` vs. `continue with 2.1` into `2.1` corner opposition)**
   - **Assessment:** Rule `2.3` has a conditional continuation: *"Then after Black's move, if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1."* Both companion entry cases (`b3` and `b4`) show only the path where Black's move leaves no valid quarter cage and `2.2` then builds a one-line cage. Neither shows:
     - **(a) Black's reply to `2.3` itself completing a valid quarter cage** (proceeding directly to Phase 3); nor
     - **(b) Black's reply to `2.3` stepping into corner opposition** (triggering `2.1` on move 2).
   - **Proposed verified game for (a) (`2.3` $\to$ Phase 3 directly):**
     - Start FEN: `8/8/8/8/8/8/3k4/RK6 w - - 0 1` (White king `b1`, rook `a1`, Black king `d2`).
     - Line: `1. Ra2+ (2.3) Kc3 2. Rb2 (3.1) Kd4 3. Rc2 (3.1) Ke5 4. Kc1 (3.4) Kf6 5. Rd2 (3.1) Kg7 6. Kd1 (3.4) Kh8 7. Re2 (3.1) Kg8 8. Ke1 (3.4) Kh8 9. Rf2 (3.1) Kg8 10. Kf1 (3.4) Kh8 11. Rg2 (3.1) Kh7 12. Kf2 (4.F4) Kh8 13. Rg3 (4.F1) Kh7 14. Kf3 (4.F4) Kh8 15. Rg4 (4.F1) Kh7 16. Kf4 (4.F4) Kh8 17. Rg5 (4.F1) Kh7 18. Kf5 (4.F4) Kh8 19. Rg6 (4.F1) Kh7 20. Kf6 (4.F4) Kh8 21. Kf7 (4.F2) Kh7 22. Rf6 (5.F2) Kh8 23. Rh6# (5.F2(2))`
   - **Proposed verified game for (b) (`2.3` $\to$ `2.1` stalemate trap prevention):**
     - Start FEN: `8/8/8/8/8/8/k7/2KR4 w - - 0 1` (White king `c1`, rook `d1`, Black king `a2`).
     - Line: `1. Rd2+ (2.3) Ka1 2. Rd3 (2.1(1)) Ka2 3. Re3 (2.1(2)) Ka1 4. Ra3# (2.1(3))`

2. **Stalemate trap after `1.4` preparation (`1.4` continuing with `1.1`)**
   - **Assessment:** The companion shows `1.1` only from starting positions (`c1` and `c1-mate`) and never shows why `1.4` must continue with `1.1` (because Black's king can enter a corner in opposition after White's `1.4` preparation move, where attempting `1.3` connection would stalemate Black).
   - **Proposed verified game (`1.4` $\to$ `1.1` 3-move manoeuvre):**
     - Start FEN: `8/8/8/8/8/4R3/k7/2K5 w - - 0 1` (White king `c1`, rook `e3`, Black king `a2`).
     - Line (choosing `1. Re2+` from `1.4`): `1. Re2+ (1.4) Ka1 2. Re3 (1.1(1)) Ka2 3. Rf3 (1.1(2)) Ka1 4. Ra3# (1.1(3))`

3. **Phase 3 (`3.2`) building the Target Cage directly and skipping Phase 4**
   - **Assessment:** When `3.2` reduces a $3 \times 3$ valid quarter cage to one line, its first move (`3.2(1)`) places White's king on a king shrink target that is simultaneously the **king cage lock square**, and its second move (`3.2(2)`) places the rook on the **rook cage lock square**. After Black's reply, `3.2`'s continuation (*"proceed to phase four"*) checks Phase 4's entry condition (*"Enter if: there is no target cage"*), skips Phase 4, and enters Phase 5 directly. The companion never shows Phase 3 skipping Phase 4.
   - **Proposed verified game (`3.2` $\to$ skip Phase 4 $\to$ `5.R2`):**
     - Start FEN: `8/8/8/8/1K6/2R5/8/1k6 w - - 0 1` (White king `b4`, rook `c3`, Black king `b1`).
     - Line: `1. Kb3 (3.2) Ka1 2. Rc2 (3.2(2)) Kb1 3. Rc3 (5.R2) Ka1 4. Rc1# (5.R2(2))`

4. **Walkthrough diagrams for `3.3` Branches 1 & 3 (king on rook's file/rank stepping onto Black's king's file/rank) and `4.R4`/`4.F4` Branches 2 & 3**
   - **Assessment:** In the diagrammed main games (Games 1 & 2), `3.3` is only shown when the kings share a rank or file (stepping *back* onto the rook's line), and `4.R4`/`4.F4` are only diagrammed when White's king is already on the king cage lock square's rank/file (Branch 1). Branches 2 and 3 of `4.R4`/`4.F4` appear only in un-diagrammed PGN text (`b4.pgn` moves 3–4 and `longest.pgn` move 33), and Branches 1 & 3 of `3.3` appear only in un-diagrammed moves of `longest.pgn`.
   - **Proposed verified game showing `3.3` Branch 1 (`Ke5`), `3.3` Branch 3 (`Ke3`), `4.F3`, and `4.F4` Branch 1:**
     - Start FEN: `8/8/8/3K4/3R4/4k3/8/8 w - - 0 1` (White king `d5`, rook `d4`, Black king `e3`).
     - Line: `1. Ke5 (3.3) Kf2 2. Re4 (3.1) Kg3 3. Rf4 (3.1) Kh3 4. Ke4 (3.4) Kg3 5. Ke3 (3.3) Kh3 6. Kf3 (3.2) Kh2 7. Rg4 (3.2(2)) Kh3 8. Kf4 (4.F3) Kh2 9. Rg3 (4.F1) Kh1 10. Kf3 (4.F4) Kh2 11. Kf2 (4.F2) Kh1 12. Rh3# (5.F1)`

5. **Corner mating task (`1.1` / `2.1`) when the rook starts *on* the kings' shared file/rank and when step 2's board-edge reversal is triggered in a file/rank finish**
   - **Assessment:** In `c1` (`WK=c1, WR=h2, BK=a1`), step 2 (`2. Rg3`) triggers the *"If that would leave the board, move it one square the other way instead"* clause (shown in PGN, though not diagrammed), while `b1` (`WK=a3, WR=b2, BK=a1`) shows the normal step 2 (`2. Rc3`) without a diagram for step 2 or 3. Neither shows the rook starting on the kings' shared line (e.g., `WK=c1, WR=d1, BK=a1`).
   - **Proposed verified game (rook on the kings' shared rank):**
     - Start FEN: `8/8/8/8/8/8/8/k1KR4 w - - 0 1` (White king `c1`, rook `d1`, Black king `a1`).
     - Line: `1. Rd3 (2.1(1)) Ka2 2. Re3 (2.1(2)) Ka1 3. Ra3# (2.1(3))`

---

## Part 3: Explanation

### 3.1 Captions Whose Reason Could Lead a Reader to a Wrong General Conclusion (Predictions About Human Readers)

1. **Game 1, move 7 (`3.3`, `companion.md`, line 102) and Game 2, move 5 (`3.3`, `companion.md`, line 280); `longest.pgn` moves 4, 7, 10, 13, 16, 19, 22, 25, 28, 31**
   - **Quotation:** *"Black attacks the king shrink target next to our king. Step our king aside to a square that guards the rook, staying next to that same target."*
   - **Why it is misleading (prediction for human readers):** A human reader relying on this caption as a general summary of Rule `3.3` would conclude that *any* king step to a square that guards the rook and stays next to the attacked shrink target is permitted by `3.3`. In fact, when White's king is on the rook's file or rank (as in `longest.pgn` moves 7 `Ka3`, 13 `Kb4`, 19 `Kc5`, 25 `Kd6`, 31 `Ke7`), there are **two** squares that guard the rook and stay next to the attacked shrink target (for example, at `longest.pgn` move 7, `WK=a2, WR=b2, BK=c3`, target `b3` is next to both `a3` and `c1`? No: with `WK=d3, WR=d4, BK=e5`, target `e4` is adjacent to `d3`, `e3`, and `d5`—wait: from `d4` with `WK=e3` or `d3`!). Specifically, when `WK` is on the rook's file `(f_R, r_R - dr)` (say `d3` with `WR=d4` and target `e4`), `3.3` specifically prescribes moving onto *Black's king's file* (`e3`), which is unique, whereas the caption omits that `3.3` alternates between stepping onto Black's king's line and stepping back onto the rook's line.
   - **Proposed wording:** *"Black attacks the king shrink target next to our king. Step our king along its rank or file between the rook's line and Black's king's line as prescribed by 3.3, keeping the rook guarded and staying next to that target."*

2. **Game 1, move 8 (`3.1`, `companion.md`, line 112) and Game 2, move 6 (`3.1`, `companion.md`, line 290)**
   - **Quotation:** *"The rook remains guarded and keeps the same corner. This is the smallest available shrink: the rectangular block falls from 20 to 15 squares, including its boundaries."*
   - **Why it is misleading (prediction for human readers):** A reader could infer that any rook move to a guarded square that reduces the block's area with the same corner is valid. Rule `3.1` additionally requires that the resulting block be a **valid** quarter cage (not $2 \times 2$, and with Black's king not on the rook's new rank or file).
   - **Proposed wording:** *"Move the rook to the guarded square that creates the smallest valid quarter cage with the same corner: the rectangular block falls from 20 to 15 squares."*

3. **Game 1, move 14–15 (`4.R4`, `companion.md`, lines 172, 182) and Game 2, move 12–13 (`4.F4`, lines 350, 360); `b3.pgn` moves 5–6, 9–10; `b4.pgn` moves 3–4**
   - **Quotation:** *"Our king approaches the king cage lock square, [g3/c7/b3], while staying outside the valid quarter cage and next to the rook."*
   - **Why it is misleading (prediction for human readers):** In `b4.pgn` move 3 (`WK=d1, WR=c2, BK=b1`, king lock `b3`), White's king is at Chebyshev distance 2 from `b3` (`d1` to `b3` is $\max(|3-1|, |0-2|) = 2$), and `4.R4` plays `3. Kd2`, after which `d2` is *still* at Chebyshev distance 2 from `b3`! More importantly, from `d2` on move 4 (`4. Kc3`), both `c3` and `c1` (or from `c3`, both `b3` and `d3`) might be confused if a reader thinks `4.R4` simply means "move closer to the lock square while staying outside the cage and guarding the rook". In reality, `4.R4` has a strict 3-way case split (first onto the rook's rank, then diagonally onto the lock square's rank, then along the lock square's rank).
   - **Proposed wording:** *"Follow 4.R4's three-case path toward the king cage lock square (first onto the rook's rank, then diagonally to the lock square's rank, then along that rank), keeping the rook guarded and staying outside the valid quarter cage."*

### 3.2 Places Where the Companion and the Method Document Explain the Same Thing Differently

1. **What defines a quarter cage (geometry alone vs. guarded rook):**
   - `method.md` (lines 49–53, 355–358) defines a quarter cage purely geometrically and states explicitly: *"A quarter cage can exist with an unguarded rook; phase one still connects the pieces before ordinary valid quarter cage play."*
   - `companion.md` (line 18) states: *"The guarded rook and the board edges define a rectangular cage."*
   - **Proposed wording for `companion.md` line 18:** *"The rook and two board edges define a rectangular quarter cage; with our king outside it and guarding the rook, Black is confined inside."*

2. **Phase 4 lock-square persistence vs. recalculation:**
   - `method.md` (`Playing instructions`, lines 219–221) instructs: *"On entering this phase, determine the rook cage lock square and the king cage lock square. Together they define the target cage. Use these same squares throughout the phase without recalculating them."*
   - `companion.md` (Game 1 moves 13–17 and Game 2 moves 11–15) states the lock squares on each move (`f2`/`g3` and `b6`/`c7`) without mentioning that Phase 4 determines and remembers them once on entry rather than recalculating them at each turn.
   - **Proposed wording for `companion.md` Game 1 move 12 / Game 2 move 10 (first move of Phase 4):** Add: *"On entering phase four, fix the rook cage lock square (f2) and king cage lock square (g3) for the rest of the phase."*

3. **Notation for multi-move rules:**
   - `method.md` (lines 103–106) treats `1.1`, `2.1`, `3.2`, `5.R2`, and `5.F2` as the rule numbers and `1.`, `2.`, `3.` as numbered steps of a manoeuvre within the rule or task.
   - `companion.md` (lines 24, 506, 508–536) introduces parenthesized step labels `1.1(1)`–`1.1(3)`, `2.1(1)`–`2.1(3)`, `3.2(2)`, `5.R2(2)`, and `5.F2(2)`.
   - **Proposed wording for `companion.md` line 24:** *"In this companion, parenthesized suffixes such as 1.1(2), 3.2(2), 5.R2(2), and 5.F2(2) indicate the step number within a multi-move rule or task; the instruction document numbers the rule itself without the suffix."*
