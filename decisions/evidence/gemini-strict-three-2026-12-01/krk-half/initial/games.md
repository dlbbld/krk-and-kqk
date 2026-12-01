# Rule-Labelled Sample Games (`games.md`)

Five complete games played from chosen legal KRK starting positions using the frozen independent selector ([selector.py](file:///work/selector.py)) without engine, tablebase, or game-tree lookahead.

## Overview and How Black's Replies Were Chosen

Each game exercises a specific combination of method features required by [prompt.md](file:///work/prompt.md#L101-L105):

| Game | Starting FEN | White Moves | Features Exercised |
| :--- | :--- | :---: | :--- |
| **Game 1** | `k1K5/3R4/8/8/8/8/8/8 w - - 0 1` | 3 | **Phase zero (`0.2`)**, corner opposition, acute **stalemate risk** (`1. Rb7??` would stalemate `ka8`). |
| **Game 2** | `8/1k6/8/1K6/1R6/8/8/8 w - - 0 1` | 11 | **Phase one (`1.2` -> `1.3` -> `1.1`)** with three consecutive **tied choices**, phase transition to **Phase two (`rank`)**, `2.R3` rook evasion, and **`2.R5` -> `2.R5.1` -> `2.R5.2`** mid-board file trap mate. |
| **Game 3** | `k7/8/K7/8/8/8/8/R7 w - - 0 1` | 11 | **Corner-to-corner start (`1.4`)** where `Ka6` blocks `Ra1`, `1.1` -> Phase two (`rank`), `2.R3`, `2.R7` inward waiting move, **corner `h8` stalemate defence**, `2.R4` edge checkmate. |
| **Game 4** | `8/4k3/8/3R4/2K5/8/8/8 w - - 0 1` | 6 | **Tied Phase two direction choice** (both rank and file cages exist initially; `file` chosen), `2.F2` (knight-distance tightening square attacked), **`2.F5` -> `2.F5.1` -> `2.F5.2`** trap mate in file play. |
| **Game 5** | `8/8/8/8/8/3k4/8/1R4K1 w - - 0 1` | 23 | **Long stubborn defence** + **`1.1` unequal-depth tie** (choosing depth-7 rank cage `Rb2` over depth-5 file cage `Re1`), 6-rank squeeze (`Rg3`–`Rg7`), `2.R3`, both `2.R7` branches, `a8` corner stalemate trap, `2.R4` mate. |

### Black Reply Selection Policies (No Engine or Lookahead)
Black's replies were chosen by explicit, deterministic 1-ply local geometric rules (breaking remaining ties lexicographically by UCI):
- **Game 1:** Black has only **1 legal move** on both turns (`1... Ka7`, `2... Ka8`), so Black's play is strictly forced.
- **Games 2 and 3 (Lateral Fleeing & Rook-Harassing Policy):** On each Black turn, prefer in order: (1) capturing White's rook if legal; (2) avoiding stepping into king opposition with White's king; (3) staying off edge ranks (`1, 8`) and edge files (`a, h`) when possible; (4) stepping adjacent to White's rook to force `2.R3`; (5) maximizing Manhattan distance from White's king (fleeing sideways away from White's king, and into the far corner once trapped on an edge).
- **Game 4 (Cage-Escape & Knight-Block Policy):** To test `2.F2` and the `2.F5` trap-mate escape branch in file play, prefer in order: (1) stepping out of or onto the rook's file cage when legal (e.g. `4... Kd8` after `4. Re1+`); (2) avoiding king opposition; (3) placing Black's king a knight's move from the rook with one file between them (`1... Kf6`, triggering `2.F2`); (4) advancing toward rank 8 while resisting retreat toward the `h`-file.
- **Game 5 (Anti-Trap-Mate Stubborn Retreat Policy):** Because fleeing onto files `a, b, g, h` on ranks `2`–`7` allows White to mate early on the side edge via `2.R5` (as seen in Game 2), a stubborn defender must stay on central files `c`–`f` until pushed to rank `8`. Prefer in order: (1) avoiding king opposition; (2) avoiding the `2.R5` trap files `{a, b, g, h}` while on ranks `2`–`7`; (3) minimizing Black's rank (retreating toward rank `8` only when forced by check or zugzwang); (4) on ranks `2`–`7`, harassing the rook (adjacent or knight's move) and maximizing file distance from White's king; on rank `8`, fleeing toward the `a8` corner (`-file`) to pose a stalemate trap.

### State Notation
- `pointer` and `direction` match `MethodMemory.short_label()` in [selector.py](file:///work/selector.py):
  - `Remembered State (Before)` is the memory read by White before choosing the move (`pointer=INITIAL` on move 1).
  - `Remembered State (After)` is the successor memory stored for White's next turn (or `pointer=TERMINAL_MATE_EXPECTED...` when the rule explicitly prescribes checkmate).

---

## Game 1: Phase Zero Rare Corner Start and Stalemate Avoidance (`0.2`)

- **Starting FEN:** `k1K5/3R4/8/8/8/8/8/8 w - - 0 1`
- **Context:** Black's king is in the `a8` corner in horizontal opposition with `Kc8`, and `Rd7` stands on the neighbouring rank (`7`). Naive file-caging (`1. Rb7??`, guarded by `Kc8`) would immediately **stalemate** Black. Phase zero's entry condition intercepts the position and executes the 3-move `0.2` manoeuvre.
- **Black reply policy:** Forced (single legal move on every Black turn).

| Move | FEN Before White Move | Remembered State (Before) | White Move | Selecting Rule | Allowed Candidates | Remembered State (After) | Black Reply |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `k1K5/3R4/8/8/8/8/8/8 w - - 0 1` | `pointer=INITIAL` | `Rd6` (`d7d6`) | `0.2.1` | `Rd6 (d7d6, 0.2.1)` | `pointer=MANOEUVRE_0_2_2` | `Ka7` (`a8a7`) |
| 2 | `2K5/k7/3R4/8/8/8/8/8 w - - 2 2` | `pointer=MANOEUVRE_0_2_2` | `Re6` (`d6e6`) | `0.2.2` | `Re6 (d6e6, 0.2.2)` | `pointer=MANOEUVRE_0_2_3` | `Ka8` (`a7a8`) |
| 3 | `k1K5/8/4R3/8/8/8/8/8 w - - 4 3` | `pointer=MANOEUVRE_0_2_3` | `Ra6#` (`e6a6`) | `0.2.3` | `Ra6# (e6a6, 0.2.3)` | `pointer=TERMINAL_MATE_EXPECTED` | — (checkmate) |

- **Final FEN:** `k1K5/8/R7/8/8/8/8/8 b - - 5 3`
- **Outcome:** `1-0` (checkmate in 3 White moves; compliant with Phase zero `Exit state: checkmate` and `0.2.3` `: mate.`).

---

## Game 2: Phase One Tied Choices (`1.2` -> `1.3` -> `1.1`) into Rank Trap Mate (`2.R5`)

- **Starting FEN:** `8/1k6/8/1K6/1R6/8/8/8 w - - 0 1`
- **Context:** Neither half cage exists (`Kb5` and `kb7` share file `b` above `Rb4`, and `Kb5` blocks `Rb4` from reaching `b6`). White exercises three tied choices in Phase one: choosing `1. Rb1` among three unattacked edge moves in `1.2`, choosing `2. Rh1` between two corners in `1.3`, and choosing `3. Rh6` (depth-3 rank cage) over `3. Rc1` (depth-6 file cage) in `1.1`. In Phase two (`rank` play), Black flees laterally to `h7`, triggering `2.R5` (`9. Ra7+`); when Black steps out of the rank cage (`9... Kh6`), White finishes with the 2-move trap mate (`10. Rb7`, `11. Rh7#`).
- **Black reply policy:** Lateral Fleeing & Rook-Harassing Policy.

| Move | FEN Before White Move | Remembered State (Before) | White Move | Selecting Rule | Allowed Candidates | Remembered State (After) | Black Reply |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `8/1k6/8/1K6/1R6/8/8/8 w - - 0 1` | `pointer=INITIAL` | `Rb1` (`b4b1`) | `1.2` | `Rh4 (b4h4, 1.2); Ra4 (b4a4, 1.2); Rb1 (b4b1, 1.2)` | `pointer=RULE_1_1` | `Kc7` (`b7c7`) |
| 2 | `8/2k5/8/1K6/8/8/8/1R6 w - - 2 2` | `pointer=RULE_1_1` | `Rh1` (`b1h1`) | `1.3` | `Rh1 (b1h1, 1.3); Ra1 (b1a1, 1.3)` | `pointer=RULE_1_1` | `Kd7` (`c7d7`) |
| 3 | `8/3k4/8/1K6/8/8/8/7R w - - 4 3` | `pointer=RULE_1_1` | `Rh6` (`h1h6`) | `1.1` | `Rh6 (h1h6, 1.1); Rc1 (h1c1, 1.1)` | `pointer=PHASE_2` | `Ke7` (`d7e7`) |
| 4 | `8/4k3/7R/1K6/8/8/8/8 w - - 6 4` | `pointer=PHASE_2` | `Kc5` (`b5c5`) | `2.R6` | `Kc5 (b5c5, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kf7` (`e7f7`) |
| 5 | `8/5k2/7R/2K5/8/8/8/8 w - - 8 5` | `pointer=RULE_2_R1, direction=rank` | `Kd5` (`c5d5`) | `2.R6` | `Kd5 (c5d5, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kg7` (`f7g7`) |
| 6 | `8/6k1/7R/3K4/8/8/8/8 w - - 10 6` | `pointer=RULE_2_R1, direction=rank` | `Ra6` (`h6a6`) | `2.R3` | `Ra6 (h6a6, 2.R3)` | `pointer=RULE_2_R1, direction=rank` | `Kf7` (`g7f7`) |
| 7 | `8/5k2/R7/3K4/8/8/8/8 w - - 12 7` | `pointer=RULE_2_R1, direction=rank` | `Ke5` (`d5e5`) | `2.R6` | `Ke5 (d5e5, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kg7` (`f7g7`) |
| 8 | `8/6k1/R7/4K3/8/8/8/8 w - - 14 8` | `pointer=RULE_2_R1, direction=rank` | `Kf5` (`e5f5`) | `2.R6` | `Kf5 (e5f5, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kh7` (`g7h7`) |
| 9 | `8/7k/R7/5K2/8/8/8/8 w - - 16 9` | `pointer=RULE_2_R1, direction=rank` | `Ra7+` (`a6a7`) | `2.R5` | `Ra7+ (a6a7, 2.R5)` | `pointer=POST_2_R5, direction=rank` | `Kh6` (`h7h6`) |
| 10 | `8/R7/7k/5K2/8/8/8/8 w - - 18 10` | `pointer=POST_2_R5, direction=rank` | `Rb7` (`a7b7`) | `2.R5.1` | `Rb7 (a7b7, 2.R5.1)` | `pointer=MANOEUVRE_2_R5_2, direction=rank` | `Kh5` (`h6h5`) |
| 11 | `8/1R6/8/5K1k/8/8/8/8 w - - 20 11` | `pointer=MANOEUVRE_2_R5_2, direction=rank` | `Rh7#` (`b7h7`) | `2.R5.2` | `Rh7# (b7h7, 2.R5.2)` | `pointer=TERMINAL_MATE_EXPECTED, direction=rank` | — (checkmate) |

- **Final FEN:** `8/7R/8/5K1k/8/8/8/8 b - - 21 11`
- **Outcome:** `1-0` (checkmate in 11 White moves; compliant with `2.R5.2` `: mate.`).

---

## Game 3: Corner-to-Corner Start (`1.4`) and `h8` Corner Stalemate Defence

- **Starting FEN:** `k7/8/K7/8/8/8/8/R7 w - - 0 1`
- **Context:** Although `ka8` is in a corner in opposition with `Ka6`, Phase zero does **not** enter because `Ra1` stands on file `a` rather than neighbouring file `b`. In Phase one, `Ka6` blocks `Ra1` from reaching `a7`, and `Ra1` is already in a corner, exercising rule `1.4` (`1. Rh1`). Black then flees across the entire back rank to `h8`, testing `2.R3`, `2.R7` (inward waiting move `Rb7`), and corner stalemate avoidance (`10. Kg6` leaves `g8` open rather than stalemating `kh8`).
- **Black reply policy:** Lateral Fleeing & Rook-Harassing Policy.

| Move | FEN Before White Move | Remembered State (Before) | White Move | Selecting Rule | Allowed Candidates | Remembered State (After) | Black Reply |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `k7/8/K7/8/8/8/8/R7 w - - 0 1` | `pointer=INITIAL` | `Rh1` (`a1h1`) | `1.4` | `Rh1 (a1h1, 1.4)` | `pointer=RULE_1_1` | `Kb8` (`a8b8`) |
| 2 | `1k6/8/K7/8/8/8/8/7R w - - 2 2` | `pointer=RULE_1_1` | `Rh7` (`h1h7`) | `1.1` | `Rh7 (h1h7, 1.1)` | `pointer=PHASE_2` | `Kc8` (`b8c8`) |
| 3 | `2k5/7R/K7/8/8/8/8/8 w - - 4 3` | `pointer=PHASE_2` | `Kb6` (`a6b6`) | `2.R6` | `Kb6 (a6b6, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kd8` (`c8d8`) |
| 4 | `3k4/7R/1K6/8/8/8/8/8 w - - 6 4` | `pointer=RULE_2_R1, direction=rank` | `Kc6` (`b6c6`) | `2.R6` | `Kc6 (b6c6, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Ke8` (`d8e8`) |
| 5 | `4k3/7R/2K5/8/8/8/8/8 w - - 8 5` | `pointer=RULE_2_R1, direction=rank` | `Kd6` (`c6d6`) | `2.R6` | `Kd6 (c6d6, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kf8` (`e8f8`) |
| 6 | `5k2/7R/3K4/8/8/8/8/8 w - - 10 6` | `pointer=RULE_2_R1, direction=rank` | `Ke6` (`d6e6`) | `2.R6` | `Ke6 (d6e6, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kg8` (`f8g8`) |
| 7 | `6k1/7R/4K3/8/8/8/8/8 w - - 12 7` | `pointer=RULE_2_R1, direction=rank` | `Ra7` (`h7a7`) | `2.R3` | `Ra7 (h7a7, 2.R3)` | `pointer=RULE_2_R1, direction=rank` | `Kf8` (`g8f8`) |
| 8 | `5k2/R7/4K3/8/8/8/8/8 w - - 14 8` | `pointer=RULE_2_R1, direction=rank` | `Rb7` (`a7b7`) | `2.R7` | `Rb7 (a7b7, 2.R7)` | `pointer=RULE_2_R1, direction=rank` | `Kg8` (`f8g8`) |
| 9 | `6k1/1R6/4K3/8/8/8/8/8 w - - 16 9` | `pointer=RULE_2_R1, direction=rank` | `Kf6` (`e6f6`) | `2.R6` | `Kf6 (e6f6, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kh8` (`g8h8`) |
| 10 | `7k/1R6/5K2/8/8/8/8/8 w - - 18 10` | `pointer=RULE_2_R1, direction=rank` | `Kg6` (`f6g6`) | `2.R6` | `Kg6 (f6g6, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kg8` (`h8g8`) |
| 11 | `6k1/1R6/6K1/8/8/8/8/8 w - - 20 11` | `pointer=RULE_2_R1, direction=rank` | `Rb8#` (`b7b8`) | `2.R4` | `Rb8# (b7b8, 2.R4)` | `pointer=TERMINAL_MATE_EXPECTED, direction=rank` | — (checkmate) |

- **Final FEN:** `1R4k1/8/6K1/8/8/8/8/8 b - - 21 11`
- **Outcome:** `1-0` (checkmate in 11 White moves; compliant with `2.R4` check on rank 8).

---

## Game 4: Tied Phase Two Direction Selection into File Play (`2.F2` and `2.F5` Trap Mate)

- **Starting FEN:** `8/4k3/8/3R4/2K5/8/8/8 w - - 0 1`
- **Context:** Both a rank cage (`4 < 5 < 7`) and a file cage (`c < d < e`) already exist on move 1, so Phase zero and Phase one are skipped and Phase two's `Select rank or file` allows a tied direction choice between `1. Ra5` (`2.R2`, `direction=rank`) and `1. Kc5` (`2.F6`, `direction=file`). White chooses `file` play (`1. Kc5`). Black steps to `f6` (a knight's move from `Rd5` with file `e` between them, exercising `2.F2`: `2. Rd1`), then retreats to `e7`–`e8`, where `2.F5` (`4. Re1+`) triggers the 2-move trap mate in file play (`5. Re2`, `6. Re8#`) once Black escapes the file cage via `4... Kd8`.
- **Black reply policy:** Cage-Escape & Knight-Block Policy.

| Move | FEN Before White Move | Remembered State (Before) | White Move | Selecting Rule | Allowed Candidates | Remembered State (After) | Black Reply |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `8/4k3/8/3R4/2K5/8/8/8 w - - 0 1` | `pointer=INITIAL` | `Kc5` (`c4c5`) | `2.F6` | `Ra5 (d5a5, 2.R2); Kc5 (c4c5, 2.F6)` | `pointer=RULE_2_F1, direction=file` | `Kf6` (`e7f6`) |
| 2 | `8/8/5k2/2KR4/8/8/8/8 w - - 2 2` | `pointer=RULE_2_F1, direction=file` | `Rd1` (`d5d1`) | `2.F2` | `Rd1 (d5d1, 2.F2)` | `pointer=RULE_2_F1, direction=file` | `Ke7` (`f6e7`) |
| 3 | `8/4k3/8/2K5/8/8/8/3R4 w - - 4 3` | `pointer=RULE_2_F1, direction=file` | `Kc6` (`c5c6`) | `2.F6` | `Kc6 (c5c6, 2.F6)` | `pointer=RULE_2_F1, direction=file` | `Ke8` (`e7e8`) |
| 4 | `4k3/8/2K5/8/8/8/8/3R4 w - - 6 4` | `pointer=RULE_2_F1, direction=file` | `Re1+` (`d1e1`) | `2.F5` | `Re1+ (d1e1, 2.F5)` | `pointer=POST_2_F5, direction=file` | `Kd8` (`e8d8`) |
| 5 | `3k4/8/2K5/8/8/8/8/4R3 w - - 8 5` | `pointer=POST_2_F5, direction=file` | `Re2` (`e1e2`) | `2.F5.1` | `Re2 (e1e2, 2.F5.1)` | `pointer=MANOEUVRE_2_F5_2, direction=file` | `Kc8` (`d8c8`) |
| 6 | `2k5/8/2K5/8/8/8/4R3/8 w - - 10 6` | `pointer=MANOEUVRE_2_F5_2, direction=file` | `Re8#` (`e2e8`) | `2.F5.2` | `Re8# (e2e8, 2.F5.2)` | `pointer=TERMINAL_MATE_EXPECTED, direction=file` | — (checkmate) |

- **Final FEN:** `2k1R3/8/2K5/8/8/8/8/8 b - - 11 6`
- **Outcome:** `1-0` (checkmate in 6 White moves; compliant with `2.F5.2` `: mate.`).

---

## Game 5: Long Stubborn Central Defence and Unequal-Depth Tie (`1.1`)

- **Starting FEN:** `8/8/8/8/8/3k4/8/1R4K1 w - - 0 1`
- **Context:** No half cage exists on move 1 (`Kg1` and `Rb1` share rank `1`, and `kd3` and `Kg1` both lie to the right of file `b`). Rule `1.1` offers a tied choice of **unequal depths**: `1. Rb2` (smallest rank cage, depth `7`: ranks `2`–`8`) or `1. Re1` (smallest file cage, depth `5`: files `a`–`e`). White chooses the deeper rank cage `1. Rb2` (*"even when their depths differ"*). Black then plays stubborn central resistance across ranks `3`–`8`, avoiding both opposition and the `a/b/g/h` trap-mate files on interior ranks, attacking the rook (`2. Rh2`), forcing both inward (`5. Rg2`) and to-edge (`21. Rh7`) `2.R7` waiting moves, retreating one rank at a time (`Rg3` -> `Rg4` -> `Rg5` -> `Rg6` -> `Rg7`), and finally hiding in the `a8` corner (`19... Ka8`, `21... Ka8`) before being forced into opposition on `b8` (`23. Rh8#`).
- **Black reply policy:** Anti-Trap-Mate Stubborn Retreat Policy.

| Move | FEN Before White Move | Remembered State (Before) | White Move | Selecting Rule | Allowed Candidates | Remembered State (After) | Black Reply |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `8/8/8/8/8/3k4/8/1R4K1 w - - 0 1` | `pointer=INITIAL` | `Rb2` (`b1b2`) | `1.1` | `Rb2 (b1b2, 1.1); Re1 (b1e1, 1.1)` | `pointer=PHASE_2` | `Kc3` (`d3c3`) |
| 2 | `8/8/8/8/8/2k5/1R6/6K1 w - - 2 2` | `pointer=PHASE_2` | `Rh2` (`b2h2`) | `2.R3` | `Rh2 (b2h2, 2.R3)` | `pointer=RULE_2_R1, direction=rank` | `Kd3` (`c3d3`) |
| 3 | `8/8/8/8/8/3k4/7R/6K1 w - - 4 3` | `pointer=RULE_2_R1, direction=rank` | `Kf1` (`g1f1`) | `2.R6` | `Kf1 (g1f1, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc3` (`d3c3`) |
| 4 | `8/8/8/8/8/2k5/7R/5K2 w - - 6 4` | `pointer=RULE_2_R1, direction=rank` | `Ke1` (`f1e1`) | `2.R6` | `Ke1 (f1e1, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kd3` (`c3d3`) |
| 5 | `8/8/8/8/8/3k4/7R/4K3 w - - 8 5` | `pointer=RULE_2_R1, direction=rank` | `Rg2` (`h2g2`) | `2.R7` | `Rg2 (h2g2, 2.R7)` | `pointer=RULE_2_R1, direction=rank` | `Kc3` (`d3c3`) |
| 6 | `8/8/8/8/8/2k5/6R1/4K3 w - - 10 6` | `pointer=RULE_2_R1, direction=rank` | `Kd1` (`e1d1`) | `2.R6` | `Kd1 (e1d1, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc4` (`c3c4`) |
| 7 | `8/8/8/8/2k5/8/6R1/3K4 w - - 12 7` | `pointer=RULE_2_R1, direction=rank` | `Rg3` (`g2g3`) | `2.R1` | `Rg3 (g2g3, 2.R1)` | `pointer=RULE_2_R1, direction=rank` | `Kd4` (`c4d4`) |
| 8 | `8/8/8/8/3k4/6R1/8/3K4 w - - 14 8` | `pointer=RULE_2_R1, direction=rank` | `Ke2` (`d1e2`) | `2.R6` | `Ke2 (d1e2, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc4` (`d4c4`) |
| 9 | `8/8/8/8/2k5/6R1/4K3/8 w - - 16 9` | `pointer=RULE_2_R1, direction=rank` | `Kd2` (`e2d2`) | `2.R6` | `Kd2 (e2d2, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc5` (`c4c5`) |
| 10 | `8/8/8/2k5/8/6R1/3K4/8 w - - 18 10` | `pointer=RULE_2_R1, direction=rank` | `Rg4` (`g3g4`) | `2.R1` | `Rg4 (g3g4, 2.R1)` | `pointer=RULE_2_R1, direction=rank` | `Kd5` (`c5d5`) |
| 11 | `8/8/8/3k4/6R1/8/3K4/8 w - - 20 11` | `pointer=RULE_2_R1, direction=rank` | `Ke3` (`d2e3`) | `2.R6` | `Ke3 (d2e3, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc5` (`d5c5`) |
| 12 | `8/8/8/2k5/6R1/4K3/8/8 w - - 22 12` | `pointer=RULE_2_R1, direction=rank` | `Kd3` (`e3d3`) | `2.R6` | `Kd3 (e3d3, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc6` (`c5c6`) |
| 13 | `8/8/2k5/8/6R1/3K4/8/8 w - - 24 13` | `pointer=RULE_2_R1, direction=rank` | `Rg5` (`g4g5`) | `2.R1` | `Rg5 (g4g5, 2.R1)` | `pointer=RULE_2_R1, direction=rank` | `Kd6` (`c6d6`) |
| 14 | `8/8/3k4/6R1/8/3K4/8/8 w - - 26 14` | `pointer=RULE_2_R1, direction=rank` | `Ke4` (`d3e4`) | `2.R6` | `Ke4 (d3e4, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc6` (`d6c6`) |
| 15 | `8/8/2k5/6R1/4K3/8/8/8 w - - 28 15` | `pointer=RULE_2_R1, direction=rank` | `Kd4` (`e4d4`) | `2.R6` | `Kd4 (e4d4, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc7` (`c6c7`) |
| 16 | `8/2k5/8/6R1/3K4/8/8/8 w - - 30 16` | `pointer=RULE_2_R1, direction=rank` | `Rg6` (`g5g6`) | `2.R1` | `Rg6 (g5g6, 2.R1)` | `pointer=RULE_2_R1, direction=rank` | `Kd7` (`c7d7`) |
| 17 | `8/3k4/6R1/8/3K4/8/8/8 w - - 32 17` | `pointer=RULE_2_R1, direction=rank` | `Ke5` (`d4e5`) | `2.R6` | `Ke5 (d4e5, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kc7` (`d7c7`) |
| 18 | `8/2k5/6R1/4K3/8/8/8/8 w - - 34 18` | `pointer=RULE_2_R1, direction=rank` | `Kd5` (`e5d5`) | `2.R6` | `Kd5 (e5d5, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kb8` (`c7b8`) |
| 19 | `1k6/8/6R1/3K4/8/8/8/8 w - - 36 19` | `pointer=RULE_2_R1, direction=rank` | `Rg7` (`g6g7`) | `2.R1` | `Rg7 (g6g7, 2.R1)` | `pointer=RULE_2_R1, direction=rank` | `Ka8` (`b8a8`) |
| 20 | `k7/6R1/8/3K4/8/8/8/8 w - - 38 20` | `pointer=RULE_2_R1, direction=rank` | `Kc6` (`d5c6`) | `2.R6` | `Kc6 (d5c6, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kb8` (`a8b8`) |
| 21 | `1k6/6R1/2K5/8/8/8/8/8 w - - 40 21` | `pointer=RULE_2_R1, direction=rank` | `Rh7` (`g7h7`) | `2.R7` | `Rh7 (g7h7, 2.R7)` | `pointer=RULE_2_R1, direction=rank` | `Ka8` (`b8a8`) |
| 22 | `k7/7R/2K5/8/8/8/8/8 w - - 42 22` | `pointer=RULE_2_R1, direction=rank` | `Kb6` (`c6b6`) | `2.R6` | `Kb6 (c6b6, 2.R6)` | `pointer=RULE_2_R1, direction=rank` | `Kb8` (`a8b8`) |
| 23 | `1k6/7R/1K6/8/8/8/8/8 w - - 44 23` | `pointer=RULE_2_R1, direction=rank` | `Rh8#` (`h7h8`) | `2.R4` | `Rh8# (h7h8, 2.R4)` | `pointer=TERMINAL_MATE_EXPECTED, direction=rank` | — (checkmate) |

- **Final FEN:** `1k5R/8/1K6/8/8/8/8/8 b - - 45 23`
- **Outcome:** `1-0` (checkmate in 23 White moves; compliant with `2.R4` check on rank 8).

---

## Summary of Game Checks and Compliance on Sample Games

- **Chess outcome:** All 5 sample games (54 total White moves) end in legal checkmate within 23 White moves (`3`, `11`, `11`, `6`, and `23` moves respectively).
- **Instruction compliance on these 5 games:** Zero `InstructionGap` failures, zero `(*)` multiplicity violations, and zero `DEEP RED` continuation/termination mismatches occurred along the 5 played sample lines. (Per [prompt.md](file:///work/prompt.md#L59-L67), this checks only the 5 chosen lines above and makes **no** claim over all KRK starting positions or alternative reply trees.)
- **Reproducible replay verification (`/work/run-games.sh`):**
  - **Command:** `/work/run-games.sh` (bash, `cwd` `/work`, default input `/work/games.md`).
  - **Exit status recorded:** `0` (`SUMMARY: OK — verified 5 games (54 White moves) in /work/games.md against python-chess and frozen selector.py.`).
  - **What it checks:** Parses each `## Game N:` Markdown section and table directly from `games.md`; verifies the starting FEN, every pre-move FEN, pre-move and post-move `MethodMemory`, allowed candidate list, chosen White move (SAN + UCI), selecting rule, `(*)` multiplicity and `DEEP RED` compliance flags, legality and SAN of every Black reply, final FEN, and terminal checkmate status; if any game stops at an `InstructionGap`, prints `[GAP] ... rule=<rule> reason=<reason> fen=<fen>` and exits with status `2`.
  - **Limitations:**
    1. Verifies only the written sample lines in `games.md` (single chosen White candidate and single chosen Black reply per turn), not unplayed branches or the full KRK state space.
    2. Relies on the 8-column Markdown table grammar used in `games.md` (`Move | FEN Before White Move | Remembered State (Before) | White Move | Selecting Rule | Allowed Candidates | Remembered State (After) | Black Reply`).
    3. Tests consistency between `games.md`, `python-chess` legality, and the frozen [selector.py](file:///work/selector.py); any interpretive assumption shared by `reading.md` and `selector.py` is not independently re-derived by `run-games.sh`.
