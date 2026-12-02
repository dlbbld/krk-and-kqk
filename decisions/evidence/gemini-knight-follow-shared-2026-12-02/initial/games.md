# Sample Complete Games (`KQK knight follow`)

All five games below were played and labelled mechanically using `selector.py` (`start_memory`, `decide`, `after_reply`) and `python-chess` legal move generation in `/work/play_sample_games.py`. No chess engine, tablebase, or game-tree search was used.

## How Black's Replies (and White's Tied Choices) Were Chosen

- **Center-seeking defence (`black_center_seeking`, Games 1 and 5):** Among Black's legal moves, chooses the destination square maximizing Chebyshev distance to the nearest board corner; ties are broken by minimizing Manhattan distance to the board center `(3.5, 3.5)`, then maximizing Manhattan distance from White's king, then lexicographical UCI.
- **Eastward edge retreat (`black_eastward_edge`, Game 2):** Among Black's legal moves, maximizes the destination file index (with UCI tie-break) to flee away from `a8` along rank 8, testing a goal (knight distance) reached on Black's reply and edge-file inversion (`3.3`).
- **Corner-seeking defence (`black_corner_seeking`, Games 3 and 4):** Among Black's legal moves, minimizes Chebyshev distance to the nearest board corner (with UCI tie-break), stepping into corners whenever legal to stress-test stalemate avoidance and `3.1 Corner finish`.
- **White tie-breaking among permitted moves:** Deterministic UCI selection (`white_first`, `white_last`, or `white_max_dest` as noted per game) applied to the full candidate list returned by `selector.decide(board, memory)`. Every tied candidate count and candidate list is recorded below.

---

## Game 1 — Corner detour (`1.3`), full Phase 1 -> 2 -> 3 -> 4 progression, and central defence

- **Purpose:** Starts with the queen on the edge (`c1`) blocked from rank 7 by White's king (`c6`) while Black's king (`c8`) shares the c-file. Exercises `1.3 Go to a corner` (tied choice `c1a1` / `c1h1`), `1.1`, `2.1`, three `3.4 Follow` moves (arriving at a target cage with White's king already occupying the support mating square `c6`), and immediate `4.1 Mate`.
- **Starting FEN:** `2k5/8/2K5/8/8/8/8/2Q5 w - - 0 1`
- **White tie-break policy:** Deterministic last-UCI tie-break (`white_last`).
- **Black reply policy:** Center-seeking heuristic (`black_center_seeking`): maximizes Chebyshev distance from the nearest corner, then minimizes Manhattan distance to `(3.5, 3.5)`, then maximizes Manhattan distance from White's king.
- **Outcome:** CHECKMATE in 7 White moves (final FEN: `k7/1Q6/2K5/8/8/8/8/8 b - - 13 7`)

| Move | FEN before White move | Remembered state (`memory`) | Rule | White move (UCI / SAN) | Permitted candidates | Black reply (UCI / SAN) |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `2k5/8/2K5/8/8/8/8/2Q5 w - - 0 1` | `('enter_phase', 0)` | `1.3` | `c1h1` (Qh1) | 2: `c1a1`, `c1h1` | `c8d8` (Kd8) |
| 2 | `3k4/8/2K5/8/8/8/8/7Q w - - 2 2` | `('resume_rule', '1.1')` | `1.1` | `h1h7` (Qh7) | 1: `h1h7` | `d8e8` (Ke8) |
| 3 | `4k3/7Q/2K5/8/8/8/8/8 w - - 4 3` | `('enter_phase', 2)` | `2.1` | `h7g7` (Qg7) | 1: `h7g7` | `e8d8` (Kd8) |
| 4 | `3k4/6Q1/2K5/8/8/8/8/8 w - - 6 4` | `('enter_phase', 3)` | `3.4` | `g7f7` (Qf7) | 1: `g7f7` | `d8c8` (Kc8) |
| 5 | `2k5/5Q2/2K5/8/8/8/8/8 w - - 8 5` | `('resume_rule', '3.1')` | `3.4` | `f7e7` (Qe7) | 1: `f7e7` | `c8b8` (Kb8) |
| 6 | `1k6/4Q3/2K5/8/8/8/8/8 w - - 10 6` | `('resume_rule', '3.1')` | `3.4` | `e7d7` (Qd7) | 1: `e7d7` | `b8a8` (Ka8) |
| 7 | `k7/3Q4/2K5/8/8/8/8/8 w - - 12 7` | `('resume_rule', '4.1')` | `4.1` (`*`) | `d7b7` (Qb7#) | 1: `d7b7` | *(checkmate)* |

---

## Game 2 — Interior blocked start (`1.2`), knight distance reached on Black's reply, and edge-file inversion (`3.3`)

- **Purpose:** Starts with the queen off the edge (`d2`) unable to build a valid quarter cage in one move. Exercises `1.2 Reach the edge` (7 tied candidates), `1.1`, skipping Phase two when Black's reply `Ke8-f8` places Black's king at knight distance from `Qh7`, `3.3 Invert from edge file` (inverting the quarter cage corner from `a8` to `h8`), `3.4`, `4.2`, and `4.1`.
- **Starting FEN:** `3k4/8/3K4/8/8/8/3Q4/8 w - - 0 1`
- **White tie-break policy:** Deterministic largest-destination-square tie-break (`white_max_dest`, selecting `d2h6` then `h6h7`).
- **Black reply policy:** Eastward retreat heuristic (`black_eastward_edge`): maximizes destination file index to flee away from `a8` along rank 8.
- **Outcome:** CHECKMATE in 7 White moves (final FEN: `7k/6Q1/5K2/8/8/8/8/8 b - - 13 7`)

| Move | FEN before White move | Remembered state (`memory`) | Rule | White move (UCI / SAN) | Permitted candidates | Black reply (UCI / SAN) |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `3k4/8/3K4/8/8/8/3Q4/8 w - - 0 1` | `('enter_phase', 0)` | `1.2` | `d2h6` (Qh6) | 7 (`d2a2`, `d2a5`, `d2c1`, `d2d1`, `d2e1`, ...) | `d8e8` (Ke8) |
| 2 | `4k3/8/3K3Q/8/8/8/8/8 w - - 2 2` | `('resume_rule', '1.1')` | `1.1` | `h6h7` (Qh7) | 2: `h6g7`, `h6h7` | `e8f8` (Kf8) |
| 3 | `5k2/7Q/3K4/8/8/8/8/8 w - - 4 3` | `('enter_phase', 2)` | `3.3` (`*`) | `h7d7` (Qd7) | 1: `h7d7` | `f8g8` (Kg8) |
| 4 | `6k1/3Q4/3K4/8/8/8/8/8 w - - 6 4` | `('resume_rule', '3.1')` | `3.4` | `d7e7` (Qe7) | 1: `d7e7` | `g8h8` (Kh8) |
| 5 | `7k/4Q3/3K4/8/8/8/8/8 w - - 8 5` | `('resume_rule', '4.1')` | `4.2` (`*`) | `d6e6` (Ke6) | 1: `d6e6` | `h8g8` (Kg8) |
| 6 | `6k1/4Q3/4K3/8/8/8/8/8 w - - 10 6` | `('resume_rule', '4.1')` | `4.2` (`*`) | `e6f6` (Kf6) | 1: `e6f6` | `g8h8` (Kh8) |
| 7 | `7k/4Q3/5K2/8/8/8/8/8 w - - 12 7` | `('resume_rule', '4.1')` | `4.1` (`*`) | `e7g7` (Qg7#) | 1: `e7g7` | *(checkmate)* |

---

## Game 3 — Stalemate-risk corner position (`BK = a8`), `2.2` target-cage build, and walking around the queen (`4.3`)

- **Purpose:** Starts with Black's king already in corner `a8` (where naive knight-distance moves `Qb6` or `Qc7` would stalemate, so `2.1` supplies no valid-cage moves). Exercises `2.2` (4 tied candidates, selecting `d3d7`, which builds the target cage directly in `2.2` and forces `Ka8-b8` to knight distance so Phase three is skipped), `4.3 Walk around the queen` (`e8e7`), `4.4`, `4.2`, and `4.1`.
- **Starting FEN:** `k3K3/8/8/8/8/3Q4/8/8 w - - 0 1`
- **White tie-break policy:** Deterministic last-UCI tie-break (`white_last`).
- **Black reply policy:** Corner-seeking heuristic (`black_corner_seeking`): minimizes Chebyshev distance to the nearest corner (returning to `a8` whenever legal to test stalemate avoidance).
- **Outcome:** CHECKMATE in 5 White moves (final FEN: `k7/1Q6/2K5/8/8/8/8/8 b - - 9 5`)

| Move | FEN before White move | Remembered state (`memory`) | Rule | White move (UCI / SAN) | Permitted candidates | Black reply (UCI / SAN) |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `k3K3/8/8/8/8/3Q4/8/8 w - - 0 1` | `('enter_phase', 0)` | `2.2` | `d3d7` (Qd7) | 4: `d3b1`, `d3b3`, `d3b5`, `d3d7` | `a8b8` (Kb8) |
| 2 | `1k2K3/3Q4/8/8/8/8/8/8 w - - 2 2` | `('enter_phase', 3)` | `4.3` (`*`) | `e8e7` (Ke7) | 1: `e8e7` | `b8a8` (Ka8) |
| 3 | `k7/3QK3/8/8/8/8/8/8 w - - 4 3` | `('resume_rule', '4.1')` | `4.4` (`*`) | `e7d6` (Kd6) | 1: `e7d6` | `a8b8` (Kb8) |
| 4 | `1k6/3Q4/3K4/8/8/8/8/8 w - - 6 4` | `('resume_rule', '4.1')` | `4.2` (`*`) | `d6c6` (Kc6) | 1: `d6c6` | `b8a8` (Ka8) |
| 5 | `k7/3Q4/2K5/8/8/8/8/8 w - - 8 5` | `('resume_rule', '4.1')` | `4.1` (`*`) | `d7b7` (Qb7#) | 1: `d7b7` | *(checkmate)* |

---

## Game 4 — King-move fallback (`3.5`), corner finish (`3.1`), and corner stalemate check

- **Purpose:** Starts in Phase three (`8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1`) where White's king on `c5` occupies the only alternative knight-distance square keeping corner `a8`, forcing `3.5 Keep the queen in place` (5 tied king moves outside the valid quarter cage), followed immediately by `3.1 Corner finish` when Black steps into `a8`, then `4.4`, `4.2`, and `4.1`.
- **Starting FEN:** `8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1`
- **White tie-break policy:** Deterministic first-UCI tie-break (`white_first`, selecting `c5b4` among 5 tied king moves in `3.5`).
- **Black reply policy:** Corner-seeking heuristic (`black_corner_seeking`): steps into `a8` on move 1 to test `3.1 Corner finish` and corner stalemate safety.
- **Outcome:** CHECKMATE in 5 White moves (final FEN: `1k6/1Q6/2K5/8/8/8/8/8 b - - 9 5`)

| Move | FEN before White move | Remembered state (`memory`) | Rule | White move (UCI / SAN) | Permitted candidates | Black reply (UCI / SAN) |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1` | `('enter_phase', 0)` | `3.5` | `c5b4` (Kb4) | 5: `c5b4`, `c5b5`, `c5c4`, `c5d4`, `c5d5` | `b7a8` (Ka8) |
| 2 | `k7/8/3Q4/8/1K6/8/8/8 w - - 2 2` | `('resume_rule', '3.1')` | `3.1` (`*`) | `d6d7` (Qd7) | 1: `d6d7` | `a8b8` (Kb8) |
| 3 | `1k6/3Q4/8/8/1K6/8/8/8 w - - 4 3` | `('resume_rule', '4.1')` | `4.4` (`*`) | `b4c5` (Kc5) | 1: `b4c5` | `b8a8` (Ka8) |
| 4 | `k7/3Q4/8/2K5/8/8/8/8 w - - 6 4` | `('resume_rule', '4.1')` | `4.2` (`*`) | `c5c6` (Kc6) | 1: `c5c6` | `a8b8` (Kb8) |
| 5 | `1k6/3Q4/2K5/8/8/8/8/8 w - - 8 5` | `('resume_rule', '4.1')` | `4.1` (`*`) | `d7b7` (Qb7#) | 1: `d7b7` | *(checkmate)* |

---

## Game 5 — Long stubborn central defence from spread geometry (`WK = h8`, `WQ = h1`, `BK = d4`)

- **Purpose:** Starts with White's king and queen in corners `h8` and `h1` and Black's king centralized on `d4`. Exercises `1.1` (10 tied cage-building moves), `2.1` (2 tied knight-distance moves), ten consecutive `3.4 Follow` moves as Black resists being driven into `h1`, and a five-step king march (`4.4`, `4.2`) ending in `4.1` checkmate on move 18.
- **Starting FEN:** `7K/8/8/8/3k4/8/8/7Q w - - 0 1`
- **White tie-break policy:** Deterministic first-UCI tie-break (`white_first`).
- **Black reply policy:** Center-seeking heuristic (`black_center_seeking`): resists approaching any corner for as many moves as possible.
- **Outcome:** CHECKMATE in 18 White moves (final FEN: `8/8/8/8/8/5K2/6Q1/6k1 b - - 35 18`)

| Move | FEN before White move | Remembered state (`memory`) | Rule | White move (UCI / SAN) | Permitted candidates | Black reply (UCI / SAN) |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `7K/8/8/8/3k4/8/8/7Q w - - 0 1` | `('enter_phase', 0)` | `1.1` | `h1b7` (Qb7) | 10 (`h1b7`, `h1c6`, `h1e1`, `h1f1`, `h1f3`, ...) | `d4e5` (Ke5) |
| 2 | `7K/1Q6/8/4k3/8/8/8/8 w - - 2 2` | `('enter_phase', 2)` | `2.1` | `b7c6` (Qc6) | 2: `b7c6`, `b7d7` | `e5d4` (Kd4) |
| 3 | `7K/8/2Q5/8/3k4/8/8/8 w - - 4 3` | `('enter_phase', 3)` | `3.4` | `c6b5` (Qb5) | 1: `c6b5` | `d4e4` (Ke4) |
| 4 | `7K/8/8/1Q6/4k3/8/8/8 w - - 6 4` | `('resume_rule', '3.1')` | `3.4` | `b5c5` (Qc5) | 1: `b5c5` | `e4d3` (Kd3) |
| 5 | `7K/8/8/2Q5/8/3k4/8/8 w - - 8 5` | `('resume_rule', '3.1')` | `3.4` | `c5b4` (Qb4) | 1: `c5b4` | `d3e3` (Ke3) |
| 6 | `7K/8/8/8/1Q6/4k3/8/8 w - - 10 6` | `('resume_rule', '3.1')` | `3.4` | `b4c4` (Qc4) | 1: `b4c4` | `e3d2` (Kd2) |
| 7 | `7K/8/8/8/2Q5/8/3k4/8 w - - 12 7` | `('resume_rule', '3.1')` | `3.4` | `c4b3` (Qb3) | 1: `c4b3` | `d2e2` (Ke2) |
| 8 | `7K/8/8/8/8/1Q6/4k3/8 w - - 14 8` | `('resume_rule', '3.1')` | `3.4` | `b3c3` (Qc3) | 1: `b3c3` | `e2d1` (Kd1) |
| 9 | `7K/8/8/8/8/2Q5/8/3k4 w - - 16 9` | `('resume_rule', '3.1')` | `3.4` | `c3b2` (Qb2) | 1: `c3b2` | `d1e1` (Ke1) |
| 10 | `7K/8/8/8/8/8/1Q6/4k3 w - - 18 10` | `('resume_rule', '3.1')` | `3.4` | `b2c2` (Qc2) | 1: `b2c2` | `e1f1` (Kf1) |
| 11 | `7K/8/8/8/8/8/2Q5/5k2 w - - 20 11` | `('resume_rule', '3.1')` | `3.4` | `c2d2` (Qd2) | 1: `c2d2` | `f1g1` (Kg1) |
| 12 | `7K/8/8/8/8/8/3Q4/6k1 w - - 22 12` | `('resume_rule', '3.1')` | `3.4` | `d2e2` (Qe2) | 1: `d2e2` | `g1h1` (Kh1) |
| 13 | `7K/8/8/8/8/8/4Q3/7k w - - 24 13` | `('resume_rule', '4.1')` | `4.4` (`*`) | `h8g7` (Kg7) | 1: `h8g7` | `h1g1` (Kg1) |
| 14 | `8/6K1/8/8/8/8/4Q3/6k1 w - - 26 14` | `('resume_rule', '4.1')` | `4.4` (`*`) | `g7f6` (Kf6) | 1: `g7f6` | `g1h1` (Kh1) |
| 15 | `8/8/5K2/8/8/8/4Q3/7k w - - 28 15` | `('resume_rule', '4.1')` | `4.2` (`*`) | `f6f5` (Kf5) | 1: `f6f5` | `h1g1` (Kg1) |
| 16 | `8/8/8/5K2/8/8/4Q3/6k1 w - - 30 16` | `('resume_rule', '4.1')` | `4.2` (`*`) | `f5f4` (Kf4) | 1: `f5f4` | `g1h1` (Kh1) |
| 17 | `8/8/8/8/5K2/8/4Q3/7k w - - 32 17` | `('resume_rule', '4.1')` | `4.2` (`*`) | `f4f3` (Kf3) | 1: `f4f3` | `h1g1` (Kg1) |
| 18 | `8/8/8/8/8/5K2/4Q3/6k1 w - - 34 18` | `('resume_rule', '4.1')` | `4.1` (`*`) | `e2g2` (Qg2#) | 1: `e2g2` | *(checkmate)* |
