# Complete Rule-Labelled Sample Games

Generated directly by running `/work/krk_quarter_board.py` via `/work/generate_games.py`.
No chess engine or tablebase is used for either side; White follows the literal rules of `/work/instructions.md` (with all permitted tied candidates listed on every move), and Black follows the deterministic geometric defence policy stated for each game.

### Summary Table

| Game | Start FEN | White Moves | Chess Outcome | Instruction Mismatches / Gaps / `(*)` Violations |
|---|---|---:|---|---|
| Game 1 | `8/8/5k2/8/3K4/8/8/R7 w - - 0 1` | 15 | `checkmate_prescribed` | mismatches=0, gaps=0, star_violations=0 |
| Game 2 | `8/8/3k4/8/8/5K2/8/R7 w - - 0 1` | 23 | `checkmate_prescribed` | mismatches=0, gaps=0, star_violations=0 |
| Game 3 | `k7/2KR4/8/8/8/8/8/8 w - - 0 1` | 14 | `checkmate_prescribed` | mismatches=0, gaps=0, star_violations=0 |
| Game 4 | `8/8/8/8/8/2K5/1R6/k7 w - - 0 1` | 3 | `checkmate_prescribed` | mismatches=0, gaps=0, star_violations=0 |
| Game 5 | `k7/8/K7/8/8/8/8/1R6 w - - 0 1` | 3 | `checkmate_prescribed` | mismatches=0, gaps=0, star_violations=0 |

---

## Game 1: All Five Phases (1 -> 2 -> 3 -> 4.R -> 5.R) with Rook-Harassment Defence

- **Starting FEN:** `8/8/5k2/8/3K4/8/8/R7 w - - 0 1`
- **Purpose:** Exercises every phase in sequence (Phase 1 `1.4` and `1.3` -> Phase 2 `2.2` -> Phase 3 `3.1`, `3.4`, `3.3` -> Phase 4.R `4.R4`, `4.R1`, `4.R2` -> Phase 5.R `5.R1`), including multiple tied candidate sets.
- **White tie-breaking policy:** Lexicographically first UCI move among all permitted White candidates (`white_first_lex`).
- **Black reply policy:** Rook-harassment defence (`black_harass_rook_or_corner`): captures an undefended rook immediately if legal; otherwise chooses the legal Black king move minimizing Chebyshev distance to the rook, breaking ties by minimizing distance to the nearest corner, then distance to White's king, then reverse UCI order.
- **Result:** `checkmate_prescribed` in **15 White moves** (final FEN: `5R1k/8/6K1/8/8/8/8/8 b - - 29 15`).

| # | FEN before White move | Rule | White move (all permitted) | Remembered state (entry → active → after Black) | Black reply |
|---:|---|---|---|---|---|
| 1 | `8/8/5k2/8/3K4/8/8/R7 w - - 0 1` | `1.4` | **`a1a3`** (tied: `a1a5`, `a1a4`, `a1a3`, `a1e1`, `a1d1`, `a1c1`) | `mode=proceed_phase, phase=1` → `mode=proceed_phase, phase=1` → `mode=continue_rule, phase=1, rule=1.1` | `f6e6` |
| 2 | `8/8/4k3/8/3K4/R7/8/8 w - - 2 2` | `1.3` | **`a3c3`** (tied: `a3e3`, `a3d3`, `a3c3`) | `mode=continue_rule, phase=1, rule=1.1` → `mode=continue_rule, phase=1, rule=1.1` → `mode=proceed_phase, phase=2` | `e6f6` |
| 3 | `8/8/5k2/8/3K4/2R5/8/8 w - - 4 3` | `2.2` | **`c3c5`** (tied: `c3c5`, `c3e3`) | `mode=proceed_phase, phase=2` → `mode=proceed_phase, phase=2` → `mode=proceed_phase, phase=3` | `f6e6` |
| 4 | `8/8/4k3/2R5/3K4/8/8/8 w - - 6 4` | `3.1` `(*)` | **`c5d5`** | `mode=proceed_phase, phase=3` → `mode=proceed_phase, phase=3` → `mode=continue_rule, phase=3, rule=3.1` | `e6f6` |
| 5 | `8/8/5k2/3R4/3K4/8/8/8 w - - 8 5` | `3.1` `(*)` | **`d5e5`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` | `f6g7` |
| 6 | `8/6k1/8/4R3/3K4/8/8/8 w - - 10 6` | `3.4` | **`d4d5`** (tied: `d4e4`, `d4d5`) | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` | `g7f6` |
| 7 | `8/8/5k2/3KR3/8/8/8/8 w - - 12 7` | `3.3` `(*)` | **`d5d6`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` | `f6g7` |
| 8 | `8/6k1/3K4/4R3/8/8/8/8 w - - 14 8` | `3.1` `(*)` | **`e5e6`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` | `g7f7` |
| 9 | `8/5k2/3KR3/8/8/8/8/8 w - - 16 9` | `3.3` `(*)` | **`d6d7`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` | `f7g8` |
| 10 | `6k1/3K4/4R3/8/8/8/8/8 w - - 18 10` | `3.1` `(*)` | **`e6e7`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=proceed_phase, phase=4` | `g8f8` |
| 11 | `5k2/3KR3/8/8/8/8/8/8 w - - 20 11` | `4.R4` `(*)` | **`d7e6`** | `mode=proceed_phase, phase=4` → `mode=proceed_phase, phase=4, p4=R(R_lock=f7,K_lock=g6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` | `f8g8` |
| 12 | `6k1/4R3/4K3/8/8/8/8/8 w - - 22 12` | `4.R1` `(*)` | **`e7f7`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` | `g8h8` |
| 13 | `7k/5R2/4K3/8/8/8/8/8 w - - 24 13` | `4.R4` `(*)` | **`e6f6`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` | `h8g8` |
| 14 | `6k1/5R2/5K2/8/8/8/8/8 w - - 26 14` | `4.R2` `(*)` | **`f6g6`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=f7,K_lock=g6)` → `mode=continue_rule, phase=5, rule=5.R1` | `g8h8` |
| 15 | `7k/5R2/6K1/8/8/8/8/8 w - - 28 15` | `5.R1` `(*)` | **`f7f8`** | `mode=continue_rule, phase=5, rule=5.R1` → `mode=continue_rule, phase=5, rule=5.R1` | — (mate) |

---

## Game 2: Long Defence (23 White Moves) with 3.2 Manoeuvre, 4.R3 Backward Step, and 5.R2 Wait-and-Mate

- **Starting FEN:** `8/8/3k4/8/8/5K2/8/R7 w - - 0 1`
- **Purpose:** Exercises long resistance (23 White moves), `1.4` -> `1.2` skipping Phase 2, repeated `3.3` + `3.2` two-move shrink manoeuvres, `4.R3` opposition backward step, `4.R4` diagonal and rank-approach branches, `4.R1` shrinks, `4.R2`, and `5.R2` wait-and-mate.
- **White tie-breaking policy:** Lexicographically last UCI move among all permitted White candidates (`white_last_lex`).
- **Black reply policy:** Rook-harassment defence (`black_harass_rook_or_corner`): captures undefended rook if legal; otherwise minimizes distance to rook, then nearest corner, then White king.
- **Result:** `checkmate_prescribed` in **23 White moves** (final FEN: `k1R5/8/1K6/8/8/8/8/8 b - - 45 23`).

| # | FEN before White move | Rule | White move (all permitted) | Remembered state (entry → active → after Black) | Black reply |
|---:|---|---|---|---|---|
| 1 | `8/8/3k4/8/8/5K2/8/R7 w - - 0 1` | `1.4` | **`a1g1`** (tied: `a1a4`, `a1a3`, `a1a2`, `a1g1`, `a1f1`, `a1e1`) | `mode=proceed_phase, phase=1` → `mode=proceed_phase, phase=1` → `mode=continue_rule, phase=1, rule=1.1` | `d6e5` |
| 2 | `8/8/8/4k3/8/5K2/8/6R1 w - - 2 2` | `1.2` | **`g1g4`** | `mode=continue_rule, phase=1, rule=1.1` → `mode=continue_rule, phase=1, rule=1.1` → `mode=proceed_phase, phase=3` | `e5f5` |
| 3 | `8/8/8/5k2/6R1/5K2/8/8 w - - 4 3` | `3.3` `(*)` | **`f3g3`** | `mode=proceed_phase, phase=3` → `mode=proceed_phase, phase=3` → `mode=continue_rule, phase=3, rule=3.1` | `f5f6` |
| 4 | `8/8/5k2/8/6R1/6K1/8/8 w - - 6 4` | `3.2.1` `(*)` | **`g3f4`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=manoeuvre, phase=3, manoeuvre=3.2#2` | `f6e6` |
| 5 | `8/8/4k3/8/5KR1/8/8/8 w - - 8 5` | `3.2.2` `(*)` | **`g4g5`** | `mode=manoeuvre, phase=3, manoeuvre=3.2#2` → `mode=manoeuvre, phase=3, manoeuvre=3.2#2` → `mode=continue_rule, phase=3, rule=3.1` | `e6f6` |
| 6 | `8/8/5k2/6R1/5K2/8/8/8 w - - 10 6` | `3.3` `(*)` | **`f4g4`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` | `f6f7` |
| 7 | `8/5k2/8/6R1/6K1/8/8/8 w - - 12 7` | `3.2.1` `(*)` | **`g4f5`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=manoeuvre, phase=3, manoeuvre=3.2#2` | `f7e7` |
| 8 | `8/4k3/8/5KR1/8/8/8/8 w - - 14 8` | `3.2.2` `(*)` | **`g5g6`** | `mode=manoeuvre, phase=3, manoeuvre=3.2#2` → `mode=manoeuvre, phase=3, manoeuvre=3.2#2` → `mode=continue_rule, phase=3, rule=3.1` | `e7f7` |
| 9 | `8/5k2/6R1/5K2/8/8/8/8 w - - 16 9` | `3.3` `(*)` | **`f5g5`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` | `f7f8` |
| 10 | `5k2/8/6R1/6K1/8/8/8/8 w - - 18 10` | `3.2.1` `(*)` | **`g5f6`** | `mode=continue_rule, phase=3, rule=3.1` → `mode=continue_rule, phase=3, rule=3.1` → `mode=manoeuvre, phase=3, manoeuvre=3.2#2` | `f8e8` |
| 11 | `4k3/8/5KR1/8/8/8/8/8 w - - 20 11` | `3.2.2` `(*)` | **`g6g7`** | `mode=manoeuvre, phase=3, manoeuvre=3.2#2` → `mode=manoeuvre, phase=3, manoeuvre=3.2#2` → `mode=proceed_phase, phase=4` | `e8f8` |
| 12 | `5k2/6R1/5K2/8/8/8/8/8 w - - 22 12` | `4.R3` `(*)` | **`f6g6`** | `mode=proceed_phase, phase=4` → `mode=proceed_phase, phase=4, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `f8e8` |
| 13 | `4k3/6R1/6K1/8/8/8/8/8 w - - 24 13` | `4.R1` `(*)` | **`g7f7`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `e8d8` |
| 14 | `3k4/5R2/6K1/8/8/8/8/8 w - - 26 14` | `4.R4` `(*)` | **`g6f6`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `d8e8` |
| 15 | `4k3/5R2/5K2/8/8/8/8/8 w - - 28 15` | `4.R4` `(*)` | **`f6e6`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `e8d8` |
| 16 | `3k4/5R2/4K3/8/8/8/8/8 w - - 30 16` | `4.R1` `(*)` | **`f7e7`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `d8c8` |
| 17 | `2k5/4R3/4K3/8/8/8/8/8 w - - 32 17` | `4.R1` `(*)` | **`e7d7`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `c8b8` |
| 18 | `1k6/3R4/4K3/8/8/8/8/8 w - - 34 18` | `4.R4` `(*)` | **`e6d6`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `b8c8` |
| 19 | `2k5/3R4/3K4/8/8/8/8/8 w - - 36 19` | `4.R4` `(*)` | **`d6c6`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `c8b8` |
| 20 | `1k6/3R4/2K5/8/8/8/8/8 w - - 38 20` | `4.R1` `(*)` | **`d7c7`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` | `b8a8` |
| 21 | `k7/2R5/2K5/8/8/8/8/8 w - - 40 21` | `4.R2` `(*)` | **`c6b6`** | `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=4, rule=4.R1, p4=R(R_lock=c7,K_lock=b6)` → `mode=continue_rule, phase=5, rule=5.R1` | `a8b8` |
| 22 | `1k6/2R5/1K6/8/8/8/8/8 w - - 42 22` | `5.R2.1` `(*)` | **`c7c6`** | `mode=continue_rule, phase=5, rule=5.R1` → `mode=continue_rule, phase=5, rule=5.R1` → `mode=manoeuvre, phase=5, manoeuvre=5.R2#2` | `b8a8` |
| 23 | `k7/8/1KR5/8/8/8/8/8 w - - 44 23` | `5.R2.2` `(*)` | **`c6c8`** | `mode=manoeuvre, phase=5, manoeuvre=5.R2#2` → `mode=manoeuvre, phase=5, manoeuvre=5.R2#2` | — (mate) |

---

## Game 3: Edge/Corner Shared-Line Start (2.3 Tied Choice -> 2.2 -> 4.F -> 5.F, 14 White Moves)

- **Starting FEN:** `k7/2KR4/8/8/8/8/8/8 w - - 0 1`
- **Purpose:** Exercises direct Phase 2 entry (connected, no quarter cage), Rule `2.3` tied perpendicular step (`d7d8` vs `d7d6`), the post-Black conditional returning to `2.1`, Rule `2.2` jumping directly to Phase 4.F (one-file quarter cage), full `4.F1`/`4.F4`/`4.F2` play, and `5.F2` wait-and-mate.
- **White tie-breaking policy:** Lexicographically last UCI move among all permitted White candidates (`white_last_lex`), deliberately selecting `d7d8` over `d7d6` on move 1 to test the long-branch consequence of a permitted `2.3` tie (choosing `d7d6` instead mates in 3 moves).
- **Black reply policy:** Central/delay defence (`black_stay_central_or_delay`): captures undefended rook if legal; otherwise maximizes distance from the nearest board edge, then distance from the nearest corner, then distance from White's king.
- **Result:** `checkmate_prescribed` in **14 White moves** (final FEN: `8/8/8/8/8/R7/2K5/k7 b - - 27 14`).

| # | FEN before White move | Rule | White move (all permitted) | Remembered state (entry → active → after Black) | Black reply |
|---:|---|---|---|---|---|
| 1 | `k7/2KR4/8/8/8/8/8/8 w - - 0 1` | `2.3` | **`d7d8`** (tied: `d7d8`, `d7d6`) | `mode=proceed_phase, phase=1` → `mode=proceed_phase, phase=2` → `mode=continue_rule, phase=2, rule=2.1` | `a8a7` |
| 2 | `3R4/k1K5/8/8/8/8/8/8 w - - 2 2` | `2.2` | **`d8b8`** | `mode=continue_rule, phase=2, rule=2.1` → `mode=continue_rule, phase=2, rule=2.1` → `mode=proceed_phase, phase=3` | `a7a6` |
| 3 | `1R6/2K5/k7/8/8/8/8/8 w - - 4 3` | `4.F1` `(*)` | **`b8b7`** | `mode=proceed_phase, phase=3` → `mode=proceed_phase, phase=4, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a6a5` |
| 4 | `8/1RK5/8/k7/8/8/8/8 w - - 6 4` | `4.F1` `(*)` | **`b7b6`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a5a4` |
| 5 | `8/2K5/1R6/8/k7/8/8/8 w - - 8 5` | `4.F4` `(*)` | **`c7c6`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a4a5` |
| 6 | `8/8/1RK5/k7/8/8/8/8 w - - 10 6` | `4.F4` `(*)` | **`c6c5`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a5a4` |
| 7 | `8/8/1R6/2K5/k7/8/8/8 w - - 12 7` | `4.F1` `(*)` | **`b6b5`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a4a3` |
| 8 | `8/8/8/1RK5/8/k7/8/8 w - - 14 8` | `4.F1` `(*)` | **`b5b4`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a3a2` |
| 9 | `8/8/8/2K5/1R6/8/k7/8 w - - 16 9` | `4.F4` `(*)` | **`c5c4`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a2a3` |
| 10 | `8/8/8/8/1RK5/k7/8/8 w - - 18 10` | `4.F4` `(*)` | **`c4c3`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a3a2` |
| 11 | `8/8/8/8/1R6/2K5/k7/8 w - - 20 11` | `4.F1` `(*)` | **`b4b3`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` | `a2a1` |
| 12 | `8/8/8/8/8/1RK5/8/k7 w - - 22 12` | `4.F2` `(*)` | **`c3c2`** | `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=4, rule=4.F1, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=5, rule=5.F1` | `a1a2` |
| 13 | `8/8/8/8/8/1R6/k1K5/8 w - - 24 13` | `5.F2.1` `(*)` | **`b3c3`** | `mode=continue_rule, phase=5, rule=5.F1` → `mode=continue_rule, phase=5, rule=5.F1` → `mode=manoeuvre, phase=5, manoeuvre=5.F2#2` | `a2a1` |
| 14 | `8/8/8/8/8/2R5/2K5/k7 w - - 26 14` | `5.F2.2` `(*)` | **`c3a3`** | `mode=manoeuvre, phase=5, manoeuvre=5.F2#2` → `mode=manoeuvre, phase=5, manoeuvre=5.F2#2` | — (mate) |

---

## Game 4: Stalemate-Risk Invalid 2x2 Quarter Cage Start (2.2 -> 4.F2 -> 5.F1)

- **Starting FEN:** `8/8/8/8/8/2K5/1R6/k7 w - - 0 1`
- **Purpose:** Exercises a corner stalemate-risk setup: Black's king on `a1` sits inside an *invalid* 2x2 quarter cage (`a1..b2`, guarded by `Kc3`), which would be stalemate if Black were to move. Phase 2 entry fires specifically on `'there is an invalid quarter cage'`, `2.2` resolves it into a valid one-file cage, and `4.F2` -> `5.F1` finishes directly.
- **White tie-breaking policy:** Lexicographically first UCI move among all permitted White candidates (`white_first_lex`), choosing `b2b3` from four tied `2.2` moves (`b2b3`, `b2b4`, `b2c2`, `b2d2`).
- **Black reply policy:** Rook-harassment defence (`black_harass_rook_or_corner`).
- **Result:** `checkmate_prescribed` in **3 White moves** (final FEN: `8/8/8/8/8/R7/2K5/k7 b - - 5 3`).

| # | FEN before White move | Rule | White move (all permitted) | Remembered state (entry → active → after Black) | Black reply |
|---:|---|---|---|---|---|
| 1 | `8/8/8/8/8/2K5/1R6/k7 w - - 0 1` | `2.2` | **`b2b3`** (tied: `b2b4`, `b2b3`, `b2d2`, `b2c2`) | `mode=proceed_phase, phase=1` → `mode=proceed_phase, phase=2` → `mode=proceed_phase, phase=3` | `a1a2` |
| 2 | `8/8/8/8/8/1RK5/k7/8 w - - 2 2` | `4.F2` `(*)` | **`c3c2`** | `mode=proceed_phase, phase=3` → `mode=proceed_phase, phase=4, p4=F(R_lock=b3,K_lock=c2)` → `mode=continue_rule, phase=5, rule=5.F1` | `a2a1` |
| 3 | `8/8/8/8/8/1R6/2K5/k7 w - - 4 3` | `5.F1` `(*)` | **`b3a3`** | `mode=continue_rule, phase=5, rule=5.F1` → `mode=continue_rule, phase=5, rule=5.F1` | — (mate) |

---

## Game 5: Corner Opposition Stalemate Prevention (1.1 -> Corner Mating Task A with Edge Flip)

- **Starting FEN:** `k7/8/K7/8/8/8/8/1R6 w - - 0 1`
- **Purpose:** Exercises Rule `1.1` stalemate prevention, the three-move Corner Mating Task A manoeuvre (`Corner.A.1` -> `Corner.A.2` -> `Corner.A.3`), and the step-2 board-edge reversal clause (`'If that would leave the board, move it one square the other way instead'`, moving `c1 -> c2`).
- **White tie-breaking policy:** All moves are marked `(*)` and yield unique candidates (`white_first_lex`).
- **Black reply policy:** Central/delay defence (`black_stay_central_or_delay`); in fact Black has exactly one legal reply after moves 1 and 2 (`a8b8`, then `b8a8`), matching the Note in `instructions.md`.
- **Result:** `checkmate_prescribed` in **3 White moves** (final FEN: `k1R5/8/K7/8/8/8/8/8 b - - 5 3`).

| # | FEN before White move | Rule | White move (all permitted) | Remembered state (entry → active → after Black) | Black reply |
|---:|---|---|---|---|---|
| 1 | `k7/8/K7/8/8/8/8/1R6 w - - 0 1` | `1.1->Corner.A.1` `(*)` | **`b1c1`** | `mode=proceed_phase, phase=1` → `mode=proceed_phase, phase=1` → `mode=manoeuvre, phase=1, manoeuvre=Corner.A#2` | `a8b8` |
| 2 | `1k6/8/K7/8/8/8/8/2R5 w - - 2 2` | `Corner.A.2` `(*)` | **`c1c2`** | `mode=manoeuvre, phase=1, manoeuvre=Corner.A#2` → `mode=manoeuvre, phase=1, manoeuvre=Corner.A#2` → `mode=manoeuvre, phase=1, manoeuvre=Corner.A#3` | `b8a8` |
| 3 | `k7/8/K7/8/8/8/2R5/8 w - - 4 3` | `Corner.A.3` `(*)` | **`c2c8`** | `mode=manoeuvre, phase=1, manoeuvre=Corner.A#3` → `mode=manoeuvre, phase=1, manoeuvre=Corner.A#3` | — (mate) |

