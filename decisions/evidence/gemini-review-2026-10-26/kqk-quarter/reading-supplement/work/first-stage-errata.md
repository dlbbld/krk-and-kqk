# First-Stage Errata (`first-stage-errata.md`)

This errata document records initial-position chess-legality (`chess.Board.is_valid()`) errors in preserved first-stage artifacts and qualifies the corresponding findings without altering any previously saved files (`reading.md`, `kqk.py`, `README_kqk.md`, `games.md`, `usability.md`, `access.md`, or `/work/game_outputs/*.json`).

---

## 1. Invalid Starting Positions (`STATUS_OPPOSITE_CHECK = 1024`)

In standard chess mechanics (`python-chess` 1.11.2), a position with White to move is illegal (`chess.Board.is_valid() == False`, `board.status() == 1024 == chess.STATUS_OPPOSITE_CHECK`) if Black's king is already under attack by White's queen before White moves. Because `python-chess` generates moves on a `chess.Board(fen)` without calling `board.is_valid()` automatically unless requested, manually constructed FENs where the queen already lies on a rank, file, or diagonal of Black's king must be rejected as illegal starting positions.

The following four preserved trials in `/work/game_outputs/` had `board.status() == 1024` (`STATUS_OPPOSITE_CHECK`) in their starting FEN:

1. **Selected Game 1 in `games.md` (`/work/game_outputs/game1_zero_a.json`):**
   - **FEN:** `k1K5/8/8/3Q4/8/8/8/8 w - - 0 1`
   - **Legality Defect:** White's queen on `d5` attacks Black's king on `a8` along the `d5-c6-b7-a8` diagonal with White to move (`board.is_valid() == False`, status `1024`).
   - **Disposition:** Preserved in `/work/game_outputs/game1_zero_a.json` and `games.md` as an invalid trial; replaced for the valid five-game set in `games-supplement.md` by `/work/game_outputs/game1_zero_a_legal.json` (`k1K5/8/8/4Q3/8/8/8/8 w - - 0 1`, where `Qe5` does not attack `Ka8`, `board.is_valid() == True`, and `ZA1` supplies three tied mate-in-one candidates `Qb8#`, `Qa5#`, `Qa1#`).

2. **Unselected Raw Trial (`/work/game_outputs/game4_full_phases.json`):**
   - **FEN:** `8/8/3k4/3Q4/2K5/8/8/8 w - - 0 1`
   - **Legality Defect:** White's queen on `d5` is orthogonally adjacent to and attacks Black's king on `d6` with White to move (`board.is_valid() == False`, status `1024`).
   - **Disposition:** Was not selected for `games.md`, but remains preserved in `/work/game_outputs/game4_full_phases.json` and is explicitly flagged here as an invalid-start raw trial.

3. **Unselected Raw Trial (`/work/game_outputs/game5_corner_escape_long.json`):**
   - **FEN:** `7Q/6k1/8/8/8/8/8/K7 w - - 0 1`
   - **Legality Defect:** White's queen on `h8` is diagonally adjacent to and attacks Black's king on `g7` with White to move (`board.is_valid() == False`, status `1024`).
   - **Disposition:** Was not selected for `games.md`, but remains preserved in `/work/game_outputs/game5_corner_escape_long.json` and is explicitly flagged here as an invalid-start raw trial.

4. **Turn 1 Finding F1 Counterexample Trial (`/work/game_outputs/trial_f1_inspect.json`):**
   - **FEN:** `k7/8/2Q5/8/8/8/8/7K w - - 2 2`
   - **Legality Defect:** As already identified in Turn 3 (`games.md` Preserved Trial section and `access.md` Section 8.D) and independently confirmed by the coordinator replay, White's queen on `c6` attacks Black's king on `a8` along the `c6-b7-a8` diagonal with White to move (`board.is_valid() == False`, status `1024`).
   - **Qualification of Finding F1 in `reading.md`:** Finding F1 in `reading.md` (which proposed `1. Qc6 Ka8` reaching `k7/8/2Q5/8/8/8/8/7K w - - 2 2` as a single-move `*` violation in `R1`) is retracted as a legal-play counterexample because `1... Ka8` is illegal into check from `Qc6`. In any legal White-to-move position with queen on `c6` and corner `a8`, Black's king can only occupy `b8` or `a7`, from which `R1` uniquely selects `Qd7` (when BK is on `b8`) or `Qb5` (when BK is on `a7`).
