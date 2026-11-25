# Final Review of the Illustrated Companion (`final-companion-review.md`)

This final report completes **Task 3** of [prompt.md](file:///work/prompt.md#L119-L150), incorporating both our full programmatic verification of `/work/companion/` ([verify_examples_and_companion.py](file:///work/verify_examples_and_companion.py)) and the complete independent exhaustive enumeration results in `/work/independent-results/` ([measurement.md](file:///work/independent-results/measurement.md), [per-start.tsv](file:///work/independent-results/per-start.tsv), and [reached.tsv](file:///work/independent-results/reached.tsv)).

We clearly separate **tested facts** (verified programmatically), **misleading or imprecise caption statements**, **coverage suggestions** (including our independently measured 37-move longest defence witness), and **predictions about human readers**.

---

## Part 1: Correctness

### 1.1 Tested Facts: Complete Verification of Games, Text, and Diagrams
Using [verify_examples_and_companion.py](file:///work/verify_examples_and_companion.py), we verified with **zero move, rule, phase, or diagram errors**:
1. **All 9 Annotated PGN Games (`/work/companion/games/*.pgn` — 39 White moves and 30 Black replies):**
   - Every White move is permitted by [`get_permitted_moves`](file:///work/krk_method.py#L648-L699) in the exact position and remembered [`MethodState`](file:///work/krk_method.py#L156-L171) reached at that turn.
   - Every `[%rule ...]` and `[%phase ...]` tag in the PGN comments—and every `Phase X - Rule Y` heading in [companion.md](file:///work/companion/companion.md)—matches the selecting rule and phase.
   - Every Black reply is legal, and every game ends in checkmate (`1-0`) as stated.
   - Every factual claim in the captions regarding square names, attacked squares, half cages and their depths, and king approach squares (`d4`, `e4`, `e3`, `d5`, `c5`, `b6`, `f2`, `c3`, `c2`) matches the exact board state.
2. **All 42 SVG Diagrams (`/work/companion/images/*.svg` — 3 overview diagrams + 39 game move diagrams):**
   - Every diagram's `<desc><pre>` 8×8 ASCII board matches its `<use href="#white-king/#white-rook/#black-king" transform="translate(x, y)"/>` coordinates.
   - All 33 non-mating game diagrams show the position before White's move, an orange arrow (`#bc6525`) for White's move, and a blue arrow (`#326aa8`, `class="black-reply"`) for Black's reply.
   - All 6 mating game diagrams (`krk-half-illustrated-rank-12.svg`, `file-12.svg`, `rank-retreat-03.svg`, `rank-refusal-03.svg`, `file-retreat-03.svg`, `file-refusal-03.svg`) show the checkmated board after White's move, with no arrows and with a check highlight (`#efc6ae`/`#f4d4c2`) on Black's king, matching [companion.md](file:///work/companion/companion.md#L20).
   - All 3 overview diagrams (`overview-1.svg`, `overview-2.svg`, `overview-3.svg`) match the checkpoints in Game 1 after `3... Ke2`, after `8... Kd1`, and after `12. Rg1#`.
   - Pale cage shading (`#c0d7d2` on dark squares, `#e3eeeb` on light squares) on all 42 diagrams matches the exact active half-cage squares.
   - Green target rings (`<circle ... stroke="#256d68" class="circle"/>`) appear if and only if the active rule is `2.R6`, `2.R7`, `2.F6`, or `2.F7`, and always mark the exact king approach square.

### 1.2 Wrong or Misleading Caption Statements Found

1. **Inaccurate statement that a *"held playing direction stays the same"* on the first move of Phase 2:**
   - **Game and move:** Game 9 ([krk-half-illustrated-corner.pgn](file:///work/companion/games/krk-half-illustrated-corner.pgn#L20-L21)), move 3 (`3. Rb8`, rule `2.F1`).
   - **Quotation:**
     > `{ [%rule 2.F1] [%phase 2] Move the fence towards Black as far as the safe tightening permits. The held playing direction stays the same. }`
   - **Correction:** In Game 9, move 1 (`1. Rh8`) is Phase 1 rule `1.4` and move 2 (`2. Rc8`) is Phase 1 rule `1.1`. Move 3 (`3. Rb8`) is White's **very first move in Phase 2**, where White enters Phase 2 and **selects** file play for the first time under *Select rank or file* (as only a file cage exists after `2. Rc8 Ka1`), rather than keeping a previously held direction. (The PGN generator reused the generic `2.F1` comment string from Game 2 move 8.)

2. **Misleading lookahead/unobstructed-line rationale in Games 1 and 2 (`move 2`, rule `1.3`):**
   - **Games and moves:**
     - Game 1 ([companion.md](file:///work/companion/companion.md#L52) / [krk-half-illustrated-rank.pgn](file:///work/companion/games/krk-half-illustrated-rank.pgn#L20)), move 2 (`2. Rh8`, rule `1.3`).
     - Game 2 ([companion.md](file:///work/companion/companion.md#L180) / [krk-half-illustrated-file.pgn](file:///work/companion/games/krk-half-illustrated-file.pgn#L20)), move 2 (`2. Rh8`, rule `1.3`).
   - **Quotations:**
     > Game 1, move 2: `After ...Kc1, our king c4 still blocks the rook's descent. Rh8 changes to an unobstructed file; after the reply the rook can descend to h3.`
     > Game 2, move 2: `After ...Ka3, our king d3 still blocks the rook's route left. Rh8 changes to an unobstructed rank; after the reply the rook can reach c8.`
   - **Correction:** Rule `1.3` (*Go to a corner*: *"If the rook is not in a corner, move it to a corner where Black's king does not attack it"*) does not test whether a file or rank is unobstructed and does not look ahead to move 3. In Game 1 move 2 (`2R5/8/8/8/2K5/8/8/2k5 w - - 1 2`), both kings stand on the c-file (`Kc4`, `kc1`), so **both** reachable corners (`Ra8` and `Rh8`) lie on unobstructed files and both are permitted by `1.3` (and similarly both `Rh1` and `Rh8` are permitted in Game 2 move 2).

3. **Overly narrow statements in the overview that opposition checks only mate at the edge:**
   - **Location:** [companion.md](file:///work/companion/companion.md#L11) and [L18](file:///work/companion/companion.md#L18) ("See the plan").
   - **Quotations:**
     > Line 11: `A check in king opposition mates at the edge.`
     > Line 18: `Opposition plus the rook check ends the game.`
   - **Correction:** Rules `2.R4` and `2.F4` (*Check in king opposition*, [method.md](file:///work/method.md#L213-L216) and [L247-L250](file:///work/method.md#L247-L250)) apply whenever the kings stand in opposition in Phase 2—both on interior ranks/files (ranks 2–7 or files b–g, where the check drives Black's king back one line and play continues with `2.R1`/`2.F1`) and on the final edge (where the check is mate).

### 1.3 Scope of Verification (Checked Completely, Checked in Part, Could Not Check)
- **Checked completely:** Every move, legality, checkmate outcome, `[%rule]` tag, `[%phase]` tag, and comment claim in all 9 PGN files; every section, move header, caption, and the *Rule map* table in `companion.md`; every XML element (`<desc><pre>`, `<use>`, `<rect>`, `<circle>`, `<line>`, `<polygon>`, `<g class="black-reply">`) across all 42 SVG files.
- **Checked in part:** SVG vector glyph paths (`<path d="...">` for piece icons and border coordinates) were checked via element IDs (`#white-king`, `#white-rook`, `#black-king`) and coordinate transforms rather than rasterized pixel rendering.
- **Could not check:** Human usability over the board, and the plain-text label `Printable PDF` on line 5 of `companion.md` (no PDF file exists in `/work/companion/`).

---

## Part 2: Coverage

### 2.1 Inventory of What the Companion Shows

| Aspect | Shown in Companion | Where Illustrated |
| --- | --- | --- |
| **Phases** | Phase 0, Phase 1, Phase 2 (Rank & File) | Games 7–8 (Phase 0); Games 1, 2, 9 (Phase 1 $\rightarrow$ Phase 2); Games 3–6 (Phase 2) |
| **Phase 0 Rules** | `0.1(1)–(3)` and `0.2(1)–(3)` (normal step-2 direction away from Black's king) | Game 8 (`trap.pgn`) for `0.1`; Game 7 (`trap-rank.pgn`) for `0.2` (SVG diagram only for step 1) |
| **Phase 1 Rules** | `1.1` (unattacked square), `1.2`, `1.3`, `1.4` | Games 1 & 2 (`1.2 -> 1.3 -> 1.1`); Game 9 (`1.4 -> 1.1`) |
| **Phase 2 Axis Selection** | Rank-only (`Game 1`), File-only (`Game 2`, `Game 9`) | After move 3 in Games 1 & 2; after move 2 in Game 9 |
| **Phase 2 Rank Rules** | `2.R1` (1-sq tighten), `2.R2`, `2.R3` (unguarded), `2.R4` (edge mate only), `2.R5`, `2.R5(1)` (inward step), `2.R5(2)`, `2.R6`, `2.R7` (inward step) | Game 1 (`2.R1–2.R4, 2.R6–2.R7`); Game 3 (`2.R5` retreat $\rightarrow$ `2.R6 -> 2.R4`); Game 4 (`2.R5` refusal $\rightarrow$ `2.R5(1) -> 2.R5(2)`) |
| **Phase 2 File Rules** | `2.F1` (1-sq tighten), `2.F2`, `2.F3` (unguarded), `2.F4` (edge mate only), `2.F5`, `2.F5(1)` (inward step), `2.F5(2)`, `2.F6`, `2.F7` (inward step) | Game 2 (`2.F1–2.F4, 2.F6–2.F7`); Game 5 (`2.F5` retreat $\rightarrow$ `2.F6 -> 2.F4`); Game 6 (`2.F5` refusal $\rightarrow$ `2.F5(1) -> 2.F5(2)`); Game 9 (`2.F1, 2.F6, 2.F4`) |
| **Special Situations** | Phase 0 priority when a half cage already exists (`Game 7`); both Black replies (retreat vs. refusal) to `2.R5` and `2.F5` (`Games 3–6`) | Games 3–8 |

### 2.2 Assessment and Prioritized List of Coverage Gaps (Most Important First)

Although every rule label in the *Rule map* appears at least once, several core mechanisms and rule branches are missing or shown only in their secondary/terminal case. Ordered from most important to least important, with concrete positions and complete games from our verified implementation:

#### Gap 1 (Most Important): Longest Defence ($L(s) = 37$ White moves vs. 12 moves in the companion) and Multi-Rank Driving Play
- **What is missing:** The longest games in the companion (Games 1 and 2) take only **12 White moves**, because Black's king starts near the edge (`b2`) and voluntarily steps onto the edge rank/file on move 7 (`7... Ke1` in Game 1, `7... Ka5` in Game 2). Exhaustive measurement ([measurement.md](file:///work/independent-results/measurement.md#L9)) shows that the mean worst-case length across all `175,168` starts is **18.14 White moves** and the maximum is **37 White moves** (`60` starting positions require 37 moves against best resistance). Showing a worst-case 37-move game illustrates how the method systematically drives Black's king across the entire board from rank 2 to rank 8 using repeated cycles of `2.R6` (approach), `2.R2` (tightening square attacked), `2.R7` (waiting move), `2.R1` (tighten), and `2.R3` (evade).
- **Complete 37-move longest-defence witness game (`2R5/8/8/8/8/1k6/8/K7 w - - 0 1`, White king `a1`, White rook `c8`, Black king `b3`):**
  ```text
  Start FEN: 2R5/8/8/8/8/1k6/8/K7 w - - 0 1
  1. c8a8:1.3 b3b4 2. a8a2:1.1 b4b3 3. a2h2:2.R3 b3c3 4. a1b1:2.R6 c3d3
  5. b1c1:2.R6 d3e3 6. c1d1:2.R6 e3f3 7. d1e1:2.R6 f3g4 8. h2a2:2.R2 g4f3
  9. a2b2:2.R7 f3e4 10. b2b3:2.R1 e4d4 11. e1e2:2.R6 d4c5 12. b3h3:2.R2 c5d4
  13. h3g3:2.R7 d4c4 14. e2d2:2.R6 c4d5 15. g3g4:2.R1 d5e5 16. d2d3:2.R6 e5f6
  17. g4a4:2.R2 f6g5 18. d3e3:2.R6 g5f5 19. a4b4:2.R7 f5e6 20. b4b5:2.R1 e6d6
  21. e3e4:2.R6 d6c7 22. b5h5:2.R2 c7d6 23. h5g5:2.R7 d6c6 24. e4d4:2.R6 c6d7
  25. g5g6:2.R1 d7e7 26. d4d5:2.R6 e7f8 27. g6a6:2.R2 f8g7 28. d5e5:2.R6 g7f7
  29. a6b6:2.R7 f7e8 30. b6b7:2.R1 e8d8 31. e5e6:2.R6 d8c8 32. b7h7:2.R3 c8d8
  33. h7g7:2.R7 d8c8 34. e6d6:2.R6 c8b8 35. d6c6:2.R6 b8a8 36. c6b6:2.R6 a8b8
  37. g7g8:2.R4 (checkmate)
  ```

#### Gap 2: Non-Mating Interior Driving Checks under `2.R4` and `2.F4`
- **What is missing:** In all 5 companion games where `2.R4` or `2.F4` occurs (Games 1, 2, 3, 5, 9), it is shown only on the final edge to deliver checkmate. The companion never shows `2.R4` or `2.F4` on an interior rank (`2–7`) or file (`b–g`) where the check forces Black's king to retreat one line and play continues with `2.R1`/`2.F1` (often followed immediately by `2.R3`/`2.F3` when Black's retreating king attacks the checking rook).
- **Proposed complete game (`8/8/8/8/8/2k5/R7/2K5 w - - 0 1`, White king `c1`, White rook `a2`, Black king `c3`):**
  ```text
  Start FEN: 8/8/8/8/8/2k5/R7/2K5 w - - 0 1
  1. a2a3:2.R4 c3b4  (interior driving check on rank 3; Black steps to b4 attacking Ra3)
  2. a3h3:2.R3 b4c4  (2.R3 evades along rank 3 to the farthest edge file h)
  3. c1c2:2.R6 c4d4  4. c2d2:2.R6 d4c4  5. d2e2:2.R6 c4d4
  6. h3h4:2.R4 d4c5  (second interior driving check on rank 4)
  7. e2d3:2.R6 c5d5  8. h4h5:2.R4 d5c6  (third interior driving check on rank 5)
  9. d3c4:2.R6 c6d6  10. c4d4:2.R6 d6e6 11. d4e4:2.R6 e6f6 12. e4f4:2.R6 f6g6
  13. h5a5:2.R3 g6f6 14. a5a6:2.R4 f6e7 (fourth interior driving check on rank 6)
  15. f4e5:2.R6 e7d7 16. e5d5:2.R6 d7c7 17. d5c5:2.R6 c7b7 18. a6h6:2.R3 b7c7
  19. c5d5:2.R6 c7b7 20. d5c5:2.R6 b7a7 21. h6h7:2.R5 a7a6 22. h7g7:2.R5 a6a5
  23. g7a7:2.R5 (checkmate)
  ```

#### Gap 3: Primary Branch of `2.R7`, `2.F7`, `2.R5(1)`, and `2.F5(1)` (Moving TO the Farthest Edge vs. Stepping Inward)
- **What is missing:** Every walkthrough move in the companion for `2.R7` (Game 1 moves 7, 11), `2.F7` (Game 2 moves 7, 11), `2.R5(1)` (Game 4 move 2), and `2.F5(1)` (Game 6 move 2) starts with the rook **already** on the farthest edge file/rank, so only the fallback clause (*"If it is already on that file/rank, move it one square inward instead"*) is ever shown in a move diagram. The primary action—moving the rook to the farthest edge file/rank when it is not already there—is never illustrated.
- **Proposed complete game (`8/8/8/k7/1R6/2K5/8/8 w - - 0 1`, White king `c3`, White rook `b4`, Black king `a5`):**
  ```text
  Start FEN: 8/8/8/k7/1R6/2K5/8/8 w - - 0 1
  1. b4b5:2.R5 a5a4  (2.R5 mate-trap check; Black refuses to retreat)
  2. b5h5:2.R5 a4a3  (2.R5(1) primary branch: rook on b5 moves to the farthest edge file h5)
  3. h5a5:2.R5       (checkmate)
  ```
  And for `2.R7` moving to the farthest edge: `8/8/8/8/8/4k3/1R6/3K4 w - - 0 1` (`Kd1, Rb2, ke3`) $\rightarrow$ `1. b2a2:2.R7` (rook on `b2` moves to the farthest edge file `a2`).

#### Gap 4: Tied Choices (`1.1` Rank vs. File Cages of Different Depths, `1.2`, `1.3`, and Phase 2 Axis Choice When Both Cages Exist)
- **What is missing:** The companion never highlights tied choices permitted by the method:
  - In `1.1`, when both a smallest rank cage and a smallest file cage can be made, either may be chosen even if their depths differ.
  - In Phase 2 (*Select rank or file*), when both a rank cage and a file cage exist on the board, either playing direction may be chosen.
  - In Games 1 and 2, moves 1 (`1.2`) and 2 (`1.3`) have tied legal alternatives (`Ra5`/`Rc8`/`Rh5` and `Ra8`/`Rh8` in Game 1; `Re1`/`Re8`/`Rh3` and `Rh1`/`Rh8` in Game 2) that go unmentioned.
- **Proposed starting positions:**
  - **Tied `1.1` choice with different depths (`8/8/k7/8/2K5/8/8/3R4 w - - 0 1`, `Kc4, Rd1, ka6`):** Rule `1.1` permits both `d1b1:1.1` (`Rb1`, depth-2 file cage) and `d1d5:1.1` (`Rd5`, depth-4 rank cage).
  - **Tied Phase 2 axis selection (`8/8/8/8/8/4k3/1R6/K7 w - - 0 1`, `Ka1, Rb2, ke3`):** Both a rank cage (depth 6) and a file cage (depth 7) exist at startup; choosing rank play gives `a1b1:2.R6` (`Kb1`), while choosing file play gives `b2c2:2.F1` (`Rc2`).

#### Gap 5: Boundary Fallback in `0.1(2)` and `0.2(2)` (*"If that would leave the board, move it one square the other way instead"*) and Diagrams for Manoeuvre Steps 2–3
- **What is missing:** Games 7 and 8 only show `0.2(2)` and `0.1(2)` when the rook can step one square farther from Black's king without leaving the board, and only include an SVG diagram for move 1 of each 3-move manoeuvre (omitting diagrams for moves 2–3 of Games 7–8 and moves 2–6 of Game 9).
- **Proposed complete game (`8/1R6/8/8/8/K7/8/k7 w - - 0 1`, White king `a3`, White rook `b8`, Black king `a1`):**
  ```text
  Start FEN: 8/1R6/8/8/8/K7/8/k7 w - - 0 1
  1. b8c8:0.1 a1b1  (0.1 step 1: move rook one square further from the a-file)
  2. c8c7:0.1 b1a1  (0.1 step 2: stepping farther from rank 1 would leave the board from rank 8, so step the other way to c7)
  3. c7c1:0.1       (0.1 step 3: mate on rank 1)
  ```

#### Gap 6: Guarded-Rook Cases in `1.1` and `2.R3`/`2.F3`, and Multi-Square Tightening in `2.R1`/`2.F1`
- **What is missing:**
  - `1.1` moving the rook to a square attacked by Black's king that our king guards (e.g., `8/8/8/8/8/8/3k4/1K5R w - - 0 1` $\rightarrow$ `1. h1c1:1.1`, where `c1` is attacked by `kd2` but guarded by `Kb1`).
  - `2.R3`/`2.F3` evading the rook even when our own king guards it (e.g., `8/8/8/8/8/2k5/1R6/K7 w - - 0 1` in rank play $\rightarrow$ `1. b2h2:2.R3`).
  - `2.R1`/`2.F1` tightening a half cage by more than one square at once (e.g., `8/8/3k4/8/8/8/7R/K7 w - - 0 1` in rank play $\rightarrow$ `1. h2h5:2.R1`, tightening by 3 ranks at once from depth 7 to depth 4).

---

## Part 3: Explanation

### 3.1 Captions Whose Reason Could Lead a Human Reader to a Wrong General Conclusion (Predictions)
*(Note: Statements below about how a human reader would interpret a caption are **predictions**, kept separate from our tested programmatic facts.)*

1. **Overview plan and table ([companion.md](file:///work/companion/companion.md#L11) and [L18](file:///work/companion/companion.md#L18)):**
   - **Quotation:** *"A check in king opposition mates at the edge."* (line 11) and *"Opposition plus the rook check ends the game."* (line 18).
   - **Prediction for human readers:** Because `2.R4` and `2.F4` are only ever shown mating at the edge in the companion games, a human reader may infer that checking in opposition is only permitted when Black's king is already on the edge rank or file.
   - **Proposed wording:**
     - Line 11: *"A check in king opposition drives Black's king back one line, or mates at the edge."*
     - Line 18: *"Opposition plus the rook check drives Black back, or ends the game at the edge."*

2. **Game 1, move 2 and Game 2, move 2 ([companion.md](file:///work/companion/companion.md#L52) and [L180](file:///work/companion/companion.md#L180)):**
   - **Quotation:** *"After ...Kc1, our king c4 still blocks the rook's descent. Rh8 changes to an unobstructed file; after the reply the rook can descend to h3."* (and analogously for Game 2 move 2).
   - **Prediction for human readers:** A human reader may infer that rule `1.3` (*Go to a corner*) requires choosing a corner on an unobstructed line or calculating a move-3 fence square, whereas `1.3` simply permits any corner not attacked by Black's king (`Ra8` and `Rh8` are both permitted in Game 1 move 2).
   - **Proposed wording:** *"After ...Kc1, our king c4 still blocks the rook's descent on the c-file. Under 1.3, move the rook to any unattacked corner (Ra8 or Rh8); from there the rook has a clear file to build a rank cage on the next turn."*

3. **Game 9, move 3 ([krk-half-illustrated-corner.pgn](file:///work/companion/games/krk-half-illustrated-corner.pgn#L21)):**
   - **Quotation:** *"Move the fence towards Black as far as the safe tightening permits. The held playing direction stays the same."*
   - **Prediction for human readers:** A human reader inspecting the PGN comment on move 3 of Game 9 may wonder when the direction was previously chosen, since moves 1 and 2 were in Phase 1.
   - **Proposed wording:** *"Enter Phase 2 and select file play (the only half cage present), then tighten the file cage as far as safe tightening permits."*

### 3.2 Places Where the Companion and the Method Document Explain the Same Thing Differently

1. **"Rook fence" metaphor vs. "Half cage" definition:**
   - [method.md](file:///work/method.md#L39-L52) defines the method around the **half cage** (the set of ranks or files on Black's king's side, including the rook's rank or file) and defines tightening as reducing its depth.
   - [companion.md](file:///work/companion/companion.md#L11) explains play visually around the **rook fence** (the rook's boundary line) and describes `2.R1`/`2.F1`, `2.R3`/`2.F3`, and `2.R7`/`2.F7` as moving the fence towards Black or moving the rook along the fence.
   - **Proposed wording:** In `2.R1`/`2.F1` captions, write *"Move the fence towards Black (tightening the rank/file cage) as far as safe tightening permits."*
2. **Manoeuvre step notation (`0.1(1)` vs. `0.1` step 1):**
   - [method.md](file:///work/method.md#L99-L103) treats `0.1`, `0.2`, `2.R5`, and `2.F5` as single rule numbers with numbered steps `1.`, `2.`, `3.`, whereas [companion.md](file:///work/companion/companion.md#L480-L505) and the PGN `[%rule ...]` tags write `0.1(1)`, `0.1(2)`, `0.1(3)`, `2.R5(1)`, `2.R5(2)`, etc.
   - **Proposed wording:** Add a sentence to `companion.md`'s *Rule map* introduction (line 478): *"Parenthesized numbers such as `0.1(1)` or `2.R5(1)` denote the numbered steps of the manoeuvre within that rule."*
