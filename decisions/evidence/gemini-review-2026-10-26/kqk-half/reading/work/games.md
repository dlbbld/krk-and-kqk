# Complete Example Games (`games.md`)

All five complete games below were generated directly by [`selector.py`](file:///work/selector.py) without move filtering or post-hoc repair.
The full raw JSON output (including per-turn `rule_traces` for every checked rule) is saved in [`games_raw_output.json`](file:///work/games_raw_output.json).

## Reproducibility and Black Reply Policies

- **Command to reproduce any game:**
  ```bash
  python3 /work/selector.py game --fen "<START_FEN>" --candidate-index <IDX> --black-policy <first|last>
  ```
- **How Black replies were chosen:**
  - `first`: selects the first legal Black move in `python-chess` generator order (`list(board.legal_moves)[0]`), which prioritizes moves to higher ranks / king steps toward corner `a8`/`h8`.
  - `last`: selects the last legal Black move in `python-chess` generator order (`list(board.legal_moves)[-1]`), which prioritizes moves toward lower ranks / central files away from rank 8.
- **Failed trials / gaps / mismatches in these trials:** None occurred during these five games (`instruction_gap = False`, `single_move_violation = False`, `continuation_mismatch_detected = False` on every turn).

---

## Game 1 — Phase Zero B: Corner Finish with White King Occupying Cage Lock Square (ZB2 -> ZB4 -> ZB3 -> ZB5 -> ZB6)

- **Starting FEN:** `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1`
- **White tied-candidate selection policy:** `candidate_index = 0`
- **Black reply policy:** `last`
- **Result:** Checkmate in `5` White moves (`final_fen = 1k6/1Q6/1K6/8/8/8/8/8 b - - 9 5`)
- **Why chosen:** Exercises Phase Zero B when ZB1 is blocked because White's king already occupies the cage lock square b5 (inside [a8, b5]), forcing ZB2 (Qc6+), Black's reply Ka7 blocking d7, ZB4 (Kc5 stepping out of the cage), ZB3 (Qb5 creating the final cage), ZB5 (tied king moves Kb6/Kc6 towards support mating square c7, then arriving on c7), and ZB6 (Qb7#).

### Move 1
- **FEN before White move:** `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1`
- **Remembered state before move:** `phase=None, transition=start, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `ZB`)
- **Selecting rule:** `ZB2`
- **All allowed candidates (1):** `b6c6` (`Qc6+`, rule `ZB2`)
- **Selected White move:** `b6c6` (`Qc6+`)
- **Remembered state after White move:** `phase=ZB, transition=continue_rule, next_rule=ZB3, starting_corner=a8, play_direction=None`
- **Black reply (`last` among `['a8b8', 'a8a7']`):** `a8a7` (`Ka7`)
- **Remembered state after Black reply:** `phase=ZB, transition=continue_rule, next_rule=ZB3, starting_corner=a8, play_direction=None`

### Move 2
- **FEN before White move:** `8/k7/2Q5/1K6/8/8/8/8 w - - 2 2`
- **Remembered state before move:** `phase=ZB, transition=continue_rule, next_rule=ZB3, starting_corner=a8, play_direction=None` (Resolved phase: `ZB`)
- **Selecting rule:** `ZB4`
- **All allowed candidates (1):** `b5c5` (`Kc5`, rule `ZB4`)
- **Selected White move:** `b5c5` (`Kc5`)
- **Remembered state after White move:** `phase=ZB, transition=continue_rule, next_rule=ZB3, starting_corner=a8, play_direction=None`
- **Black reply (`last` among `['a7b8']`):** `a7b8` (`Kb8`)
- **Remembered state after Black reply:** `phase=ZB, transition=continue_rule, next_rule=ZB3, starting_corner=a8, play_direction=None`

### Move 3
- **FEN before White move:** `1k6/8/2Q5/2K5/8/8/8/8 w - - 4 3`
- **Remembered state before move:** `phase=ZB, transition=continue_rule, next_rule=ZB3, starting_corner=a8, play_direction=None` (Resolved phase: `ZB`)
- **Selecting rule:** `ZB3`
- **All allowed candidates (1):** `c6d7` (`Qd7`, rule `ZB3`)
- **Selected White move:** `c6d7` (`Qd7`)
- **Remembered state after White move:** `phase=ZB, transition=continue_rule, next_rule=ZB5, starting_corner=a8, play_direction=None`
- **Black reply (`last` among `['b8a8']`):** `b8a8` (`Ka8`)
- **Remembered state after Black reply:** `phase=ZB, transition=continue_rule, next_rule=ZB5, starting_corner=a8, play_direction=None`

### Move 4
- **FEN before White move:** `k7/3Q4/8/2K5/8/8/8/8 w - - 6 4`
- **Remembered state before move:** `phase=ZB, transition=continue_rule, next_rule=ZB5, starting_corner=a8, play_direction=None` (Resolved phase: `ZB`)
- **Selecting rule:** `ZB5`
- **All allowed candidates (1):** `c5b6` (`Kb6`, rule `ZB5`)
- **Selected White move:** `c5b6` (`Kb6`)
- **Remembered state after White move:** `phase=ZB, transition=continue_rule, next_rule=ZB5, starting_corner=a8, play_direction=None`
- **Black reply (`last` among `['a8b8']`):** `a8b8` (`Kb8`)
- **Remembered state after Black reply:** `phase=ZB, transition=continue_rule, next_rule=ZB5, starting_corner=a8, play_direction=None`

### Move 5
- **FEN before White move:** `1k6/3Q4/1K6/8/8/8/8/8 w - - 8 5`
- **Remembered state before move:** `phase=ZB, transition=continue_rule, next_rule=ZB5, starting_corner=a8, play_direction=None` (Resolved phase: `ZB`)
- **Selecting rule:** `ZB6`
- **All allowed candidates (1):** `d7b7` (`Qb7#`, rule `ZB6`)
- **Selected White move:** `d7b7` (`Qb7#`)
- **Remembered state after White move:** `phase=ZB, transition=terminal, next_rule=None, starting_corner=a8, play_direction=None`
- **Game termination:** `Outcome(termination=<Termination.CHECKMATE: 1>, winner=True)` (FEN after mate: `1k6/1Q6/1K6/8/8/8/8/8 b - - 9 5`)

---

## Game 2 — Phase One B2 (Half Cage Reached by Black Reply) -> Phase Two File Play

- **Starting FEN:** `2k5/8/1K6/8/8/8/3Q4/8 w - - 0 1`
- **White tied-candidate selection policy:** `candidate_index = 6`
- **Black reply policy:** `first`
- **Result:** Checkmate in `11` White moves (`final_fen = 8/5K1k/8/8/8/8/8/7Q b - - 21 11`)
- **Why chosen:** Exercises Phase One when B1 has no moves, B2 moves the queen to an empty edge line (1. Qc1+ on rank 1) giving check, and Black's reply (1... Kd8) steps across the c-file to create a half cage by Black's reply, triggering B2's transition directly to Phase Two.

### Move 1
- **FEN before White move:** `2k5/8/1K6/8/8/8/3Q4/8 w - - 0 1`
- **Remembered state before move:** `phase=None, transition=start, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `Phase1`)
- **Selecting rule:** `B2`
- **All allowed candidates (7):** `d2h6` (`Qh6`, rule `B2`), `d2a5` (`Qa5`, rule `B2`), `d2h2` (`Qh2`, rule `B2`), `d2a2` (`Qa2`, rule `B2`), `d2e1` (`Qe1`, rule `B2`), `d2d1` (`Qd1`, rule `B2`), `d2c1` (`Qc1+`, rule `B2`)
- **Selected White move:** `d2c1` (`Qc1+`)
- **Remembered state after White move:** `phase=Phase1, transition=after_B2, next_rule=None, starting_corner=None, play_direction=None`
- **Black reply (`first` among `['c8d8', 'c8b8', 'c8d7']`):** `c8d8` (`Kd8`)
- **Remembered state after Black reply:** `phase=Phase1, transition=proceed_phase2, next_rule=None, starting_corner=None, play_direction=None`

### Move 2
- **FEN before White move:** `3k4/8/1K6/8/8/8/8/2Q5 w - - 2 2`
- **Remembered state before move:** `phase=Phase1, transition=proceed_phase2, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `b6b7` (`Kb7`, rule `FF5`, dir=file)
- **Selected White move:** `b6b7` (`Kb7`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['d8e8', 'd8e7', 'd8d7']`):** `d8e8` (`Ke8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 3
- **FEN before White move:** `4k3/1K6/8/8/8/8/8/2Q5 w - - 4 3`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF1`
- **All allowed candidates (2):** `c1d2` (`Qd2`, rule `FF1`, dir=file), `c1d1` (`Qd1`, rule `FF1`, dir=file)
- **Selected White move:** `c1d1` (`Qd1`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['e8f8', 'e8f7', 'e8e7']`):** `e8f8` (`Kf8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 4
- **FEN before White move:** `5k2/1K6/8/8/8/8/8/3Q4 w - - 6 4`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF1`
- **All allowed candidates (2):** `d1e2` (`Qe2`, rule `FF1`, dir=file), `d1e1` (`Qe1`, rule `FF1`, dir=file)
- **Selected White move:** `d1e1` (`Qe1`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['f8g8', 'f8g7', 'f8f7']`):** `f8g8` (`Kg8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 5
- **FEN before White move:** `6k1/1K6/8/8/8/8/8/4Q3 w - - 8 5`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF1`
- **All allowed candidates (2):** `e1f2` (`Qf2`, rule `FF1`, dir=file), `e1f1` (`Qf1`, rule `FF1`, dir=file)
- **Selected White move:** `e1f1` (`Qf1`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['g8h8', 'g8h7', 'g8g7']`):** `g8h8` (`Kh8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 6
- **FEN before White move:** `7k/1K6/8/8/8/8/8/5Q2 w - - 10 6`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF1`
- **All allowed candidates (2):** `f1g2` (`Qg2`, rule `FF1`, dir=file), `f1g1` (`Qg1`, rule `FF1`, dir=file)
- **Selected White move:** `f1g1` (`Qg1`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['h8h7']`):** `h8h7` (`Kh7`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 7
- **FEN before White move:** `8/1K5k/8/8/8/8/8/6Q1 w - - 12 7`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `b7c6` (`Kc6`, rule `FF5`, dir=file)
- **Selected White move:** `b7c6` (`Kc6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['h7h8', 'h7h6']`):** `h7h8` (`Kh8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 8
- **FEN before White move:** `7k/8/2K5/8/8/8/8/6Q1 w - - 14 8`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `c6d7` (`Kd7`, rule `FF5`, dir=file)
- **Selected White move:** `c6d7` (`Kd7`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['h8h7']`):** `h8h7` (`Kh7`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 9
- **FEN before White move:** `8/3K3k/8/8/8/8/8/6Q1 w - - 16 9`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `d7e6` (`Ke6`, rule `FF5`, dir=file)
- **Selected White move:** `d7e6` (`Ke6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['h7h8', 'h7h6']`):** `h7h8` (`Kh8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 10
- **FEN before White move:** `7k/8/4K3/8/8/8/8/6Q1 w - - 18 10`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `e6f7` (`Kf7`, rule `FF5`, dir=file)
- **Selected White move:** `e6f7` (`Kf7`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['h8h7']`):** `h8h7` (`Kh7`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 11
- **FEN before White move:** `8/5K1k/8/8/8/8/8/6Q1 w - - 20 11`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF4`
- **All allowed candidates (1):** `g1h1` (`Qh1#`, rule `FF4`, dir=file)
- **Selected White move:** `g1h1` (`Qh1#`)
- **Remembered state after White move:** `phase=Phase2, transition=terminal, next_rule=None, starting_corner=None, play_direction=file`
- **Game termination:** `Outcome(termination=<Termination.CHECKMATE: 1>, winner=True)` (FEN after mate: `8/5K1k/8/8/8/8/8/7Q b - - 21 11`)

---

## Game 3 — Phase One B3 (Corner Entry & Stalemate-Risk Avoidance) -> B1 -> Phase Two with Already-Occupied King Approach Square & FF6 Wait

- **Starting FEN:** `k7/2K5/7Q/8/8/8/8/8 w - - 0 1`
- **White tied-candidate selection policy:** `candidate_index = 0`
- **Black reply policy:** `first`
- **Result:** Checkmate in `8` White moves (`final_fen = 8/k1K5/8/8/8/8/8/Q7 b - - 15 8`)
- **Why chosen:** Exercises Phase One when Black's king is in corner a8 and White's king is at c7 (where moving Q to b6 in B1 would stalemate Black and is excluded by B1's corner-knight rule). B2 is skipped because Q=h6 is already on the empty h-file; B3 moves Q to corner h8; B1 then builds a depth-1 file cage on b2 with White's king already occupying the king approach square c7, exercising FF5, FF6 (Wait), and FF4 (mate).

### Move 1
- **FEN before White move:** `k7/2K5/7Q/8/8/8/8/8 w - - 0 1`
- **Remembered state before move:** `phase=None, transition=start, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `Phase1`)
- **Selecting rule:** `B3`
- **All allowed candidates (2):** `h6h8` (`Qh8+`, rule `B3`), `h6h1` (`Qh1+`, rule `B3`)
- **Selected White move:** `h6h8` (`Qh8+`)
- **Remembered state after White move:** `phase=Phase1, transition=continue_rule, next_rule=B1, starting_corner=None, play_direction=None`
- **Black reply (`first` among `['a8a7']`):** `a8a7` (`Ka7`)
- **Remembered state after Black reply:** `phase=Phase1, transition=continue_rule, next_rule=B1, starting_corner=None, play_direction=None`

### Move 2
- **FEN before White move:** `7Q/k1K5/8/8/8/8/8/8 w - - 2 2`
- **Remembered state before move:** `phase=Phase1, transition=continue_rule, next_rule=B1, starting_corner=None, play_direction=None` (Resolved phase: `Phase1`)
- **Selecting rule:** `B1`
- **All allowed candidates (2):** `h8b8` (`Qb8+`, rule `B1`), `h8b2` (`Qb2`, rule `B1`)
- **Selected White move:** `h8b8` (`Qb8+`)
- **Remembered state after White move:** `phase=Phase1, transition=proceed_phase2, next_rule=None, starting_corner=None, play_direction=None`
- **Black reply (`first` among `['a7a6']`):** `a7a6` (`Ka6`)
- **Remembered state after Black reply:** `phase=Phase1, transition=proceed_phase2, next_rule=None, starting_corner=None, play_direction=None`

### Move 3
- **FEN before White move:** `1Q6/2K5/k7/8/8/8/8/8 w - - 4 3`
- **Remembered state before move:** `phase=Phase1, transition=proceed_phase2, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `c7c6` (`Kc6`, rule `FF5`, dir=file)
- **Selected White move:** `c7c6` (`Kc6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['a6a5']`):** `a6a5` (`Ka5`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 4
- **FEN before White move:** `1Q6/8/2K5/k7/8/8/8/8 w - - 6 4`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `c6c5` (`Kc5`, rule `FF5`, dir=file)
- **Selected White move:** `c6c5` (`Kc5`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['a5a6', 'a5a4']`):** `a5a6` (`Ka6`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 5
- **FEN before White move:** `1Q6/8/k7/2K5/8/8/8/8 w - - 8 5`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF6`
- **All allowed candidates (1):** `b8b1` (`Qb1`, rule `FF6`, dir=file)
- **Selected White move:** `b8b1` (`Qb1`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['a6a7', 'a6a5']`):** `a6a7` (`Ka7`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 6
- **FEN before White move:** `8/k7/8/2K5/8/8/8/1Q6 w - - 10 6`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `c5c6` (`Kc6`, rule `FF5`, dir=file)
- **Selected White move:** `c5c6` (`Kc6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['a7a8', 'a7a6']`):** `a7a8` (`Ka8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 7
- **FEN before White move:** `k7/8/2K5/8/8/8/8/1Q6 w - - 12 7`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF5`
- **All allowed candidates (1):** `c6c7` (`Kc7`, rule `FF5`, dir=file)
- **Selected White move:** `c6c7` (`Kc7`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`
- **Black reply (`first` among `['a8a7']`):** `a8a7` (`Ka7`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file`

### Move 8
- **FEN before White move:** `8/k1K5/8/8/8/8/8/1Q6 w - - 14 8`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FF1, starting_corner=None, play_direction=file` (Resolved phase: `Phase2`)
- **Selecting rule:** `FF4`
- **All allowed candidates (1):** `b1a1` (`Qa1#`, rule `FF4`, dir=file)
- **Selected White move:** `b1a1` (`Qa1#`)
- **Remembered state after White move:** `phase=Phase2, transition=terminal, next_rule=None, starting_corner=None, play_direction=file`
- **Game termination:** `Outcome(termination=<Termination.CHECKMATE: 1>, winner=True)` (FEN after mate: `8/k1K5/8/8/8/8/8/Q7 b - - 15 8`)

---

## Game 4 — Phase Two Rank Play Exercising FR2 (Tightening Square Attacked), FR3 (Diagonal Check), FR5, FR6 (Wait), and FR4

- **Starting FEN:** `8/1k6/8/1Q6/K7/8/8/8 w - - 0 1`
- **White tied-candidate selection policy:** `candidate_index = 0`
- **Black reply policy:** `last`
- **Result:** Checkmate in `6` White moves (`final_fen = 1k5Q/8/1K6/8/8/8/8/8 b - - 11 6`)
- **Why chosen:** Starts in a rank cage where all rank-6 squares reachable by Q=b5 (a6, b6, c6) are attacked by Black's king on b7, triggering FR2 (1. Qh5). After 1... Ka8, FR1 tightens to rank 6 (2. Qc6, avoiding knight-distance square b6 and attacked square b7); after 2... Ka7, White's king on a5 and Black's king on a7 stand in edge-file opposition with Q=c6 two squares diagonally inward from a8, triggering FR3 (3. Qd7+), followed by FR5, FR6, and FR4.

### Move 1
- **FEN before White move:** `8/1k6/8/1Q6/K7/8/8/8 w - - 0 1`
- **Remembered state before move:** `phase=None, transition=start, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR2`
- **All allowed candidates (1):** `b5h5` (`Qh5`, rule `FR2`, dir=rank)
- **Selected White move:** `b5h5` (`Qh5`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['b7c8', 'b7b8', 'b7a8', 'b7c7', 'b7a7', 'b7c6', 'b7b6', 'b7a6']`):** `b7a6` (`Ka6`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 2
- **FEN before White move:** `8/8/k7/7Q/K7/8/8/8 w - - 2 2`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR4`
- **All allowed candidates (1):** `h5h6` (`Qh6+`, rule `FR4`, dir=rank)
- **Selected White move:** `h5h6` (`Qh6+`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a6b7', 'a6a7']`):** `a6a7` (`Ka7`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 3
- **FEN before White move:** `8/k7/7Q/8/K7/8/8/8 w - - 4 3`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `a4b5` (`Kb5`, rule `FR5`, dir=rank)
- **Selected White move:** `a4b5` (`Kb5`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a7b8', 'a7a8', 'a7b7']`):** `a7b7` (`Kb7`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 4
- **FEN before White move:** `8/1k6/7Q/1K6/8/8/8/8 w - - 6 4`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR4`
- **All allowed candidates (1):** `h6h7` (`Qh7+`, rule `FR4`, dir=rank)
- **Selected White move:** `h6h7` (`Qh7+`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['b7c8', 'b7b8', 'b7a8']`):** `b7a8` (`Ka8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 5
- **FEN before White move:** `k7/7Q/8/1K6/8/8/8/8 w - - 8 5`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `b5b6` (`Kb6`, rule `FR5`, dir=rank)
- **Selected White move:** `b5b6` (`Kb6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a8b8']`):** `a8b8` (`Kb8`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 6
- **FEN before White move:** `1k6/7Q/1K6/8/8/8/8/8 w - - 10 6`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR4`
- **All allowed candidates (1):** `h7h8` (`Qh8#`, rule `FR4`, dir=rank)
- **Selected White move:** `h7h8` (`Qh8#`)
- **Remembered state after White move:** `phase=Phase2, transition=terminal, next_rule=None, starting_corner=None, play_direction=rank`
- **Game termination:** `Outcome(termination=<Termination.CHECKMATE: 1>, winner=True)` (FEN after mate: `1k5Q/8/1K6/8/8/8/8/8 b - - 11 6`)

---

## Game 5 — Phase One B4 (Queen in Corner on One Empty and One Occupied Edge Line) -> B1 -> Long Defence in Phase Two Rank Play (14 White Moves)

- **Starting FEN:** `QK6/3k4/8/8/8/8/8/8 w - - 0 1`
- **White tied-candidate selection policy:** `candidate_index = 0`
- **Black reply policy:** `last`
- **Result:** Checkmate in `14` White moves (`final_fen = 8/8/8/8/8/1K6/8/1k5Q b - - 27 14`)
- **Why chosen:** Starts with Q in corner a8 where rank 8 is occupied by WK=b8 and file a is an empty edge line (Finding F3 / Wording Point 2). B1, B2, and B3 do not apply; B4 moves Q to another corner (1. Qh1), followed by B1 (2. Qh6) and a 12-move Phase Two rank-play squeeze with repeated FR1, FR5, and non-edge FR4 checks driving Black's king down to rank 8 for mate.

### Move 1
- **FEN before White move:** `QK6/3k4/8/8/8/8/8/8 w - - 0 1`
- **Remembered state before move:** `phase=None, transition=start, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `Phase1`)
- **Selecting rule:** `B4`
- **All allowed candidates (2):** `a8h1` (`Qh1`, rule `B4`), `a8a1` (`Qa1`, rule `B4`)
- **Selected White move:** `a8h1` (`Qh1`)
- **Remembered state after White move:** `phase=Phase1, transition=continue_rule, next_rule=B1, starting_corner=None, play_direction=None`
- **Black reply (`last` among `['d7e8', 'd7d8', 'd7e7', 'd7e6', 'd7d6']`):** `d7d6` (`Kd6`)
- **Remembered state after Black reply:** `phase=Phase1, transition=continue_rule, next_rule=B1, starting_corner=None, play_direction=None`

### Move 2
- **FEN before White move:** `1K6/8/3k4/8/8/8/8/7Q w - - 2 2`
- **Remembered state before move:** `phase=Phase1, transition=continue_rule, next_rule=B1, starting_corner=None, play_direction=None` (Resolved phase: `Phase1`)
- **Selecting rule:** `B1`
- **All allowed candidates (3):** `h1h7` (`Qh7`, rule `B1`), `h1b7` (`Qb7`, rule `B1`), `h1c1` (`Qc1`, rule `B1`)
- **Selected White move:** `h1h7` (`Qh7`)
- **Remembered state after White move:** `phase=Phase1, transition=proceed_phase2, next_rule=None, starting_corner=None, play_direction=None`
- **Black reply (`last` among `['d6e6', 'd6c6', 'd6e5', 'd6d5', 'd6c5']`):** `d6c5` (`Kc5`)
- **Remembered state after Black reply:** `phase=Phase1, transition=proceed_phase2, next_rule=None, starting_corner=None, play_direction=None`

### Move 3
- **FEN before White move:** `1K6/7Q/8/2k5/8/8/8/8 w - - 4 3`
- **Remembered state before move:** `phase=Phase1, transition=proceed_phase2, next_rule=None, starting_corner=None, play_direction=None` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR1`
- **All allowed candidates (2):** `h7h6` (`Qh6`, rule `FR1`, dir=rank), `h7g6` (`Qg6`, rule `FR1`, dir=rank)
- **Selected White move:** `h7h6` (`Qh6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['c5d5', 'c5b5', 'c5d4', 'c5c4', 'c5b4']`):** `c5b4` (`Kb4`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 4
- **FEN before White move:** `1K6/8/7Q/8/1k6/8/8/8 w - - 6 4`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR1`
- **All allowed candidates (2):** `h6h5` (`Qh5`, rule `FR1`, dir=rank), `h6g5` (`Qg5`, rule `FR1`, dir=rank)
- **Selected White move:** `h6h5` (`Qh5`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['b4c4', 'b4a4', 'b4c3', 'b4b3', 'b4a3']`):** `b4a3` (`Ka3`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 5
- **FEN before White move:** `1K6/8/8/7Q/8/k7/8/8 w - - 8 5`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR1`
- **All allowed candidates (2):** `h5h4` (`Qh4`, rule `FR1`, dir=rank), `h5g4` (`Qg4`, rule `FR1`, dir=rank)
- **Selected White move:** `h5h4` (`Qh4`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a3b3', 'a3b2', 'a3a2']`):** `a3a2` (`Ka2`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 6
- **FEN before White move:** `1K6/8/8/8/7Q/8/k7/8 w - - 10 6`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR1`
- **All allowed candidates (2):** `h4h3` (`Qh3`, rule `FR1`, dir=rank), `h4g3` (`Qg3`, rule `FR1`, dir=rank)
- **Selected White move:** `h4h3` (`Qh3`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a2b2', 'a2b1', 'a2a1']`):** `a2a1` (`Ka1`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 7
- **FEN before White move:** `1K6/8/8/8/8/7Q/8/k7 w - - 12 7`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR1`
- **All allowed candidates (2):** `h3h2` (`Qh2`, rule `FR1`, dir=rank), `h3g2` (`Qg2`, rule `FR1`, dir=rank)
- **Selected White move:** `h3h2` (`Qh2`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a1b1']`):** `a1b1` (`Kb1`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 8
- **FEN before White move:** `1K6/8/8/8/8/8/7Q/1k6 w - - 14 8`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `b8c7` (`Kc7`, rule `FR5`, dir=rank)
- **Selected White move:** `b8c7` (`Kc7`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['b1c1', 'b1a1']`):** `b1a1` (`Ka1`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 9
- **FEN before White move:** `8/2K5/8/8/8/8/7Q/k7 w - - 16 9`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `c7b6` (`Kb6`, rule `FR5`, dir=rank)
- **Selected White move:** `c7b6` (`Kb6`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a1b1']`):** `a1b1` (`Kb1`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 10
- **FEN before White move:** `8/8/1K6/8/8/8/7Q/1k6 w - - 18 10`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `b6c5` (`Kc5`, rule `FR5`, dir=rank)
- **Selected White move:** `b6c5` (`Kc5`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['b1c1', 'b1a1']`):** `b1a1` (`Ka1`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 11
- **FEN before White move:** `8/8/8/2K5/8/8/7Q/k7 w - - 20 11`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `c5b4` (`Kb4`, rule `FR5`, dir=rank)
- **Selected White move:** `c5b4` (`Kb4`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a1b1']`):** `a1b1` (`Kb1`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 12
- **FEN before White move:** `8/8/8/8/1K6/8/7Q/1k6 w - - 22 12`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `b4c3` (`Kc3`, rule `FR5`, dir=rank)
- **Selected White move:** `b4c3` (`Kc3`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['b1c1', 'b1a1']`):** `b1a1` (`Ka1`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 13
- **FEN before White move:** `8/8/8/8/8/2K5/7Q/k7 w - - 24 13`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR5`
- **All allowed candidates (1):** `c3b3` (`Kb3`, rule `FR5`, dir=rank)
- **Selected White move:** `c3b3` (`Kb3`)
- **Remembered state after White move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`
- **Black reply (`last` among `['a1b1']`):** `a1b1` (`Kb1`)
- **Remembered state after Black reply:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank`

### Move 14
- **FEN before White move:** `8/8/8/8/8/1K6/7Q/1k6 w - - 26 14`
- **Remembered state before move:** `phase=Phase2, transition=continue_rule, next_rule=FR1, starting_corner=None, play_direction=rank` (Resolved phase: `Phase2`)
- **Selecting rule:** `FR4`
- **All allowed candidates (1):** `h2h1` (`Qh1#`, rule `FR4`, dir=rank)
- **Selected White move:** `h2h1` (`Qh1#`)
- **Remembered state after White move:** `phase=Phase2, transition=terminal, next_rule=None, starting_corner=None, play_direction=rank`
- **Game termination:** `Outcome(termination=<Termination.CHECKMATE: 1>, winner=True)` (FEN after mate: `8/8/8/8/8/1K6/8/1k5Q b - - 27 14`)
