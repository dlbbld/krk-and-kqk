# Verified Complete Example Games (`games.md`)

All games below were generated and replayed programmatically by `/work/generate_games.py` using `/work/selector.py` and `/work/chess` (`python-chess`).
- Every starting position is verified with `board.is_valid() == True` and `board.turn == chess.WHITE`.
- Every White move is chosen programmatically from `select_moves(board, state).candidates` and verified with `move in board.legal_moves` before `board.push(move)`.
- Every Black reply is chosen programmatically from `list(board.legal_moves)` by an explicit deterministic policy and verified with `move in board.legal_moves` before `board.push(move)`.

## Game 1: Phase 1 Corner Setup and Edge-Rank Inversion (`1.3 -> 1.1 -> 3.2 -> 3.4 -> 4.1 -> 4.2`)

- **Purpose & features exercised:** Starts with no valid quarter cage and the queen on a king-free edge line where no immediate 1.1 cage-building move exists (`k7/2K5/7Q/8/8/8/8/8 w - - 0 1`), forcing `1.3` (reach a free corner), then `1.1` (build valid quarter cage `[a1, b8]`), cascading past Phase 2 into Phase 3 when Black steps to knight distance (`2... Ka6`), then `3.2` (invert from edge rank `Qb8-b4`, flipping the quarter cage corner from `a1` to `a8`), `3.4` (follow to lock square `b5`), and Phase 4 (`4.1` -> `4.2`).
- **Starting FEN:** `k7/2K5/7Q/8/8/8/8/8 w - - 0 1` (`board.is_valid() == True`)
- **White tie-breaking policy:** First candidate returned by `selector.py` (`index 0`).
- **Black reply policy:** Programmatic maximum-resistance policy: chooses the legal Black king move maximizing Chebyshev distance from the nearest corner, tie-breaking by next-turn mobility and UCI order.

| Move # | FEN before White move | Remembered state before move | Resolved entry & selecting rule | All legal method candidates | Chosen White move | Remembered state set | Black reply (all legal replies) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `k7/2K5/7Q/8/8/8/8/8 w - - 0 1` | `proceed_to_phase(0)` | `enter_phase(1) -> 1.1` -> **1.3** | `h6h8`, `h6h1` (2 tied) | `h6h8` (Qh8+) | `continue_with(1.1)` (valid_cage=none, target_cage=none) | `a8a7` (Ka7) from [`a8a7`] |
| 2 | `7Q/k1K5/8/8/8/8/8/8 w - - 2 2` | `continue_with(1.1)` | `continue_with(1.1) [no phase entry recheck]` -> **1.1** | `h8b8`, `h8b2` (2 tied) | `h8b8` (Qb8+) | `proceed_to_phase(2)` (valid_cage=['a1'], target_cage=none) | `a7a6` (Ka6) from [`a7a6`] |
| 3 | `1Q6/2K5/k7/8/8/8/8/8 w - - 4 3` | `proceed_to_phase(2)` | `enter_phase(3) -> 3.1` -> **3.2** | `b8b4` (unique) | `b8b4` (Qb4) | `continue_with(3.1)` (valid_cage=['a8'], target_cage=none) | `a6a7` (Ka7) from [`a6a7`] |
| 4 | `8/k1K5/8/8/1Q6/8/8/8 w - - 6 4` | `continue_with(3.1)` | `continue_with(3.1) [no phase entry recheck]` -> **3.4** | `b4b5` (unique) | `b4b5` (Qb5) | `continue_with(4.1)` (valid_cage=['a8'], target_cage=['a8']) | `a7a8` (Ka8) from [`a7a8`] |
| 5 | `k7/2K5/8/1Q6/8/8/8/8 w - - 8 5` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.1** | `c7c6` (unique) | `c7c6` (Kc6) | `continue_with(4.1)` (valid_cage=['a8'], target_cage=['a8']) | `a8a7` (Ka7) from [`a8a7`] |
| 6 | `8/k7/2K5/1Q6/8/8/8/8 w - - 10 6` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.2** | `b5b7` (unique) | `b5b7` (Qb7#) | `terminal_after(4.2)` (valid_cage=none, target_cage=none) | *(Checkmate)* |

- **Total White moves to checkmate:** 6
- **Rules exercised:** 1.3, 1.1, 3.2, 3.4, 4.1, 4.2
- **Final FEN:** `8/kQ6/2K5/8/8/8/8/8 b - - 11 6` (`is_checkmate() == True`)
- **Move list (SAN):** 1. Qh8+ Ka7 2. Qb8+ Ka6 3. Qb4 Ka7 4. Qb5 Ka8 5. Kc6 Ka7 6. Qb7#

## Game 2: Phase 1 King-Free Edge Line (`1.2 -> 1.1`), Phase 2 (`2.2` Creating Target Cage), and Phase 4 (`4.1 -> 4.2`)

- **Purpose & features exercised:** Starts with both kings on the a-file (`k7/8/K7/Q7/8/8/8/8 w - - 0 1`, so `Ka6` shields `Ka8` from `Qa5` and the a-file is not king-free). Exercises `1.2` (move queen to a king-free edge line), `1.1` (build valid quarter cage), `2.2` (move to an adjacent rank when Black is in the corner `a8`, directly creating target cage `[a8, d7]` and cascading to Phase 4 after `3... Kb8`), `4.1` (king march to support mating square), and `4.2` (mate).
- **Starting FEN:** `k7/8/K7/Q7/8/8/8/8 w - - 0 1` (`board.is_valid() == True`)
- **White tie-breaking policy:** Last candidate among tied choices (`index -1`), exercising alternative tied branches.
- **Black reply policy:** Programmatic corner-entry / resistance policy: enters a board corner whenever legal (testing stalemate avoidance and in-corner handling), otherwise maximizes distance from corners.

| Move # | FEN before White move | Remembered state before move | Resolved entry & selecting rule | All legal method candidates | Chosen White move | Remembered state set | Black reply (all legal replies) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `k7/8/K7/Q7/8/8/8/8 w - - 0 1` | `proceed_to_phase(0)` | `enter_phase(1) -> 1.1` -> **1.2** | `a5h5`, `a5e1`, `a5a1` (3 tied) | `a5a1` (Qa1) | `after_1.2(if valid_quarter_cage -> phase 2 else 1.1)` (valid_cage=none, target_cage=none) | `a8b8` (Kb8) from [`a8b8`] |
| 2 | `1k6/8/K7/8/8/8/8/Q7 w - - 2 2` | `after_1.2(if valid_quarter_cage -> phase 2 else 1.1)` | `continue_with(1.1) [after 1.2: no valid quarter cage]` -> **1.1** | `a1g7` (unique) | `a1g7` (Qg7) | `proceed_to_phase(2)` (valid_cage=['a8'], target_cage=none) | `b8a8` (Ka8) from [`b8c8`, `b8a8`] |
| 3 | `k7/6Q1/K7/8/8/8/8/8 w - - 4 3` | `proceed_to_phase(2)` | `enter_phase(2) -> 2.1` -> **2.2** | `g7h7`, `g7f7`, `g7e7`, `g7d7` (4 tied) | `g7d7` (Qd7) | `after_2.2(if knight_distance -> phase 3 else 2.1)` (valid_cage=['a8'], target_cage=['a8']) | `a8b8` (Kb8) from [`a8b8`] |
| 4 | `1k6/3Q4/K7/8/8/8/8/8 w - - 6 4` | `after_2.2(if knight_distance -> phase 3 else 2.1)` | `enter_phase(4) -> 4.1` -> **4.1** | `a6b6` (unique) | `a6b6` (Kb6) | `continue_with(4.1)` (valid_cage=['a8'], target_cage=['a8']) | `b8a8` (Ka8) from [`b8a8`] |
| 5 | `k7/3Q4/1K6/8/8/8/8/8 w - - 8 5` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.1** | `b6c6` (unique) | `b6c6` (Kc6) | `continue_with(4.1)` (valid_cage=['a8'], target_cage=['a8']) | `a8b8` (Kb8) from [`a8b8`] |
| 6 | `1k6/3Q4/2K5/8/8/8/8/8 w - - 10 6` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.2** | `d7b7` (unique) | `d7b7` (Qb7#) | `terminal_after(4.2)` (valid_cage=none, target_cage=none) | *(Checkmate)* |

- **Total White moves to checkmate:** 6
- **Rules exercised:** 1.2, 1.1, 2.2, 4.1, 4.2
- **Final FEN:** `1k6/1Q6/2K5/8/8/8/8/8 b - - 11 6` (`is_checkmate() == True`)
- **Move list (SAN):** 1. Qa1 Kb8 2. Qg7 Ka8 3. Qd7 Kb8 4. Kb6 Ka8 5. Kc6 Kb8 6. Qb7#

## Game 3: Long Central Defence (`1.1 -> 2.1 -> 3.4` 7-Move Knight-Distance Chase `-> 4.1 -> 4.2`)

- **Purpose & features exercised:** Starts with Black's king near the centre (`8/8/8/4k3/8/8/1K6/Q7 w - - 0 1`) and White's king far away on `b2`, exercising `1.1` (initial valid quarter cage), `2.1` (establish knight distance), a 7-move `3.4` knight-distance follow driving Black's king from the centre to the `h8` corner target cage (`Qg5`), and a 4-move `4.1` king march (`b2 -> c3 -> d4 -> e5 -> f6`) to `4.2` (`Qg7#`).
- **Starting FEN:** `8/8/8/4k3/8/8/1K6/Q7 w - - 0 1` (`board.is_valid() == True`)
- **White tie-breaking policy:** First candidate returned by `selector.py` (`index 0`).
- **Black reply policy:** Programmatic maximum-resistance policy (maximizes distance from corners, tie-breaking by next-turn mobility).

| Move # | FEN before White move | Remembered state before move | Resolved entry & selecting rule | All legal method candidates | Chosen White move | Remembered state set | Black reply (all legal replies) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/4k3/8/8/1K6/Q7 w - - 0 1` | `proceed_to_phase(0)` | `enter_phase(1) -> 1.1` -> **1.1** | `a1a4`, `a1a3`, `a1d1`, `a1c1` (4 tied) | `a1a4` (Qa4) | `proceed_to_phase(2)` (valid_cage=['h8'], target_cage=none) | `e5e6` (Ke6) from [`e5f6`, `e5e6`, `e5d6`, `e5f5`, `e5d5`] |
| 2 | `8/8/4k3/8/Q7/8/1K6/8 w - - 2 2` | `proceed_to_phase(2)` | `enter_phase(2) -> 2.1` -> **2.1** | `a4d4` (unique) | `a4d4` (Qd4) | `proceed_to_phase(3)` (valid_cage=['h8'], target_cage=none) | `e6e7` (Ke7) from [`e6f7`, `e6e7`, `e6f5`] |
| 3 | `8/4k3/8/8/3Q4/8/1K6/8 w - - 4 3` | `proceed_to_phase(3)` | `enter_phase(3) -> 3.1` -> **3.4** | `d4d5` (unique) | `d4d5` (Qd5) | `continue_with(3.1)` (valid_cage=['h8'], target_cage=none) | `e7e8` (Ke8) from [`e7f8`, `e7e8`, `e7f6`] |
| 4 | `4k3/8/8/3Q4/8/8/1K6/8 w - - 6 4` | `continue_with(3.1)` | `continue_with(3.1) [no phase entry recheck]` -> **3.4** | `d5d6` (unique) | `d5d6` (Qd6) | `continue_with(3.1)` (valid_cage=['h8'], target_cage=none) | `e8f7` (Kf7) from [`e8f7`] |
| 5 | `8/5k2/3Q4/8/8/8/1K6/8 w - - 8 5` | `continue_with(3.1)` | `continue_with(3.1) [no phase entry recheck]` -> **3.4** | `d6e5` (unique) | `d6e5` (Qe5) | `continue_with(3.1)` (valid_cage=['h8'], target_cage=none) | `f7g6` (Kg6) from [`f7g8`, `f7f8`, `f7g6`] |
| 6 | `8/8/6k1/4Q3/8/8/1K6/8 w - - 10 6` | `continue_with(3.1)` | `continue_with(3.1) [no phase entry recheck]` -> **3.4** | `e5f4` (unique) | `e5f4` (Qf4) | `continue_with(3.1)` (valid_cage=['h8'], target_cage=none) | `g6h5` (Kh5) from [`g6h7`, `g6g7`, `g6h5`] |
| 7 | `8/8/8/7k/5Q2/8/1K6/8 w - - 12 7` | `continue_with(3.1)` | `continue_with(3.1) [no phase entry recheck]` -> **3.4** | `f4g3` (unique) | `f4g3` (Qg3) | `continue_with(3.1)` (valid_cage=['h8'], target_cage=none) | `h5h6` (Kh6) from [`h5h6`] |
| 8 | `8/8/7k/8/8/6Q1/1K6/8 w - - 14 8` | `continue_with(3.1)` | `continue_with(3.1) [no phase entry recheck]` -> **3.4** | `g3g4` (unique) | `g3g4` (Qg4) | `continue_with(3.1)` (valid_cage=['h8'], target_cage=none) | `h6h7` (Kh7) from [`h6h7`] |
| 9 | `8/7k/8/8/6Q1/8/1K6/8 w - - 16 9` | `continue_with(3.1)` | `continue_with(3.1) [no phase entry recheck]` -> **3.4** | `g4g5` (unique) | `g4g5` (Qg5) | `continue_with(4.1)` (valid_cage=['h8'], target_cage=['h8']) | `h7h8` (Kh8) from [`h7h8`] |
| 10 | `7k/8/8/6Q1/8/8/1K6/8 w - - 18 10` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.1** | `b2c3` (unique) | `b2c3` (Kc3) | `continue_with(4.1)` (valid_cage=['h8'], target_cage=['h8']) | `h8h7` (Kh7) from [`h8h7`] |
| 11 | `8/7k/8/6Q1/8/2K5/8/8 w - - 20 11` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.1** | `c3d4` (unique) | `c3d4` (Kd4) | `continue_with(4.1)` (valid_cage=['h8'], target_cage=['h8']) | `h7h8` (Kh8) from [`h7h8`] |
| 12 | `7k/8/8/6Q1/3K4/8/8/8 w - - 22 12` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.1** | `d4e5` (unique) | `d4e5` (Ke5) | `continue_with(4.1)` (valid_cage=['h8'], target_cage=['h8']) | `h8h7` (Kh7) from [`h8h7`] |
| 13 | `8/7k/8/4K1Q1/8/8/8/8 w - - 24 13` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.1** | `e5f6` (unique) | `e5f6` (Kf6) | `continue_with(4.1)` (valid_cage=['h8'], target_cage=['h8']) | `h7h8` (Kh8) from [`h7h8`] |
| 14 | `7k/8/5K2/6Q1/8/8/8/8 w - - 26 14` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.2** | `g5g7` (unique) | `g5g7` (Qg7#) | `terminal_after(4.2)` (valid_cage=none, target_cage=none) | *(Checkmate)* |

- **Total White moves to checkmate:** 14
- **Rules exercised:** 1.1, 2.1, 3.4, 4.1, 4.2
- **Final FEN:** `7k/6Q1/5K2/8/8/8/8/8 b - - 27 14` (`is_checkmate() == True`)
- **Move list (SAN):** 1. Qa4 Ke6 2. Qd4 Ke7 3. Qd5 Ke8 4. Qd6 Kf7 5. Qe5 Kg6 6. Qf4 Kh5 7. Qg3 Kh6 8. Qg4 Kh7 9. Qg5 Kh8 10. Kc3 Kh7 11. Kd4 Kh8 12. Ke5 Kh7 13. Kf6 Kh8 14. Qg7#

## Game 4: Stalemate-Risk Corner Play with Phase 3 King Waiting Move (`3.5`) and Corner Finish (`3.1`)

- **Purpose & features exercised:** Starts in a tight corner configuration (`8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1`) where the queen is already at knight distance (`d6` vs `Kb7`) and the only other knight-distance square (`c5`) is occupied by White's king. Exercises `3.5` (king waiting move outside the valid quarter cage), `3.1` (corner finish when Black steps into `a8`), `4.1`, and `4.2`.
- **Starting FEN:** `8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1` (`board.is_valid() == True`)
- **White tie-breaking policy:** First candidate returned by `selector.py` (`index 0`).
- **Black reply policy:** Programmatic corner-entry policy (steps into corner `a8` when legal to test `3.5 -> 3.1` transition).

| Move # | FEN before White move | Remembered state before move | Resolved entry & selecting rule | All legal method candidates | Chosen White move | Remembered state set | Black reply (all legal replies) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1` | `proceed_to_phase(0)` | `enter_phase(3) -> 3.1` -> **3.5** | `c5d5`, `c5b5`, `c5d4`, `c5c4`, `c5b4` (5 tied) | `c5d5` (Kd5) | `continue_with(3.1)` (valid_cage=['a8'], target_cage=none) | `b7a8` (Ka8) from [`b7c8`, `b7a8`, `b7a7`] |
| 2 | `k7/8/3Q4/3K4/8/8/8/8 w - - 2 2` | `continue_with(3.1)` | `continue_with(3.1) [no phase entry recheck]` -> **3.1** | `d6d7` (unique) | `d6d7` (Qd7) | `continue_with(4.1)` (valid_cage=['a8'], target_cage=['a8']) | `a8b8` (Kb8) from [`a8b8`] |
| 3 | `1k6/3Q4/8/3K4/8/8/8/8 w - - 4 3` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.1** | `d5c6` (unique) | `d5c6` (Kc6) | `continue_with(4.1)` (valid_cage=['a8'], target_cage=['a8']) | `b8a8` (Ka8) from [`b8a8`] |
| 4 | `k7/3Q4/2K5/8/8/8/8/8 w - - 6 4` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.2** | `d7b7` (unique) | `d7b7` (Qb7#) | `terminal_after(4.2)` (valid_cage=none, target_cage=none) | *(Checkmate)* |

- **Total White moves to checkmate:** 4
- **Rules exercised:** 3.5, 3.1, 4.1, 4.2
- **Final FEN:** `k7/1Q6/2K5/8/8/8/8/8 b - - 7 4` (`is_checkmate() == True`)
- **Move list (SAN):** 1. Kd5 Ka8 2. Qd7 Kb8 3. Kc6 Ka8 4. Qb7#

## Game 5: Phase 2 In-Corner Recovery via `2.2` Followed by `2.1` (`1.1 -> 2.2 -> 2.1 -> 4.1 -> 4.2`)

- **Purpose & features exercised:** Starts from `1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1` where White chooses the shortest-step `1.1` candidate (`1. Qe6`) and Black immediately steps into the corner `a8` (`1... Ka8`). On Move 2 White enters Phase 2 with Black's king in the corner (so `2.1` has 0 moves because knight distance from the corner is excluded from valid quarter cages), forcing `2.2` (`2. Qe7`, moving to an adjacent rank), followed after `2... Kb8` by `2.1` (`3. Qd7`, creating the target cage), skipping Phase 3, and finishing in Phase 4 (`4.1 -> 4.2`).
- **Starting FEN:** `1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1` (`board.is_valid() == True`)
- **White tie-breaking policy:** Shortest-step candidate among tied choices (`Qe4-e6` on Move 1, `Qe6-e7` on Move 2).
- **Black reply policy:** Programmatic corner-entry policy (steps into `a8` on Move 1 to force Phase 2 in-corner `2.2` handling).

| Move # | FEN before White move | Remembered state before move | Resolved entry & selecting rule | All legal method candidates | Chosen White move | Remembered state set | Black reply (all legal replies) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1` | `proceed_to_phase(0)` | `enter_phase(1) -> 1.1` -> **1.1** | `e4h7`, `e4e7`, `e4g6`, `e4e6`, `e4c6` (5 tied) | `e4g6` (Qg6) | `proceed_to_phase(2)` (valid_cage=['a8'], target_cage=none) | `b8a8` (Ka8) from [`b8c8`, `b8a8`, `b8c7`, `b8b7`, `b8a7`] |
| 2 | `k7/8/6Q1/1K6/8/8/8/8 w - - 2 2` | `proceed_to_phase(2)` | `enter_phase(2) -> 2.1` -> **2.2** | `g6h7`, `g6g7`, `g6f7` (3 tied) | `g6h7` (Qh7) | `after_2.2(if knight_distance -> phase 3 else 2.1)` (valid_cage=['a8'], target_cage=none) | `a8b8` (Kb8) from [`a8b8`] |
| 3 | `1k6/7Q/8/1K6/8/8/8/8 w - - 4 3` | `after_2.2(if knight_distance -> phase 3 else 2.1)` | `continue_with(2.1) [after 2.2: queen not at knight distance]` -> **2.1** | `h7d7` (unique) | `h7d7` (Qd7) | `proceed_to_phase(3)` (valid_cage=['a8'], target_cage=['a8']) | `b8a8` (Ka8) from [`b8a8`] |
| 4 | `k7/3Q4/8/1K6/8/8/8/8 w - - 6 4` | `proceed_to_phase(3)` | `enter_phase(4) -> 4.1` -> **4.1** | `b5c6` (unique) | `b5c6` (Kc6) | `continue_with(4.1)` (valid_cage=['a8'], target_cage=['a8']) | `a8b8` (Kb8) from [`a8b8`] |
| 5 | `1k6/3Q4/2K5/8/8/8/8/8 w - - 8 5` | `continue_with(4.1)` | `continue_with(4.1) [no phase entry recheck]` -> **4.2** | `d7b7` (unique) | `d7b7` (Qb7#) | `terminal_after(4.2)` (valid_cage=none, target_cage=none) | *(Checkmate)* |

- **Total White moves to checkmate:** 5
- **Rules exercised:** 1.1, 2.2, 2.1, 4.1, 4.2
- **Final FEN:** `1k6/1Q6/2K5/8/8/8/8/8 b - - 9 5` (`is_checkmate() == True`)
- **Move list (SAN):** 1. Qg6 Ka8 2. Qh7 Kb8 3. Qd7 Ka8 4. Kc6 Kb8 5. Qb7#
