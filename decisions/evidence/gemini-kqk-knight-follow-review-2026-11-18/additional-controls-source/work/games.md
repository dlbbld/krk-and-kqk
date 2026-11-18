# Complete Replayed Games (KQK Knight Follow)

All five games below were generated and verified by `/work/check_games.py` calling the literal selector `/work/knight_follow.py`.

## Command to Verify All Games

```bash
python3 /work/check_games.py
```

Single-position CLI command for `/work/knight_follow.py`:

```bash
python3 /work/knight_follow.py "<FEN>" --memory phase:1
```

## Rule Coverage Across the Five Games

| Game | Start FEN | White Moves | Rules Exercised | Issues / Mismatches |
| --- | --- | --- | --- | --- |
| 1 | `8/8/8/k1K3Q1/8/8/8/8 w - - 0 1` | 9 | 1.1, 1.2, 2.1, 3.4, 3.6, 4.1, 4.2 | None (0 gaps, 0 mismatches) |
| 2 | `k7/8/1K6/8/8/8/8/2Q5 w - - 0 1` | 16 | 1.1, 1.3, 2.1, 3.4, 3.5, 4.1, 4.2 | None (0 gaps, 0 mismatches) |
| 3 | `8/8/2k5/8/8/4Q3/8/7K w - - 0 1` | 10 | 2.1, 3.1, 3.4, 4.1, 4.2 | None (0 gaps, 0 mismatches) |
| 4 | `2Q1K3/k7/8/8/8/8/8/8 w - - 0 1` | 7 | 3.2, 3.5, 4.1, 4.2 | None (0 gaps, 0 mismatches) |
| 5 | `2k5/Q7/8/8/8/8/8/4K3 w - - 0 1` | 8 | 3.3, 3.4, 4.1, 4.2 | None (0 gaps, 0 mismatches) |

**All 12 playing rules covered:** 1.1, 1.2, 1.3, 2.1, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 4.1, 4.2 (including `4.1`'s diagonal-enters-cage straight fallback in Game 4).

---

## Game 1: Full Four-Phase Walkthrough With Rule 1.2, Rule 3.6 King Waiting Move, and Tied Choices

- **Starting FEN:** `8/8/8/k1K3Q1/8/8/8/8 w - - 0 1`
- **Features exercised:** Rules 1.2 (7 ties), 1.1 (2 ties), 2.1 (check), 3.6 (5 ties; WK blocks 3.5), 3.4, 4.1, 4.2.
- **White tie-breaking choice:** First legal candidate in alphabetical UCI order whenever a rule yields tied choices.
- **Black reply policy:** Stay central: maximize Chebyshev distance from nearest corner, then minimize Manhattan distance to center (3.5, 3.5), tie-breaking by UCI ascending.
- **Result:** Checkmate in **9 White moves** (`8/kQK5/8/8/8/8/8/8 b - - 17 9`).

| Move | FEN before White's move | Remembered state (in) | Rule | White move | All permitted candidates | Black reply | Next remembered state |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/k1K3Q1/8/8/8/8 w - - 0 1` | proceed to phase 1 | 1.2 | **Qc1** (`g5c1`) | Qc1, Qd8+, Qg1, Qg8, Qh4, Qh5, Qh6 | Ka4 | continue with 1.1 |
| 2 | `8/8/8/2K5/k7/8/8/2Q5 w - - 2 2` | continue with 1.1 | 1.1 | **Qb1** (`c1b1`) | Qb1, Qb2 | Ka5 | proceed to phase 2 |
| 3 | `8/8/8/k1K5/8/8/8/1Q6 w - - 4 3` | proceed to phase 2 | 2.1 | **Qb4+** (`b1b4`) | Qb4+ | Ka6 | proceed to phase 3 |
| 4 | `8/8/k7/2K5/1Q6/8/8/8 w - - 6 4` | proceed to phase 3 | 3.6 | **Kc4** (`c5c4`) | Kc4, Kc6, Kd4, Kd5, Kd6 | Ka7 | continue with 3.1 |
| 5 | `8/k7/8/8/1QK5/8/8/8 w - - 8 5` | continue with 3.1 | 3.4 | **Qb5** (`b4b5`) | Qb5 | Ka8 | continue with 4.1 |
| 6 | `k7/8/8/1Q6/2K5/8/8/8 w - - 10 6` | continue with 4.1 | 4.1 (*) | **Kc5** (`c4c5`) | Kc5 | Ka7 | continue with 4.1 |
| 7 | `8/k7/8/1QK5/8/8/8/8 w - - 12 7` | continue with 4.1 | 4.1 (*) | **Kc6** (`c5c6`) | Kc6 | Ka8 | continue with 4.1 |
| 8 | `k7/8/2K5/1Q6/8/8/8/8 w - - 14 8` | continue with 4.1 | 4.1 (*) | **Kc7** (`c6c7`) | Kc7 | Ka7 | continue with 4.1 |
| 9 | `8/k1K5/8/1Q6/8/8/8/8 w - - 16 9` | continue with 4.1 | 4.2 (*) | **Qb7#** (`b5b7`) | Qb7# | — | finished (mate) |

---

## Game 2: Corner Stalemate-Risk Avoidance (Invalid Cage c7), Rule 1.3 Corner Reach, and 16-Move Cross-Board Chase

- **Starting FEN:** `k7/8/1K6/8/8/8/8/2Q5 w - - 0 1`
- **Features exercised:** Invalid-cage stalemate risk (Qc7 excluded), Rules 1.3 (2 ties), 1.1 (2 ties), 2.1 (king-guarded shrink), long 3.5/3.4 chase from a8 to h8, 4.1, 4.2 (16 White moves).
- **White tie-breaking choice:** First legal candidate in alphabetical UCI order whenever a rule yields tied choices.
- **Black reply policy:** Long corner-avoiding resistance: maximize Chebyshev distance from nearest corner, tie-breaking by UCI ascending.
- **Result:** Checkmate in **16 White moves** (`7k/5KQ1/8/8/8/8/8/8 b - - 31 16`).

| Move | FEN before White's move | Remembered state (in) | Rule | White move | All permitted candidates | Black reply | Next remembered state |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `k7/8/1K6/8/8/8/8/2Q5 w - - 0 1` | proceed to phase 1 | 1.3 | **Qa1+** (`c1a1`) | Qa1+, Qh1+ | Kb8 | continue with 1.1 |
| 2 | `1k6/8/1K6/8/8/8/8/Q7 w - - 2 2` | continue with 1.1 | 1.1 | **Qa7+** (`a1a7`) | Qa7+, Qg7 | Kc8 | proceed to phase 2 |
| 3 | `2k5/Q7/1K6/8/8/8/8/8 w - - 4 3` | proceed to phase 2 | 2.1 | **Qb7+** (`a7b7`) | Qb7+ | Kd8 | proceed to phase 3 |
| 4 | `3k4/1Q6/1K6/8/8/8/8/8 w - - 6 4` | proceed to phase 3 | 3.5 (*) | **Qc6** (`b7c6`) | Qc6 | Ke7 | continue with 3.1 |
| 5 | `8/4k3/1KQ5/8/8/8/8/8 w - - 8 5` | continue with 3.1 | 3.5 (*) | **Qd5** (`c6d5`) | Qd5 | Ke8 | continue with 3.1 |
| 6 | `4k3/8/1K6/3Q4/8/8/8/8 w - - 10 6` | continue with 3.1 | 3.4 | **Qd6** (`d5d6`) | Qd6 | Kf7 | continue with 3.1 |
| 7 | `8/5k2/1K1Q4/8/8/8/8/8 w - - 12 7` | continue with 3.1 | 3.5 (*) | **Qe5** (`d6e5`) | Qe5 | Kg6 | continue with 3.1 |
| 8 | `8/8/1K4k1/4Q3/8/8/8/8 w - - 14 8` | continue with 3.1 | 3.5 (*) | **Qf4** (`e5f4`) | Qf4 | Kh5 | continue with 3.1 |
| 9 | `8/8/1K6/7k/5Q2/8/8/8 w - - 16 9` | continue with 3.1 | 3.5 (*) | **Qg3** (`f4g3`) | Qg3 | Kh6 | continue with 3.1 |
| 10 | `8/8/1K5k/8/8/6Q1/8/8 w - - 18 10` | continue with 3.1 | 3.4 | **Qg4** (`g3g4`) | Qg4 | Kh7 | continue with 3.1 |
| 11 | `8/7k/1K6/8/6Q1/8/8/8 w - - 20 11` | continue with 3.1 | 3.4 | **Qg5** (`g4g5`) | Qg5 | Kh8 | continue with 4.1 |
| 12 | `7k/8/1K6/6Q1/8/8/8/8 w - - 22 12` | continue with 4.1 | 4.1 (*) | **Kc7** (`b6c7`) | Kc7 | Kh7 | continue with 4.1 |
| 13 | `8/2K4k/8/6Q1/8/8/8/8 w - - 24 13` | continue with 4.1 | 4.1 (*) | **Kd7** (`c7d7`) | Kd7 | Kh8 | continue with 4.1 |
| 14 | `7k/3K4/8/6Q1/8/8/8/8 w - - 26 14` | continue with 4.1 | 4.1 (*) | **Ke7** (`d7e7`) | Ke7 | Kh7 | continue with 4.1 |
| 15 | `8/4K2k/8/6Q1/8/8/8/8 w - - 28 15` | continue with 4.1 | 4.1 (*) | **Kf7** (`e7f7`) | Kf7 | Kh8 | continue with 4.1 |
| 16 | `7k/5K2/8/6Q1/8/8/8/8 w - - 30 16` | continue with 4.1 | 4.2 (*) | **Qg7#** (`g5g7`) | Qg7# | — | finished (mate) |

---

## Game 3: Tied Phase 2 Shrink, Tied Rule 3.4 Restore, Rule 3.1 Corner Finish, and Long Phase 4 King March

- **Starting FEN:** `8/8/2k5/8/8/4Q3/8/7K w - - 0 1`
- **Features exercised:** Phase 1 skipped, Rules 2.1 (tied area 20: Qd4/Qe5), 3.4 (tied Qc5/Qd6), 3.1 (*), 6-move 4.1 walk, 4.2.
- **White tie-breaking choice:** First legal candidate in alphabetical UCI order whenever a rule yields tied choices.
- **Black reply policy:** Corner-seeking test: minimize Chebyshev distance to nearest corner, tie-breaking by UCI ascending (drives Black into a8 to exercise Rule 3.1).
- **Result:** Checkmate in **10 White moves** (`8/kQK5/8/8/8/8/8/8 b - - 19 10`).

| Move | FEN before White's move | Remembered state (in) | Rule | White move | All permitted candidates | Black reply | Next remembered state |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `8/8/2k5/8/8/4Q3/8/7K w - - 0 1` | proceed to phase 1 | 2.1 | **Qd4** (`e3d4`) | Qd4, Qe5 | Kb7 | proceed to phase 3 |
| 2 | `8/1k6/8/8/3Q4/8/8/7K w - - 2 2` | proceed to phase 3 | 3.4 | **Qc5** (`d4c5`) | Qc5, Qd6 | Ka8 | continue with 3.1 |
| 3 | `k7/8/8/2Q5/8/8/8/7K w - - 4 3` | continue with 3.1 | 3.1 (*) | **Qb5** (`c5b5`) | Qb5 | Ka7 | continue with 4.1 |
| 4 | `8/k7/8/1Q6/8/8/8/7K w - - 6 4` | continue with 4.1 | 4.1 (*) | **Kg2** (`h1g2`) | Kg2 | Ka8 | continue with 4.1 |
| 5 | `k7/8/8/1Q6/8/8/6K1/8 w - - 8 5` | continue with 4.1 | 4.1 (*) | **Kf3** (`g2f3`) | Kf3 | Ka7 | continue with 4.1 |
| 6 | `8/k7/8/1Q6/8/5K2/8/8 w - - 10 6` | continue with 4.1 | 4.1 (*) | **Ke4** (`f3e4`) | Ke4 | Ka8 | continue with 4.1 |
| 7 | `k7/8/8/1Q6/4K3/8/8/8 w - - 12 7` | continue with 4.1 | 4.1 (*) | **Kd5** (`e4d5`) | Kd5 | Ka7 | continue with 4.1 |
| 8 | `8/k7/8/1Q1K4/8/8/8/8 w - - 14 8` | continue with 4.1 | 4.1 (*) | **Kc6** (`d5c6`) | Kc6 | Ka8 | continue with 4.1 |
| 9 | `k7/8/2K5/1Q6/8/8/8/8 w - - 16 9` | continue with 4.1 | 4.1 (*) | **Kc7** (`c6c7`) | Kc7 | Ka7 | continue with 4.1 |
| 10 | `8/k1K5/8/1Q6/8/8/8/8 w - - 18 10` | continue with 4.1 | 4.2 (*) | **Qb7#** (`b5b7`) | Qb7# | — | finished (mate) |

---

## Game 4: Edge-Rank Inversion (Rule 3.2) and Rule 4.1 Diagonal-Enters-Cage Fallback (e8 -> Ke7)

- **Starting FEN:** `2Q1K3/k7/8/8/8/8/8/8 w - - 0 1`
- **Features exercised:** Phases 1 & 2 skipped (Qb8 attacked by BK, unguarded), Rule 3.2 (*) edge-rank inversion (a1 -> a8), Rule 3.5 (*), Rule 4.1 (*) fallback straight step Ke7 when diagonal d7 enters cage, 4.2 (*).
- **White tie-breaking choice:** First legal candidate (every move in this game is uniquely forced).
- **Black reply policy:** Maximize Chebyshev distance from nearest corner, tie-breaking by UCI ascending.
- **Result:** Checkmate in **7 White moves** (`k7/1Q6/1K6/8/8/8/8/8 b - - 13 7`).

| Move | FEN before White's move | Remembered state (in) | Rule | White move | All permitted candidates | Black reply | Next remembered state |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `2Q1K3/k7/8/8/8/8/8/8 w - - 0 1` | proceed to phase 1 | 3.2 (*) | **Qc6** (`c8c6`) | Qc6 | Kb8 | continue with 3.1 |
| 2 | `1k2K3/8/2Q5/8/8/8/8/8 w - - 2 2` | continue with 3.1 | 3.5 (*) | **Qd7** (`c6d7`) | Qd7 | Ka8 | continue with 4.1 |
| 3 | `k3K3/3Q4/8/8/8/8/8/8 w - - 4 3` | continue with 4.1 | 4.1 (*) | **Ke7** (`e8e7`) | Ke7 | Kb8 | continue with 4.1 |
| 4 | `1k6/3QK3/8/8/8/8/8/8 w - - 6 4` | continue with 4.1 | 4.1 (*) | **Kd6** (`e7d6`) | Kd6 | Ka8 | continue with 4.1 |
| 5 | `k7/3Q4/3K4/8/8/8/8/8 w - - 8 5` | continue with 4.1 | 4.1 (*) | **Kc6** (`d6c6`) | Kc6 | Kb8 | continue with 4.1 |
| 6 | `1k6/3Q4/2K5/8/8/8/8/8 w - - 10 6` | continue with 4.1 | 4.1 (*) | **Kb6** (`c6b6`) | Kb6 | Ka8 | continue with 4.1 |
| 7 | `k7/3Q4/1K6/8/8/8/8/8 w - - 12 7` | continue with 4.1 | 4.2 (*) | **Qb7#** (`d7b7`) | Qb7# | — | finished (mate) |

---

## Game 5: Edge-File Inversion (Rule 3.3) Skipping Attacked Phase 2 Shrink

- **Starting FEN:** `2k5/Q7/8/8/8/8/8/4K3 w - - 0 1`
- **Features exercised:** Phases 1 & 2 skipped (Qb7 attacked by BK, unguarded), Rule 3.3 (*) edge-file inversion (h8 -> a8), Rule 3.4 reaching target cage, 5-move 4.1 walk, 4.2 (*).
- **White tie-breaking choice:** First legal candidate (every move in this game is uniquely forced).
- **Black reply policy:** Maximize Chebyshev distance from nearest corner, tie-breaking by UCI ascending.
- **Result:** Checkmate in **8 White moves** (`1k6/1Q6/1K6/8/8/8/8/8 b - - 15 8`).

| Move | FEN before White's move | Remembered state (in) | Rule | White move | All permitted candidates | Black reply | Next remembered state |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `2k5/Q7/8/8/8/8/8/4K3 w - - 0 1` | proceed to phase 1 | 3.3 (*) | **Qe7** (`a7e7`) | Qe7 | Kb8 | continue with 3.1 |
| 2 | `1k6/4Q3/8/8/8/8/8/4K3 w - - 2 2` | continue with 3.1 | 3.4 | **Qd7** (`e7d7`) | Qd7 | Ka8 | continue with 4.1 |
| 3 | `k7/3Q4/8/8/8/8/8/4K3 w - - 4 3` | continue with 4.1 | 4.1 (*) | **Kd2** (`e1d2`) | Kd2 | Kb8 | continue with 4.1 |
| 4 | `1k6/3Q4/8/8/8/8/3K4/8 w - - 6 4` | continue with 4.1 | 4.1 (*) | **Kc3** (`d2c3`) | Kc3 | Ka8 | continue with 4.1 |
| 5 | `k7/3Q4/8/8/8/2K5/8/8 w - - 8 5` | continue with 4.1 | 4.1 (*) | **Kb4** (`c3b4`) | Kb4 | Kb8 | continue with 4.1 |
| 6 | `1k6/3Q4/8/8/1K6/8/8/8 w - - 10 6` | continue with 4.1 | 4.1 (*) | **Kb5** (`b4b5`) | Kb5 | Ka8 | continue with 4.1 |
| 7 | `k7/3Q4/8/1K6/8/8/8/8 w - - 12 7` | continue with 4.1 | 4.1 (*) | **Kb6** (`b5b6`) | Kb6 | Kb8 | continue with 4.1 |
| 8 | `1k6/3Q4/1K6/8/8/8/8/8 w - - 14 8` | continue with 4.1 | 4.2 (*) | **Qb7#** (`d7b7`) | Qb7# | — | finished (mate) |
