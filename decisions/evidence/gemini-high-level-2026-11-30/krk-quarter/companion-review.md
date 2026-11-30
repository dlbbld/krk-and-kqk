# Illustrated Companion Review (`companion-review.md`)

## Part 1: Correctness

### 1.1 Replay of All Games in `companion/games/`

All 12 annotated PGN files in `/work/companion/games/` were replayed move-by-move against our independent implementation of the method (`python3 /work/test_replay.py` and `python3 /work/check_companion.py`):

| PGN File | Starting FEN | White Moves | Rules Used (Base Rules) | Linked in `companion.md`? | Replay Result |
| --- | --- | ---: | --- | --- | --- |
| `krk-quarter-illustrated-complete-rank.pgn` | `8/8/5R2/3K4/8/4k3/8/8 w - - 0 1` | 18 | `1.3, 2.3, 2.2, 3.4, 3.1, 3.3, 3.2, 4.R3, 4.R1, 4.R4, 4.R2, 5.R2` | Yes (Game 1) | Valid, ends in `18. Rf1#` |
| `krk-quarter-illustrated-complete-file.pgn` | `8/8/5R2/2k5/4K3/8/8/8 w - - 0 1` | 18 | `1.3, 2.3, 2.2, 3.4, 3.1, 3.3, 3.2, 4.F3, 4.F1, 4.F4, 4.F2, 5.F2` | Yes (Game 2) | Valid, ends in `18. Ra6#` |
| `krk-quarter-illustrated-c1.pgn` | `8/8/8/8/8/8/7R/k1K5 w - - 0 1` | 3 | `1.1` (3-move manoeuvre B) | Yes (Entry 1) | Valid, ends in `3. Ra3#` |
| `krk-quarter-illustrated-c1-mate.pgn` | `8/8/8/3R4/8/K7/8/k7 w - - 0 1` | 1 | `1.1` (single move A) | Yes (Entry 2) | Valid, ends in `1. Rd1#` |
| `krk-quarter-illustrated-b1.pgn` | `8/8/8/8/8/K7/1R6/k7 w - - 0 1` | 3 | `2.1` (3-move manoeuvre A) | Yes (Entry 3) | Valid, ends in `3. Rc1#` |
| `krk-quarter-illustrated-rank.pgn` | `8/8/8/2R5/8/K7/8/1k6 w - - 0 1` | 19 | `1.4, 1.2, 3.2, 3.4, 3.1, 3.3, 4.R3, 4.R1, 4.R4, 4.R2, 5.R2` | Yes (Entries 4 & 5) | Valid, ends in `19. Rf1#` |
| `krk-quarter-illustrated-mr1.pgn` | `8/8/8/8/8/1K6/2R5/k7 w - - 0 1` | 1 | `5.R1` | Yes (Entry 6) | Valid, ends in `1. Rc1#` |
| `krk-quarter-illustrated-mf1.pgn` | `8/8/8/8/8/1R6/2K5/k7 w - - 0 1` | 1 | `5.F1` | Yes (Entry 7) | Valid, ends in `1. Ra3#` |
| `krk-quarter-illustrated-longest.pgn` | `7R/8/8/8/8/4k3/8/1K6 w - - 0 1` | 36 | `1.4, 1.3, 2.2, 3.4, 3.1, 3.3, 3.2, 4.R4, 4.R2, 5.R2` | Yes (Longest defence) | Valid, ends in `36. Rf8#` |
| `krk-quarter-illustrated-b3.pgn` | `8/8/8/8/8/8/2KR4/k7 w - - 0 1` | 14 | `2.3, 2.2, 4.F1, 4.F4, 4.F2, 5.F2` | No (in `games/` only) | Valid, ends in `14. Ra6#` |
| `krk-quarter-illustrated-b4.pgn` | `8/8/8/8/8/8/8/1k1KR3 w - - 0 1` | 6 | `2.3, 2.2, 4.R4, 4.R2, 5.R1` | No (in `games/` only) | Valid, ends in `6. Rc1#` |
| `krk-quarter-illustrated-file.pgn` | `8/8/8/8/3R4/k7/2K5/8 w - - 0 1` | 17 | `1.3, 2.2, 3.2, 3.4, 3.1, 3.3, 4.F3, 4.F1, 4.F4, 4.F2, 5.F2` | No (in `games/` only) | Valid, ends in `17. Ra6#` |

Across all 12 games (137 total White moves):
- Every White move is permitted by the method under the remembered state reached at that point.
- Every rule tag `[%rule ...]` and phase tag `[%phase ...]` matches the selecting rule and phase (with the step-notation convention `1.1(1..3)`, `2.1(1..3)`, `3.2(2)`, `5.R2(2)`, `5.F2(2)` for manoeuvre steps).
- Every Black reply is legal, every `[WhiteMoveCount]` and `[RulesCovered]` PGN header matches the game moves, and every game ends in checkmate as stated.
- In `krk-quarter-illustrated-longest.pgn`, ply-by-ply verification (`python3 /work/deep_companion_audit.py`) confirms that every White move and every Black reply achieves the exact theoretical maximum remaining move count $36 - m + 1$.

---

### 1.2 Wrong or Misleading Items in PGN Comments, Companion Text/Captions, and SVG Diagrams

1. **Wrong opposition square `"on e7"` on 9 moves of `krk-quarter-illustrated-longest.pgn`**
   - **Game & Moves**: `companion/games/krk-quarter-illustrated-longest.pgn`, White moves `4. Ka1`, `7. Ka3`, `10. Kb2`, `13. Kb4`, `16. Kc3`, `19. Kc5`, `22. Kd4`, `25. Kd6`, and `28. Ke5` (Rule `3.4`).
   - **Quotation**:
     > `{ [%rule 3.4] [%phase 3] Black attacks the king shrink target next to our king. The kings are not in opposition: step our king into opposition on e7. }`
   - **Correction**: On moves 4, 7, 10, 13, 16, 19, 22, 25, and 28, White's king does **not** step onto `e7` (only on move `31. Ke7` is the square `e7`). The actual destination squares into opposition are:
     - Move `4. Ka1`: `a1` (into opposition with Black's king on `b3`)
     - Move `7. Ka3`: `a3` (into opposition with `Kc3`)
     - Move `10. Kb2`: `b2` (into opposition with `Kd3`)
     - Move `13. Kb4`: `b4` (into opposition with `Kd4`)
     - Move `16. Kc3`: `c3` (into opposition with `Ke4`)
     - Move `19. Kc5`: `c5` (into opposition with `Ke5`)
     - Move `22. Kd4`: `d4` (into opposition with `Kf5`)
     - Move `25. Kd6`: `d6` (into opposition with `Kf6`)
     - Move `28. Ke5`: `e5` (into opposition with `Kg6`)

2. **Green target ring (`#256d68`) in SVG diagrams contradicts `companion.md`'s diagram key and `method.md`'s rules**
   - **Games & Moves**:
     - `companion/companion.md` line 20
     - Game 1 (`complete-rank-04.svg`, `-06.svg`, `-07.svg`, `-09.svg`, moves 4, 6, 7, 9)
     - Game 2 (`complete-file-04.svg`, `-06.svg`, `-07.svg`, `-09.svg`, moves 4, 6, 7, 9)
   - **Quotation (`companion.md` line 20)**:
     > `A green ring marks the king shrink target when the rule uses it.`
   - **Correction**:
     - In `method.md` (lines 73–75 and 180–205), there are **two** king shrink targets whenever a valid quarter cage exists, and the rules that use the king shrink targets are **3.2** (*"If our king can move to a king shrink target, perform this two-move manoeuvre: 1. King to shrink target. Move our king to the king shrink target."*) and **3.3** (*"If our king is at king distance two from both king shrink targets..."*), preceded by *"Before checking rules 3.2 and 3.3, determine the king shrink targets from the rook's current square."* Rule **3.4** (*"If the kings are in opposition, move our king out of opposition to the square next to the rook. Otherwise, move our king into opposition."*) does not use or mention king shrink targets.
     - In the SVG files, however, **no green ring** appears on any diagram for Rule `3.2` (`complete-rank-07.svg` where `Kd5-e4` moves to shrink target `e4`; `complete-rank-09.svg` where `Ke4-e3` moves to shrink target `e3`; `complete-file-07.svg` where `Ke4-d5` moves to shrink target `d5`; `complete-file-09.svg` where `Kd5-c5` moves to shrink target `c5`) or Rule `3.3` (`complete-rank-06.svg`, targets `e4, d3`; `complete-file-06.svg`, targets `c4, d5`).
     - Instead, the green ring (`<circle ... stroke="#256d68" />`) appears **only** on the two diagrams for Rule `3.4` (`complete-rank-04.svg` and `complete-file-04.svg`), where it marks only one of the two shrink targets (`d4`, omitting `c3`) to show the square attacked by Black's king that prevented `3.2` from applying.

3. **Wrong rule branch cited for `4.R4` (Game 1 moves 13 & 15) and `4.F4` (Game 2 moves 13 & 15)**
   - **Games & Moves**:
     - Game 1 (`companion.md` lines 162, 182; `complete-rank.pgn` moves `13. Ke3` and `15. Kf3`, Rule `4.R4`)
     - Game 2 (`companion.md` lines 350, 370; `complete-file.pgn` moves `13. Kc5` and `15. Kc6`, Rule `4.F4`)
   - **Quotations**:
     - Game 1, move 13 (`13. Ke3`): `"Approach the fixed king cage lock square g3. From d3, step along the rank to e3, onto the rook's file. Keep guarding the rook."`
     - Game 1, move 15 (`15. Kf3`): `"The king cage lock square is g3. From e3, step along the rank to f3, onto the rook's file, keeping the rook guarded."`
     - Game 2, move 13 (`13. Kc5`): `"Approach the fixed king cage lock square c7. From c4, step along the file to c5, onto the rook's rank. Keep guarding the rook."`
     - Game 2, move 15 (`15. Kc6`): `"The king cage lock square is c7. From c5, step along the file to c6, onto the rook's rank, keeping the rook guarded."`
   - **Correction**: In `method.md` (lines 234–238 and 254–258), `4.R4` has three distinct branches:
     1. *"If our king is on the king cage lock square's rank, move our king one square along that rank towards the king cage lock square."*
     2. *"Otherwise, if our king is on the rook's rank, move our king diagonally to the square that guards the rook and is outside the valid quarter cage."*
     3. *"Otherwise, move our king one square along its file onto the rook's rank."*
     In Game 1 moves 13 and 15, our king is on `d3` and `e3` (rank 3), which is the rank of the king cage lock square `g3` (rank 3). Therefore, **Branch 1** of `4.R4` selects `13. Ke3` and `15. Kf3` (*"move our king one square along that rank towards the king cage lock square"*). Explaining these moves as `"step along the rank to e3/f3, onto the rook's file"` imports the wording of **Branch 3 of `4.F4`** (*"move our king one square along its rank onto the rook's file"*), which is a different rule branch for when our king is on the edge file of a one-file cage. (Symmetrically, Game 2 moves 13 and 15 are selected by Branch 1 of `4.F4` because our king is on file `c`, the file of the king cage lock square `c7`, not by Branch 3 of `4.R4` `"along the file ... onto the rook's rank"`.)

4. **Omitted tied choices in Game 1 moves 1 & 2 (`1. Rd6`, `2. Rc6`) and Game 2 moves 1 & 2 (`1. Rf4`, `2. Rf3`)**
   - **Games & Moves**:
     - Game 1, move 1 (`1. Rd6`, Rule `1.3`, `companion.md` line 42 & `complete-rank.pgn` line 17) and move 2 (`2. Rc6`, Rule `2.3`, `companion.md` line 52 & `complete-rank.pgn` line 19)
     - Game 2, move 1 (`1. Rf4`, Rule `1.3`, `companion.md` line 230 & `complete-file.pgn` line 17) and move 2 (`2. Rf3`, Rule `2.3`, `companion.md` line 240 & `complete-file.pgn` line 19)
   - **Quotations**:
     - Game 1, move 1: `"The pieces are not connected and there is no quarter cage. No guarded rook move builds one. Rd6 connects our king and rook; after ...Kd3 there is still no cage. Phase two is needed."`
     - Game 1, move 2: `"No guarded rook move yet builds a valid cage. The rook shares our king's file: step it off that line to c6, keeping it guarded."`
     - Game 2, move 1: `"Rf4 connects our king and rook; after ...Kc4 there is still no cage. Phase two is needed."`
     - Game 2, move 2: `"The rook shares our king's rank: step it off that line to f3, keeping it guarded."`
   - **Correction**:
     - On move 1 of Game 1 (`Kd5, Rf6; Ke3`), Rule `1.3` permits **three** moves: `Rd6`, `Rc6`, and `Re6+` (and on move 1 of Game 2, `1.3` permits **three** moves: `Rf4`, `Rf3`, and `Rf5+`). Moreover, choosing `1. Rc6` (or `1. Rf3` in Game 2) connects the rook diagonally on move 1 so that `2.3` is not needed on move 2.
     - On move 2 of Game 1 (`Kd5, Rd6; Kd3`), Rule `2.3` (*"Move the rook to a square diagonally next to our king"*) permits **two** moves: `Rc6` and `Re6` (and on move 2 of Game 2, `2.3` permits **two** moves: `Rf3` and `Rf5`). Compare `krk-quarter-illustrated-b3.pgn` move 1 (`2.3`), which explicitly states `"Step the rook one square along its file; Rd3 is also permitted"`. Omitting the tied alternatives in Game 1 and Game 2 makes `1. Rd6 / 2. Rc6` and `1. Rf4 / 2. Rf3` read as unique forced moves.

5. **Misleading heading and caption vs shaded 35-square valid quarter cage in `1.2: build a guarded cage directly` (`krk-quarter-illustrated-rank-02.svg`)**
   - **Game & Move**: Short entry case `1.2`, `companion.md` lines 456–462 (`krk-quarter-illustrated-rank.pgn`, move `2. Rb4`, diagram `krk-quarter-illustrated-rank-02.svg`).
   - **Quotation**:
     > `### 1.2: build a guarded cage directly`
     > `White king a3, rook c5; Black king b1. White to move. The diagram shows the position after 1. Rb5+ Kc2.`
     > `Move the rook to a square guarded by our king so that there is a valid quarter cage; Rb3 is also permitted.`
   - **Correction**: In the position shown in `krk-quarter-illustrated-rank-02.svg` (`Ka3, Rb5; Kc2`, before `2. Rb4`), the 35 squares `b1..h5` (`[b..h] x [1..5]`, corner `h1`) are **already shaded** because by `method.md`'s definition (lines 50–56) `[b..h] x [1..5]` is already a valid quarter cage (though our king `a3` and rook `b5` are not yet connected). Using the heading `"1.2: build a guarded cage directly"` (instead of `method.md`'s `"1.2 Connect with a valid quarter cage"`) without noting that an unguarded 35-square valid quarter cage already exists before `2. Rb4` makes the existing 35-square shading in `rank-02.svg` appear contradictory.

6. **Overview checkpoint 2 caption compresses two White moves (`2.3` and `2.2`) across an unmentioned Black reply (`overview-2.svg`)**
   - **Location**: `companion.md` lines 18 and 20, middle panel (`overview-2.svg`, showing `Kd5, Rc4; Kd3` after `3...Kd3` of Game 1).
   - **Quotation**:
     > `| Build the first cage |`
     > `| After stepping the rook off the shared line, build a valid cage of 24 squares. |`
     > `The overview pictures are checkpoints after Black's reply (or at mate).`
   - **Correction**: Stepping the rook off the shared line (`2. Rc6`, Rule `2.3`) and building the 24-square valid cage (`3. Rc4`, Rule `2.2`) are two separate White turns separated by Black's reply `2...Ke2`. After `2. Rc6 Ke2`, there is still no quarter cage; the 24-square cage in `overview-2.svg` exists after `3. Rc4 Kd3`.

7. **Longest defence uniqueness claim (`companion.md` line 498 & `krk-quarter-illustrated-longest.pgn` move 1)**
   - **Game & Move**: `The longest defence: 36 White moves`, `companion.md` line 498 and `krk-quarter-illustrated-longest.pgn` line 15.
   - **Quotation**:
     > `From here on, this game takes at every turn the permitted White move and the Black reply that make the game longest.`
   - **Correction**: Use `"a permitted White move and a Black reply that make the game longest"` rather than `"the"`. After move 1, the longest-defence choice is **not unique**:
     - On White moves `6. Ka2` (`Kb1` also gives $L=31$), `12. Kb3` (`Kc2` also gives $L=25$), `18. Kc4` (`Kd3` also gives $L=19$), `24. Kd5` (`Ke4` also gives $L=13$), and `30. Ke6` (`Kf5` also gives $L=7`), both moves permitted by Rule `3.3` tie for the exact same maximum remaining length.
     - On 14 of Black's turns (`4...Kc4`, `5...Kd4`, `8...Ke4`, `10...Ke4`, `11...Ke5`, `14...Kf5`, `16...Kf5`, `17...Kf6`, `20...Kg6`, `22...Kg6`, `23...Kg7`, `26...Kh7`, `28...Kh7`, `29...Kh8`), Black has 2 or 3 tied legal replies that achieve the exact same maximum remaining length.

8. **Scope of Verification (Checked Completely vs Checked in Part vs Could Not Check)**
   - **Checked completely**:
     - All 12 PGN files in `companion/games/` (FENs, headers, every White move, every `[%rule]` and `[%phase]` tag, all tied choices, every Black reply, checkmate termination, and every factual statement in every comment).
     - All text and captions in `companion/companion.md` (every square, attacked square, cage and cage size, shrink target, lock square, rule claim, and ply-by-ply optimality of the 36-move longest defence).
     - All 47 SVG diagram files in `companion/images/` by parsing their exact XML/SVG definitions (`<desc><pre>` ASCII diagrams, `<use>` piece types and board coordinates, `<rect>` shaded cage squares and counts, `<circle>` target ring squares and stroke colors, `<line>`/`<polygon>` White move arrows, and `<g class="black-reply">` Black reply arrows).
   - **Checked in part / Could not check**:
     - External artefacts referenced in the text (`"Printable PDF"` on line 5 of `companion.md`, `"the island book"` on line 333 of `method.md`, and `"guide builder"` / `"reproduction and artwork credits"` on line 536 of `companion.md`) are not included in `/work` (expected per `prompt.md` lines 13–17).
     - SVG files were verified structurally and geometrically from their exact XML elements and coordinates rather than via a raster browser render.

---

## Part 2: Coverage

### 2.1 What the Companion Shows

1. **Phases and Rules**:
   - All 5 phases (`Phase 1` through `Phase 5`) and all 23 rules (`1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 3.4, 4.R1, 4.R2, 4.R3, 4.R4, 4.F1, 4.F2, 4.F3, 4.F4, 5.R1, 5.R2, 5.F1, 5.F2`) are shown at least once across `companion/companion.md` and `companion/games/`.
   - Note that 3 of the 12 PGN files in `companion/games/` (`krk-quarter-illustrated-b3.pgn`, `krk-quarter-illustrated-b4.pgn`, and `krk-quarter-illustrated-file.pgn`) are **not linked or mentioned** in `companion/companion.md`.
2. **Remembered Facts and Continuations Shown**:
   - Remembering the pending second step of `3.2` (`3.2(2)`), the pending second step of `5.R2` / `5.F2` (`5.R2(2)`, `5.F2(2)`), and the pending steps of `1.1` / `2.1` (`1.1(2..3)`, `2.1(2..3)`).
   - Identifying and keeping fixed the rook cage lock square and king cage lock square throughout Phase 4 (`f2, g3` for corner `h1` in Game 1; `b6, c7` for corner `a8` in Game 2; `f7, g6` for corner `h8` in Longest Defence; `c2, b3` for corner `a1` in `b4.pgn`).
   - Continuations shown in `companion.md`: `1.4 -> 1.1` check (continuing at `1.2`), `1.3 -> Phase 2`, `1.2 -> Phase 3`, `2.3 -> 2.1` check (continuing at `2.2`), `2.2 -> Phase 3`, `3.1 -> 3.1`, `3.1 -> Phase 4` (move 32 of Longest Defence), `3.2 -> 3.2(2) -> 3.1`, `3.2 -> 3.2(2) -> Phase 4` (move 10 of Games 1 & 2), `3.3 -> 3.1`, `3.4 -> 3.1`, `4.R1/R3/R4 -> 4.R1`, `4.R2 -> 5.R1` (continuing at `5.R2`), `4.F1/F3/F4 -> 4.F1`, `4.F2 -> 5.F1` (continuing at `5.F2`), and direct start entry into `1.1`, `2.1`, `5.R1`, and `5.F1`.
3. **Special Situations Shown**:
   - Invalid $2 \times 2$ quarter cage at move 1 (`krk-quarter-illustrated-b1.pgn`: `Ka3, Rb2; Ka1`), triggering `2.1`.
   - Rare corner start mate 3-move manoeuvre with the board-edge boundary fallback in step 2 (`krk-quarter-illustrated-c1.pgn`: `1. Rh3 Ka2 2. Rg3 Ka1 3. Ra3#`, where moving farther from file `a` off `h3` would leave the board, so the rook steps the other way to `g3`).
   - Rare corner start mate single-move mate (`krk-quarter-illustrated-c1-mate.pgn`: `1. Rd1#`).
   - The 36-move longest defence (`krk-quarter-illustrated-longest.pgn`).

---

### 2.2 Assessment and Main Coverage Gaps (Ordered Most Important First)

While the companion covers the standard path through all five phases and lists every rule number at least once, it omits several important branches, phase-skipping transitions, stalemate-avoidance dynamics, and multi-square shrinks. Below are the main coverage gaps, most important first, each with a concrete starting position and complete game from our implementation showing the rule of every White move.

#### Gap 1 (Most Important): Rule `2.3` ("Step the rook off the shared line") never shows its primary success branch (`"if there is a valid quarter cage, proceed to phase three"`) or its dynamic corner-mate branch (`2.3 -> 2.1`)
- **What is missing**: Rule `2.3` states: *"Move the rook to a square diagonally next to our king - Then after Black's move, if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1."* Every game in `companion.md` and `companion/games/` that plays `2.3` (Game 1 move 2, Game 2 move 2, `b3.pgn` move 1, `b4.pgn` move 1) results in **no** valid quarter cage after Black's reply and falls back to `2.2`. Neither the branch where Black's reply to `2.3` yields a valid quarter cage (proceeding directly to Phase 3 without `2.2`) nor the branch where Black's reply to `2.3` steps into corner opposition (triggering `2.1` on the next turn, as discussed in `method.md` line 350) is ever shown.
- **Proposed Position & Complete Games (showing both outcomes of Black's reply to `2.3` from a single start)**:
  - **Starting FEN**: `8/8/8/8/8/8/k7/2KR4 w - - 0 1` (White: `Kc1, Rd1`; Black: `Ka2`)
  - On move 1, Rule `2.3` plays `1. Rd2+`, giving Black two legal replies (`1...Ka1` and `1...Kb3`) that demonstrate **both** missing branches of `2.3`:
  - **Branch A (`1...Ka1`: `2.3` continues with `2.1` Rare corner start mate)**:
    ```text
    1. Rd2+ {2.3} Ka1 2. Rd3 {2.1} Ka2 3. Re3 {2.1} Ka1 4. Ra3# {2.1} 1-0
    ```
  - **Branch B (`1...Kb3`: `2.3` creates a valid 28-square quarter cage `[a..d] x [2..8]` after Black's move and proceeds directly to Phase 3 without `2.2`)**:
    ```text
    1. Rd2+ {2.3} Kb3 2. Rc2 {3.1} Kb4 3. Kb2 {3.2} Kb5 4. Rc3 {3.2} Kb6
    5. Kb3 {3.2} Kb7 6. Rc4 {3.2} Kb8 7. Kb4 {3.2} Ka8 8. Rc5 {3.2} Kb8
    9. Kb5 {3.2} Ka8 10. Rc6 {3.2} Kb8 11. Kb6 {3.2} Ka8 12. Rc7 {3.2} Kb8
    13. Rc6 {5.R2} Ka8 14. Rc8# {5.R2} 1-0
    ```

#### Gap 2: Dynamic stalemate avoidance (`1.4 -> 1.1` into Rare corner start mate, and rejecting a $2 \times 2$ stalemate trap in `1.2` / `2.2`)
- **What is missing**: In `companion.md`, `1.1` and `2.1` are only shown as static move-1 starting positions where Black is already in the corner on move 1. A reader never sees *why* `1.1` and `2.1` exist in the priority order ahead of `1.2`/`1.3` and `2.2`: when `1.4` (or `2.3`) forces Black's king into a corner in opposition (`method.md` lines 343–346), returning to `1.1` triggers the rare corner start mate instead of connecting on `b2` (which would build an invalid $2 \times 2$ cage and stalemate Black).
- **Proposed Position & Complete Game (`1.4 -> 1.1` stalemate trap avoidance)**:
  - **Starting FEN**: `8/8/8/8/8/4R3/k7/2K5 w - - 0 1` (White: `Kc1, Re3`; Black: `Ka2`)
  - **Complete Line**:
    ```text
    1. Re2+ {1.4} Ka1 2. Re3 {1.1} Ka2 3. Rf3 {1.1} Ka1 4. Ra3# {1.1} 1-0
    ```
    *(Note: `1.4` also permits `1. Rd3`, `1. Rc3`, `1. Rb3+`, and `1. Re1`; after `1. Re2+ Ka1` or `1. Re1 Ka1`, continuing with `1.1` mates in 3 more moves rather than stalemating with `Rb2`.)*

#### Gap 3: Phase-skipping transitions (`1.2 -> Phase 5`, `1.2 -> Phase 4`, `2.2 -> Phase 4`, `3.2 -> Phase 5`, `4.R2 -> 5.R1`)
- **What is missing**: `"How to follow the instructions"` (`method.md` lines 107–109) states that whenever a rule tells you to proceed to a phase, you check its entry condition and skip forward if it already holds. In `companion.md` (the document text), no game ever skips Phase 3 or Phase 4 (`b3.pgn` and `b4.pgn`, which show `2.2 -> Phase 4` and `4.R2 -> 5.R1`, exist in `companion/games/` but are unlinked in `companion.md`), and no game in either `companion.md` or `companion/games/` shows `1.2` skipping directly to Phase 4 or Phase 5, or `3.1`/`3.2` skipping Phase 4 directly to Phase 5.
- **Proposed Positions & Complete Games**:
  - **`1.2` skipping Phases 2, 3, and 4 directly to Phase 5 (`1.2 -> 5.F2` / `5.F1`)**:
    - **Starting FEN**: `8/8/8/8/8/4R3/2K5/k7 w - - 0 1` (White: `Kc2, Re3`; Black: `Ka1`)
    - **Complete Line (if `1...Ka2`)**:
      ```text
      1. Rb3 {1.2} Ka2 2. Rc3 {5.F2} Ka1 3. Ra3# {5.F2} 1-0
      ```
      *(On move 1, `1. Rb3 {1.2}` connects the pieces and immediately forms the target cage `Rb3, Kc2` with corner `a1`; after `1...Ka2`, `"proceed to phase three"` skips Phase 3 and Phase 4 and enters Phase 5 at `5.F2`.)*
  - **`3.2` building the target cage on the final shrink and skipping Phase 4 directly to Phase 5 (`3.2 -> 5.R2`)**:
    - Shown on moves 11–14 of Branch B in Gap 1 above (`8/8/8/8/8/8/k7/2KR4 w - - 0 1`, where `11. Kb6 {3.2} Ka8 12. Rc7 {3.2} Kb8` reaches the target cage `Rc7, Kb6` for corner `a8` and jumps directly to `13. Rc6 {5.R2} Ka8 14. Rc8# {5.R2}`).

#### Gap 4: Multi-square rook shrinks under `3.1` and `4.R1` / `4.F1` (moving the rook 2 squares at once)
- **What is missing**: Both `3.1` and `4.R1`/`4.F1` instruct the player to *"play the move creating the smallest such valid quarter cage"*, and `method.md` line 207 explicitly notes: *"When 3.1 applies, the rook moves at most two squares."* Yet in every game in `companion.md` and `companion/games/`, `3.1`, `4.R1`, and `4.F1` only ever move the rook **1 square**. A reader never sees a 2-square rook jump where our king stands on the far side of the rook and allows it to shrink across two files or two ranks in a single move.
- **Proposed Positions & Complete Games**:
  - **2-square rook shrink under `3.1` (`1. Rc2` from `a2`, jumping over `b2`)**:
    - **Starting FEN**: `8/8/8/8/8/3k4/R7/1K6 w - - 0 1` (White: `Kb1, Ra2`; Black: `Kd3`)
    - **Complete Line**:
      ```text
      1. Rc2 {3.1} Ke4 2. Kb2 {3.3} Kf5 3. Rc3 {3.1} Kg6 4. Kb3 {3.3} Kh7
      5. Rc4 {3.1} Kh8 6. Kb4 {3.3} Kg8 7. Rc5 {3.1} Kh8 8. Kb5 {3.3} Kg8
      9. Rc6 {3.1} Kh8 10. Kb6 {3.3} Kg8 11. Rc7 {3.1} Kh8 12. Kc6 {4.R4} Kg8
      13. Rd7 {4.R1} Kh8 14. Kd6 {4.R4} Kg8 15. Re7 {4.R1} Kh8 16. Ke6 {4.R4} Kg8
      17. Rf7 {4.R1} Kh8 18. Kf6 {4.R4} Kg8 19. Kg6 {4.R2} Kh8 20. Rf8# {5.R1} 1-0
      ```
      *(On move 1, both `Rb2` [35 squares] and `Rc2` [30 squares] are guarded by `Kb1` and create smaller valid quarter cages with corner `h8`; `3.1` selects the smallest one, `1. Rc2`, moving 2 squares.)*
  - **2-square rook shrink under `4.R1` (`1. Rc2` from `a2`, jumping over `b2`)**:
    - **Starting FEN**: `8/8/8/8/8/1K6/R7/3k4 w - - 0 1` (White: `Kb3, Ra2`; Black: `Kd1`)
    - **Complete Line**:
      ```text
      1. Rc2 {4.R1} Ke1 2. Kc3 {4.R4} Kf1 3. Rd2 {4.R1} Kg1 4. Kd3 {4.R4} Kh1
      5. Re2 {4.R1} Kg1 6. Ke3 {4.R4} Kh1 7. Rf2 {4.R1} Kg1 8. Kf3 {4.R4} Kh1
      9. Kg3 {4.R2} Kg1 10. Rf3 {5.R2} Kh1 11. Rf1# {5.R2} 1-0
      ```

#### Gap 5: Unlinked PGNs in `companion/games/` covering `4.R4` Sub-clauses 2 & 3 and `5.R1` after Phase 4
- **What is missing**: In `companion.md`, `4.R4` / `4.F4` is only illustrated with diagrams for Sub-clause 1 (king already on the king cage lock square's rank/file), and `5.R1` / `5.F1` is only shown as a 1-move entry case from move 1 (`mr1`, `mf1`) rather than after `4.R2` / `4.F2` when Black replies into the corner. The file `companion/games/krk-quarter-illustrated-b4.pgn` (`8/8/8/8/8/8/8/1k1KR3 w - - 0 1`: `1. Re2 {2.3} Ka1 2. Rc2 {2.2} Kb1 3. Kd2 {4.R4} Ka1 4. Kc3 {4.R4} Kb1 5. Kb3 {4.R2} Ka1 6. Rc1# {5.R1}`) shows **all three** missing items (`2.2 -> Phase 4` skipping Phase 3, `4.R4` Sub-clause 3 on move 3 followed by Sub-clause 2 on move 4, and `4.R2 -> 5.R1` immediate corner mate on move 6), but is not included in `companion.md`.

---

## Part 3: Explanation

All statements below regarding how a human reader would interpret a caption or explanation are marked as **predictions** (our exhaustive play tests the formal rules, not human psychology).

### 3.1 Captions Whose Reason Could Lead a Reader to a Wrong General Conclusion

1. **Conflating Branch 1 and Branch 3 of `4.R4` / `4.F4` (`companion.md` lines 162, 182, 350, 370)**
   - **Captions**:
     - Game 1, move 13 (`13. Ke3`, `4.R4`): *"Approach the fixed king cage lock square g3. From d3, step along the rank to e3, onto the rook's file. Keep guarding the rook."*
     - Game 1, move 15 (`15. Kf3`, `4.R4`): *"The king cage lock square is g3. From e3, step along the rank to f3, onto the rook's file, keeping the rook guarded."*
     - Game 2, move 13 (`13. Kc5`, `4.F4`) and move 15 (`15. Kc6`, `4.F4`): *"From c4, step along the file to c5, onto the rook's rank..."* / *"From c5, step along the file to c6, onto the rook's rank..."*
   - **Prediction for a human reader**: These captions give `"onto the rook's file"` (for `4.R4`) and `"onto the rook's rank"` (for `4.F4`) as the reason for the move. A reader generalizing this reason would expect `4.R4` to move our king onto the rook's file in general — which fails when the rook is already on its lock square `f2` and our king is on `e1` (Sub-clause 3 of `4.R4` moves `Ke1-e2`, onto the rook's **rank**, not file) or when our king is on `e3` and the rook is already on `e2` (where our king is *already* on the rook's file and Sub-clause 1 moves `Ke3-f3` *off* the rook's file towards `g3`, as in `krk-quarter-illustrated-rank.pgn` move 15: `15. Kf3` while the rook is still on `e2`!).
   - **Proposed wording**:
     > *"Our king is on rank 3, the rank of the king cage lock square g3: move our king one square along that rank towards g3."* (And for Game 2 moves 13 & 15: *"Our king is on file c, the file of the king cage lock square c7: move our king one square along that file towards c7."*)

2. **Attributing king shrink target checks to Rule `3.4` (`companion.md` lines 20, 72, 260; `longest.pgn`, `rank.pgn`, `file.pgn`)**
   - **Captions**:
     - Game 1, move 4 (`4. Kc5`, `3.4`) and Game 2, move 4 (`4. Ke3`, `3.4`): *"The king shrink targets are c3 and d4. Black attacks d4, so our king cannot step onto it. The kings are in opposition: make the king waiting move out of opposition to c5 [e3], the square next to the rook."*
     - `longest.pgn` moves 4, 7, 10, 13, 16, 19, 22, 25, 28, 31 (`3.4`): *"Black attacks the king shrink target next to our king. The kings are not in opposition: step our king into opposition..."*
   - **Prediction for a human reader**: Combined with line 20 (*"A green ring marks the king shrink target when the rule uses it"*) and the green ring appearing only on the `3.4` diagrams (`complete-rank-04.svg`, `complete-file-04.svg`), a human reader is likely to conclude that Rule `3.4`'s condition requires checking the king shrink targets (specifically `"the king shrink target next to our king"`), whereas `method.md` line 180 restricts king shrink targets to `3.2` and `3.3`, and `3.4` only checks whether the kings are in opposition.
   - **Proposed wording**:
     > *"Rules 3.1–3.3 do not apply (Black attacks the shrink target d4, and c3 is two steps away). Under 3.4, since the kings are in opposition, move our king out of opposition to c5, the square next to the rook."*

3. **Omitting the axis test in `3.2(2)` (`companion.md` lines 132, 320; `longest.pgn` moves 9, 15, 21, 27)**
   - **Captions**:
     - `longest.pgn` moves 9, 15, 21, 27 (`3.2(2)`): *"Complete the manoeuvre: move the rook one square towards Black's king. This restores a smaller valid quarter cage with the same corner."*
     - `companion.md` line 132 (Game 1, move 10: `"Step the rook from d3 to d2"`) and line 320 (Game 2, move 10: `"Step the rook from c4 to b4"`).
   - **Prediction for a human reader**: A human reader learning `3.2(2)` from *"move the rook one square towards Black's king"* could be unsure whether to step the rook along its rank or along its file (since Black's king is offset along both rank and file from the rook, and the quarter cage temporarily vanished on `3.2` step 1). In `method.md` lines 192–194, the direction is determined explicitly by whether our king stands on the rook's rank (move rook along its file) or not (move rook along its rank).
   - **Proposed wording**:
     > *"Complete the manoeuvre: our king is on the rook's rank (file), so move the rook one square along its file (rank) towards Black's king's rank (file)."*

4. **Implying that a `"valid quarter cage"` requires the rook to be guarded by our king (`companion.md` lines 11, 456)**
   - **Captions**:
     - `companion.md` line 11: *"Keep the rook guarded while building and reducing the cage and preparing the final mate."*
     - `companion.md` line 456: *"### 1.2: build a guarded cage directly"* (with `krk-quarter-illustrated-rank-02.svg` already shading a 35-square valid quarter cage `[b..h] x [1..5]` before `2. Rb4` is played).
   - **Prediction for a human reader**: A human reader could infer that a quarter cage is only valid when the rook is guarded by our king, which conflicts with the definition of *Quarter cage* and *Valid quarter cage* in `method.md` (lines 50–56) and makes the 35-square shading in `rank-02.svg` (where the rook on `b5` is unguarded by `Ka3`) appear inexplicable.
   - **Proposed wording**:
     > Use `method.md`'s rule title *"1.2: Connect with a valid quarter cage"* and explain: *"After 1...Kc2 the rook on b5 already forms an unguarded 35-square valid quarter cage, but our pieces are not connected. Move the rook to b4 (or b3) to connect our king and rook while maintaining a valid quarter cage."*

---

### 3.2 Places Where `companion.md` and `method.md` Explain the Same Thing Differently

| Topic | `method.md` Explanation | `companion/companion.md` (& PGN) Explanation | Proposed Reconciliation |
| --- | --- | --- | --- |
| **Connection invariant** | *"Once our king and rook are connected, they stay connected, except during the rare corner start mate and on the mating move of phase five."* (lines 28–29) | *"Keep the rook guarded while building and reducing the cage and preparing the final mate."* (line 11) | Add *"except when 2.1 enters the rare corner start mate or on the final mating move"* to `companion.md` line 11. |
| **Disappearance of the valid quarter cage during `3.2` and `5.R2`/`5.F2`** | Explicitly explains in `Explanations` (lines 358–360, 382–383) that after `3.2` step 1 *"The valid quarter cage temporarily disappears"* and after `5.R2` step 1 *"our king and rook share a rank. The pending mating move still follows directly."* | Removes the pale cage shading in `complete-rank-08.svg`, `-10.svg`, `complete-file-08.svg`, and `-10.svg`, but never explains in `companion.md`'s text why those diagrams have no shaded cage. | Note in Game 1 & Game 2 moves 7/8 (and 9/10) of `companion.md`: *"Stepping our king onto the shrink target places it on the rook's line, so the valid quarter cage temporarily disappears until move 8 completes the manoeuvre."* |
| **Criterion for `4.R1` / `4.F1` rook shrink** | Defined via **quarter cage size**: *"creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage"* (lines 223–225, 243–245). | Explained via **distance to lock square**: *"the furthest guarded square that shrinks the cage towards that lock square"* (lines 152, 340). | State both: *"the guarded square creating the smallest same-corner valid quarter cage (shrinking as close to the rook cage lock square as our king's guard allows)."* |
| **Rule numbering and headings for manoeuvres** | Rule numbers are `1.1`, `2.1`, `3.2`, `5.R2`, `5.F2`; manoeuvre steps are numbered `1., 2., 3.` inside each rule (lines 101–104). | Uses step-suffixed rule labels `1.1(1..3)`, `2.1(1..3)`, `3.2(2)`, `5.R2(2)`, `5.F2(2)`, and labels step 1 of `3.2`, `5.R2`, `5.F2` with the step's sub-heading (`3.2: King to shrink target.`, `5.R2: Rook waiting move.`) instead of the rule's heading (`3.2 Shrink with king and rook`, `5.R2 Wait and mate`). | Note in `companion.md` line 26 that `(1)`, `(2)`, `(3)` denote the step numbers within a multi-move manoeuvre rule. |
