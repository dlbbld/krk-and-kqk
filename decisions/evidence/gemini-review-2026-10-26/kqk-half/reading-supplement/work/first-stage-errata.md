# First-Stage Errata (`first-stage-errata.md`)

## 1. Invalid Starting Position in Game 4 of `games.md`

- **Errata item:** In [`games.md`](file:///work/games.md) (and [`games_raw_output.json`](file:///work/games_raw_output.json)), **Game 4** was initialized from the FEN:
  ```text
  8/1k6/8/1Q6/K7/8/8/8 w - - 0 1
  ```
- **Why it is invalid:** With White to move (`w`), White's queen on `b5` and Black's king on `b7` stand on the unobstructed `b`-file, so Black's king is already in check before White moves (`chess.Board("8/1k6/8/1Q6/K7/8/8/8 w - - 0 1").is_valid() == False`, `board.status() == 1024` / ` chess.STATUS_OPPOSITE_CHECK`).
- **How the example error occurred:** When constructing a starting position to illustrate rule `FR2` (*"Moving the queen one square along its file towards Black would tighten the half cage, but that square is attacked"*), the queen was placed on `b5` instead of `a5` (`8/1k6/8/Q7/K7/8/8/8 w - - 0 1`), without asserting `board.is_valid()` on the hand-constructed starting FEN in the game-generation script.
- **Disposition:**
  - Original [`games.md`](file:///work/games.md), [`games_raw_output.json`](file:///work/games_raw_output.json), [`reading.md`](file:///work/reading.md), and [`selector.py`](file:///work/selector.py) are **preserved unchanged**.
  - **Game 4 in `games.md` is withdrawn as an invalid starting position and does not count as a legal example.**
  - **Games 1, 2, 3, and 5** in `games.md` start from valid legal positions (`chess.Board.is_valid() == True`, `status() == 0`) and replay legally to checkmate.
  - A legal replacement example (**Game 4R**, starting from `8/1k6/8/Q7/K7/8/8/8 w - - 0 1`, where `is_valid() == True` and `status() == 0` at the start and after every ply) is recorded in [`games-supplement.md`](file:///work/games-supplement.md) and [`game4_replacement_raw.json`](file:///work/game4_replacement_raw.json), using the unchanged [`selector.py`](file:///work/selector.py).
