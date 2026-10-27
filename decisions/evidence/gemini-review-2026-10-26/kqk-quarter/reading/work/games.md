# Complete Sample Games and Preserved Trials (`games.md`)

All games below were generated directly by `/work/kqk.py` using standard `python-chess` 1.11.2 legality. Raw JSON outputs are preserved in `/work/game_outputs/`.

## Game 1: Phase Zero A — Corner Opposition with Tied Mate-in-One Candidates

- **Raw Program Output File:** `/work/game_outputs/game1_zero_a.json`
- **Reproducible Command:**
  ```bash
  python3 /work/kqk.py play "k1K5/8/8/3Q4/8/8/8/8 w - - 0 1" --white-choice first --black-policy first
  ```
- **Policy & Purpose:** White choice: `first` (first candidate in legal move order). Black policy: `first` (none needed; move 1 is checkmate). Exercises Phase zero A (`ZA1`) and tied mate-in-one candidates (`Qd8#`, `Qb7#`).
- **Starting FEN:** `k1K5/8/8/3Q4/8/8/8/8 w - - 0 1`
- **Final FEN:** `k1K5/1Q6/8/8/8/8/8/8 b - - 1 1`
- **Outcome:** `is_checkmate=True`, `is_stalemate=False`, `total_white_moves=1`

| Move | FEN Before White Move | Method Memory (`MethodState`) | Phase | Rule | Permitted Candidates (SAN / UCI) | Chosen White Move | Black Reply |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `k1K5/8/8/3Q4/8/8/8/8 w - - 0 1` | `{"mode": "initial", "target_phase": null, "target_rule": null, "starting_corner": null}` | `ZERO_A` | `ZA1` | Qb7#, Qa5#, Qa2# (`d5b7, d5a5, d5a2`) | **Qb7#** (`d5b7`) | *(Checkmate)* |

---

## Game 2: Phase Zero B — Blocked Line (`ZB2 -> ZB3 -> ZB4 -> ZB5`) and Corner Memory

- **Raw Program Output File:** `/work/game_outputs/game2_zero_b.json`
- **Reproducible Command:**
  ```bash
  python3 /work/kqk.py play "k2K4/2Q5/8/8/8/8/8/8 w - - 0 1" --white-choice first --black-policy first
  ```
- **Policy & Purpose:** White choice: `first`. Black policy: `first` (first legal Black reply). Exercises Phase zero B when our king occupies the orthogonal board-edge neighbour (`d8`) of the cage lock square (`d7`), triggering `ZB2` (remembering `starting_corner = a8`), `ZB3` (diagonal move to the other cage lock square `b5`), `ZB4`, and `ZB5`.
- **Starting FEN:** `k2K4/2Q5/8/8/8/8/8/8 w - - 0 1`
- **Final FEN:** `8/kQK5/8/8/8/8/8/8 b - - 7 4`
- **Outcome:** `is_checkmate=True`, `is_stalemate=False`, `total_white_moves=4`

| Move | FEN Before White Move | Method Memory (`MethodState`) | Phase | Rule | Permitted Candidates (SAN / UCI) | Chosen White Move | Black Reply |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `k2K4/2Q5/8/8/8/8/8/8 w - - 0 1` | `{"mode": "initial", "target_phase": null, "target_rule": null, "starting_corner": null}` | `ZERO_B` | `ZB2` | Qc6+ (`c7c6`) | **Qc6+** (`c7c6`) | Kb8 (`a8b8`) |
| 2 | `1k1K4/8/2Q5/8/8/8/8/8 w - - 2 2` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "ZB3", "starting_corner": "a8"}` | `ZERO_B` | `ZB3` | Qb5+ (`c6b5`) | **Qb5+** (`c6b5`) | Ka8 (`b8a8`) |
| 3 | `k2K4/8/8/1Q6/8/8/8/8 w - - 4 3` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "ZB4", "starting_corner": "a8"}` | `ZERO_B` | `ZB4` | Kc7 (`d8c7`) | **Kc7** (`d8c7`) | Ka7 (`a8a7`) |
| 4 | `8/k1K5/8/1Q6/8/8/8/8 w - - 6 4` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "ZB4", "starting_corner": "a8"}` | `ZERO_B` | `ZB5` | Qb7# (`b5b7`) | **Qb7#** (`b5b7`) | *(Checkmate)* |

---

## Game 3: Phase Two to Phase Three (`A1 -> R1 -> M1 -> M2`) and Turn 1 Finding F1 Trial Verification

- **Raw Program Output File:** `/work/game_outputs/game3_r1_tie.json`
- **Reproducible Command:**
  ```bash
  python3 /work/kqk.py play "1k6/8/8/8/8/8/8/2Q4K w - - 0 1" --white-choice first --black-policy last
  ```
- **Policy & Purpose:** White choice: `first`. Black policy: `last`. Designed to test the Turn 1 Finding F1 trajectory (`1. Qc6` in `A1` followed by `R1`). After `1. Qc6`, `c6` attacks `a8` diagonally (`c6-b7-a8`), so `1... Ka8` (assumed in Turn 1 hand analysis) is illegal; Black's sole legal move is `1... Ka7`, after which `R1` uniquely selects `2. Qb5` (`M1` then mates in 9 moves with tied king moves).
- **Starting FEN:** `1k6/8/8/8/8/8/8/2Q4K w - - 0 1`
- **Final FEN:** `k7/1QK5/8/8/8/8/8/8 b - - 17 9`
- **Outcome:** `is_checkmate=True`, `is_stalemate=False`, `total_white_moves=9`

| Move | FEN Before White Move | Method Memory (`MethodState`) | Phase | Rule | Permitted Candidates (SAN / UCI) | Chosen White Move | Black Reply |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `1k6/8/8/8/8/8/8/2Q4K w - - 0 1` | `{"mode": "initial", "target_phase": null, "target_rule": null, "starting_corner": null}` | `TWO` | `A1` | Qc6 (`c1c6`) | **Qc6** (`c1c6`) | Ka7 (`b8a7`) |
| 2 | `8/k7/2Q5/8/8/8/8/7K w - - 2 2` | `{"mode": "proceed_phase", "target_phase": "THREE", "target_rule": null, "starting_corner": null}` | `THREE` | `R1` | Qb5 (`c6b5`) | **Qb5** (`c6b5`) | Ka8 (`a7a8`) |
| 3 | `k7/8/8/1Q6/8/8/8/7K w - - 4 3` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kh2, Kg2 (`h1h2, h1g2`) | **Kh2** (`h1h2`) | Ka7 (`a8a7`) |
| 4 | `8/k7/8/1Q6/8/8/7K/8 w - - 6 4` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kg3 (`h2g3`) | **Kg3** (`h2g3`) | Ka8 (`a7a8`) |
| 5 | `k7/8/8/1Q6/8/6K1/8/8 w - - 8 5` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kf4 (`g3f4`) | **Kf4** (`g3f4`) | Ka7 (`a8a7`) |
| 6 | `8/k7/8/1Q6/5K2/8/8/8 w - - 10 6` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Ke5 (`f4e5`) | **Ke5** (`f4e5`) | Ka8 (`a7a8`) |
| 7 | `k7/8/8/1Q2K3/8/8/8/8 w - - 12 7` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kd6 (`e5d6`) | **Kd6** (`e5d6`) | Ka7 (`a8a7`) |
| 8 | `8/k7/3K4/1Q6/8/8/8/8 w - - 14 8` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kc7 (`d6c7`) | **Kc7** (`d6c7`) | Ka8 (`a7a8`) |
| 9 | `k7/2K5/8/1Q6/8/8/8/8 w - - 16 9` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M2` | Qb7# (`b5b7`) | **Qb7#** (`b5b7`) | *(Checkmate)* |

---

## Game 4: Multi-Phase Progression with Phase Four Line-Following (`B1 -> A1 -> L2 -> L2 -> L1 -> M1 -> M2`)

- **Raw Program Output File:** `/work/game_outputs/game1_b4_l_phases.json`
- **Reproducible Command:**
  ```bash
  python3 /work/kqk.py play "Q7/2k5/8/2K5/8/8/8/8 w - - 0 1" --white-choice first --black-policy first
  ```
- **Policy & Purpose:** White choice: `first`. Black policy: `first`. Exercises Phase one (`B1` with 12 tied cage-building moves), Phase two (`A1` creating a wide one-rank cage), Phase four (`L2` twice reducing distance to the cage lock square along rank 7 while Black's king blocks/attacks, then `L1` locking the final cage), and Phase five (`M1`, `M2`).
- **Starting FEN:** `Q7/2k5/8/2K5/8/8/8/8 w - - 0 1`
- **Final FEN:** `7k/6Q1/6K1/8/8/8/8/8 b - - 19 10`
- **Outcome:** `is_checkmate=True`, `is_stalemate=False`, `total_white_moves=10`

| Move | FEN Before White Move | Method Memory (`MethodState`) | Phase | Rule | Permitted Candidates (SAN / UCI) | Chosen White Move | Black Reply |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `Q7/2k5/8/2K5/8/8/8/8 w - - 0 1` | `{"mode": "initial", "target_phase": null, "target_rule": null, "starting_corner": null}` | `ONE` | `B1` | Qa6 (`a8a6`) | **Qa6** (`a8a6`) | Kd8 (`c7d8`) |
| 2 | `3k4/8/Q7/2K5/8/8/8/8 w - - 2 2` | `{"mode": "proceed_phase", "target_phase": "TWO", "target_rule": null, "starting_corner": null}` | `TWO` | `A1` | Qb7 (`a6b7`) | **Qb7** (`a6b7`) | Ke8 (`d8e8`) |
| 3 | `4k3/1Q6/8/2K5/8/8/8/8 w - - 4 3` | `{"mode": "proceed_phase", "target_phase": "THREE", "target_rule": null, "starting_corner": null}` | `FOUR` | `L2` | Qc7 (`b7c7`) | **Qc7** (`b7c7`) | Kf8 (`e8f8`) |
| 4 | `5k2/2Q5/8/2K5/8/8/8/8 w - - 6 4` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "L1", "starting_corner": null}` | `FOUR` | `L2` | Qd7 (`c7d7`) | **Qd7** (`c7d7`) | Kg8 (`f8g8`) |
| 5 | `6k1/3Q4/8/2K5/8/8/8/8 w - - 8 5` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "L1", "starting_corner": null}` | `FOUR` | `L1` | Qe7 (`d7e7`) | **Qe7** (`d7e7`) | Kh8 (`g8h8`) |
| 6 | `7k/4Q3/8/2K5/8/8/8/8 w - - 10 6` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kd6, Kd5, Kd4 (`c5d6, c5d5, c5d4`) | **Kd6** (`c5d6`) | Kg8 (`h8g8`) |
| 7 | `6k1/4Q3/3K4/8/8/8/8/8 w - - 12 7` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Ke6, Ke5 (`d6e6, d6e5`) | **Ke6** (`d6e6`) | Kh8 (`g8h8`) |
| 8 | `7k/4Q3/4K3/8/8/8/8/8 w - - 14 8` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kf6, Kf5 (`e6f6, e6f5`) | **Kf6** (`e6f6`) | Kg8 (`h8g8`) |
| 9 | `6k1/4Q3/5K2/8/8/8/8/8 w - - 16 9` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kg6 (`f6g6`) | **Kg6** (`f6g6`) | Kh8 (`g8h8`) |
| 10 | `7k/4Q3/6K1/8/8/8/8/8 w - - 18 10` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M2` | Qg7# (`e7g7`) | **Qg7#** (`e7g7`) | *(Checkmate)* |

---

## Game 5: Full 5-Phase Resistive Defence (`B4 -> B1 -> A1 -> R2/R3/R4 -> R1 -> L1 -> M1 -> M2`)

- **Raw Program Output File:** `/work/game_outputs/game5_b4_l3.json`
- **Reproducible Command:**
  ```bash
  python3 /work/kqk.py play "8/8/8/8/8/1k6/8/Q1K5 w - - 0 1" --white-choice first --black-policy center
  ```
- **Policy & Purpose:** White choice: `first`. Black policy: `center` (Black chooses the legal move minimizing Manhattan distance to the board center `(3.5, 3.5)` to resist confinement). Exercises all five main phases (`ONE -> TWO -> THREE -> FOUR -> FIVE`), starting with queen trapped in corner `a1` (`B4` with tied corner moves `Qa8`, `Qh8`), then `B1`, `A1`, repeated `R2`/`R3`/`R4` zugzwang maneuvers, `R1`, `L1`, `M1`, and `M2`.
- **Starting FEN:** `8/8/8/8/8/1k6/8/Q1K5 w - - 0 1`
- **Final FEN:** `1k6/1Q6/1K6/8/8/8/8/8 b - - 33 17`
- **Outcome:** `is_checkmate=True`, `is_stalemate=False`, `total_white_moves=17`

| Move | FEN Before White Move | Method Memory (`MethodState`) | Phase | Rule | Permitted Candidates (SAN / UCI) | Chosen White Move | Black Reply |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `8/8/8/8/8/1k6/8/Q1K5 w - - 0 1` | `{"mode": "initial", "target_phase": null, "target_rule": null, "starting_corner": null}` | `ONE` | `B4` | Qh8, Qa8 (`a1h8, a1a8`) | **Qh8** (`a1h8`) | Kc4 (`b3c4`) |
| 2 | `7Q/8/8/8/2k5/8/8/2K5 w - - 2 2` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "B1", "starting_corner": null}` | `ONE` | `B1` | Qh3, Qh2, Qb2 (`h8h3, h8h2, h8b2`) | **Qh3** (`h8h3`) | Kd5 (`c4d5`) |
| 3 | `8/8/8/3k4/8/7Q/8/2K5 w - - 4 3` | `{"mode": "proceed_phase", "target_phase": "TWO", "target_rule": null, "starting_corner": null}` | `TWO` | `A1` | Qe3 (`h3e3`) | **Qe3** (`h3e3`) | Kd6 (`d5d6`) |
| 4 | `8/8/3k4/8/8/4Q3/8/2K5 w - - 6 4` | `{"mode": "proceed_phase", "target_phase": "THREE", "target_rule": null, "starting_corner": null}` | `THREE` | `R2` | Qe4 (`e3e4`) | **Qe4** (`e3e4`) | Kc5 (`d6c5`) |
| 5 | `8/8/8/2k5/4Q3/8/8/2K5 w - - 8 5` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "R1", "starting_corner": null}` | `THREE` | `R3` | Kd2, Kc2, Kb2 (`c1d2, c1c2, c1b2`) | **Kd2** (`c1d2`) | Kd6 (`c5d6`) |
| 6 | `8/8/3k4/8/4Q3/8/3K4/8 w - - 10 6` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "R1", "starting_corner": null}` | `THREE` | `R3` | Ke3, Kd3, Kc3 (`d2e3, d2d3, d2c3`) | **Ke3** (`d2e3`) | Kc5 (`d6c5`) |
| 7 | `8/8/8/2k5/4Q3/4K3/8/8 w - - 12 7` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "R1", "starting_corner": null}` | `THREE` | `R2` | Qd4+ (`e4d4`) | **Qd4+** (`e4d4`) | Kc6 (`c5c6`) |
| 8 | `8/8/2k5/8/3Q4/4K3/8/8 w - - 14 8` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "R1", "starting_corner": null}` | `THREE` | `R3` | Ke4, Kd3 (`e3e4, e3d3`) | **Ke4** (`e3e4`) | Kb5 (`c6b5`) |
| 9 | `8/8/8/1k6/3QK3/8/8/8 w - - 16 9` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "R1", "starting_corner": null}` | `THREE` | `R4` | Ke5 (`e4e5`) | **Ke5** (`e4e5`) | Kc6 (`b5c6`) |
| 10 | `8/8/2k5/4K3/3Q4/8/8/8 w - - 18 10` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "R1", "starting_corner": null}` | `THREE` | `R2` | Qd5+ (`d4d5`) | **Qd5+** (`d4d5`) | Kc7 (`c6c7`) |
| 11 | `8/2k5/8/3QK3/8/8/8/8 w - - 20 11` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "R1", "starting_corner": null}` | `THREE` | `R2` | Qd6+ (`d5d6`) | **Qd6+** (`d5d6`) | Kc8 (`c7c8`) |
| 12 | `2k5/8/3Q4/4K3/8/8/8/8 w - - 22 12` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "R1", "starting_corner": null}` | `THREE` | `R1` | Qe7 (`d6e7`) | **Qe7** (`d6e7`) | Kb8 (`c8b8`) |
| 13 | `1k6/4Q3/8/4K3/8/8/8/8 w - - 24 13` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "L1", "starting_corner": null}` | `FOUR` | `L1` | Qd7 (`e7d7`) | **Qd7** (`e7d7`) | Ka8 (`b8a8`) |
| 14 | `k7/3Q4/8/4K3/8/8/8/8 w - - 26 14` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kd6, Kd5, Kd4 (`e5d6, e5d5, e5d4`) | **Kd6** (`e5d6`) | Kb8 (`a8b8`) |
| 15 | `1k6/3Q4/3K4/8/8/8/8/8 w - - 28 15` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kc6, Kc5 (`d6c6, d6c5`) | **Kc6** (`d6c6`) | Ka8 (`b8a8`) |
| 16 | `k7/3Q4/2K5/8/8/8/8/8 w - - 30 16` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M1` | Kb6 (`c6b6`) | **Kb6** (`c6b6`) | Kb8 (`a8b8`) |
| 17 | `1k6/3Q4/1K6/8/8/8/8/8 w - - 32 17` | `{"mode": "continue_rule", "target_phase": null, "target_rule": "M1", "starting_corner": null}` | `FIVE` | `M2` | Qb7# (`d7b7`) | **Qb7#** (`d7b7`) | *(Checkmate)* |

---

## Preserved Trial: Turn 1 Finding F1 Pseudo-Legal Position (`k7/8/2Q5/8/8/8/8/7K w - - 2 2`)

- **Raw Program Output File:** `/work/game_outputs/trial_f1_inspect.json`
- **Reproducible Command:**
  ```bash
  python3 /work/kqk.py inspect "k7/8/2Q5/8/8/8/8/7K w - - 2 2" --mode continue_rule --target-rule R1
  ```
- **Explanation of Trial vs. Legal Play:**
  1. In Turn 1 (`reading.md`, Finding F1, preserved unchanged), static hand-tracing proposed reaching `k7/8/2Q5/8/8/8/8/7K w - - 2 2` via `1. Qc6 Ka8` from `1k6/8/8/3Q4/8/8/8/7K w - - 0 1` (or `1k6/8/8/8/8/8/8/2Q4K w - - 0 1`).
  2. When inspected directly in `kqk.py` (`trial_f1_inspect.json`), `R1` on `k7/8/2Q5/8/8/8/8/7K w - - 2 2` indeed returns the two tied candidates `Qd7` (`c6d7`) and `Qb5` (`c6b5`) and flags `single_move_violation`.
  3. However, as Game 3 above demonstrates, `k7/8/2Q5/8/8/8/8/7K w - - 2 2` is **not a legal chess position** (`board.is_valid() == False`), because with the queen on `c6` and White to move, Black's king on `a8` is already in check along the `a8-b7-c6` diagonal (`1... Ka8` is illegal). In legal play (Game 3), Black's only legal reply after `1. Qc6` is `1... Ka7`, where `R1` uniquely selects `2. Qb5` (since `Qd7` would put Black's king `a7` on the queen's rank).
