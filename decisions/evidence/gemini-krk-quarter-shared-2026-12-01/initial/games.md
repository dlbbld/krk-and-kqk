# Sample Complete Games (`games.md`)

These five complete games were generated with `selector.py` and `python-chess` legal mechanics via `play_games.py` (no search tree, engine, or tablebase).

## How Black's Replies and White's Tied Choices Were Chosen

- **Black's reply policy (`black_resistant_reply` in `play_games.py`):** Deterministic, zero-lookahead coordinate heuristic over `board.legal_moves`: (1) capture an unguarded White rook if ever legal; (2) avoid stepping into a board corner (`a1, a8, h1, h8`) when a non-corner move exists; (3) minimize distance `min(|f - rf|, |r - rr|)` to White's rook's file/rank (resisting cage shrinking); (4) minimize Manhattan distance to the board centre `(3.5, 3.5)`; (5) break any remaining tie alphabetically by UCI.
- **White's tied-choice policy:** Each move row lists every candidate permitted by `selector.decide(board, memory)` in the *Permitted* column; Games 1, 3, and 5 pick `options[0]`, while Games 2 and 4 pick `options[-1]` to exercise alternate tied branches.

---

## Game 1: Long Central Defence from Opposite Corners (Phases 1 -> 3 -> 4.F -> 5.F2)

- **Starting FEN:** `7R/8/8/4k3/8/8/8/K7 w - - 0 1`
- **Purpose:** Starts with White's king and rook on opposite corners (`a1`, `h8`) and Black's king centralized on `e5`. Exercises `1.4` -> `1.2` (skipping Phase 2), long Phase 3 defence (`3.3` tied choices, `3.1`, `3.2` two-move shrink manoeuvre, `3.4` waiting move), Phase 4 file play (`4.F3` backward step, `4.F1`, `4.F4`, `4.F2`), and `5.F2` wait-and-mate.
- **White tie policy:** First permitted candidate (`options[0]`).
- **Outcome:** checkmate in 26 White moves (`expect=mate`) — Final FEN: `7k/5K2/7R/8/8/8/8/8 b - - 51 26`

| # | FEN before White move | Remembered state (`memory`) | Permitted | White move | Selecting rule | Black reply |
|---:|---|---|---|---|---|---|
| 1 | `7R/8/8/4k3/8/8/8/K7 w - - 0 1` | `('phase', 1)` | `h8b8`, `h8a8`, `h8h2`, `h8h1` | `h8b8` (Rb8) | `1.4` (`expect=reply`) | `e5d5` (Kd5) |
| 2 | `1R6/8/8/3k4/8/8/8/K7 w - - 2 2` | `('rule', '1.1')` | `b8b2`, `b8b1` | `b8b2` (Rb2) | `1.2` (`expect=reply`) | `d5c5` (Kc5) |
| 3 | `8/8/8/2k5/8/8/1R6/K7 w - - 4 3` | `('phase', 3)` | `a1a2`, `a1b1` | `a1a2` (Ka2) | `3.3` (`expect=reply`) | `c5c4` (Kc4) |
| 4 | `8/8/8/8/2k5/8/KR6/8 w - - 6 4` | `('rule', '3.1')` | `b2b3` | `b2b3` (Rb3) | `3.1` (`expect=reply`) | `c4d4` (Kd4) |
| 5 | `8/8/8/8/3k4/1R6/K7/8 w - - 8 5` | `('rule', '3.1')` | `a2a3`, `a2b2` | `a2a3` (Ka3) | `3.3` (`expect=reply`) | `d4e4` (Ke4) |
| 6 | `8/8/8/8/4k3/KR6/8/8 w - - 10 6` | `('rule', '3.1')` | `a3b4` | `a3b4` (Kb4) | `3.2` (step 1) (`expect=reply`) | `e4d4` (Kd4) |
| 7 | `8/8/8/8/1K1k4/1R6/8/8 w - - 12 7` | `('manoeuvre', '3.2', None, 2)` | `b3c3` | `b3c3` (Rc3) | `3.2` (step 2) (`expect=reply`) | `d4e4` (Ke4) |
| 8 | `8/8/8/8/1K2k3/2R5/8/8 w - - 14 8` | `('rule', '3.1')` | `b4c4` | `b4c4` (Kc4) | `3.2` (step 1) (`expect=reply`) | `e4f4` (Kf4) |
| 9 | `8/8/8/8/2K2k2/2R5/8/8 w - - 16 9` | `('manoeuvre', '3.2', None, 2)` | `c3d3` | `c3d3` (Rd3) | `3.2` (step 2) (`expect=reply`) | `f4e5` (Ke5) |
| 10 | `8/8/8/4k3/2K5/3R4/8/8 w - - 18 10` | `('rule', '3.1')` | `d3d4` | `d3d4` (Rd4) | `3.1` (`expect=reply`) | `e5f5` (Kf5) |
| 11 | `8/8/8/5k2/2KR4/8/8/8 w - - 20 11` | `('rule', '3.1')` | `c4d5` | `c4d5` (Kd5) | `3.2` (step 1) (`expect=reply`) | `f5g5` (Kg5) |
| 12 | `8/8/8/3K2k1/3R4/8/8/8 w - - 22 12` | `('manoeuvre', '3.2', None, 2)` | `d4e4` | `d4e4` (Re4) | `3.2` (step 2) (`expect=reply`) | `g5f5` (Kf5) |
| 13 | `8/8/8/3K1k2/4R3/8/8/8 w - - 24 13` | `('rule', '3.1')` | `d5d4` | `d5d4` (Kd4) | `3.4` (`expect=reply`) | `f5g5` (Kg5) |
| 14 | `8/8/8/6k1/3KR3/8/8/8 w - - 26 14` | `('rule', '3.1')` | `d4e5` | `d4e5` (Ke5) | `3.2` (step 1) (`expect=reply`) | `g5h5` (Kh5) |
| 15 | `8/8/8/4K2k/4R3/8/8/8 w - - 28 15` | `('manoeuvre', '3.2', None, 2)` | `e4f4` | `e4f4` (Rf4) | `3.2` (step 2) (`expect=reply`) | `h5g5` (Kg5) |
| 16 | `8/8/8/4K1k1/5R2/8/8/8 w - - 30 16` | `('rule', '3.1')` | `e5e4` | `e5e4` (Ke4) | `3.4` (`expect=reply`) | `g5h5` (Kh5) |
| 17 | `8/8/8/7k/4KR2/8/8/8 w - - 32 17` | `('rule', '3.1')` | `e4f5` | `e4f5` (Kf5) | `3.2` (step 1) (`expect=reply`) | `h5h6` (Kh6) |
| 18 | `8/8/7k/5K2/5R2/8/8/8 w - - 34 18` | `('manoeuvre', '3.2', None, 2)` | `f4g4` | `f4g4` (Rg4) | `3.2` (step 2) (`expect=reply`) | `h6h5` (Kh5) |
| 19 | `8/8/8/5K1k/6R1/8/8/8 w - - 36 19` | `('phase', 4)` | `f5f4` | `f5f4` (Kf4) | `4.F3` (`expect=reply`) | `h5h6` (Kh6) |
| 20 | `8/8/7k/8/5KR1/8/8/8 w - - 38 20` | `('phase4_rule', '4.F1', 46 [g6], 53 [f7])` | `g4g5` | `g4g5` (Rg5) | `4.F1` (`expect=reply`) | `h6h7` (Kh7) |
| 21 | `8/7k/8/6R1/5K2/8/8/8 w - - 40 21` | `('phase4_rule', '4.F1', 46 [g6], 53 [f7])` | `f4f5` | `f4f5` (Kf5) | `4.F4` (`expect=reply`) | `h7h6` (Kh6) |
| 22 | `8/8/7k/5KR1/8/8/8/8 w - - 42 22` | `('phase4_rule', '4.F1', 46 [g6], 53 [f7])` | `f5f6` | `f5f6` (Kf6) | `4.F4` (`expect=reply`) | `h6h7` (Kh7) |
| 23 | `8/7k/5K2/6R1/8/8/8/8 w - - 44 23` | `('phase4_rule', '4.F1', 46 [g6], 53 [f7])` | `g5g6` | `g5g6` (Rg6) | `4.F1` (`expect=reply`) | `h7h8` (Kh8) |
| 24 | `7k/8/5KR1/8/8/8/8/8 w - - 46 24` | `('phase4_rule', '4.F1', 46 [g6], 53 [f7])` | `f6f7` | `f6f7` (Kf7) | `4.F2` (`expect=reply`) | `h8h7` (Kh7) |
| 25 | `8/5K1k/6R1/8/8/8/8/8 w - - 48 25` | `('rule', '5.F1')` | `g6f6` | `g6f6` (Rf6) | `5.F2` (step 1) (`expect=reply`) | `h7h8` (Kh8) |
| 26 | `7k/5K2/5R2/8/8/8/8/8 w - - 50 26` | `('manoeuvre', '5.F2', None, 2)` | `f6h6` | `f6h6` (Rh6#) | `5.F2` (step 2) (`expect=mate`) | — (checkmate) |

---

## Game 2: Full Sequential Traversal Through Every Phase 1 -> 2 -> 3 -> 4 -> 5 (Tied Choices)

- **Starting FEN:** `4k3/8/8/4K3/8/8/8/4R3 w - - 0 1`
- **Purpose:** Starts on shared file `e` (`WK=e5, WR=e1, BK=e8`). Exercises `1.3` (connecting without a cage), `2.3` (stepping off the shared file with tied diagonal options), `2.2` (building a valid quarter cage), Phase 3 (`3.4`, `3.1`, `3.3`), Phase 4 (`4.F4`, `4.F2`), and `5.F1` immediate corner mate.
- **White tie policy:** Last permitted candidate (`options[-1]`) to exercise alternate tied choices.
- **Outcome:** checkmate in 12 White moves (`expect=mate`) — Final FEN: `7k/5K2/7R/8/8/8/8/8 b - - 23 12`

| # | FEN before White move | Remembered state (`memory`) | Permitted | White move | Selecting rule | Black reply |
|---:|---|---|---|---|---|---|
| 1 | `4k3/8/8/4K3/8/8/8/4R3 w - - 0 1` | `('phase', 1)` | `e1e4` | `e1e4` (Re4) | `1.3` (`expect=reply`) | `e8e7` (Ke7) |
| 2 | `8/4k3/8/4K3/4R3/8/8/8 w - - 2 2` | `('phase', 2)` | `e4f4`, `e4d4` | `e4d4` (Rd4) | `2.3` (`expect=reply`) | `e7e8` (Ke8) |
| 3 | `4k3/8/8/4K3/3R4/8/8/8 w - - 4 3` | `('rule', '2.1')` | `d4d6` | `d4d6` (Rd6) | `2.2` (`expect=reply`) | `e8e7` (Ke7) |
| 4 | `8/4k3/3R4/4K3/8/8/8/8 w - - 6 4` | `('phase', 3)` | `e5d5` | `e5d5` (Kd5) | `3.4` (`expect=reply`) | `e7f7` (Kf7) |
| 5 | `8/5k2/3R4/3K4/8/8/8/8 w - - 8 5` | `('rule', '3.1')` | `d6e6` | `d6e6` (Re6) | `3.1` (`expect=reply`) | `f7g7` (Kg7) |
| 6 | `8/6k1/4R3/3K4/8/8/8/8 w - - 10 6` | `('rule', '3.1')` | `d5d6`, `d5e5` | `d5e5` (Ke5) | `3.3` (`expect=reply`) | `g7f7` (Kf7) |
| 7 | `8/5k2/4R3/4K3/8/8/8/8 w - - 12 7` | `('rule', '3.1')` | `e5f5` | `e5f5` (Kf5) | `3.4` (`expect=reply`) | `f7g7` (Kg7) |
| 8 | `8/6k1/4R3/5K2/8/8/8/8 w - - 14 8` | `('rule', '3.1')` | `e6f6` | `e6f6` (Rf6) | `3.1` (`expect=reply`) | `g7h7` (Kh7) |
| 9 | `8/7k/5R2/5K2/8/8/8/8 w - - 16 9` | `('rule', '3.1')` | `f6g6` | `f6g6` (Rg6) | `3.1` (`expect=reply`) | `h7h8` (Kh8) |
| 10 | `7k/8/6R1/5K2/8/8/8/8 w - - 18 10` | `('phase', 4)` | `f5f6` | `f5f6` (Kf6) | `4.F4` (`expect=reply`) | `h8h7` (Kh7) |
| 11 | `8/7k/5KR1/8/8/8/8/8 w - - 20 11` | `('phase4_rule', '4.F1', 46 [g6], 53 [f7])` | `f6f7` | `f6f7` (Kf7) | `4.F2` (`expect=reply`) | `h7h8` (Kh8) |
| 12 | `7k/5K2/6R1/8/8/8/8/8 w - - 22 12` | `('rule', '5.F1')` | `g6h6` | `g6h6` (Rh6#) | `5.F1` (`expect=mate`) | — (checkmate) |

---

## Game 3: Edge King-Walk and One-Rank Cage Play (`4.R4` All Three Bullets, `4.R1`, `4.R2`, `5.R1`)

- **Starting FEN:** `3k1K2/4R3/8/8/8/8/8/8 w - - 0 1`
- **Purpose:** Starts in a one-rank quarter cage (`a7..e8`, corner `a8`) with White's king on the back rank (`f8`). Exercises all three bullets of `4.R4` (`f8f7` onto rook's rank, `f7e6` diagonally outside the cage, and rank-6 steps toward `b6`), `4.R1` rook shrinking to `c7`, `4.R2` target-cage lock, and `5.R1` rank mate.
- **White tie policy:** First permitted candidate (`options[0]`).
- **Outcome:** checkmate in 8 White moves (`expect=mate`) — Final FEN: `k1R5/8/1K6/8/8/8/8/8 b - - 15 8`

| # | FEN before White move | Remembered state (`memory`) | Permitted | White move | Selecting rule | Black reply |
|---:|---|---|---|---|---|---|
| 1 | `3k1K2/4R3/8/8/8/8/8/8 w - - 0 1` | `('phase', 1)` | `f8f7` | `f8f7` (Kf7) | `4.R4` (`expect=reply`) | `d8c8` (Kc8) |
| 2 | `2k5/4RK2/8/8/8/8/8/8 w - - 2 2` | `('phase4_rule', '4.R1', 50 [c7], 41 [b6])` | `f7e6` | `f7e6` (Ke6) | `4.R4` (`expect=reply`) | `c8d8` (Kd8) |
| 3 | `3k4/4R3/4K3/8/8/8/8/8 w - - 4 3` | `('phase4_rule', '4.R1', 50 [c7], 41 [b6])` | `e6d6` | `e6d6` (Kd6) | `4.R4` (`expect=reply`) | `d8c8` (Kc8) |
| 4 | `2k5/4R3/3K4/8/8/8/8/8 w - - 6 4` | `('phase4_rule', '4.R1', 50 [c7], 41 [b6])` | `e7d7` | `e7d7` (Rd7) | `4.R1` (`expect=reply`) | `c8b8` (Kb8) |
| 5 | `1k6/3R4/3K4/8/8/8/8/8 w - - 8 5` | `('phase4_rule', '4.R1', 50 [c7], 41 [b6])` | `d7c7` | `d7c7` (Rc7) | `4.R1` (`expect=reply`) | `b8a8` (Ka8) |
| 6 | `k7/2R5/3K4/8/8/8/8/8 w - - 10 6` | `('phase4_rule', '4.R1', 50 [c7], 41 [b6])` | `d6c6` | `d6c6` (Kc6) | `4.R4` (`expect=reply`) | `a8b8` (Kb8) |
| 7 | `1k6/2R5/2K5/8/8/8/8/8 w - - 12 7` | `('phase4_rule', '4.R1', 50 [c7], 41 [b6])` | `c6b6` | `c6b6` (Kb6) | `4.R2` (`expect=reply`) | `b8a8` (Ka8) |
| 8 | `k7/2R5/1K6/8/8/8/8/8 w - - 14 8` | `('rule', '5.R1')` | `c7c8` | `c7c8` (Rc8#) | `5.R1` (`expect=mate`) | — (checkmate) |

---

## Game 4: Stalemate-Risk Corner Geometry (Avoiding the 2x2 `b7` Stalemate Trap)

- **Starting FEN:** `k7/8/2K5/8/8/8/8/1R6 w - - 0 1`
- **Purpose:** Starts with `BK=a8, WK=c6, WR=b1`, where moving the rook to `b7` (guarded by `c6`) would immediately stalemate Black in a `2x2` quarter cage (`a7..b8`). Exercises `1.2` excluding `b1b7` via the *Valid quarter cage* definition (`!= 2x2`) while offering tied valid-cage moves (`b1b6`, `b1b5`), followed by `4.F1`, `4.F2`, and `5.F1`.
- **White tie policy:** Last permitted candidate (`options[-1]`, choosing `b1b5` from the tied `1.2` set).
- **Outcome:** checkmate in 5 White moves (`expect=mate`) — Final FEN: `k7/2K5/R7/8/8/8/8/8 b - - 9 5`

| # | FEN before White move | Remembered state (`memory`) | Permitted | White move | Selecting rule | Black reply |
|---:|---|---|---|---|---|---|
| 1 | `k7/8/2K5/8/8/8/8/1R6 w - - 0 1` | `('phase', 1)` | `b1b6`, `b1b5` | `b1b5` (Rb5) | `1.2` (`expect=reply`) | `a8a7` (Ka7) |
| 2 | `8/k7/2K5/1R6/8/8/8/8 w - - 2 2` | `('phase', 3)` | `b5b6` | `b5b6` (Rb6) | `4.F1` (`expect=reply`) | `a7a8` (Ka8) |
| 3 | `k7/8/1RK5/8/8/8/8/8 w - - 4 3` | `('phase4_rule', '4.F1', 41 [b6], 50 [c7])` | `c6c7` | `c6c7` (Kc7) | `4.F2` (`expect=reply`) | `a8a7` (Ka7) |
| 4 | `8/k1K5/1R6/8/8/8/8/8 w - - 6 4` | `('rule', '5.F1')` | `b6c6` | `b6c6` (Rc6) | `5.F2` (step 1) (`expect=reply`) | `a7a8` (Ka8) |
| 5 | `k7/2K5/2R5/8/8/8/8/8 w - - 8 5` | `('manoeuvre', '5.F2', None, 2)` | `c6a6` | `c6a6` (Ra6#) | `5.F2` (step 2) (`expect=mate`) | — (checkmate) |

---

## Game 5: Rare Corner Start Mate with Off-Board Waiting-Move Reversal (`1.1` Three-Move Manoeuvre)

- **Starting FEN:** `k7/8/K7/8/8/8/8/1R6 w - - 0 1`
- **Purpose:** Starts with `BK=a8` in the corner, `WK=a6` in opposition on file `a`, and disconnected `WR=b1`. Exercises `1.1` delegating to *Rare corner start mate* (branch A, 3-move manoeuvre), including step 2's board-edge reversal (*'If that would leave the board, move it one square the other way instead'*: `c1c2`) and step 3's rank mate (`c2c8#`).
- **White tie policy:** Unique move (`*`) at every step.
- **Outcome:** checkmate in 3 White moves (`expect=mate`) — Final FEN: `k1R5/8/K7/8/8/8/8/8 b - - 5 3`

| # | FEN before White move | Remembered state (`memory`) | Permitted | White move | Selecting rule | Black reply |
|---:|---|---|---|---|---|---|
| 1 | `k7/8/K7/8/8/8/8/1R6 w - - 0 1` | `('phase', 1)` | `b1c1` | `b1c1` (Rc1) | `1.1` (step 1) (`expect=reply`) | `a8b8` (Kb8) |
| 2 | `1k6/8/K7/8/8/8/8/2R5 w - - 2 2` | `('manoeuvre', '1.1', 'A', 2)` | `c1c2` | `c1c2` (Rc2) | `1.1` (step 2) (`expect=reply`) | `b8a8` (Ka8) |
| 3 | `k7/8/K7/8/8/8/2R5/8 w - - 4 3` | `('manoeuvre', '1.1', 'A', 3)` | `c2c8` | `c2c8` (Rc8#) | `1.1` (step 3) (`expect=mate`) | — (checkmate) |
