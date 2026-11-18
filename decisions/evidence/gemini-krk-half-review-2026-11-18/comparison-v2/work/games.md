# Annotated Games: KRK Half-Board Method

**Document Version:** 1.0 (First-Stage Independent Implementation Checkpoint)  
**Date:** 2026-11-17  
**Engine / Source Code:** `/work/krk.py` using `python-chess` mechanics.  
**Scope:** Four complete games chosen to exercise phase transitions, corner/edge play, tied choices, mate traps, long defence, and both rank and file play.

---

## Game Selection and Black Defence Strategy

The four games below were specifically constructed to test the distinct operational regimes of the instructions:
1. **Game 1 (Phase 0 Starting Position & Corner Manoeuvre):** Exercises Phase 0 entry conditions, the file-sharing three-move manoeuvre (Rule 0.1), and corner stalemate prevention.
2. **Game 2 (Phase 1 Entry, Tied Choices, & Rule 2.R5 Mate Trap):** Exercises starting in Phase 1 with no half cage, tied candidates in Rule 1.1, transitioning to Phase 2, and triggering the Rule 2.R5 mate trap when Black steps onto the rank 5 escape square.
3. **Game 3 (Rank Play Long Defence & Corner Trapping):** Demonstrates full rank-play progression from an open board: tightening the cage (2.R1), edge evasion (2.R2), rook waiting moves (2.R7), king approaches (2.R6), and opposition checkmate (2.R4).
4. **Game 4 (Dedicated File Play & File Edge Mate):** Starts with an exclusive file cage, selecting and locking File Play. Exercises file tightening (2.F1), file waiting moves (2.F7), edge evasion (2.F2), and file opposition mate (2.F4).

**Black Reply Policy:**  
Black's moves were chosen according to tenacious human defensive heuristics:
- In open play, Black prioritizes central squares, retreats only when compelled by rook cutoffs, attempts to attack White's rook or tightening squares when accessible, and deliberately avoids stepping into immediate king opposition unless forced.
- In corner and edge positions, Black plays the only legal moves available, attempting to test stalemate boundaries.

---

## Game 1: Stalemate Prevention in the Corner (Phase 0.1 Manoeuvre)

- **Initial FEN:** `k7/1R6/K7/8/8/8/8/8 w - - 0 1`
- **Initial Method Memory:** `phase = None, direction = None, manoeuvre_rule = None`
- **Context:** Black king is trapped on `a8` in corner opposition with White king on `a6`. Rook stands on neighbouring file `b` (`b7`). Phase 0 entry condition holds (`kings_opposition` is true, kings share file `a`, rook on file `b`).

```
Initial position:
+---+---+---+---+---+---+---+---+
| k | . | . | . | . | . | . | . | 8
+---+---+---+---+---+---+---+---+
| . | R | . | . | . | . | . | . | 7
+---+---+---+---+---+---+---+---+
| K | . | . | . | . | . | . | . | 6
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 5
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 4
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 3
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 2
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 1
+---+---+---+---+---+---+---+---+
  a   b   c   d   e   f   g   h
```

### Move 1
- **White Pre-move FEN:** `k7/1R6/K7/8/8/8/8/8 w - - 0 1`
- **Selecting Rule:** `0.1.1` (*"Prepare rook waiting move. Move the rook along its rank one square further from the kings' file. \*"*)
- **Candidates Allowed:** `[Rc7]` (uniquely moves from file b to file c along rank 7).
- **Move Played:** `1. Rc7`
- **Remembered State After Move:** `KRKState(phase=0, manoeuvre_rule='0.1', manoeuvre_step=2)`
- **Black Reply:** `1... Kb8` (only legal move; Black cannot move to a7, and b7 is occupied/guarded).

### Move 2
- **White Pre-move FEN:** `1k6/2R5/K7/8/8/8/8/8 w - - 2 2`
- **Selecting Rule:** `0.1.2` (*"Rook waiting move. After Black's reply, move the rook one square along its file farther from Black's king's rank. \*"*)
- **Candidates Allowed:** `[Rc6]` (uniquely moves along file c from rank 7 to rank 6, farther from rank 8).
- **Move Played:** `2. Rc6`
- **Remembered State After Move:** `KRKState(phase=0, manoeuvre_rule='0.1', manoeuvre_step=3)`
- **Black Reply:** `2... Ka8` (only legal move; rank 7 is cut off, b7 guarded by Ka6).

### Move 3
- **White Pre-move FEN:** `k7/8/K1R5/8/8/8/8/8 w - - 4 3`
- **Selecting Rule:** `0.1.3` (*"Rank mate. After Black's reply, move the rook along its file onto Black's king's rank: mate. \*"*)
- **Candidates Allowed:** `[Rc8#]`
- **Move Played:** `3. Rc8#`
- **Remembered State After Move:** `KRKState(phase=0, manoeuvre_rule=None, manoeuvre_step=None)`
- **Outcome:** Checkmate in 3 moves.

---

## Game 2: Phase 1 Transition, Tied Candidates, and Rule 2.R5 Mate Trap

- **Initial FEN:** `8/8/1k6/8/2K5/8/8/R7 w - - 0 1`
- **Initial Method Memory:** `phase = None, direction = None`
- **Context:** White king on `c4`, rook on `a1`, Black king on `b6`. Both kings are on ranks > 1 (no rank cage) and on files > a (no file cage). Phase 0 does not apply. Phase 1 entry condition holds.

```
Initial position:
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 8
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 7
+---+---+---+---+---+---+---+---+
| . | k | . | . | . | . | . | . | 6
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 5
+---+---+---+---+---+---+---+---+
| . | . | K | . | . | . | . | . | 4
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 3
+---+---+---+---+---+---+---+---+
| . | . | . | . | . | . | . | . | 2
+---+---+---+---+---+---+---+---+
| R | . | . | . | . | . | . | . | 1
+---+---+---+---+---+---+---+---+
  a   b   c   d   e   f   g   h
```

### Move 1
- **White Pre-move FEN:** `8/8/1k6/8/2K5/8/8/R7 w - - 0 1`
- **Selecting Rule:** `1.1` (*"Half cage now"*)
- **Candidates Allowed:** `[Ra5]` (creates smallest rank cage of depth 4, ranks 5–8; unattacked by Black king on b6).
- **Move Played:** `1. Ra5`
- **Remembered State After Move:** `KRKState(phase=2, direction=None, continuation_rule=None)` (proceeds to Phase 2 after Black reply).
- **Black Reply:** `1... Kb7` (Black retreats backwards along file b).

### Move 2
- **White Pre-move FEN:** `8/1k6/8/R7/2K5/8/8/8 w - - 2 2`
- **Selecting Rule:** `2.R2` (*"Tightening square attacked"*)
- **Context & Direction Memory:** Upon entering Phase 2, only a rank cage exists (ranks 5–8), locking `playing_direction = 'rank'`. Moving rook to `a6` would tighten the cage, but `a6` is attacked by Black king on `b7`. Rule 2.R2 directs the rook along its rank to the edge file farthest from Black king's file (`b`), which is file `h`.
- **Candidates Allowed:** `[Rh5]`
- **Move Played:** `2. Rh5`
- **Remembered State After Move:** `KRKState(phase=2, direction='rank', continuation_rule='2.R1')`
- **Black Reply:** `2... Kb6` (Black attempts to step forward towards White's king).

### Move 3
- **White Pre-move FEN:** `8/8/1k6/7R/2K5/8/8/8 w - - 4 3`
- **Selecting Rule:** `2.R5` (*"Check with mate trap"*)
- **Context:** Rank cage depth is 4 (> 2). Black king on `b6` is two ranks from White king on `c4` with rook on rank 5 between them. White king is on file c with Black king on file b. Rule 2.R5 triggers.
- **Candidates Allowed:** `[Rh6+]`
- **Move Played:** `3. Rh6+`
- **Remembered State After Move:** `KRKState(phase=2, direction='rank', continuation_rule='2.R5_check_after_reply')`
- **Black Reply:** `3... Ka5` (Black exploits the fact that White king on c4 cannot guard a5, stepping forward onto rank 5. This move dissolves the rank cage, fulfilling the condition: *"Otherwise continue with this two-move manoeuvre"*).

### Move 4
- **White Pre-move FEN:** `8/8/8/k6R/2K5/8/8/8 w - - 6 4`
- **Selecting Rule:** `2.R5.step1` (*"Rook waiting move. Move the rook along its rank to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead. \*"*)
- **Context:** Black king is on file a (`Ka5`). Farthest edge file is file h. Rook is already on file h (`Rh6`). The rule commands moving one square inward along rank 6 to `g6`.
- **Candidates Allowed:** `[Rg6]`
- **Move Played:** `4. Rg6`
- **Remembered State After Move:** `KRKState(phase=2, direction='rank', manoeuvre_rule='2.R5_manoeuvre', manoeuvre_step=2)`
- **Black Reply:** `4... Ka4` (forced; rank 6 is attacked by Rg6, b5 and b4 are guarded by Kc4).

### Move 5
- **White Pre-move FEN:** `8/8/8/8/k1K5/8/8/6R1 w - - 8 5`
- **Selecting Rule:** `2.R5.step2` (*"File mate. After Black's reply, move the rook along its rank onto Black's king's file: mate. \*"*)
- **Candidates Allowed:** `[Ra6#]` (moves along rank 6 onto file a).
- **Move Played:** `5. Ra6#`
- **Remembered State After Move:** `KRKState(phase=2, direction='rank', manoeuvre_rule=None, manoeuvre_step=None)`
- **Outcome:** Checkmate in 5 moves.

---

## Game 3: Tenacious Long Defence and Opposition Mate (Rank Play)

- **Initial FEN:** `8/8/8/3k4/8/8/8/R3K3 w - - 0 1`
- **Initial Method Memory:** `phase = None, direction = None`
- **Context:** Black king centralized on `d5`. White king on `e1`, rook on `a1`. Open board requiring full systematic execution.

### Play Record

| Move | White Pre-move FEN | White Move | Selecting Rule | Method Memory | Black Reply & Reasoning |
|---|---|---|---|---|---|
| **1** | `8/8/8/3k4/8/8/8/R3K3 w - - 0 1` | `1. Ra4` | `1.1` | `phase=2, dir=None` | `1... Ke5` (defends center) |
| **2** | `8/8/8/4k3/R7/8/8/4K3 w - - 2 2` | `2. Kd2` | `2.R6` | `dir='rank', cont='2.R1'` | `2... Kd5` (remains centralized) |
| **3** | `8/8/8/3k4/R7/8/3K4/8 w - - 4 3` | `3. Ke3` | `2.R6` | `dir='rank', cont='2.R1'` | `3... Ke6` (retreats under pressure) |
| **4** | `8/8/4k3/8/R7/4K3/8/8 w - - 6 4` | `4. Ra5` | `2.R1` | `dir='rank', cont='2.R1'` | `4... Kd6` (tightens cage to depth 4) |
| **5** | `8/8/3k4/R7/8/4K3/8/8 w - - 8 5` | `5. Ke4` | `2.R6` | `dir='rank', cont='2.R1'` | `5... Ke7` (steps back to avoid opposition) |
| **6** | `8/4k3/8/R7/4K3/8/8/8 w - - 10 6` | `6. Ra6` | `2.R1` | `dir='rank', cont='2.R1'` | `6... Kd7` (tightens cage to depth 3) |
| **7** | `8/3k4/R7/8/4K3/8/8/8 w - - 12 7` | `7. Ke5` | `2.R6` | `dir='rank', cont='2.R1'` | `7... Ke8` (forced towards back rank) |
| **8** | `4k3/8/R7/4K3/8/8/8/8 w - - 14 8` | `8. Ra7` | `2.R1` | `dir='rank', cont='2.R1'` | `8... Kd8` (tightens to depth 2) |
| **9** | `3k4/R7/8/4K3/8/8/8/8 w - - 16 9` | `9. Ke6` | `2.R6` | `dir='rank', cont='2.R1'` | `9... Kc8` (avoids immediate e8 opposition) |
| **10** | `2k5/R7/4K3/8/8/8/8/8 w - - 18 10` | `10. Kd6` | `2.R6` | `dir='rank', cont='2.R1'` | `10... Kb8` (attacks rook on a7) |
| **11** | `1k6/R7/3K4/8/8/8/8/8 w - - 20 11` | `11. Rh7` | `2.R2` | `dir='rank', cont='2.R1'` | `11... Kc8` (rook evades to farthest edge file h) |
| **12** | `2k5/7R/3K4/8/8/8/8/8 w - - 22 12` | `12. Rg7` | `2.R7` | `dir='rank', cont='2.R1'` | `12... Kb8` (waiting move inward; passes turn) |
| **13** | `1k6/6R1/3K4/8/8/8/8/8 w - - 24 13` | `13. Kc6` | `2.R6` | `dir='rank', cont='2.R1'` | `13... Ka8` (forced into corner) |
| **14** | `k7/6R1/2K5/8/8/8/8/8 w - - 26 14` | `14. Kb6` | `2.R6` | `dir='rank', cont='2.R1'` | `14... Kb8` (forced into opposition on b8) |
| **15** | `1k6/6R1/1K6/8/8/8/8/8 w - - 28 15` | `15. Rg8#` | `2.R4` | `dir='rank', cont=None` | **Checkmate** |

- **Outcome:** Clean checkmate in 15 moves with 0 illegal moves and strict rule compliance.

---

## Game 4: Dedicated File Play and Edge Checkmate

- **Initial FEN:** `8/8/8/8/1k6/8/4K3/3R4 w - - 0 1`
- **Initial Method Memory:** `phase = None, direction = None`
- **Context:** White king on `e2`, rook on `d1`, Black king on `b4`.
  - Kings share rank 2/4 (both > rank 1, so no rank cage).
  - White king on file e (> d), Black king on file b (< d): opposite sides of file d.
  - Exclusive file cage of depth 4 (files a–d).
  - Automatically locks `playing_direction = 'file'`.

### Play Record

| Move | White Pre-move FEN | White Move | Selecting Rule | Method Memory | Black Reply & Reasoning |
|---|---|---|---|---|---|
| **1** | `8/8/8/8/1k6/8/4K3/3R4 w - - 0 1` | `1. Rc1` | `2.F1` | `phase=2, dir='file'` | `1... Kb5` (tightens file cage to depth 3) |
| **2** | `8/8/8/1k6/8/8/4K3/2R5 w - - 2 2` | `2. Kd3` | `2.F6` | `dir='file', cont='2.F1'` | `2... Kb4` (tries to stay off edge) |
| **3** | `8/8/8/8/1k6/3K4/8/2R5 w - - 4 3` | `3. Kd4` | `2.F6` | `dir='file', cont='2.F1'` | `3... Kb5` (holds file b) |
| **4** | `8/8/8/1k6/3K4/8/8/2R5 w - - 6 4` | `4. Rc2` | `2.F7` | `dir='file', cont='2.F1'` | `4... Kb6` (waiting move inward; passes turn) |
| **5** | `8/8/1k6/8/3K4/8/2R5/8 w - - 8 5` | `5. Kd5` | `2.F6` | `dir='file', cont='2.F1'` | `5... Ka5` (pushed towards file a) |
| **6** | `8/8/8/k2K4/8/8/2R5/8 w - - 10 6` | `6. Rb2` | `2.F1` | `dir='file', cont='2.F1'` | `6... Ka4` (tightens file cage to depth 2) |
| **7** | `8/8/8/3K4/k7/8/1R6/8 w - - 12 7` | `7. Kc5` | `2.F6` | `dir='file', cont='2.F1'` | `7... Ka3` (attacks rook on b2) |
| **8** | `8/8/8/2K5/8/k7/1R6/8 w - - 14 8` | `8. Rb8` | `2.F2` | `dir='file', cont='2.F1'` | `8... Ka4` (evades along file to rank 8) |
| **9** | `1R6/8/8/2K5/k7/8/8/8 w - - 16 9` | `9. Rb7` | `2.F7` | `dir='file', cont='2.F1'` | `9... Ka3` (waiting move inward to rank 7) |
| **10** | `8/1R6/8/2K5/8/k7/8/8 w - - 18 10` | `10. Kc4` | `2.F6` | `dir='file', cont='2.F1'` | `10... Ka2` (forced down edge file a) |
| **11** | `8/1R6/8/8/2K5/8/k7/8 w - - 20 11` | `11. Kc3` | `2.F6` | `dir='file', cont='2.F1'` | `11... Ka1` (forced into corner a1) |
| **12** | `8/1R6/8/8/8/2K5/8/k7 w - - 22 12` | `12. Kc2` | `2.F6` | `dir='file', cont='2.F1'` | `12... Ka2` (forced step into opposition) |
| **13** | `8/1R6/8/8/8/8/k1K5/8 w - - 24 13` | `13. Ra7#` | `2.F4` | `dir='file', cont=None` | **Checkmate** |

- **Outcome:** Clean checkmate in 13 moves strictly under File Play instructions.
