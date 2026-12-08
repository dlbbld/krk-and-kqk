# Sample Complete Games: KRK Half-Board

Five complete games were played from hand-chosen starting positions using `selector.py` for White and deterministic single-ply geometric heuristics (no chess engine, tablebase, or game-tree search) for Black.

## How Black's replies were chosen

Each Black reply was selected strictly from `board.legal_moves` in the current position using local square coordinates only:

1. **Forced replies (Game 1):** Only one legal Black move exists on each turn.
2. **Tenacious barrier heuristic (Game 5, and Game 2 except on the `e`-file check where Black enters the trap):** Lexicographically minimizes `(steps_into_opposition, breaks_cage_when_checked, -attacks_rook, distance_to_rook_line, manhattan_distance_to_board_centre, uci)`. In Game 2, once checked on file `e` (move 8), Black chooses the cage-breaking move `e8d8` so both branches of `2.F5` are demonstrated.
3. **Trap-testing heuristic (Game 3):** Avoids opposition, prefers stepping to a knight's-move square with one rank between Black's king and the rook (to trigger `2.R2`), and when checked by `2.R5` prefers stepping onto the rook's previous rank so the rank cage disappears (to trigger the `2.R5` trap-mate manoeuvre).
4. **Central-resistance heuristic (Game 4):** Avoids opposition, preserves the half cage if checked, attacks the rook whenever legal, and otherwise maximizes `min(file, 7 - file, rank, 7 - rank)` to resist edge confinement as long as possible.

## Overview of exercised features

| Game | Start FEN | White moves | Features exercised |
| ---: | --- | ---: | --- |
| 1 | `k7/8/K7/8/8/8/8/1R6 w - - 0 1` | 3 | Phase zero (`0.1` steps 1–3), corner & edge reversal (`c1c2`), stalemate risk (`b1b7` avoided) |
| 2 | `k7/8/K7/8/8/8/R7/8 w - - 0 1` | 10 | Phase one corner sequence (`1.3` -> `1.4` -> `1.1`) -> Phase two file play, `2.F5` both branches (cage kept & trap mate `2.F5.1` inward + `2.F5.2`), corner stalemate risk |
| 3 | `7K/8/4k3/8/8/8/7R/8 w - - 0 1` | 11 | Tied `1.1` choice with differing depths (`h2h7` depth 7 vs `h2f2` depth 6), phase change, `2.R2`, `2.R6`, `2.R7`, `2.R5` trap mate (`2.R5.1` + `2.R5.2`) |
| 4 | `4K3/8/3k4/8/2R5/8/8/8 w - - 0 1` | 26 | Off-edge 4-way tied choice (`1.2`) -> `1.1` -> long Rank Play defence (`2.R1`, `2.R3`, `2.R6`, `2.R7` far-edge & inward, `2.R4` mate) |
| 5 | `8/8/8/8/3k4/8/1R6/K7 w - - 0 1` | 18 | Direct Phase two start, tied direction choice (`2.R1` vs `2.F1`), tenacious File Play (`2.F1`, `2.F3`, `2.F6`, `2.F7`, `2.F5` retreats, `2.F4` mate) |

---

## Game 1: Phase zero rare corner start, edge boundary, and stalemate avoidance (`0.1`)

White has `Ka6, Rb1` against `Ka8`. Black stands in corner `a8`, the kings stand in file opposition (`a6`/`a8`), and the rook stands on the neighbouring `b`-file (`b1`), entering **Phase zero** (`0.1`). Playing `b1b7` would stalemate Black; instead `0.1` step 1 moves to `c1`, step 2 reverses to `c2` because stepping farther from rank 8 would leave the board from rank 1, and step 3 delivers checkmate on `c8`.

- **Starting FEN:** `k7/8/K7/8/8/8/8/1R6 w - - 0 1`
- **White tie-breaking:** Unique move (`*`) on all three steps of `0.1`.
- **Black reply rule:** Forced legal replies (`a8b8` on move 1, `b8a8` on move 2).

| Move | FEN before White move | Remembered state (`memory`) | Permitted candidates | Chosen White move | Selecting rule | Black reply | Next `memory` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `k7/8/K7/8/8/8/8/1R6 w - - 0 1` | `None` | `b1c1` [0.1 (step 1)] | `b1c1` (Rc1) | `0.1` (step `1`) | `a8b8` (Kb8) | `('manoeuvre', '0.1', 2)` |
| 2 | `1k6/8/K7/8/8/8/8/2R5 w - - 2 2` | `('manoeuvre', '0.1', 2)` | `c1c2` [0.1 (step 2)] | `c1c2` (Rc2) | `0.1` (step `2`) | `b8a8` (Ka8) | `('manoeuvre', '0.1', 3)` |
| 3 | `k7/8/K7/8/8/8/2R5/8 w - - 4 3` | `('manoeuvre', '0.1', 3)` | `c2c8` [0.1 (step 3)] | `c2c8` (Rc8#) | `0.1` (step `3`) | — *(checkmate)* | — |

- **Final checkmate FEN:** `k1R5/8/K7/8/8/8/8/8 b - - 5 3`
- **Move list:** `1. Rc1 Kb8 2. Rc2 Ka8 3. Rc8#`

---

## Game 2: Corner escape (`1.3` -> `1.4` -> `1.1`) into file play and trap mate (`2.F5`)

White has `Ka6, Ra2` against `Ka8`. Because the rook stands on file `a` rather than neighbouring file `b`, **Phase zero** is skipped and **Phase one** is entered. `Ka6` blocks `a2a7`, so `1.3` moves to corner `a1`, `1.4` moves to corner `h1`, and `1.1` builds a depth-2 file cage (`h1b1`), transitioning to **Phase two** file play. Moves 4 and 6 exercise `2.F5` where Black preserves the file cage (`continue with 2.F1`), while on move 8 Black plays `e8d8`, destroying the file cage and triggering **Trap mate in file play (`2.F5` steps 1 and 2)**, including the inward waiting move `e1e2`.

- **Starting FEN:** `k7/8/K7/8/8/8/R7/8 w - - 0 1`
- **White tie-breaking:** Single permitted move on each turn.
- **Black reply rule:** Tenacious barrier heuristic, keeping the file cage on the first two `2.F5` checks (`c8d7`, `d8e7`) and stepping back onto file `d` (`e8d8`) once checked on file `e` so both branches of `2.F5` are exercised.

| Move | FEN before White move | Remembered state (`memory`) | Permitted candidates | Chosen White move | Selecting rule | Black reply | Next `memory` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `k7/8/K7/8/8/8/R7/8 w - - 0 1` | `None` | `a2a1` [1.3] | `a2a1` (Ra1) | `1.3` | `a8b8` (Kb8) | `('rule', '1.1')` |
| 2 | `1k6/8/K7/8/8/8/8/R7 w - - 2 2` | `('rule', '1.1')` | `a1h1` [1.4] | `a1h1` (Rh1) | `1.4` | `b8c7` (Kc7) | `('rule', '1.1')` |
| 3 | `8/2k5/K7/8/8/8/8/7R w - - 4 3` | `('rule', '1.1')` | `h1b1` [1.1] | `h1b1` (Rb1) | `1.1` | `c7c8` (Kc8) | `('phase', 2)` |
| 4 | `2k5/8/K7/8/8/8/8/1R6 w - - 6 4` | `('phase', 2)` | `b1c1` [2.F5] | `b1c1` (Rc1+) | `2.F5` | `c8d7` (Kd7) | `('rule', '2.F1')` |
| 5 | `8/3k4/K7/8/8/8/8/2R5 w - - 8 5` | `('rule', '2.F1')` | `a6b6` [2.F6] | `a6b6` (Kb6) | `2.F6` | `d7d8` (Kd8) | `('rule', '2.F1')` |
| 6 | `3k4/8/1K6/8/8/8/8/2R5 w - - 10 6` | `('rule', '2.F1')` | `c1d1` [2.F5] | `c1d1` (Rd1+) | `2.F5` | `d8e7` (Ke7) | `('rule', '2.F1')` |
| 7 | `8/4k3/1K6/8/8/8/8/3R4 w - - 12 7` | `('rule', '2.F1')` | `b6c6` [2.F6] | `b6c6` (Kc6) | `2.F6` | `e7e8` (Ke8) | `('rule', '2.F1')` |
| 8 | `4k3/8/2K5/8/8/8/8/3R4 w - - 14 8` | `('rule', '2.F1')` | `d1e1` [2.F5] | `d1e1` (Re1+) | `2.F5` | `e8d8` (Kd8) | `('manoeuvre', '2.F5', 1)` |
| 9 | `3k4/8/2K5/8/8/8/8/4R3 w - - 16 9` | `('manoeuvre', '2.F5', 1)` | `e1e2` [2.F5 (step 1)] | `e1e2` (Re2) | `2.F5` (step `1`) | `d8c8` (Kc8) | `('manoeuvre', '2.F5', 2)` |
| 10 | `2k5/8/2K5/8/8/8/4R3/8 w - - 18 10` | `('manoeuvre', '2.F5', 2)` | `e2e8` [2.F5 (step 2)] | `e2e8` (Re8#) | `2.F5` (step `2`) | — *(checkmate)* | — |

- **Final checkmate FEN:** `2k1R3/8/2K5/8/8/8/8/8 b - - 19 10`
- **Move list:** `1. Ra1 Kb8 2. Rh1 Kc7 3. Rb1 Kc8 4. Rc1+ Kd7 5. Kb6 Kd8 6. Rd1+ Ke7 7. Kc6 Ke8 8. Re1+ Kd8 9. Re2 Kc8 10. Re8#`

---

## Game 3: Differing-depth tied choice in `1.1`, knight-attacked tightening square (`2.R2`), and rank trap mate (`2.R5`)

White has `Kh8, Rh2` against `Ke6` (no half cage). In **Phase one**, `1.1` permits a tied choice between `h2h7` (smallest safe rank cage, depth 7: ranks 1-7) and `h2f2` (smallest safe file cage, depth 6: files a-f), exercising `even when their depths differ`. Choosing `h2h7` transitions to **Phase two** rank play and exercises `2.R6`, `2.R2` (`h7a7`), `2.R7`, `2.R5` check (`h7h6+`), and **Trap mate in rank play (`2.R5` steps 1 and 2)**.

- **Starting FEN:** `7K/8/4k3/8/8/8/7R/8 w - - 0 1`
- **White tie-breaking:** Chooses the first option `h2h7` (depth-7 rank cage) from the tied `1.1` pair `h2h7` and `h2f2`.
- **Black reply rule:** Trap-testing defender: avoids opposition, steps to a knight-distance square with one rank between Black king and rook (`f6g5`) to test `2.R2`, and when checked by `2.R5` steps onto rank 7 (`a6a7`) to test the `2.R5` trap-mate manoeuvre.

| Move | FEN before White move | Remembered state (`memory`) | Permitted candidates | Chosen White move | Selecting rule | Black reply | Next `memory` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `7K/8/4k3/8/8/8/7R/8 w - - 0 1` | `None` | `h2h7` [1.1], `h2f2` [1.1] | `h2h7` (Rh7) | `1.1` | `e6f6` (Kf6) | `('phase', 2)` |
| 2 | `7K/7R/5k2/8/8/8/8/8 w - - 2 2` | `('phase', 2)` | `h8g8` [2.R6] | `h8g8` (Kg8) | `2.R6` | `f6g5` (Kg5) | `('rule', '2.R1')` |
| 3 | `6K1/7R/8/6k1/8/8/8/8 w - - 4 3` | `('rule', '2.R1')` | `h7a7` [2.R2] | `h7a7` (Ra7) | `2.R2` | `g5f6` (Kf6) | `('rule', '2.R1')` |
| 4 | `6K1/R7/5k2/8/8/8/8/8 w - - 6 4` | `('rule', '2.R1')` | `g8f8` [2.R6] | `g8f8` (Kf8) | `2.R6` | `f6e6` (Ke6) | `('rule', '2.R1')` |
| 5 | `5K2/R7/4k3/8/8/8/8/8 w - - 8 5` | `('rule', '2.R1')` | `f8e8` [2.R6] | `f8e8` (Ke8) | `2.R6` | `e6d6` (Kd6) | `('rule', '2.R1')` |
| 6 | `4K3/R7/3k4/8/8/8/8/8 w - - 10 6` | `('rule', '2.R1')` | `a7h7` [2.R7] | `a7h7` (Rh7) | `2.R7` | `d6c6` (Kc6) | `('rule', '2.R1')` |
| 7 | `4K3/7R/2k5/8/8/8/8/8 w - - 12 7` | `('rule', '2.R1')` | `e8d8` [2.R6] | `e8d8` (Kd8) | `2.R6` | `c6b6` (Kb6) | `('rule', '2.R1')` |
| 8 | `3K4/7R/1k6/8/8/8/8/8 w - - 14 8` | `('rule', '2.R1')` | `d8c8` [2.R6] | `d8c8` (Kc8) | `2.R6` | `b6a6` (Ka6) | `('rule', '2.R1')` |
| 9 | `2K5/7R/k7/8/8/8/8/8 w - - 16 9` | `('rule', '2.R1')` | `h7h6` [2.R5] | `h7h6` (Rh6+) | `2.R5` | `a6a7` (Ka7) | `('manoeuvre', '2.R5', 1)` |
| 10 | `2K5/k7/7R/8/8/8/8/8 w - - 18 10` | `('manoeuvre', '2.R5', 1)` | `h6g6` [2.R5 (step 1)] | `h6g6` (Rg6) | `2.R5` (step `1`) | `a7a8` (Ka8) | `('manoeuvre', '2.R5', 2)` |
| 11 | `k1K5/8/6R1/8/8/8/8/8 w - - 20 11` | `('manoeuvre', '2.R5', 2)` | `g6a6` [2.R5 (step 2)] | `g6a6` (Ra6#) | `2.R5` (step `2`) | — *(checkmate)* | — |

- **Final checkmate FEN:** `k1K5/8/R7/8/8/8/8/8 b - - 21 11`
- **Move list:** `1. Rh7 Kf6 2. Kg8 Kg5 3. Ra7 Kf6 4. Kf8 Ke6 5. Ke8 Kd6 6. Rh7 Kc6 7. Kd8 Kb6 8. Kc8 Ka6 9. Rh6+ Ka7 10. Rg6 Ka8 11. Ra6#`

---

## Game 4: Long central defence from off-edge rook (`1.2` 4-way tie -> `1.1` -> 26-move Rank Play)

White has `Ke8, Rc4` against `Kd6`. Neither cage exists, and `1.1` cannot form a safe half cage because `c4c7` is attacked by `Kd6` without being guarded by `Ke8` and files `d`/`e` are adjacent. `1.2` supplies four tied edge moves; after `1. Rc8 Kd5 2. Rc7`, `1.1` builds a depth-7 rank cage and Black resists for 26 White moves across `2.R1`, `2.R3`, `2.R6`, `2.R7` (both far-edge and inward), and `2.R4`.

- **Starting FEN:** `4K3/8/3k4/8/2R5/8/8/8 w - - 0 1`
- **White tie-breaking:** Chooses the first permitted move (`c4c8`) from the 4-way `1.2` tie (`c4c8`, `c4h4`, `c4a4`, `c4c1`).
- **Black reply rule:** Central-resistance heuristic: avoids opposition, preserves the half cage when checked, attacks White rook whenever adjacent, and otherwise maximizes distance from the board edges (`min(file, 7-file, rank, 7-rank)`), breaking ties by proximity to `(3.5, 3.5)` then UCI.

| Move | FEN before White move | Remembered state (`memory`) | Permitted candidates | Chosen White move | Selecting rule | Black reply | Next `memory` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `4K3/8/3k4/8/2R5/8/8/8 w - - 0 1` | `None` | `c4c8` [1.2], `c4h4` [1.2], `c4a4` [1.2], `c4c1` [1.2] | `c4c8` (Rc8) | `1.2` | `d6d5` (Kd5) | `('rule', '1.1')` |
| 2 | `2R1K3/8/8/3k4/8/8/8/8 w - - 2 2` | `('rule', '1.1')` | `c8c7` [1.1] | `c8c7` (Rc7) | `1.1` | `d5d6` (Kd6) | `('phase', 2)` |
| 3 | `4K3/2R5/3k4/8/8/8/8/8 w - - 4 3` | `('phase', 2)` | `c7h7` [2.R3] | `c7h7` (Rh7) | `2.R3` | `d6d5` (Kd5) | `('rule', '2.R1')` |
| 4 | `4K3/7R/8/3k4/8/8/8/8 w - - 6 4` | `('rule', '2.R1')` | `h7h6` [2.R1] | `h7h6` (Rh6) | `2.R1` | `d5d4` (Kd4) | `('rule', '2.R1')` |
| 5 | `4K3/8/7R/8/3k4/8/8/8 w - - 8 5` | `('rule', '2.R1')` | `h6h5` [2.R1] | `h6h5` (Rh5) | `2.R1` | `d4e4` (Ke4) | `('rule', '2.R1')` |
| 6 | `4K3/8/8/7R/4k3/8/8/8 w - - 10 6` | `('rule', '2.R1')` | `e8d7` [2.R6] | `e8d7` (Kd7) | `2.R6` | `e4d4` (Kd4) | `('rule', '2.R1')` |
| 7 | `8/3K4/8/7R/3k4/8/8/8 w - - 12 7` | `('rule', '2.R1')` | `d7e6` [2.R6] | `d7e6` (Ke6) | `2.R6` | `d4c4` (Kc4) | `('rule', '2.R1')` |
| 8 | `8/8/4K3/7R/2k5/8/8/8 w - - 14 8` | `('rule', '2.R1')` | `e6d6` [2.R6] | `e6d6` (Kd6) | `2.R6` | `c4d3` (Kd3) | `('rule', '2.R1')` |
| 9 | `8/8/3K4/7R/8/3k4/8/8 w - - 16 9` | `('rule', '2.R1')` | `h5h4` [2.R1] | `h5h4` (Rh4) | `2.R1` | `d3e3` (Ke3) | `('rule', '2.R1')` |
| 10 | `8/8/3K4/8/7R/4k3/8/8 w - - 18 10` | `('rule', '2.R1')` | `d6d5` [2.R6] | `d6d5` (Kd5) | `2.R6` | `e3f3` (Kf3) | `('rule', '2.R1')` |
| 11 | `8/8/8/3K4/7R/5k2/8/8 w - - 20 11` | `('rule', '2.R1')` | `d5e5` [2.R6] | `d5e5` (Ke5) | `2.R6` | `f3g3` (Kg3) | `('rule', '2.R1')` |
| 12 | `8/8/8/4K3/7R/6k1/8/8 w - - 22 12` | `('rule', '2.R1')` | `h4a4` [2.R3] | `h4a4` (Ra4) | `2.R3` | `g3f3` (Kf3) | `('rule', '2.R1')` |
| 13 | `8/8/8/4K3/R7/5k2/8/8 w - - 24 13` | `('rule', '2.R1')` | `a4b4` [2.R7] | `a4b4` (Rb4) | `2.R7` | `f3e2` (Ke2) | `('rule', '2.R1')` |
| 14 | `8/8/8/4K3/1R6/8/4k3/8 w - - 26 14` | `('rule', '2.R1')` | `b4b3` [2.R1] | `b4b3` (Rb3) | `2.R1` | `e2d2` (Kd2) | `('rule', '2.R1')` |
| 15 | `8/8/8/4K3/8/1R6/3k4/8 w - - 28 15` | `('rule', '2.R1')` | `e5e4` [2.R6] | `e5e4` (Ke4) | `2.R6` | `d2c2` (Kc2) | `('rule', '2.R1')` |
| 16 | `8/8/8/8/4K3/1R6/2k5/8 w - - 30 16` | `('rule', '2.R1')` | `b3h3` [2.R3] | `b3h3` (Rh3) | `2.R3` | `c2d2` (Kd2) | `('rule', '2.R1')` |
| 17 | `8/8/8/8/4K3/7R/3k4/8 w - - 32 17` | `('rule', '2.R1')` | `h3g3` [2.R7] | `h3g3` (Rg3) | `2.R7` | `d2c2` (Kc2) | `('rule', '2.R1')` |
| 18 | `8/8/8/8/4K3/6R1/2k5/8 w - - 34 18` | `('rule', '2.R1')` | `e4d4` [2.R6] | `e4d4` (Kd4) | `2.R6` | `c2b2` (Kb2) | `('rule', '2.R1')` |
| 19 | `8/8/8/8/3K4/6R1/1k6/8 w - - 36 19` | `('rule', '2.R1')` | `d4c4` [2.R6] | `d4c4` (Kc4) | `2.R6` | `b2c1` (Kc1) | `('rule', '2.R1')` |
| 20 | `8/8/8/8/2K5/6R1/8/2k5 w - - 38 20` | `('rule', '2.R1')` | `g3g2` [2.R1] | `g3g2` (Rg2) | `2.R1` | `c1d1` (Kd1) | `('rule', '2.R1')` |
| 21 | `8/8/8/8/2K5/8/6R1/3k4 w - - 40 21` | `('rule', '2.R1')` | `c4d3` [2.R6] | `c4d3` (Kd3) | `2.R6` | `d1e1` (Ke1) | `('rule', '2.R1')` |
| 22 | `8/8/8/8/8/3K4/6R1/4k3 w - - 42 22` | `('rule', '2.R1')` | `g2a2` [2.R7] | `g2a2` (Ra2) | `2.R7` | `e1f1` (Kf1) | `('rule', '2.R1')` |
| 23 | `8/8/8/8/8/3K4/R7/5k2 w - - 44 23` | `('rule', '2.R1')` | `d3e3` [2.R6] | `d3e3` (Ke3) | `2.R6` | `f1g1` (Kg1) | `('rule', '2.R1')` |
| 24 | `8/8/8/8/8/4K3/R7/6k1 w - - 46 24` | `('rule', '2.R1')` | `e3f3` [2.R6] | `e3f3` (Kf3) | `2.R6` | `g1h1` (Kh1) | `('rule', '2.R1')` |
| 25 | `8/8/8/8/8/5K2/R7/7k w - - 48 25` | `('rule', '2.R1')` | `f3g3` [2.R6] | `f3g3` (Kg3) | `2.R6` | `h1g1` (Kg1) | `('rule', '2.R1')` |
| 26 | `8/8/8/8/8/6K1/R7/6k1 w - - 50 26` | `('rule', '2.R1')` | `a2a1` [2.R4] | `a2a1` (Ra1#) | `2.R4` | — *(checkmate)* | — |

- **Final checkmate FEN:** `8/8/8/8/8/6K1/8/R5k1 b - - 51 26`
- **Move list:** `1. Rc8 Kd5 2. Rc7 Kd6 3. Rh7 Kd5 4. Rh6 Kd4 5. Rh5 Ke4 6. Kd7 Kd4 7. Ke6 Kc4 8. Kd6 Kd3 9. Rh4 Ke3 10. Kd5 Kf3 11. Ke5 Kg3 12. Ra4 Kf3 13. Rb4 Ke2 14. Rb3 Kd2 15. Ke4 Kc2 16. Rh3 Kd2 17. Rg3 Kc2 18. Kd4 Kb2 19. Kc4 Kc1 20. Rg2 Kd1 21. Kd3 Ke1 22. Ra2 Kf1 23. Ke3 Kg1 24. Kf3 Kh1 25. Kg3 Kg1 26. Ra1#`

---

## Game 5: Direct Phase two entry with tied direction choice (`2.R1` vs `2.F1`) and tenacious File Play

White has `Ka1, Rb2` against `Kd4`. Both a rank cage (depth 7) and a file cage (depth 7) exist in the starting position, skipping Phases zero and one and presenting a tied direction choice in **Phase two**. Selecting file play (`b2c2`) exercises `2.F1`, `2.F3`, `2.F6`, `2.F7`, repeated `2.F5` checks where Black preserves the file cage, and `2.F4` mate on the `h`-file.

- **Starting FEN:** `8/8/8/8/3k4/8/1R6/K7 w - - 0 1`
- **White tie-breaking:** Chooses the second entry (`b2c2`, selecting **file play** via `2.F1`) from the Phase-two direction tie (`b2b3` [2.R1] vs `b2c2` [2.F1]).
- **Black reply rule:** Tenacious barrier heuristic (avoid opposition, preserve file cage when checked by `2.F5`, attack rook if possible, stay adjacent to rook file to block `2.F1`, stay near centre, break ties by UCI).

| Move | FEN before White move | Remembered state (`memory`) | Permitted candidates | Chosen White move | Selecting rule | Black reply | Next `memory` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/8/3k4/8/1R6/K7 w - - 0 1` | `None` | `b2b3` [2.R1], `b2c2` [2.F1] | `b2c2` (Rc2) | `2.F1` | `d4d3` (Kd3) | `('rule', '2.F1')` |
| 2 | `8/8/8/8/8/3k4/2R5/K7 w - - 2 2` | `('rule', '2.F1')` | `c2c8` [2.F3] | `c2c8` (Rc8) | `2.F3` | `d3d4` (Kd4) | `('rule', '2.F1')` |
| 3 | `2R5/8/8/8/3k4/8/8/K7 w - - 4 3` | `('rule', '2.F1')` | `a1b2` [2.F6] | `a1b2` (Kb2) | `2.F6` | `d4d5` (Kd5) | `('rule', '2.F1')` |
| 4 | `2R5/8/8/3k4/8/8/1K6/8 w - - 6 4` | `('rule', '2.F1')` | `b2b3` [2.F6] | `b2b3` (Kb3) | `2.F6` | `d5d4` (Kd4) | `('rule', '2.F1')` |
| 5 | `2R5/8/8/8/3k4/1K6/8/8 w - - 8 5` | `('rule', '2.F1')` | `b3b4` [2.F6] | `b3b4` (Kb4) | `2.F6` | `d4d5` (Kd5) | `('rule', '2.F1')` |
| 6 | `2R5/8/8/3k4/1K6/8/8/8 w - - 10 6` | `('rule', '2.F1')` | `c8c1` [2.F7] | `c8c1` (Rc1) | `2.F7` | `d5d6` (Kd6) | `('rule', '2.F1')` |
| 7 | `8/8/3k4/8/1K6/8/8/2R5 w - - 12 7` | `('rule', '2.F1')` | `b4b5` [2.F6] | `b4b5` (Kb5) | `2.F6` | `d6d7` (Kd7) | `('rule', '2.F1')` |
| 8 | `8/3k4/8/1K6/8/8/8/2R5 w - - 14 8` | `('rule', '2.F1')` | `b5b6` [2.F6] | `b5b6` (Kb6) | `2.F6` | `d7d8` (Kd8) | `('rule', '2.F1')` |
| 9 | `3k4/8/1K6/8/8/8/8/2R5 w - - 16 9` | `('rule', '2.F1')` | `c1d1` [2.F5] | `c1d1` (Rd1+) | `2.F5` | `d8e7` (Ke7) | `('rule', '2.F1')` |
| 10 | `8/4k3/1K6/8/8/8/8/3R4 w - - 18 10` | `('rule', '2.F1')` | `b6c6` [2.F6] | `b6c6` (Kc6) | `2.F6` | `e7e8` (Ke8) | `('rule', '2.F1')` |
| 11 | `4k3/8/2K5/8/8/8/8/3R4 w - - 20 11` | `('rule', '2.F1')` | `d1e1` [2.F5] | `d1e1` (Re1+) | `2.F5` | `e8f7` (Kf7) | `('rule', '2.F1')` |
| 12 | `8/5k2/2K5/8/8/8/8/4R3 w - - 22 12` | `('rule', '2.F1')` | `c6d6` [2.F6] | `c6d6` (Kd6) | `2.F6` | `f7f8` (Kf8) | `('rule', '2.F1')` |
| 13 | `5k2/8/3K4/8/8/8/8/4R3 w - - 24 13` | `('rule', '2.F1')` | `e1f1` [2.F5] | `e1f1` (Rf1+) | `2.F5` | `f8g7` (Kg7) | `('rule', '2.F1')` |
| 14 | `8/6k1/3K4/8/8/8/8/5R2 w - - 26 14` | `('rule', '2.F1')` | `d6e6` [2.F6] | `d6e6` (Ke6) | `2.F6` | `g7g8` (Kg8) | `('rule', '2.F1')` |
| 15 | `6k1/8/4K3/8/8/8/8/5R2 w - - 28 15` | `('rule', '2.F1')` | `f1g1` [2.F5] | `f1g1` (Rg1+) | `2.F5` | `g8h7` (Kh7) | `('rule', '2.F1')` |
| 16 | `8/7k/4K3/8/8/8/8/6R1 w - - 30 16` | `('rule', '2.F1')` | `e6f6` [2.F6] | `e6f6` (Kf6) | `2.F6` | `h7h8` (Kh8) | `('rule', '2.F1')` |
| 17 | `7k/8/5K2/8/8/8/8/6R1 w - - 32 17` | `('rule', '2.F1')` | `f6f7` [2.F6] | `f6f7` (Kf7) | `2.F6` | `h8h7` (Kh7) | `('rule', '2.F1')` |
| 18 | `8/5K1k/8/8/8/8/8/6R1 w - - 34 18` | `('rule', '2.F1')` | `g1h1` [2.F4] | `g1h1` (Rh1#) | `2.F4` | — *(checkmate)* | — |

- **Final checkmate FEN:** `8/5K1k/8/8/8/8/8/7R b - - 35 18`
- **Move list:** `1. Rc2 Kd3 2. Rc8 Kd4 3. Kb2 Kd5 4. Kb3 Kd4 5. Kb4 Kd5 6. Rc1 Kd6 7. Kb5 Kd7 8. Kb6 Kd8 9. Rd1+ Ke7 10. Kc6 Ke8 11. Re1+ Kf7 12. Kd6 Kf8 13. Rf1+ Kg7 14. Ke6 Kg8 15. Rg1+ Kh7 16. Kf6 Kh8 17. Kf7 Kh7 18. Rh1#`
