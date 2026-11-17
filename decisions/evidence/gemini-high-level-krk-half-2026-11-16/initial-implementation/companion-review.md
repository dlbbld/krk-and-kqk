# Review of the Illustrated Companion (`companion-review.md`)

> **Checkpoint Status (Pre-Exhaustive Enumeration):**
> This report records incremental findings prior to launching the full exhaustive enumeration (`python3 /work/run_enumeration.py --full`). All 9 PGN games in `/work/companion/games/`, all 42 SVG diagrams in `/work/companion/images/`, and all text/captions in `/work/companion/companion.md` have been completely verified against our independent implementation (`/work/krk_method.py` and `/work/verify_examples_and_companion.py`). Exact global longest-defence statistics (`Maximum L(s)`) in the Coverage section will be finalized after the post-checkpoint exhaustive enumeration run.

---

## Part 1: Correctness

### 1.1 Verification Summary
Using `/work/verify_examples_and_companion.py`, we programmatically verified:
- **All 9 annotated PGN games (`/work/companion/games/*.pgn`, 39 White moves and 30 Black replies in total):**
  - Every White move is permitted by the KRK half-board method in the exact position and remembered state (`MethodState`) reached at that ply.
  - Every `[%rule ...]` and `[%phase ...]` tag in the PGN comments (and every `Phase X - Rule Y` heading in `/work/companion/companion.md`) matches the phase and rule/step that selects the move.
  - Every Black reply is legal, and every game ends in checkmate (`1-0`) on the stated move.
  - All 36 walkthrough move sections and 3 short entry case sections in `/work/companion/companion.md` match the corresponding PGN moves, rules, phases, and comments word-for-word.
- **All 42 SVG diagrams (`/work/companion/images/*.svg` — 3 overview diagrams + 39 game move diagrams):**
  - Every SVG's `<desc><pre>` 8×8 ASCII board matches its `<use href="#white-king/#white-rook/#black-king" transform="translate(x, y)"/>` piece coordinates.
  - All 33 non-mating game diagrams display the exact board before White's move, an orange arrow (`#bc6525`) for White's move, and a blue arrow (`#326aa8`, with `data-uci`) for Black's reply.
  - All 6 mating game diagrams (`krk-half-illustrated-rank-12.svg`, `file-12.svg`, `rank-retreat-03.svg`, `rank-refusal-03.svg`, `file-retreat-03.svg`, `file-refusal-03.svg`) display the board after White's mating move, with no arrows and with a check-highlight square (`#efc6ae`/`#f4d4c2`) on Black's checkmated king, matching `companion.md` line 20 (*"A mating diagram shows the result after White's move, with no reply arrow"*).
  - All 3 overview diagrams (`overview-1.svg`, `overview-2.svg`, `overview-3.svg`) match the checkpoints after Black's reply (Game 1 after `3... Ke2`, after `8... Kd1`, and after `12. Rg1#`).
  - Pale cage shading (`#c0d7d2` on dark squares, `#e3eeeb` on light squares) on all 42 diagrams matches the exact active half-cage squares.
  - Green target circles (`<circle ... stroke="#256d68" class="circle"/>`) appear if and only if the active rule is `2.R6`, `2.R7`, `2.F6`, or `2.F7`, and always lie on the exact computed king approach square.

### 1.2 Inaccurate or Misleading Items Found
While no move, rule label, phase label, or diagram coordinate is erroneous, the following caption statements are inaccurate or misleading in context:

1. **Inaccurate statement that a *"held playing direction stays the same"* on the very first move of Phase 2:**
   - **Game and move:** Game 9 (`krk-half-illustrated-corner.pgn`), move 3 (`3. Rb8`, rule `2.F1`).
   - **Quotation (`/work/companion/games/krk-half-illustrated-corner.pgn`, line 21):**
     > `{ [%rule 2.F1] [%phase 2] Move the fence towards Black as far as the safe tightening permits. The held playing direction stays the same. }`
   - **Correction:** In Game 9, move 1 (`1. Rh8`) is Phase 1 rule `1.4`, and move 2 (`2. Rc8`) is Phase 1 rule `1.1`. Move 3 (`3. Rb8`) is White's **first move in Phase 2**. Before move 3, no playing direction was previously held; rather, White enters Phase 2 on move 3 and selects file play for the first time under *Select rank or file* (because only a file cage exists after `2. Rc8 Ka1`). The PGN generator reused the generic `2.F1` caption template from Game 2 move 8 (where file play had already been held since move 4).

2. **Caption claims in Games 1 and 2 (`move 2`, rule `1.3`) that attribute lookahead/unobstructed-line selection to rule `1.3`:**
   - **Games and moves:**
     - Game 1 (`krk-half-illustrated-rank.pgn` / `companion.md`), move 2 (`2. Rh8`, rule `1.3`).
     - Game 2 (`krk-half-illustrated-file.pgn` / `companion.md`), move 2 (`2. Rh8`, rule `1.3`).
   - **Quotations (`/work/companion/companion.md`, lines 52 and 180):**
     > `After ...Kc1, our king c4 still blocks the rook's descent. Rh8 changes to an unobstructed file; after the reply the rook can descend to h3.`
     > `After ...Ka3, our king d3 still blocks the rook's route left. Rh8 changes to an unobstructed rank; after the reply the rook can reach c8.`
   - **Correction:** At move 2 of Game 1 (`2R5/8/8/8/2K5/8/8/2k5 w - - 1 2`), Black's king is on `c1` and White's king is on `c4`—both on the c-file—so `Ra8` and `Rh8` are both equally unobstructed, and rule `1.3` (*"If the rook is not in a corner, move it to a corner where Black's king does not attack it"*) permits both `Ra8` and `Rh8` without testing whether a file/rank is unobstructed or planning a move-3 descent to `h3`/`c8`.

3. **Overview caption claims in `companion.md` that state opposition checks only mate at the edge:**
   - **Location:** `/work/companion/companion.md`, lines 11 and 18 ("See the plan").
   - **Quotations:**
     > Line 11: `A check in king opposition mates at the edge.`
     > Line 18: `Opposition plus the rook check ends the game.`
   - **Correction:** Rules `2.R4` and `2.F4` (*Check in king opposition*, `/work/method.md`, lines 213–216 and 247–250) apply whenever the kings stand in opposition in Phase 2, both on interior ranks/files (ranks 2–7 / files b–g, where the check drives Black's king back one line and play continues with `2.R1`/`2.F1`) and on the final edge (where the check is mate).

### 1.3 Statement of Verification Scope
- **Checked completely:** Every move, legality, checkmate outcome, `[%rule]` tag, `[%phase]` tag, and comment claim in all 9 PGN files; every section, move header, caption, and the Rule map table in `companion.md`; every XML element (`<desc><pre>`, `<use>`, `<rect>`, `<circle>`, `<line>`, `<polygon>`, `<g class="black-reply">`) across all 42 SVG files.
- **Checked in part:** Visual aesthetics of rendered SVG glyph paths (`<path d="...">` for chess piece icons and coordinate labels) were verified structurally by element IDs (`#white-king`, `#white-rook`, `#black-king`) and bounding-box transforms rather than raster pixel rendering.
- **Could not check:** Practical human usability and the link target `Printable PDF` (plain text on line 5 of `companion.md` with no file in `/work/companion/`).

---

## Part 2: Coverage

### 2.1 Inventory of What the Companion Shows

| Category | Shown in Companion | Where Shown |
| --- | --- | --- |
| **Phases** | Phase 0, Phase 1, Phase 2 (Rank & File) | Games 7–8 (Phase 0); Games 1, 2, 9 (Phase 1 -> Phase 2); Games 3–6 (Phase 2) |
| **Phase 0 Rules** | `0.1(1)`, `0.1(2)`, `0.1(3)` and `0.2(1)`, `0.2(2)`, `0.2(3)` (normal step-2 direction away from Black's king) | Game 8 (`trap.pgn`) for `0.1`; Game 7 (`trap-rank.pgn`) for `0.2` (diagrams only for step 1) |
| **Phase 1 Rules** | `1.1` (unattacked square), `1.2`, `1.3`, `1.4` | Games 1 & 2 (`1.2 -> 1.3 -> 1.1`); Game 9 (`1.4 -> 1.1`) |
| **Phase 2 Selection** | Rank-only (`Game 1`), File-only (`Game 2`, `Game 9`) | After move 3 in Games 1 & 2; after move 2 in Game 9 |
| **Phase 2 Rank Rules** | `2.R1` (1-sq tighten), `2.R2`, `2.R3` (unguarded), `2.R4` (edge mate only), `2.R5`, `2.R5(1)` (inward step), `2.R5(2)`, `2.R6`, `2.R7` (inward step) | Game 1 (`2.R1–2.R4, 2.R6–2.R7`); Game 3 (`2.R5` retreat -> `2.R6 -> 2.R4`); Game 4 (`2.R5` refusal -> `2.R5(1) -> 2.R5(2)`) |
| **Phase 2 File Rules** | `2.F1` (1-sq tighten), `2.F2`, `2.F3` (unguarded), `2.F4` (edge mate only), `2.F5`, `2.F5(1)` (inward step), `2.F5(2)`, `2.F6`, `2.F7` (inward step) | Game 2 (`2.F1–2.F4, 2.F6–2.F7`); Game 5 (`2.F5` retreat -> `2.F6 -> 2.F4`); Game 6 (`2.F5` refusal -> `2.F5(1) -> 2.F5(2)`); Game 9 (`2.F1, 2.F6, 2.F4`) |
| **Special Situations** | Phase 0 priority over existing half cage (`Game 7`); both Black replies to `2.R5`/`2.F5` (`Games 3–4`, `Games 5–6`) | Games 3–8 |

### 2.2 Assessment and Prioritized List of Coverage Gaps (Most Important First)

While the companion touches every rule number in the Rule map, it omits several essential branches and mechanisms of the method. Listed from most important to least important:

#### Gap 1 (Most Important): Non-mating driving checks under `2.R4` and `2.F4` (and subsequent `2.R3`/`2.F3` evasion)
- **What is missing:** In all 5 games where `2.R4` or `2.F4` occurs (Games 1, 2, 3, 5, 9), it is used exclusively on the final edge to deliver checkmate. The companion never shows `2.R4` or `2.F4` on an interior rank (`2–7`) or file (`b–g`) to drive Black's king backward, nor does it show how Black's king can step diagonally after an interior `2.R4`/`2.F4` check to attack the checking rook, triggering `2.R3`/`2.F3` (*Evade rook*).
- **Proposed complete game from our implementation (`8/8/8/8/8/2k5/R7/2K5 w - - 0 1`, White king `c1`, White rook `a2`, Black king `c3`):**
  ```text
  Start FEN: 8/8/8/8/8/2k5/R7/2K5 w - - 0 1
  1. a2a3:2.R4  c3b4   (interior driving check on rank 3; Black attacks the unguarded rook on a3)
  2. a3h3:2.R3  b4c4   (2.R3 evades along rank 3 to the farthest edge file h)
  3. c1c2:2.R6  c4d4
  4. c2d2:2.R6  d4c4
  5. d2e2:2.R6  c4d4
  6. h3h4:2.R4  d4c5   (second interior driving check on rank 4)
  7. e2d3:2.R6  c5d5
  8. h4h5:2.R4  d5c6   (third interior driving check on rank 5)
  9. d3c4:2.R6  c6d6
  10. c4d4:2.R6 d6e6
  11. d4e4:2.R6 e6f6
  12. e4f4:2.R6 f6g6
  13. h5a5:2.R3 g6f6   (evade rook when attacked by Kg6)
  14. a5a6:2.R4 f6e7   (fourth interior driving check on rank 6)
  15. f4e5:2.R6 e7d7
  16. e5d5:2.R6 d7c7
  17. d5c5:2.R6 c7b7
  18. a6h6:2.R3 b7c7
  19. c5d5:2.R6 c7b7
  20. d5c5:2.R6 b7a7
  21. h6h7:2.R5 a7a6   (2.R5 mate trap check; Black refuses to retreat)
  22. h7g7:2.R5 a6a5
  23. g7a7:2.R5        (checkmate)
  ```

#### Gap 2: Primary branch of `2.R7`, `2.F7`, `2.R5(1)`, and `2.F5(1)` (moving TO the farthest edge rather than stepping one square inward)
- **What is missing:** Every single occurrence of `2.R7` (Game 1 moves 7, 11), `2.F7` (Game 2 moves 7, 11), `2.R5(1)` (Game 4 move 2), and `2.F5(1)` (Game 6 move 2) in the companion starts with the rook *already* standing on the farthest edge file/rank, so only the fallback *"If it is already on that file/rank, move it one square inward instead"* is ever shown in a walkthrough move! The primary instruction—moving the rook to the farthest edge file/rank when it is not already there—is never illustrated in a game move.
- **Proposed complete game showing `2.R7` and `2.R5(1)` moving to the farthest edge (`8/8/8/k7/1R6/2K5/8/8 w - - 0 1`, White king `c3`, White rook `b4`, Black king `a5`):**
  ```text
  Start FEN: 8/8/8/k7/1R6/2K5/8/8 w - - 0 1
  1. b4b5:2.R5  a5a4   (2.R5 check with rook on b-file; Black steps to a4)
  2. b5h5:2.R5  a4a3   (2.R5(1) primary branch: rook on b5 is not on the farthest edge file h, so it moves to h5)
  3. h5a5:2.R5         (checkmate)
  ```
  And for `2.R7` moving to the farthest edge (`8/8/8/8/8/4k3/1R6/3K4 w - - 0 1`, White king `d1`, White rook `b2`, Black king `e3`):
  ```text
  Start FEN: 8/8/8/8/8/4k3/1R6/3K4 w - - 0 1
  1. b2a2:2.R7  e3d3   (our king d1 is already on the approach square; rook on b2 moves to the farthest edge file a2)
  ```

#### Gap 3: Tied choices (`1.1` rank vs. file cage of different depths, `1.2`, `1.3`, and Phase 2 direction choice when both cages exist)
- **What is missing:** The companion never discusses or contrasts tied choices permitted by the method:
  1. In `1.1`, when both a smallest rank cage and a smallest file cage can be made, either may be chosen even when their depths differ.
  2. In Phase 2 (*Select rank or file*), when both a rank cage and a file cage exist on the board, either playing direction may be chosen.
  3. In Games 1 and 2, moves 1 (`1.2`) and 2 (`1.3`) have multiple permitted moves (`Ra5`/`Rc8`/`Rh5` and `Ra8`/`Rh8` in Game 1; `Re1`/`Re8`/`Rh3` and `Rh1`/`Rh8` in Game 2), which the captions do not mention.
- **Proposed starting positions from our implementation:**
  - **Tied `1.1` choice with different depths (`8/8/k7/8/2K5/8/8/3R4 w - - 0 1`, `Kc4, Rd1, ka6`):**
    Rule `1.1` permits both `b1` (`d1b1:1.1`, making a depth-2 file cage) and `d5` (`d1d5:1.1`, making a depth-4 rank cage).
  - **Tied Phase 2 direction choice at startup (`8/8/8/8/8/4k3/1R6/K7 w - - 0 1`, `Ka1, Rb2, ke3`):**
    Both a rank cage (depth 6) and a file cage (depth 7) exist; choosing rank play selects `a1b1:2.R6` (`Kb1`), while choosing file play selects `b2c2:2.F1` (`Rc2`).

#### Gap 4: Boundary fallback in `0.1(2)` and `0.2(2)` (*"If that would leave the board, move it one square the other way instead"*)
- **What is missing:** Games 7 and 8 only show `0.2(2)` and `0.1(2)` when the rook can step farther from Black's king without leaving the board. Neither shows the edge-of-board fallback clause (nor do Games 7 and 8 include SVG diagrams for steps 2 and 3).
- **Proposed complete game (`8/1R6/8/8/8/K7/8/k7 w - - 0 1`, White king `a3`, White rook `b8`, Black king `a1`):**
  ```text
  Start FEN: 8/1R6/8/8/8/K7/8/k7 w - - 0 1
  1. b8c8:0.1  a1b1   (0.1 step 1: move rook one square further from the a-file)
  2. c8c7:0.1  b1a1   (0.1 step 2: moving farther from rank 1 would leave the board from rank 8, so move one square the other way to c7)
  3. c7c1:0.1         (0.1 step 3: mate on rank 1)
  ```

#### Gap 5: `1.1` using an attacked square guarded by our king, and `2.R3`/`2.F3` evading when our king guards the rook
- **What is missing:**
  - In `1.1`, all companion examples (`Game 1 move 3`, `Game 2 move 3`, `Game 9 move 2`) move the rook to an unattacked square, never to a square attacked by Black's king that our king guards.
  - In `2.R3`/`2.F3` (`Game 1 move 10`, `Game 2 move 10`), the attacked rook is unguarded, never illustrating that the rook must still evade even when guarded by our own king.
- **Proposed positions from our implementation:**
  - **Guarded square in `1.1` (`8/8/8/8/8/8/3k4/1K5R w - - 0 1`, `Kb1, Rh1, kd2`):**
    Rule `1.1` selects `h1c1:1.1` (`Rc1`), which is attacked by `kd2` but guarded by `Kb1`, creating a file cage of depth 6 (`1. h1c1:1.1 d2e2 2. c1d1:2.F1 ...`).
  - **Guarded rook in `2.R3` (`8/8/8/8/8/2k5/1R6/K7 w - - 0 1`, `Ka1, Rb2, kc3`, rank play):**
    Although `Ka1` guards `Rb2`, `kc3` attacks `Rb2`, so `2.R3` selects `b2h2:2.R3` (`Rh2`).

#### Gap 6: Multi-square tightening in `2.R1` and `2.F1`, and the longest defence
- **What is missing:**
  - Every `2.R1`/`2.F1` move in the companion (Game 1 move 8, Game 2 move 8, Game 9 move 3) tightens the cage by only 1 square (depth 3 to depth 2), never showing a multi-square tightening jump (such as `8/8/3k4/8/8/8/7R/K7 w - - 0 1` -> `1. h2h5:2.R1`, shrinking the rank cage from depth 7 to depth 4 in one move).
  - The longest game in the companion is 12 White moves (Games 1 and 2). After the post-checkpoint exhaustive enumeration run, we will include the exact maximum `L(s)` and a complete longest-defence game witness here.

---

## Part 3: Explanation

### 3.1 Captions Whose Reason Could Lead a Reader to a Wrong General Conclusion
*(Note: All statements below about how a human reader would interpret a caption are **predictions**; our programmatic verification does not test human readers.)*

1. **Overview table and plan text (`companion.md`, lines 11 and 18):**
   - **Quotation:** *"A check in king opposition mates at the edge."* (line 11) and *"Opposition plus the rook check ends the game."* (line 18).
   - **Prediction for human readers:** Because `2.R4` and `2.F4` are only ever shown on the final edge in Games 1, 2, 3, 5, and 9, a human reader is likely to conclude that `2.R4`/`2.F4` applies only when Black's king is already on the edge rank/file.
   - **Proposed wording:**
     - Line 11: *"A check in king opposition drives Black's king back one line, or mates at the edge."*
     - Line 18: *"Opposition plus the rook check drives Black back, or ends the game at the edge."*

2. **Game 1, move 2 and Game 2, move 2 (`companion.md`, lines 52 and 180; `rank.pgn` and `file.pgn` move 2):**
   - **Quotation:** *"After ...Kc1, our king c4 still blocks the rook's descent. Rh8 changes to an unobstructed file; after the reply the rook can descend to h3."* (and analogously for Game 2 move 2).
   - **Prediction for human readers:** A reader may conclude that rule `1.3` (*Go to a corner*) requires checking which file/rank is unobstructed by our king or looking ahead to move 3, whereas `1.3` simply instructs moving to *any* corner not attacked by Black's king (both `Ra8` and `Rh8` are unobstructed and permitted in Game 1 move 2).
   - **Proposed wording:** *"After ...Kc1, our king c4 still blocks the rook's descent on the c-file. Under 1.3, move the rook to any unattacked corner (Ra8 or Rh8); from there the rook has a clear file to build a rank cage on the next turn."*

3. **Game 9, move 3 (`krk-half-illustrated-corner.pgn`, line 21):**
   - **Quotation:** *"Move the fence towards Black as far as the safe tightening permits. The held playing direction stays the same."*
   - **Prediction for human readers:** A reader inspecting the PGN annotations for Game 9 move 3 may be confused as to when the playing direction was chosen, since moves 1 and 2 were in Phase 1.
   - **Proposed wording:** *"Enter Phase 2 and select file play (the only half cage present), then tighten the file cage as far as safe tightening permits."*

### 3.2 Places Where the Companion and the Method Document Explain the Same Thing Differently

1. **"Rook fence" vs. "Half cage":**
   - `/work/method.md` frames the method around the **half cage** (the set of ranks or files on Black's king's side, including the rook's rank or file) and defines tightening as reducing the number of ranks/files in the half cage.
   - `/work/companion/companion.md` frames play visually around the **rook fence** (the boundary rank or file occupied by the rook) and describes tightening (`2.R1`/`2.F1`), evading (`2.R3`/`2.F3`), and waiting (`2.R7`/`2.F7`) as moving the fence towards Black or moving the rook along the fence.
   - **Proposed harmonization:** Where `companion.md` says *"Move the fence towards Black"* or *"Evade along the fence"*, retaining the parenthetical reminder *"tightening the rank/file cage"* keeps the visual fence metaphor aligned with the method document's definitions.

2. **Step-numbered rule labels (`0.1(1)` vs. `0.1` step 1):**
   - `/work/method.md` (lines 99–103) treats `0.1`, `0.2`, `2.R5`, and `2.F5` as single rule numbers containing numbered manoeuvre steps (`1.`, `2.`, `3.`).
   - `/work/companion/companion.md` and the PGN `[%rule ...]` tags write `0.1(1)`, `0.1(2)`, `0.1(3)`, `2.R5(1)`, `2.R5(2)`, etc., while printing bare `2.R5` and `2.F5` on the initial check move of the mate trap.
   - **Proposed harmonization:** Note in `companion.md`'s *Rule map* intro (line 478) that `X(k)` denotes step `k` of the manoeuvre within rule `X`.
