# Text Gaps and Terminology Review (`method.md` and `companion/`)

---

## 1. Needed Help

- **For move selection, phase transitions, and game play**: The **"Definitions"**, **"How to follow the instructions"**, and **"Playing instructions"** sections of `method.md` (lines 26–280) alone were **sufficient everywhere**. Every rule condition, move candidate, tie-break, and continuation across all `175,168` legal starting positions and all reachable states was settled directly from those three sections without needing the explanations, examples, or companion to decide what a rule means or which moves it permits.
- **For rule-number attribution of the Trap mate steps in output reporting**:
  - In `method.md` (lines 213–219, 243–249, and 257–280), rules `2.R5` and `2.F5` end with:
    > `"Then after Black's reply, if we still have a rank [file] cage, continue with 2.R1 [2.F1]. Otherwise perform the trap mate."`
    And the trap mate appears under its own unnumbered heading:
    > `"### Trap mate`
    > `Follow the steps for your playing direction.`
    > `#### Rank play`
    > `Perform this two-move manoeuvre:`
    > `1. **Rook waiting move.** ...`
    > `2. **File mate.** ..."`
  - Because `### Trap mate` has no rule number of its own in `method.md`, attributing a rule number to its two moves is settled by `prompt.md` (lines 116–118: `"After each move write a colon and the number of the rule that selects it, exactly as the instructions print the number, without the rule's name (for example c5c8:1.2). When a rule consists of several consecutive moves, use the rule's number for each of them"`) and confirmed by `companion/companion.md` (lines 164, 174, 342, 352) and `companion/games/krk-half-illustrated-complete-rank.pgn` (lines 13, 27, 29):
    > `[RulesCovered "1.1 1.2 1.3 2.R1 2.R2 2.R3 2.R4 2.R5 2.R6 2.R7"]`
    > `6. Rg5 { [%rule 2.R5(1)] [%phase 2] After 5...Ka4 there is no rank cage: perform the trap mate. ... }`
    > `6... Ka3 7. Ra5# { [%rule 2.R5(2)] [%phase 2] Move the rook onto Black's file: Ra5 is mate. ... }`
  - **Concrete position**: `8/8/8/7R/k7/2K5/8/8 w - - 1 6` (after `5. Rh5+ Ka4` in Game 1; White plays `6. Rg5` and, after `6...Ka3`, `7. Ra5#`, both attributed to rule `2.R5`).

---

## 2. Contradictions

Between the playing instructions (`method.md` lines 26–280), the explanations and 34 worked examples (`method.md` lines 281–611), and the moves and rule selections in the companion (`companion/companion.md` and `companion/games/*.pgn`), there are **no contradictions in permitted moves or rule selection**. Every one of the 34 examples in `method.md` and every move of all 15 PGN games in `companion/games/` matches the playing instructions.

The only contradictions found are between the **companion's diagram legend / PGN cross-reference comments** and the actual diagrams or positions:

1. **Green approach-square ring on `2.R7` and `2.F7` diagrams vs the companion's diagram legend**
   - **Companion legend** (`companion/companion.md`, line 20):
     > `"A green ring marks the king approach square when the illustrated rule uses it."`
   - **Playing instructions** (`method.md`, lines 223–225 and 253–255):
     > `"- **2.R7 Rook waiting move.** * Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead - Then after any Black move, continue with 2.R1."`
     (and `2.F7` for file play; neither rule uses or mentions the king approach square).
   - **Companion diagrams**:
     - `companion/images/krk-half-illustrated-complete-rank-14.svg` (Game 1, move 14: `14. Rb7`, illustrating rule `2.R7` at position `8/R5k1/5K2/8/8/8/8/8 w - - 8 14`) draws a green ring (`class="circle"`) on `f6`.
     - `companion/images/krk-half-illustrated-complete-file-14.svg` (Game 2, move 14: `14. Rg2`, illustrating rule `2.F7` at position `8/7k/5K2/8/8/8/8/6R1 w - - 8 14`) draws a green ring (`class="circle"`) on `f6`.

2. **Mating rank/file shading in `complete-rank-15.svg`, `complete-file-15.svg`, and `overview-3.svg` vs the companion's diagram legend**
   - **Companion legend** (`companion/companion.md`, line 20):
     > `"In a mating diagram Black's king stands on the rook's rank or file, so there is no half cage; any pale squares are that rank or file."`
   - **Companion diagrams**:
     - In `companion/images/krk-half-illustrated-complete-rank-15.svg` and `companion/images/overview-3.svg` (position `1R3k2/8/5K2/8/8/8/8/8 b - - 10 15` after `15. Rb8#`), only 7 of the 8 squares on rank 8 (`a8, b8, c8, d8, e8, g8, h8`) are shaded; Black's king's square `f8` is left unshaded.
     - In `companion/images/krk-half-illustrated-complete-file-15.svg` (position `8/8/5K1k/8/8/8/7R/8 b - - 10 15` after `15. Rh2#`), only 7 of the 8 squares on the h-file (`h1, h2, h3, h4, h5, h7, h8`) are shaded; Black's king's square `h6` is left unshaded.

3. **Companion PGN comments claiming `rank-retreat.pgn` / `rank-refusal.pgn` (and `file-retreat.pgn` / `file-refusal.pgn`) show the alternative Black replies to the same position**
   - **`companion/games/krk-half-illustrated-rank-refusal.pgn`** (line 16, starting at `8/8/8/k7/7R/2K5/8/8 w - - 0 1`, after `1. Rh5+`):
     > `"Here Black steps to a4, on our king's side of the rook's rank, so there is no rank cage now: perform the trap mate. The other replies, Ka6 and Kb6, are on the far side: see game 4."`
   - **`companion/games/krk-half-illustrated-rank-retreat.pgn`** (lines 8 and 16, starting at a different position `8/k7/7R/2K5/8/8/8/8 w - - 0 1`, after `1. Rh7+`):
     > `"Here Black retreats to a8, on the far side of the rook's rank, leaving a rank cage of depth two: resume with 2.R1. The other replies are Kb8, where the same holds, and Ka6, on our king's side: see game 5."`
   - (The exact transposed contradiction occurs between `companion/games/krk-half-illustrated-file-refusal.pgn` at `3R4/8/8/8/8/2K5/8/4k3 w - - 0 1` and `companion/games/krk-half-illustrated-file-retreat.pgn` at `5R2/8/8/8/8/4K3/8/6k1 w - - 0 1`.)

---

## 3. Open Gaps

- **None (`0` open gaps)**. Across all `175,168` legal KRK starting positions and every state reachable under any permitted White move and legal Black reply, the complete material leaves **zero** positions undetermined.
- **Note on why `2.R6` / `2.F6` never hits an undefined king approach square**:
  - In `Definitions` (`method.md` lines 60–61 and 70–71), the **King approach square** is `"defined only when Black's king is on a rank [file] immediately next to the rook's rank [file]"`.
  - Rules `2.R6` (line 220) and `2.F6` (line 250) instruct the player to `"Determine the king approach square anew from Black's king's current position"` without an explicit precondition stating that Black's king is on a rank/file immediately next to the rook's rank/file.
  - However, in every legal White-to-move position with a rank cage where $|r_k - r_R| \ge 2$, Black's king cannot stand on the rook's file $f_R$ (since White's king is on the opposite side of $r_R$ and cannot shield the check, so $f_k = f_R$ would mean Black is already in check on White's turn). Thus $|f_k - f_R| \ge 1$. Whenever $|r_k - r_R| \ge 3$, or $|r_k - r_R| = 2$ with $|f_k - f_R| \ge 2$, rule `2.R1` (`Tighten the rank cage`) always applies; and whenever $|r_k - r_R| = 2$ with $|f_k - f_R| = 1$, rule `2.R2` (`Tightening square attacked`) always applies. Consequently, execution reaches `2.R6` (and by symmetry `2.F6`) *only* when $|r_k - r_R| = 1$ ($|f_k - f_R| = 1$), where the king approach square is always defined.

---

## 4. Undefined or Inconsistent Terms

1. **Board-geometry terms used in `Playing instructions` without formal entries in `Definitions`**:
   - **`corner`** (`Phase zero` entry line 134, `1.3` line 173, `1.4` line 176): used without definition for the four squares `a1`, `h1`, `a8`, `h8`.
   - **`edge` / `off the edge` / `edge square`** (`1.2` line 170): while `Rank cage` (line 45) parenthetically identifies `"the edge rank on Black's king's side (rank 1 or 8)"` and `File cage` (line 49) identifies `"the edge file on Black's king's side (the a-file or h-file)"`, the terms `"off the edge"` and `"edge square"` in `1.2` are not in `Definitions`.
   - **`a knight's move from`** (`King approach` Note line 79, `2.R2` line 201, `2.F2` line 231): relies on standard chess terminology ($\{|f_1 - f_2|, |r_1 - r_2|\} = \{1, 2\}$).
   - **`farthest from Black's king's file [rank]`** (`2.R2`, `2.R3`, `2.R7`, `2.F2`, `2.F3`, `2.F7`, `Trap mate` step 1): relies on 1D coordinate distance to files `a`/`h` or ranks `1`/`8`, whereas `King approach` (lines 66–68 and 75–77) spells out the equivalent half-board split explicitly (`"towards file h if Black's king is on files a-d, or towards file a if Black's king is on files e-h"`).
   - **Three variants for adjacency (`next to`, `immediately next to`, `neighbouring`)**:
     - `Definitions` uses `"next to"` for king adjacency (`"A square next to our king, including diagonally"`, line 32) and `"immediately next to"` for rank/file adjacency (`"on a rank immediately next to the rook's rank"`, line 61) alongside `"neighbouring square"` (line 66).
     - `Playing instructions` uses `"neighbouring file"`, `"neighbouring rank"`, and `"three neighbouring ranks [files]"` (lines 135, 136, 214, 244).

2. **Implicit orthogonal rook line in `"Move the rook to [file/rank]"`**:
   - In `0.1` (steps 1 and 3), `0.2` (steps 1 and 3), `2.R2`–`2.R5`, `2.R7`, `2.F2`–`2.F5`, `2.F7`, and `Trap mate` (steps 1 and 2), the instructions specify only the destination rank or destination file of the rook move (e.g., `"move the rook to the edge file farthest from Black's king's file"`, `"move the rook onto Black's king's rank"`), leaving implicit that the other coordinate remains fixed (as required for a legal rook move).

3. **Inconsistent heading hierarchy and numbering of `### Trap mate`**:
   - In `method.md`, `### Trap mate` (line 257) is formatted at the same `###` heading level as `### Phase zero`, `### Phase one`, and `### Phase two`, with no rule number and no `**Exit state:**` line, even though line 97 refers to `"The numbered steps in 0.1, 0.2 and the trap mate"` and it is a sub-manoeuvre of rules `2.R5` and `2.F5` inside Phase 2 (labelled `2.R5(1)`/`2.R5(2)` and `2.F5(1)`/`2.F5(2)` in the companion).

4. **Terminology divergences between `method.md` and `companion/`**:
   - `"fence"` / `"rook fence"` appears throughout `companion/companion.md` and `companion/games/*.pgn` but never in `method.md`.
   - `"playing direction"` (`method.md` line 187) is called `StartingAxis` in `companion/games/*.pgn`.
   - `"Tightening"` is defined in `method.md` (line 56) as `"Reducing the depth of a half cage"`, whereas `companion/companion.md` uses `"shrinking"` for check-forced retreats (`2.R4`/`2.R5`) and `"tightening"` only for `2.R1`/`2.F1`.

---

## Short Wording Proposals for `method.md`

1. **Define `Edge` and `Corner` under `### Distances and squares`**:
   > **Edge and corner.** The edge files are files a and h; the edge ranks are ranks 1 and 8. An edge square is any square on an edge file or edge rank. The corners are a1, h1, a8 and h8.
2. **Place `Trap mate` inside `### Phase two` and assign explicit step numbers matching the companion**:
   > Demote `### Trap mate` to `#### Trap mate` inside `### Phase two`, and label the steps `2.R5(1)` / `2.R5(2)` under Rank play and `2.F5(1)` / `2.F5(2)` under File play (or state under `How to follow the instructions` that the trap-mate moves carry rule number `2.R5` in rank play and `2.F5` in file play).
3. **Standardize adjacency wording**:
   > Use `"adjacent"` (or `"neighbouring"`) consistently for ranks or files whose coordinates differ by 1.
