# Companion Review: `companion/companion.md`, `companion/games/`, and `companion/images/`

---

## 1. Correctness

### Replay of All Games in `companion/games/`

All 15 annotated PGN games in `companion/games/` (including the sub-variations in `krk-half-illustrated-complete-rank.pgn`, `krk-half-illustrated-complete-file.pgn`, and `krk-half-illustrated-both-checks.pgn`) were replayed through our independent implementation (`/work/krk_method.py` and `/work/test_examples.py`):

| PGN File | Linked in `companion.md`? | Start FEN | White Moves (Main / Var) | All White Moves Permitted & Rules Match? | All Black Replies Legal & Ends in Mate? |
| --- | --- | --- | --- | --- | --- |
| `krk-half-illustrated-trap.pgn` | Yes (0.1 example) | `8/8/1R6/8/8/K7/8/k7 w - - 0 1` | 3 | Yes (`0.1(1)..0.1(3)`) | Yes (`1-0`) |
| `krk-half-illustrated-phase-zero-file.pgn` | Yes (0.2 example) | `8/8/8/8/8/8/5R2/k1K5 w - - 0 1` | 3 | Yes (`0.2(1)..0.2(3)`) | Yes (`1-0`) |
| `krk-half-illustrated-complete-rank.pgn` | Yes (Game 1) | `8/8/8/2k5/8/2K5/2R5/8 w - - 0 1` | 15 (var: 7) | Yes | Yes (`1-0`) |
| `krk-half-illustrated-complete-file.pgn` | Yes (Game 2) | `8/8/8/8/8/1RK1k3/8/8 w - - 0 1` | 15 (var: 7) | Yes | Yes (`1-0`) |
| `krk-half-illustrated-longest.pgn` | Yes (Longest defence) | `8/8/8/8/8/1k6/8/K1R5 w - - 0 1` | 37 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-both-checks.pgn` | No | `8/8/1k6/3R4/8/8/K7/8 w - - 0 1` | 7 (var: 7) | Yes | Yes (`1-0`) |
| `krk-half-illustrated-corner.pgn` | No | `8/8/8/8/8/8/8/2k1K2R w - - 0 1` | 6 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-file-refusal.pgn` | No | `3R4/8/8/8/8/2K5/8/4k3 w - - 0 1` | 3 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-file-retreat.pgn` | No | `5R2/8/8/8/8/4K3/8/6k1 w - - 0 1` | 3 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-file.pgn` | No | `8/8/8/8/8/3KR3/1k6/8 w - - 0 1` | 12 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-interior-check.pgn` | No | `8/2k5/R7/2K5/8/8/8/8 w - - 0 1` | 3 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-rank-refusal.pgn` | No | `8/8/8/k7/7R/2K5/8/8 w - - 0 1` | 3 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-rank-retreat.pgn` | No | `8/k7/7R/2K5/8/8/8/8 w - - 0 1` | 3 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-rank.pgn` | No | `8/8/8/2R5/2K5/8/1k6/8 w - - 0 1` | 12 | Yes | Yes (`1-0`) |
| `krk-half-illustrated-trap-rank.pgn` | No | `8/8/8/8/8/8/1R6/k1K5 w - - 0 1` | 3 | Yes (`0.2(1)..0.2(3)`) | Yes (`1-0`) |

- Every White move in every game and variation is permitted by the method under the remembered state reached at that point.
- Every rule tag printed for a White move matches the rule that selects it (with manoeuvre step suffixes `(1)`, `(2)`, `(3)` appended in the companion for `0.1`, `0.2`, `2.R5`, and `2.F5`).
- Every Black reply is legal, every game and variation ends in checkmate as stated, and the `37`-move longest defence in `companion.md` matches our independent exhaustive maximum $\max_s L(s) = 37$.

---

### Wrong or Misleading Items in Text, Captions, PGNs, and Diagrams

1. **False cross-references between `krk-half-illustrated-rank-refusal.pgn` and `krk-half-illustrated-rank-retreat.pgn` (different positions and non-existent game numbers)**
   - **Game & Move**:
     - `companion/games/krk-half-illustrated-rank-refusal.pgn`, move `1. Rh5+` (FEN `8/8/8/k7/7R/2K5/8/8 w - - 0 1`, `K=c3, R=h4, k=a5`, depth-5 rank cage)
     - `companion/games/krk-half-illustrated-rank-retreat.pgn`, move `1. Rh7+` (FEN `8/k7/7R/2K5/8/8/8/8 w - - 0 1`, `K=c5, R=h6, k=a7`, depth-3 rank cage)
   - **Quotations**:
     - In `krk-half-illustrated-rank-refusal.pgn` (line 16): `"Here Black steps to a4, on our king's side of the rook's rank, so there is no rank cage now: perform the trap mate. The other replies, Ka6 and Kb6, are on the far side: see game 4."`
     - In `krk-half-illustrated-rank-retreat.pgn` (line 16): `"Here Black retreats to a8, on the far side of the rook's rank, leaving a rank cage of depth two: resume with 2.R1. The other replies are Kb8, where the same holds, and Ka6, on our king's side: see game 5."`
   - **Correction**:
     First, there are no games numbered `"game 4"` or `"game 5"` in `companion.md`. Second, the two PGNs do **not** branch from the same position: `rank-refusal.pgn` starts with a depth-5 rank cage (`K=c3, R=h4, k=a5`, where after `1. Rh5+` Black's legal moves are `1...Ka4`, `1...Ka6`, and `1...Kb6`), whereas `rank-retreat.pgn` starts two ranks higher with a depth-3 rank cage (`K=c5, R=h6, k=a7`, where after `1. Rh7+` Black's legal moves are `1...Ka8`, `1...Kb8`, and `1...Ka6`). Thus `rank-retreat.pgn` does not show `1...Ka6` or `1...Kb6` from `rank-refusal.pgn`, and `rank-refusal.pgn` does not show `1...Ka6` from `rank-retreat.pgn`.

2. **False cross-references between `krk-half-illustrated-file-refusal.pgn` and `krk-half-illustrated-file-retreat.pgn` (different positions and non-existent game numbers)**
   - **Game & Move**:
     - `companion/games/krk-half-illustrated-file-refusal.pgn`, move `1. Re8+` (FEN `3R4/8/8/8/8/2K5/8/4k3 w - - 0 1`, `K=c3, R=d8, k=e1`, depth-5 file cage)
     - `companion/games/krk-half-illustrated-file-retreat.pgn`, move `1. Rg8+` (FEN `5R2/8/8/8/8/4K3/8/6k1 w - - 0 1`, `K=e3, R=f8, k=g1`, depth-3 file cage)
   - **Quotations**:
     - In `krk-half-illustrated-file-refusal.pgn` (line 16): `"Here Black steps to d1, on our king's side of the rook's file, so there is no file cage now: perform the trap mate. The other replies, Kf1 and Kf2, are on the far side: see game 6."`
     - In `krk-half-illustrated-file-retreat.pgn` (line 16): `"Here Black retreats to h1, on the far side of the rook's file, leaving a file cage of depth two: resume with 2.F1. The other replies are Kh2, where the same holds, and Kf1, on our king's side: see game 7."`
   - **Correction**:
     There are no games numbered `"game 6"` or `"game 7"` in `companion.md`, and the two PGNs start from different positions (`K=c3, R=d8, k=e1` at depth 5 vs `K=e3, R=f8, k=g1` at depth 3), so neither game shows the alternative replies to the other's check.

3. **Green approach-square ring shown on `2.R7` and `2.F7` diagrams contrary to the diagram legend**
   - **Game & Move**:
     - `companion/companion.md` diagram legend (line 20)
     - Game 1, move 14: `14. Rb7` (`Phase 2 - 2.R7: Rook waiting move`, diagram `companion/images/krk-half-illustrated-complete-rank-14.svg`)
     - Game 2, move 14: `14. Rg2` (`Phase 2 - 2.F7: Rook waiting move`, diagram `companion/images/krk-half-illustrated-complete-file-14.svg`)
   - **Quotation**:
     `"A green ring marks the king approach square when the illustrated rule uses it."`
   - **Correction**:
     Both `krk-half-illustrated-complete-rank-14.svg` and `krk-half-illustrated-complete-file-14.svg` draw a green ring (`<circle ... class="circle" stroke="#256d68">`) on `f6`, even though the illustrated rules are `2.R7` and `2.F7` (`Rook waiting move`), whose instructions in `method.md` do not mention or use the king approach square. The ring on `f6` reflects why rule `2.R6` / `2.F6` was skipped (our king was already on the approach square `f6`). The legend should state that the green ring marks the king approach square when `2.R6`/`2.F6` or `2.R7`/`2.F7` is illustrated.

4. **Incomplete pale shading of the mating rank/file in `complete-rank-15.svg`, `complete-file-15.svg`, and `overview-3.svg`**
   - **Game & Move**:
     - `companion/companion.md` diagram legend (line 20)
     - Game 1, move 15 (`15. Rb8#`, `companion/images/krk-half-illustrated-complete-rank-15.svg` and `companion/images/overview-3.svg`)
     - Game 2, move 15 (`15. Rh2#`, `companion/images/krk-half-illustrated-complete-file-15.svg`)
   - **Quotation**:
     `"In a mating diagram Black's king stands on the rook's rank or file, so there is no half cage; any pale squares are that rank or file."`
   - **Correction**:
     In `krk-half-illustrated-complete-rank-15.svg` and `overview-3.svg`, only 7 of the 8 squares of rank 8 (`a8, b8, c8, d8, e8, g8, h8`) are shaded; Black's king's square `f8` is not shaded. Likewise, in `krk-half-illustrated-complete-file-15.svg`, only 7 of the 8 squares of the h-file (`h1, h2, h3, h4, h5, h7, h8`) are shaded; Black's king's square `h6` is not shaded.

5. **Inconsistent `[RulesCovered]` PGN header for `2.R5(1) 2.R5(2)` and `2.F5(1) 2.F5(2)`**
   - **Game & Move**:
     - `companion/games/krk-half-illustrated-complete-rank.pgn` (line 13, variation moves 6–7)
     - `companion/games/krk-half-illustrated-complete-file.pgn` (line 13, variation moves 6–7)
   - **Quotations**:
     - `complete-rank.pgn`: `[RulesCovered "1.1 1.2 1.3 2.R1 2.R2 2.R3 2.R4 2.R5 2.R6 2.R7"]` (while moves 6 and 7 in the variation carry `[%rule 2.R5(1)]` and `[%rule 2.R5(2)]`)
     - `complete-file.pgn`: `[RulesCovered "1.1 1.2 1.3 2.F1 2.F2 2.F3 2.F4 2.F5 2.F6 2.F7"]` (while moves 6 and 7 in the variation carry `[%rule 2.F5(1)]` and `[%rule 2.F5(2)]`)
   - **Correction**:
     Other PGNs in the same folder (`krk-half-illustrated-both-checks.pgn`, `krk-half-illustrated-rank-refusal.pgn`, `krk-half-illustrated-file-refusal.pgn`) list `2.R5(1) 2.R5(2)` / `2.F5(1) 2.F5(2)` explicitly in `[RulesCovered]`. The `[RulesCovered]` headers in `complete-rank.pgn` and `complete-file.pgn` omit the `(1)` and `(2)` step tags present in their variations.

6. **Unmentioned tied choices for `1.2` and `1.3` in Game 1 and Game 2 captions**
   - **Game & Move**:
     - Game 1, move 1 (`1. Rc1`, rule `1.2`, line 118) and move 2 (`2. Ra1`, rule `1.3`, line 128)
     - Game 2, move 1 (`1. Ra3`, rule `1.2`, line 296) and move 2 (`2. Ra1`, rule `1.3`, line 306)
   - **Quotations**:
     - Game 1, move 1: `"Reach the edge with Rc1."`
     - Game 1, move 2: `"Move along the edge to the corner a1."`
     - Game 2, move 1: `"Reach the edge with Ra3."`
     - Game 2, move 2: `"Move along the edge to the corner a1."`
   - **Correction**:
     In Game 1 move 1 (`8/8/8/2k5/8/2K5/2R5/8 w - - 0 1`), rule `1.2` permits **three** moves: `Ra2`, `Rc1`, and `Rh2`. In Game 1 move 2 (`8/8/2k5/8/8/2K5/8/2R5 w - - 0 1`), rule `1.3` permits **two** moves: `Ra1` and `Rh1`. Symmetric ties hold in Game 2 move 1 (`Ra3`, `Rb1`, `Rb8`) and move 2 (`Ra1`, `Ra8`), and in `rank.pgn` / `file.pgn` moves 1–2. The captions phrase the selected move as if it were unique.

7. **Confusing PGN/SVG filename for Phase 0 rule `0.2 Kings sharing a rank`**
   - **Game & Move**:
     - `companion/companion.md` lines 68–98 (`### 0.2 Kings sharing a rank`)
   - **Quotation**:
     `[Complete annotated PGN](games/krk-half-illustrated-phase-zero-file.pgn)`
   - **Correction**:
     Rule `0.2` is **"Kings sharing a rank"** (and its mate is `3. File mate`), whereas another unlinked PGN for the same rule `0.2` is named `krk-half-illustrated-trap-rank.pgn`. Naming the `0.2` file `...-phase-zero-file.pgn` invites confusion between the shared line of the kings (rank) and the mating line (file).

---

### Verification Scope Statement

- **Checked completely**:
  - All 15 PGN files in `companion/games/` (headers, FENs, every White move and Black reply in every main line and variation, rule and phase tags, checkmate terminations, and all commentary text).
  - All 44 SVG files in `companion/images/` by parsing the XML directly: `<desc><pre>` ASCII board vs `<use>` piece elements and `transform="translate(x,y)"` coordinates, board square colours and pale cage-shading `<rect>` elements (`#c0d7d2` / `#e3eeeb`), orange White-move `<line>` and `<polygon>` arrow endpoints (`#bc6525`), blue Black-reply `<g class="black-reply">` arrow elements and `data-uci` attributes (`#326aa8`), and green king-approach `<circle>` rings (`#256d68`).
  - All text, captions, and claims in `companion/companion.md`, including verifying the 37-move longest-defence claim against our exhaustive measurement of all 175,168 legal starts.
- **Checked in part**:
  - Visual browser rendering of the 44 SVG files (verified structurally and geometrically from the SVG XML coordinates rather than a raster display).
- **Could not check**:
  - The `"Printable PDF"` (referenced on `companion.md` line 5), `"the island book"` (referenced on `method.md` line 283), and `"reproduction and artwork credits"` (referenced on `companion.md` line 504), because those external files are not included in `/work`.

---

## 2. Coverage

### What the Companion Shows

1. **Phases**:
   - `companion.md` illustrates **Phase 0**, **Phase 1**, and **Phase 2** (including the **Trap mate** manoeuvre in both rank and file play).
2. **Rules**:
   - Shown in `companion.md` (with diagrams): `0.1` (steps 1–3), `0.2` (steps 1–3), `1.1`, `1.2`, `1.3`, `2.R1`, `2.R2`, `2.R3`, `2.R4` (both interior check and edge checkmate), `2.R5` (both retreat continuation and refusal leading to Trap mate steps 1–2), `2.R6` (diagonal and straight king steps), `2.R7` (inward step from far edge), and the exact file-play transposes `2.F1`–`2.F7`.
   - Shown only in the unlinked PGN `companion/games/krk-half-illustrated-corner.pgn` (not in `companion.md` and without diagrams): **`1.4` (`Go to another corner`)**.
3. **Remembered facts and continuations**:
   - Choosing and keeping the playing direction (`rank play` vs `file play`) across Phase 2 (`2.R*` vs `2.F*`).
   - Executing the three steps of `0.1` and `0.2` in order.
   - Resuming at `1.1` after `1.2` and `1.3` (and after `1.4` in `corner.pgn`), and proceeding to Phase 2 after `1.1`.
   - Both outcomes after `2.R5` / `2.F5`: continuing with `2.R1` / `2.F1` when Black retreats (preserving the half cage) vs entering the two-step Trap mate when Black steps onto our king's side of the rook's line (destroying the half cage).
4. **Special situations**:
   - Corner opposition stalemate avoidance via Phase 0 (`0.1` and `0.2`).
   - Blocked direct fence-building in Phase 1 where White's own king stands between the rook and the only separating line (`Game 1` and `Game 2` moves 1–3).
   - The 37-move longest defence (`8/8/8/8/8/1k6/8/K1R5 w - - 0 1`).

---

### Assessment of Coverage and Missing / Under-Illustrated Aspects (Most Important First)

While `companion.md` covers the core happy path of Phase 0, Phase 1 (`1.2 -> 1.3 -> 1.1`), Phase 2 (`2.R1..2.R7` and `2.F1..2.F7`), both branches of `2.R5`/`2.F5`, and the 37-move longest defence, several key rules and edge cases of the method are either completely missing from `companion.md` or shown only in one sub-branch:

#### Gap 1 (Most Important): Rule `1.4` (`Go to another corner`) is completely omitted from `companion.md`
- **What is missing**: `companion.md` never shows or mentions rule `1.4` (when the rook starts in a corner, cannot build a half cage under `1.1`, and must move to another safe corner). It appears only in the unlinked PGN `companion/games/krk-half-illustrated-corner.pgn`.
- **Proposed complete game from our implementation**:
  Starting FEN: `8/8/8/8/8/8/8/2k1K2R w - - 0 1` (White king `e1`, White rook `h1`, Black king `c1`; $L(s) = 6$):
  ```text
  1. h1h8 {1.4} c1b1
  2. h8c8 {1.1} b1a1
  3. c8b8 {2.F1} a1a2
  4. e1d2 {2.F6} a2a1
  5. d2c2 {2.F6} a1a2
  6. b8a8 {2.F4}#
  ```

#### Gap 2: Tied choices in `1.1` (smallest rank cage vs smallest file cage of different depths) and in Phase 2 direction selection (when both half cages exist)
- **What is missing**: Every game in `companion.md` and `companion/games/` has only one half-cage direction available when `1.1` applies and when Phase 2 is entered. The companion never shows:
  1. Rule `1.1` permitting both the smallest rank cage and the smallest file cage (even when their depths differ); or
  2. Phase 2's `Select rank or file` rule permitting either rank play or file play when both a rank cage and a file cage exist on White's first turn in Phase 2 (including when `1.1` built a single cage and Black's reply crossed the rook's other line to create both cages!).
- **Proposed complete games from our implementation**:
  - **2a. Tied choice in `1.1` (rank cage of depth 4 vs file cage of depth 2)**:
    Starting FEN: `8/8/k7/8/2K5/8/8/3R4 w - - 0 1` (White king `c4`, White rook `d1`, Black king `a6`; $L(s) = 13$).
    At move 1, rule `1.1` permits both `1. d1b1 {1.1}` (file cage of depth 2) and `1. d1d5 {1.1}` (rank cage of depth 4):
    - Line A (choosing `1. d1b1 {1.1}`, file play):
      `1. d1b1 {1.1} a6a5 2. c4c5 {2.F6} a5a4 3. c5c4 {2.F6} a4a3 4. c4c3 {2.F6} a3a2 5. b1b8 {2.F3} a2a1 6. c3c2 {2.F6} a1a2 7. b8a8 {2.F4}#`
    - Line B (choosing `1. d1d5 {1.1}`, rank play):
      `1. d1d5 {1.1} a6b6 2. d5h5 {2.R3} b6a6 3. c4b4 {2.R6} a6b6 4. h5h6 {2.R4} b6b7 5. b4c5 {2.R6} b7a7 6. h6h7 {2.R5} a7a6 7. h7a7 {2.R5} a6a5 8. a7a5 {2.R5}#` (or after `6...a7a8 7. c5b6 {2.R6} a8b8 8. h7h8 {2.R4}#`).
  - **2b. Tied direction choice upon entering Phase 2 (both rank and file cages exist)**:
    Starting FEN: `8/k7/8/2R5/8/4K3/8/8 w - - 0 1` (White king `e3`, White rook `c5`, Black king `a7`; both a rank cage of depth 4 and a file cage of depth 3 exist on move 1, so Phase 1 is skipped and Phase 2 permits either rank play `1. c5c6 {2.R1}` or file play `1. c5b5 {2.F1}`):
    - Choosing rank play:
      `1. c5c6 {2.R1} a7b7 2. c6h6 {2.R3} b7a7 3. e3d4 {2.R6} a7b7 4. d4c5 {2.R6} b7a7 5. h6h7 {2.R5} a7a8 6. c5b6 {2.R6} a8b8 7. h7h8 {2.R4}#`
    - Choosing file play:
      `1. c5b5 {2.F1} a7a6 2. b5b1 {2.F3} a6a5 3. e3d4 {2.F6} a5a4 4. d4c4 {2.F6} a4a5 5. b1a1 {2.F4}#`

#### Gap 3: Rule `1.1` building a half cage on a square attacked by Black's king that our king guards
- **What is missing**: Rule `1.1` allows moving the rook to a square that Black's king attacks provided our king guards it (`"to a square that Black's king does not attack or that our king guards"`), whereas `2.R1`/`2.F1` requires the square to be strictly unattacked by Black's king. Every `1.1` move in the companion moves to an unattacked square.
- **Proposed complete game from our implementation**:
  Starting FEN: `8/8/8/8/8/8/3k4/1K5R w - - 0 1` (White king `b1`, White rook `h1`, Black king `d2`; $L(s) = 16$).
  Here `c1` is attacked by Black's king `d2` but guarded by White's king `b1`, allowing `1. h1c1 {1.1}` to build a file cage of depth 6:
  ```text
  1. h1c1 {1.1} d2e2
  2. c1d1 {2.F1} e2e3
  3. d1d8 {2.F3} e3f3
  4. b1c2 {2.F6} f3e2
  5. c2c3 {2.F6} e2e1
  6. d8e8 {2.F5} e1d1
  7. e8e7 {2.F5} d1c1
  8. e7e1 {2.F5}#
  ```

#### Gap 4: Rule `2.R3` / `2.F3` (`Evade rook`) when White's own king guards the attacked rook
- **What is missing**: Rules `2.R3` and `2.F3` state: `"If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge file [rank] farthest from Black's king's file [rank]"`. In every companion game, the attacked rook is far from White's king and unguarded. Without an example where White's king guards the rook, a player might assume the rook does not need to evade when defended.
- **Proposed complete game from our implementation**:
  Starting FEN: `8/k7/1R6/2K5/8/8/8/8 w - - 0 1` (White king `c5`, White rook `b6`, Black king `a7`; $L(s) = 5$).
  Here both a rank cage and a file cage exist, and White's king on `c5` guards the rook on `b6` while Black's king on `a7` attacks `b6`:
  ```text
  1. b6h6 {2.R3} a7b7
  2. h6h7 {2.R4} b7a8
  3. c5b6 {2.R6} a8b8
  4. h7h8 {2.R4}#
  ```

#### Gap 5: Phase 0 priority over an existing half cage, and the Phase 0 step 2 board-edge boundary case (`"If that would leave the board, move it one square the other way instead"`)
- **What is missing**:
  1. In `companion.md`, neither Phase 0 example starts with an existing half cage (though the unlinked `krk-half-illustrated-trap-rank.pgn` shows `8/8/8/8/8/8/1R6/k1K5 w - - 0 1` where a file cage exists).
  2. Neither `companion.md` nor any of the 15 PGNs shows the `"If that would leave the board, move it one square the other way instead"` branch of `0.1` step 2 / `0.2` step 2 (which triggers when the rook starts on rank 8 against Black's king on `a1`/`h1`, or on file h against Black's king on `a1`/`a8`), nor when the rook starts on `b2` (`K=a3, R=b2, k=a1`) where Black's `1...Kb1` attacks the rook on `c2` after step 1.
- **Proposed complete game from our implementation (combining existing file cage + board-edge boundary in `0.1` step 2)**:
  Starting FEN: `1R6/8/8/8/8/K7/8/k7 w - - 0 1` (White king `a3`, White rook `b8`, Black king `a1`; $L(s) = 3$):
  ```text
  1. b8c8 {0.1} a1b1
  2. c8c7 {0.1} b1a1
  3. c7c1 {0.1}#
  ```
  (On move 2, moving the rook on `c8` one square farther from rank 1 would leave the board, so `0.1` step 2 moves it one square the other way to `c7`.)

#### Gap 6: Multi-square tightening in `2.R1` / `2.F1` (`"tighten as much as possible"`), primary far-edge branch of Trap mate step 1 (`2.R5` / `2.F5`), and primary far-edge branch of `2.R7` / `2.F7`
- **What is missing**:
  - Every `2.R1` and `2.F1` move in `companion.md` and `companion/games/` tightens the cage by only 1 square.
  - Every Trap mate step 1 diagram in `companion.md` (`Game 1` var move 6 `Rg5` and `Game 2` var move 6 `Re7`) starts with the rook already on the far edge and shows only the `"move it one square inward instead"` branch.
  - Every `2.R7`/`2.F7` walkthrough diagram in `companion.md` (`Game 1` move 14 `Rb7` and `Game 2` move 14 `Rg2`) also starts with the rook already on the far edge and shows only the `"move it one square inward instead"` branch.
- **Proposed complete game from our implementation (showing 3-square tightening in `2.R1`, primary far-edge waiting move in `2.R7`, and primary far-edge move in Trap mate step 1)**:
  Starting FEN: `8/1k6/8/8/8/2R5/1K6/8 w - - 0 1` (White king `b2`, White rook `c3`, Black king `b7`; $L(s) = 10$):
  ```text
  1. c3c6 {2.R1} b7a7   (tightens rank cage by 3 ranks at once, from depth 6 to depth 3)
  2. b2c3 {2.R6} a7b7
  3. c6h6 {2.R3} b7a7
  4. c3b4 {2.R6} a7b7
  5. b4c5 {2.R6} b7a7
  6. h6h7 {2.R5} a7a6   (if 6. c6d6 were played, Trap mate step 1 would move to the far edge h7)
  7. h7g7 {2.R5} a6a5
  8. g7a7 {2.R5}#
  ```
  And for the primary far-edge branch of Trap mate step 1 (`2.R5`) and `2.R7`, from `8/8/1k6/3R4/1K6/8/8/8 w - - 0 1` (White king `b4`, White rook `d5`, Black king `b6`):
  ```text
  1. d5d6 {2.R4} b6b7
  2. b4c5 {2.R6} b7a7
  3. d6d7 {2.R5} a7a6
  4. d7h7 {2.R5} a6a5   (Trap mate step 1 primary branch: rook moves from d7 to far edge file h7)
  5. h7a7 {2.R5}#
  ```

---

## 3. Explanation

### Captions Whose Reason Could Lead a Reader to a Wrong General Conclusion

*(Note: All statements below regarding how a human reader would interpret a caption are **predictions**; automated play does not measure human comprehension.)*

1. **Phase 0 captions suggesting the player checks for stalemate (`companion.md` lines 44 and 80)**
   - **Quotation**: `"The kings share the a-file. Rb2 would be stalemate. The kings are on file a, so the first move of the manoeuvre takes the rook to file c."` (and similarly line 80: `"The kings share the first rank. Rb2 would be stalemate."`)
   - **Prediction of wrong general conclusion**: A human reader could conclude that Phase 0 applies only when moving the rook to `b2` is a legal move that causes stalemate, or that the player must check for stalemate before entering Phase 0. In fact, Phase 0's entry condition is purely positional and also triggers when the rook already stands on `b2` (`8/8/8/8/8/K7/1R6/k7 w - - 0 1`), where `Rb2` is not a move at all.
   - **Proposed wording**: `"Black's king is in a corner, the kings are in opposition on the a-file, and the rook stands on the neighbouring b-file, so Phase 0 applies (avoiding the stalemate trap Rb2). Because the kings share file a, step 1 moves the rook to file c."`

2. **Phase 1 (`1.2` and `1.3`) captions presenting one tied move as the unique choice (`companion.md` lines 118, 128, 296, 306)**
   - **Quotation**: `"Reach the edge with Rc1."` / `"Move along the edge to the corner a1."`
   - **Prediction of wrong general conclusion**: A human reader could conclude that `1.2` requires moving to the edge along the line shared by the kings (`Rc1` in Game 1, `Ra3` in Game 2) and that `1.3` requires choosing `a1`. In fact, `1.2` permits *any* unattacked edge square (`Ra2`, `Rc1`, or `Rh2` in Game 1) and `1.3` permits *any* unattacked reachable corner (`Ra1` or `Rh1` in Game 1).
   - **Proposed wording**: `"Reach any unattacked edge square; here White chooses Rc1 (Ra2 and Rh2 are also permitted)."` and `"Move along the edge to an unattacked corner; here White chooses a1 (Rh1 is also permitted)."`

3. **Phase 1 (`1.1`) captions saying `"After Black replies, choose rank [file] play"` when only one cage exists (`companion.md` lines 138 and 316)**
   - **Quotation**: `"Build the first rank cage on move three. After Black replies, choose rank play; the cage has depth five."`
   - **Prediction of wrong general conclusion**: A human reader could conclude either that `1.1` itself commits to rank play or that White has an open choice between rank and file play after Black's reply. Under Phase 2 (`Select rank or file`), White selects rank play because *only* a rank cage exists after `3...Kb6` (a free choice exists only if both a rank cage and a file cage exist on White's first turn in Phase 2).
   - **Proposed wording**: `"Build a depth-five rank cage on move three. After Black's reply 3...Kb6, only a rank cage exists, so Phase 2 selects rank play."`

4. **Rule `2.R2` / `2.F2` captions in `krk-half-illustrated-rank.pgn` and `krk-half-illustrated-file.pgn` (move 6)**
   - **Quotation**: `"The one-square tightening destination is attacked. Move along the fence to the edge farthest from Black; do not tighten yet."`
   - **Prediction of wrong general conclusion**: A human reader could conclude that `2.R2` / `2.F2` applies whenever the one-square tightening destination is attacked by Black's king. In fact, `2.R2` / `2.F2` applies *only* when Black's king is a knight's move from the rook with one rank/file between them (`|r_k - r_R| = 2, |f_k - f_R| = 1` in rank play). When Black's king is on the adjacent rank/file (`|r_k - r_R| = 1`), the one-square tightening square does not exist and the position is handled by `2.R3`–`2.R7`.
   - **Proposed wording**: `"Black's king is a knight's move from the rook across one intervening rank (attacking the only tightening square). Move the rook along its rank to the edge file farthest from Black's king."`

5. **Longest-defence caption for move 1 (`companion.md` line 466 and `krk-half-illustrated-longest.pgn` line 16)**
   - **Quotation**: `"Rc2 would build a rank cage, but Black's king could capture the rook there. The rook is already on the edge. Rh1 takes it to an unattacked corner."`
   - **Prediction of wrong general conclusion**: A human reader could conclude that `1.1` never allows moving to a square attacked by Black's king. In fact, `1.1` allows an attacked square if our king guards it; here `Rc2` fails because `c2` is attacked by Black's king `b3` *and* not guarded by our king `a1` (and no file exists between files a and b for a file cage).
   - **Proposed wording**: `"Rc2 would separate the kings by rank, but c2 is attacked by Black's king on b3 and not guarded by our king on a1 (and no file lies between files a and b for a file cage). Since the rook is already on the edge, 1.3 moves it to the unattacked corner h1."`

---

### Places Where `companion.md` and `method.md` Explain or Format the Same Thing Differently

| Topic | `method.md` | `companion/companion.md` & `companion/games/*.pgn` | Proposed Alignment |
| --- | --- | --- | --- |
| **Trap mate heading & rule numbering** | Placed under a separate top-level `### Trap mate` heading (lines 257–280, same level as `### Phase two`) with unnumbered steps `1.` and `2.` under `#### Rank play` and `#### File play`. | Treated as part of Phase 2 under rule `2.R5` / `2.F5` and numbered `Phase 2 - 2.R5(1): Rook waiting move`, `Phase 2 - 2.R5(2): File mate`, `Phase 2 - 2.F5(1)`, `Phase 2 - 2.F5(2)`. | Demote `### Trap mate` in `method.md` to `#### Trap mate` inside `### Phase two` (or number its steps `2.R5(1)` / `2.R5(2)` and `2.F5(1)` / `2.F5(2)` in both documents). |
| **Phase 0 manoeuvre step labels** | Rules `0.1` and `0.2` contain numbered steps `1.`, `2.`, `3.`. Line 97 states: `"The numbered steps in 0.1, 0.2 and the trap mate are the moves of a manoeuvre."` | PGN comments tag the moves `0.1(1)`, `0.1(2)`, `0.1(3)` and `0.2(1)`, `0.2(2)`, `0.2(3)`. | Document the `rule(step)` notation (`0.1(1)`, `2.R5(1)`, etc.) in `method.md` under `How to follow the instructions` if PGNs use it, or use base rule numbers consistently. |
| **"Fence" / "rook fence" terminology** | Never uses the word `"fence"`; refers exclusively to `"the rook's rank"`, `"the rook's file"`, and `"half cage"`. | Uses `"fence"` and `"rook fence"` throughout (`"Build a fence. Keep it."`, `"A rook fence (the rook's rank or file, which bounds the half cage)..."`, `"Evade along the fence"`). | Either mention `"rook fence"` as an informal synonym in `method.md` Explanations, or use `"the rook's rank/file"` in the companion captions. |
| **"Playing direction" vs `StartingAxis`** | Calls the remembered Phase 2 choice `"the playing direction"` (`rank play` or `file play`). | PGN headers call this `[StartingAxis "not chosen"]` or `[StartingAxis "rank"]`. | Use consistent naming (`PlayingDirection` or note `axis` as a synonym). |
| **Maximum move bound** | Line 9 states: `"leads to checkmate within 50 White moves, whichever permitted moves White chooses and however Black replies."` | Line 460 states the exact worst-case figure: `"The longest defence: 37 White moves ... the longest game the method permits"`. | Compatible (37 is within 50), though `method.md` could state `"within 37 White moves (and at most 50)"` if exactness is desired. |
