# Exhaustive Measurement Report (`measurement.md`)

## Summary Table

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) | 36 |
| Mean L(s), each start weighted once, to nine decimals | 24.908864633 |
| States reached (board together with remembered state) | 176672 |
| Failure types and number of affected starts | None (0) |
| Instruction-gap results, rules and affected starts | None (0) |
| Rules marked as one-move rules that gave no move or several | None (0) |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | None (0) |
| Threefold repetition possible? | No |
| Exhaustive run complete? | Yes |

- **Total sum of $L(s)$ across all 175,168 legal starts**: $\sum_{s} L(s) = 4,363,236$, giving $\text{Mean } L(s) = \frac{4,363,236}{175,168} \approx 24.908864632809645$ (`24.908864633` to nine decimals).
- **Witnesses for failures, instruction gaps, one-move rule violations, or early game ends under continuation rules**: All four counts are **zero** (`0`) across all 175,168 starting positions and all 176,672 reachable states. Every applicable rule marked `(*)` permits a single unique legal move; every terminal rule (`1.1`/`2.1` mate step, `5.R1`, `5.R2(2)`, `5.F1`, `5.F2(2)`) delivers immediate checkmate; and no rule requiring a Black reply and continuation ever ends the game on White's move.

---

## Analytic Derivation of Legal Starting Positions (175,168)

A legal starting position has White's king (`wk`), White's rook (`wr`), and Black's king (`bk`) on three distinct squares of the 64-square board, with White to move, no castling rights, en passant `-`, and half-move clock `0`:

1. **Valid king placements `(wk, bk)`** (kings not on the same or adjacent squares, i.e., Chebyshev distance $> 1$):
   - `bk` on one of the $4$ corner squares (`a1, h1, a8, h8`): excludes $4$ squares, leaving $64 - 4 = 60$ squares for `wk` $\implies 4 \times 60 = 240$ pairs.
   - `bk` on one of the $24$ non-corner edge squares: excludes $6$ squares, leaving $64 - 6 = 58$ squares for `wk` $\implies 24 \times 58 = 1,392$ pairs.
   - `bk` on one of the $36$ interior squares (`b2..g7`): excludes $9$ squares, leaving $64 - 9 = 55$ squares for `wk` $\implies 36 \times 55 = 1,980$ pairs.
   - **Total valid `(wk, bk)` pairs**: $240 + 1,392 + 1,980 = 3,612$.

2. **Valid rook placements `wr` for each `(wk, bk)` pair** (since it is White to move, Black's king `bk` cannot already be in check from `wr`):
   - Without `wk` blocking, `bk`'s rank ($7$ other squares) and file ($7$ other squares) contain $14$ squares that attack `bk`.
   - **Case A (`wk` does not share a rank or file with `bk`)**:
     - On each of the $16$ lines (8 ranks + 8 files) of length 8, there are $6 \times 7 = 42$ ordered pairs of non-adjacent squares, giving $16 \times 42 = 672$ aligned `(wk, bk)` pairs and $3,612 - 672 = 2,940$ non-aligned `(wk, bk)` pairs.
     - For each of the $2,940$ non-aligned pairs, `wk` neither occupies nor blocks any of the $14$ rook-check squares, leaving $62 - 14 = 48$ valid squares for `wr`.
     - Contribution: $2,940 \times 48 = 141,120$.
   - **Case B (`wk` shares a rank or file with `bk`)**:
     - For each of the $672$ aligned pairs, `wk` occupies $1$ of the $14$ squares on `bk`'s rank/file and shadows (blocks) all squares strictly behind `wk` along the ray from `bk`.
     - Without shadowing, there are $62 - (14 - 1) = 49$ valid squares per aligned pair ($672 \times 49 = 32,928$).
     - On a single 8-square line ($0 \le i, j, k \le 7$), a shadowed rook square `k` behind `wk = j` from `bk = i` satisfies either $0 \le i < i+1 < j < k \le 7$ (of which there are $\sum_{d=1}^{5} \frac{d(d+1)}{2} = 1 + 3 + 6 + 10 + 15 = 35$ triples) or symmetrically $0 \le k < j < i-1 < i \le 7$ ($35$ triples), giving $35 + 35 = 70$ shadowed triples per line. Across all $16$ lines, this adds $16 \times 70 = 1,120$ shadowed positions.
     - Contribution: $32,928 + 1,120 = 34,048$.
   - **Total legal starting positions**:
     $$141,120 + 34,048 = 175,168.$$

---

## Breakdown of Reached States (176,672)

Every reachable White-to-move state `(board, remembered_state)` falls into either an active phase entry/continuation point or a pending multi-move manoeuvre step:

| Remembered State Mode | Description | Count |
| --- | --- | --- |
| `PHASE_1` | Phase 1 rule check starting at `1.1` | 155,512 |
| `PHASE_2` | Phase 2 rule check starting at `2.1` | 8,504 |
| `PHASE_3` | Phase 3 rule check starting at `3.1` | 10,240 |
| `PHASE_4_R(rook_lock, king_lock)` | Phase 4 one-rank rule check at `4.R1` with fixed lock squares | 448 |
| `PHASE_4_F(rook_lock, king_lock)` | Phase 4 one-file rule check at `4.F1` with fixed lock squares | 448 |
| `PHASE_5_R` | Phase 5 one-rank rule check starting at `5.R1` | 8 |
| `PHASE_5_F` | Phase 5 one-file rule check starting at `5.F1` | 8 |
| **Subtotal (non-manoeuvre states)** | **Exact partition of all 175,168 legal boards** | **175,168** |
| `M_1_1_A2` | Rule `1.1` Rare corner start mate (A, step 2) | 16 |
| `M_1_1_A3` | Rule `1.1` Rare corner start mate (A, step 3) | 12 |
| `M_1_1_B2` | Rule `1.1` Rare corner start mate (B, step 2) | 16 |
| `M_1_1_B3` | Rule `1.1` Rare corner start mate (B, step 3) | 12 |
| `M_2_1_A2` | Rule `2.1` Rare corner start mate (A, step 2) | 12 |
| `M_2_1_A3` | Rule `2.1` Rare corner start mate (A, step 3) | 12 |
| `M_2_1_B2` | Rule `2.1` Rare corner start mate (B, step 2) | 12 |
| `M_2_1_B3` | Rule `2.1` Rare corner start mate (B, step 3) | 12 |
| `M_3_2_2` | Rule `3.2` step 2 (`Shrink with rook`) | 1,392 |
| `M_5_R2_2` | Rule `5.R2` step 2 (`Rank mate`) | 4 |
| `M_5_F2_2` | Rule `5.F2` step 2 (`File mate`) | 4 |
| **Subtotal (pending manoeuvre states)** | **Reached across 1,496 distinct boards (8 boards reach 2 manoeuvre states)** | **1,504** |
| **Total reached `(board, remembered_state)`** | | **176,672** |

Because every non-manoeuvre continuation (`1.4 -> 1.1`, `2.3 -> 2.1`, `3.1/3.2/3.3/3.4 -> 3.1`, `4.R* -> 4.R1`, `4.F* -> 4.F1`, `4.R2 -> 5.R1`, `4.F2 -> 5.F1`) lands on a board whose phase entry conditions and Phase 4 lock squares match `enter_from_phase(1, wk, wr, bk)` with **zero** differences across the entire reachable graph, the count `176,672` is invariant across state representations (whether storing full `(phase, pending_step, lock_squares)` or minimal `(pending_step, lock_squares)`).

---

## Cycle and Board-History Repetition Analysis (Both Sides' Turns)

1. **No `(board, remembered_state)` cycles**:
   Topological sorting of the 176,672-node state transition graph succeeds completely (`topo.size() == 176,672`), proving that the state graph is a strict Directed Acyclic Graph (DAG). No `(board, remembered_state)` pair can ever be visited twice in any permitted game.

2. **White-to-move board repetitions**:
   - Since `(board, remembered_state)` never repeats, a White-to-move board `B` can repeat during a game only if `B` is visited under two different remembered states $s_1 \neq s_2$ where state $(B, s_1)$ can reach state $(B, s_2)$.
   - Out of 175,168 boards, 1,488 occur with 2 remembered states and 8 occur with 3 remembered states.
   - Exhaustive reachability over all multi-state boards finds **64 ordered pairs** of states on the same White-to-move board where the non-manoeuvre state $(B, s_1)$ reaches a pending manoeuvre state $(B, s_2)$ (producing a **2-fold** board repetition), and **0** chains of length 3 (`white_3fold = 0`, maximum occurrences of any White-to-move board on any game history = **2**).

3. **Black-to-move board repetitions**:
   - A Black-to-move board $B_{\text{black}}$ can repeat during a game only if two distinct White states $u_1 \neq u_2$ both have a permitted White move resulting in $B_{\text{black}}$, and a legal Black reply from $B_{\text{black}}$ after $u_1$'s move can reach $u_2$.
   - Exhaustive reachability across all Black-to-move boards produced by $\ge 2$ White states finds **56 ordered pairs** $(u_1, u_2)$ where $B_{\text{black}}$ can repeat a second time (`black_2fold = 56`), and **0** chains of length 3 (`black_3fold = 0`, maximum occurrences of any Black-to-move board on any game history = **2**).

4. **Conclusion**: Threefold repetition is **impossible** (`No`) on both White's and Black's turns across all permitted games from all 175,168 starting positions.

5. **Concrete Witness of a 2-Fold Board Repetition (and Why It Cannot Reach 3-Fold)**:
   - **Starting FEN**: `8/8/8/8/8/2R5/k7/2K5 w - - 0 1` (White: `Kc1, Rc3`; Black: `Ka2`)
   - **Move 1** (state `PHASE_1`): Rule `1.3` plays `1. Rc2+` (`c3c2:1.3`), connecting the rook to `Kc1`. Black's only legal reply is `1...Ka1` (`a2a1`), into the corner.
   - **Move 2** (state `PHASE_2`): Now `bk = a1` is in a corner in opposition with `wk = c1`. Rule `2.1` (Rare corner start mate B, step 1) plays `2. Rc3` (`c2c3:2.1`). Black's only legal reply is `2...Ka2` (`a1a2`).
   - **Move 3** (state `M_2_1_B2`): After `2...Ka2`, the White-to-move board is `8/8/8/8/8/2R5/k7/2K5 w - -`, **repeating the starting board a second time**. However, the remembered state is now `M_2_1_B2` (step 2 of `2.1`) rather than `PHASE_1`, so White must play `3. Rd3` (`c3d3:2.1`), forcing `3...Ka1`, and mates on move 4 with `4. Ra3#` (`d3a3:2.1`).
   - Similarly, if started one move earlier from `8/8/8/8/8/7R/k7/2K5 w - - 0 1` (`1. Rc3+ {1.4} Ka1 2. Rc2 {1.3} Ka2 3. Rd2+ {2.3} Ka1 4. Rd3 {2.1} ...`) or `8/8/8/8/8/3R4/k7/2K5 w - - 0 1`, a Black-to-move board can occur at most twice (once after a Phase 1/2 setup move and once during the `1.1`/`2.1` manoeuvre) and never a third time.

---

## Distribution of $L(s)$ Across All 175,168 Starting Positions

| $L(s)$ | Starts | $L(s)$ | Starts | $L(s)$ | Starts | $L(s)$ | Starts |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 344 | 10 | 1,588 | 19 | 4,864 | 28 | 15,496 |
| 2 | 64 | 11 | 1,860 | 20 | 4,072 | 29 | 7,700 |
| 3 | 264 | 12 | 2,416 | 21 | 8,804 | 30 | 9,948 |
| 4 | 136 | 13 | 2,508 | 22 | 8,384 | 31 | 12,412 |
| 5 | 408 | 14 | 2,328 | 23 | 5,340 | 32 | 6,304 |
| 6 | 532 | 15 | 3,576 | 24 | 10,968 | 33 | 5,864 |
| 7 | 796 | 16 | 2,512 | 25 | 11,552 | 34 | 9,912 |
| 8 | 888 | 17 | 2,828 | 26 | 5,860 | 35 | 4,376 |
| 9 | 1,420 | 18 | 6,284 | 27 | 11,464 | 36 | 1,096 |

---

## Witness Longest Lines ($L(s) = 36$)

There are `1,096` starting positions with the maximum $L(s) = 36$ White moves (including the companion's longest-defence starting position `7R/8/8/8/8/4k3/8/1K6 w - - 0 1`).

### Witness 1 (Lexicographically first start with $L(s) = 36$, File Finish)
- **Starting FEN**: `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1` (White: `Kb1, Rd3`; Black: `Ke1`)
- **Initial Remembered State**: `PHASE_1` (rule check starting at `1.1`)
- **Permitted Starting Moves (`1.4`)**: `d3a3 d3b3 d3c3 d3d1 d3d2`
- **36-Move Line (UCI with rule number for each White move)**:
  ```text
  1. d3a3:1.4 e1d2 2. a3a1:1.3 d2c3 3. a1a2:2.2 c3b3 4. b1a1:3.4 b3c3
  5. a2b2:3.1 c3d3 6. a1b1:3.3 d3c3 7. b1c1:3.4 c3c4 8. c1c2:3.2 c4d4
  9. b2b3:3.2 d4c4 10. c2b2:3.4 c4d4 11. b3c3:3.1 d4e4 12. b2c2:3.3 e4d4
  13. c2d2:3.4 d4d5 14. d2d3:3.2 d5e5 15. c3c4:3.2 e5d5 16. d3c3:3.4 d5e5
  17. c4d4:3.1 e5f5 18. c3d3:3.3 f5e5 19. d3e3:3.4 e5e6 20. e3e4:3.2 e6f6
  21. d4d5:3.2 f6e6 22. e4d4:3.4 e6f6 23. d5e5:3.1 f6g6 24. d4e4:3.3 g6f6
  25. e4f4:3.4 f6f7 26. f4f5:3.2 f7g7 27. e5e6:3.2 g7f7 28. f5e5:3.4 f7g7
  29. e6f6:3.1 g7h7 30. e5f5:3.3 h7g7 31. f5g5:3.4 g7h8 32. f6g6:3.1 h8h7
  33. g5f6:4.F4 h7h8 34. f6f7:4.F2 h8h7 35. g6f6:5.F2 h7h8 36. f6h6:5.F2#
  ```

### Witness 2 (Companion's Longest-Defence Start, Rank Finish)
- **Starting FEN**: `7R/8/8/8/8/4k3/8/1K6 w - - 0 1` (White: `Kb1, Rh8`; Black: `Ke3`)
- **Initial Remembered State**: `PHASE_1` (rule check starting at `1.1`)
- **Permitted Starting Moves (`1.4`)**: `h8a8 h8b8 h8c8 h8h1 h8h2`
- **36-Move Line (SAN & UCI with rule number for each White move)**:
  ```text
  1. Ra8 (h8a8:1.4) Kd2 2. Ra1 (a8a1:1.3) Kc3 3. Ra2 (a1a2:2.2) Kb3 4. Ka1 (b1a1:3.4) Kc4
  5. Rb2 (a2b2:3.1) Kd4 6. Ka2 (a1a2:3.3) Kc3 7. Ka3 (a2a3:3.4) Kd3 8. Kb3 (a3b3:3.2) Ke4
  9. Rc2 (b2c2:3.2) Kd3 10. Kb2 (b3b2:3.4) Ke4 11. Rc3 (c2c3:3.1) Ke5 12. Kb3 (b2b3:3.3) Kd4
  13. Kb4 (b3b4:3.4) Ke4 14. Kc4 (b4c4:3.2) Kf5 15. Rd3 (c3d3:3.2) Ke4 16. Kc3 (c4c3:3.4) Kf5
  17. Rd4 (d3d4:3.1) Kf6 18. Kc4 (c3c4:3.3) Ke5 19. Kc5 (c4c5:3.4) Kf5 20. Kd5 (c5d5:3.2) Kg6
  21. Re4 (d4e4:3.2) Kf5 22. Kd4 (d5d4:3.4) Kg6 23. Re5 (e4e5:3.1) Kg7 24. Kd5 (d4d5:3.3) Kf6
  25. Kd6 (d5d6:3.4) Kg6 26. Ke6 (d6e6:3.2) Kh7 27. Rf5 (e5f5:3.2) Kg6 28. Ke5 (e6e5:3.4) Kh7
  29. Rf6 (f5f6:3.1) Kh8 30. Ke6 (e5e6:3.3) Kg7 31. Ke7 (e6e7:3.4) Kh8 32. Rf7 (f6f7:3.1) Kg8
  33. Kf6 (e7f6:4.R4) Kh8 34. Kg6 (f6g6:4.R2) Kg8 35. Rf6 (f7f6:5.R2) Kh8 36. Rf8# (f6f8:5.R2)
  ```

---

## Commands to Reproduce the Run

```bash
# Compile and run the memory-bounded exhaustive C++ measurement and TSV generator (~4 seconds, <50 MB RAM)
g++ -O3 -std=c++20 /work/krk_measure.cpp -o /work/krk_measure
bash -c "ulimit -v 1100000 && /work/krk_measure"

# Cross-check generated TSV files against the independent python-chess implementation
python3 /work/verify_tsvs.py

# Replay all 12 annotated PGN games in companion/games/
python3 /work/test_replay.py
```
