# Games Supplement (`games-supplement.md`)

This supplement accompanies [`games.md`](file:///work/games.md) and [`first-stage-errata.md`](file:///work/first-stage-errata.md).

## 1. Status of the Five Games in `games.md`

| Game in `games.md` | Starting FEN | `chess.Board.is_valid()` | Status |
| --- | --- | --- | --- |
| **Game 1** | `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1` | `True` (`status = 0`) | **Valid** (5 White moves to checkmate; `ZB2 -> ZB4 -> ZB3 -> ZB5 -> ZB6`) |
| **Game 2** | `2k5/8/1K6/8/8/8/3Q4/8 w - - 0 1` | `True` (`status = 0`) | **Valid** (11 White moves to checkmate; `B2 -> FF5 -> FF1 -> FF5 -> FF4`) |
| **Game 3** | `k7/2K5/7Q/8/8/8/8/8 w - - 0 1` | `True` (`status = 0`) | **Valid** (8 White moves to checkmate; `B3 -> B1 -> FF5 -> FF6 -> FF5 -> FF4`) |
| ~~Game 4~~ | `8/1k6/8/1Q6/K7/8/8/8 w - - 0 1` | `False` (`status = 1024`) | **Invalid start (withdrawn):** `Qb5` attacks `Kb7` with White to move; replaced by **Game 4R** below |
| **Game 5** | `QK6/3k4/8/8/8/8/8/8 w - - 0 1` | `True` (`status = 0`) | **Valid** (14 White moves to checkmate; `B4 -> B1 -> FR1 -> FR5 -> FR4`) |

---

## 2. Replacement Game 4R — Legal Phase Two Rank Play Exercising FR2 (Tightening Square Attacked), FR1, FR5, FR6 (Wait), and FR4

- **Starting FEN:** `8/1k6/8/Q7/K7/8/8/8 w - - 0 1` (`chess.Board.is_valid() == True`, `status() == 0`)
- **Reproducibility command (using unchanged `selector.py`):**
  ```bash
  python3 /work/selector.py game --fen "8/1k6/8/Q7/K7/8/8/8 w - - 0 1" --candidate-index 0 --black-policy first
  ```
- **Raw JSON output:** [`game4_replacement_raw.json`](file:///work/game4_replacement_raw.json)
- **White tied-candidate selection policy:** `candidate_index = 0`
- **Black reply policy:** `first` (`list(board.legal_moves)[0]`)
- **Result:** Checkmate in `10` White moves (`final_fen = Q5k1/8/6K1/8/8/8/8/8 b - - 19 10`)
- **Why chosen:** With Black's king on `b7`, White's queen on `a5`, and White's king on `a4`, a rank cage of depth 3 exists (`rank(b7)=7 > rank(a5)=5 > rank(a4)=4`) and `chess.Board.is_valid()` is `True`. From `a5`, the only squares on rank 6 reachable by the queen are `a6` (along the `a`-file) and `b6` (along the `a5-d8` diagonal), both of which are attacked by Black's king on `b7`. Thus `FR1` supplies no candidate and `FR2` (*Half-cage tightening square attacked*) fires on Move 1 (`1. Qh5`), followed by `FR1` (`2. Qh7`, avoiding knight-distance square `c7` when Black steps into corner `a8`), `FR5` king approach steps, `FR6` wait move (`6. Qg7`), and `FR4` checkmate (`10. Qg8#`).

### Move 1
- **FEN before White move:** `8/1k6/8/Q7/K7/8/8/8 w - - 0 1` (`is_valid() = True`)
- **Remembered state before move:** `phase=None, transition=start, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR2`
- **All allowed candidates (1):** `a5h5` (`Qh5`, rule `FR2`, dir=rank)
- **Selected White move:** `a5h5` (`Qh5`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['b7c8', 'b7b8', 'b7a8', 'b7c7', 'b7a7', 'b7c6', 'b7b6', 'b7a6']`):** `b7c8` (`Kc8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 2
- **FEN before White move:** `2k5/8/8/7Q/K7/8/8/8 w - - 2 2` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR1`
- **All allowed candidates (2):** `h5h7` (`Qh7`, rule `FR1`, dir=rank), `h5f7` (`Qf7`, rule `FR1`, dir=rank)
- **Selected White move:** `h5h7` (`Qh7`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['c8d8', 'c8b8']`):** `c8d8` (`Kd8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 3
- **FEN before White move:** `3k4/7Q/8/8/K7/8/8/8 w - - 4 3` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `a4b5` (`Kb5`, rule `FR5`, dir=rank)
- **Selected White move:** `a4b5` (`Kb5`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['d8e8', 'd8c8']`):** `d8e8` (`Ke8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 4
- **FEN before White move:** `4k3/7Q/8/1K6/8/8/8/8 w - - 6 4` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `b5c6` (`Kc6`, rule `FR5`, dir=rank)
- **Selected White move:** `b5c6` (`Kc6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['e8f8', 'e8d8']`):** `e8f8` (`Kf8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 5
- **FEN before White move:** `5k2/7Q/2K5/8/8/8/8/8 w - - 8 5` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `c6d6` (`Kd6`, rule `FR5`, dir=rank)
- **Selected White move:** `c6d6` (`Kd6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['f8e8']`):** `f8e8` (`Ke8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 6
- **FEN before White move:** `4k3/7Q/3K4/8/8/8/8/8 w - - 10 6` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR6`
- **All allowed candidates (1):** `h7a7` (`Qa7`, rule `FR6`, dir=rank)
- **Selected White move:** `h7a7` (`Qa7`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['e8f8', 'e8d8']`):** `e8f8` (`Kf8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 7
- **FEN before White move:** `5k2/Q7/3K4/8/8/8/8/8 w - - 12 7` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `d6e6` (`Ke6`, rule `FR5`, dir=rank)
- **Selected White move:** `d6e6` (`Ke6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['f8g8', 'f8e8']`):** `f8g8` (`Kg8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 8
- **FEN before White move:** `6k1/Q7/4K3/8/8/8/8/8 w - - 14 8` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `e6f6` (`Kf6`, rule `FR5`, dir=rank)
- **Selected White move:** `e6f6` (`Kf6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['g8h8', 'g8f8']`):** `g8h8` (`Kh8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 9
- **FEN before White move:** `7k/Q7/5K2/8/8/8/8/8 w - - 16 9` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `f6g6` (`Kg6`, rule `FR5`, dir=rank)
- **Selected White move:** `f6g6` (`Kg6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`first` among `['h8g8']`):** `h8g8` (`Kg8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 10
- **FEN before White move:** `6k1/Q7/6K1/8/8/8/8/8 w - - 18 10` (`is_valid() = True`)
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR4`
- **All allowed candidates (1):** `a7a8` (`Qa8#`, rule `FR4`, dir=rank)
- **Selected White move:** `a7a8` (`Qa8#`)
- **Remembered state after White move:** `phase=Phase2, transition=terminal, next_rule=None, starting_corner=None, play_direction=rank`
- **Game termination:** `Outcome(termination=<Termination.CHECKMATE: 1>, winner=True)` (FEN after mate: `Q5k1/8/6K1/8/8/8/8/8 b - - 19 10`)
