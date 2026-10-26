# Validated Complete Sample Games Supplement (`games-supplement.md`)

This supplement identifies the **four valid complete games** from `games.md` (Games 2, 3, 4, and 5) and adds **one newly generated legal Phase Zero A (`ZA1`) example** (`/work/game_outputs/game1_zero_a_legal.json`, replacing the invalid-start `game1_zero_a.json` documented in `first-stage-errata.md`), using the unchanged selector `/work/kqk.py`.

Every starting position and every intermediate position in all five games below has been verified with `chess.Board.is_valid() == True` (`status() == 0 == chess.STATUS_VALID`) and replayed legally to `chess.Board.is_checkmate() == True`.

---

## 1. Summary of the Five Validated Complete Games

| Game Label | Raw JSON File | Starting FEN (`board.is_valid() == True`) | White Moves to Mate | Phases & Rules Exercised |
| :--- | :--- | :--- | ---: | :--- |
| **Game 1 (Legal Supplement)** | `/work/game_outputs/game1_zero_a_legal.json` | `k1K5/8/8/4Q3/8/8/8/8 w - - 0 1` | 1 | `ZERO_A`: `ZA1` (3 tied mate-in-one candidates: `Qb8#`, `Qa5#`, `Qa1#`) |
| **Game 2 (From `games.md`)** | `/work/game_outputs/game2_zero_b.json` | `k2K4/2Q5/8/8/8/8/8/8 w - - 0 1` | 4 | `ZERO_B`: `ZB2 -> ZB3 -> ZB4 -> ZB5` (with `starting_corner = "a8"` memory) |
| **Game 3 (From `games.md`)** | `/work/game_outputs/game3_r1_tie.json` | `1k6/8/8/8/8/8/8/2Q4K w - - 0 1` | 9 | `TWO -> THREE -> FIVE`: `A1 -> R1 -> M1 (x6) -> M2` |
| **Game 4 (From `games.md`)** | `/work/game_outputs/game1_b4_l_phases.json` | `Q7/2k5/8/2K5/8/8/8/8 w - - 0 1` | 10 | `ONE -> TWO -> FOUR -> FIVE`: `B1 -> A1 -> L2 -> L2 -> L1 -> M1 (x4) -> M2` |
| **Game 5 (From `games.md`)** | `/work/game_outputs/game5_b4_l3.json` | `8/8/8/8/8/1k6/8/Q1K5 w - - 0 1` | 17 | `ONE -> TWO -> THREE -> FOUR -> FIVE`: `B4 -> B1 -> A1 -> R2 -> R3 (x2) -> R2 -> R3 -> R4 -> R2 (x2) -> R1 -> L1 -> M1 (x3) -> M2` |

---

## 2. Newly Chosen Legal Phase Zero A (`ZA1`) Game

- **Raw Program Output File:** `/work/game_outputs/game1_zero_a_legal.json`
- **Reproducible Command:**
  ```bash
  python3 /work/kqk.py play "k1K5/8/8/4Q3/8/8/8/8 w - - 0 1" --white-choice first --black-policy first
  ```
- **Legality & Policy Check:**
  - Starting FEN `k1K5/8/8/4Q3/8/8/8/8 w - - 0 1` has Black's king on `a8`, White's king on `c8` (in orthogonal opposition on rank 8 with `b8` between them), and White's queen on `e5` (which attacks rank 5, file e, diagonal `a1-h8`, and diagonal `b8-h2`, leaving `a8` unattacked; `chess.Board.is_valid() == True`, `status == 0`).
  - Phase zero A entry condition holds (`bk_in_corner=True`, `in_opposition=True`).
  - Rule `ZA1` (`Play any mate in one`) returns all three legal mate-in-one moves: `Qb8#` (`e5b8`), `Qa5#` (`e5a5`), and `Qa1#` (`e5a1`).
  - With `--white-choice first`, White plays `1. Qb8#` (`e5b8`), delivering immediate checkmate on `kQK5/8/8/8/8/8/8/8 b - - 1 1`.

| Move | FEN Before White Move | Method Memory (`MethodState`) | Phase | Rule | Permitted Candidates (SAN / UCI) | Chosen White Move | Black Reply |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `k1K5/8/8/4Q3/8/8/8/8 w - - 0 1` | `{"mode": "initial", "target_phase": null, "target_rule": null, "starting_corner": null}` | `ZERO_A` | `ZA1` | Qb8#, Qa5#, Qa1# (`e5b8, e5a5, e5a1`) | **Qb8#** (`e5b8`) | *(Checkmate)* |

---

## 3. Reference to the Four Valid Complete Games Already Recorded in `games.md`

The complete move-by-move tables (showing FEN before each White move, `MethodState`, phase, selecting rule, all permitted candidates, chosen White move, and Black reply) for **Game 2** (`game2_zero_b.json`), **Game 3** (`game3_r1_tie.json`), **Game 4** (`game1_b4_l_phases.json`), and **Game 5** (`game5_b4_l3.json`) are preserved verbatim in [`games.md`](file:///work/games.md) and verified legal at every ply.
