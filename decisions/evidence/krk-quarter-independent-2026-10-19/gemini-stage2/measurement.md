# Exhaustive Measurement of Frozen Implementation: KRK Quarter-Board

## 1. Frozen First-Stage Artifact Hashes (SHA-256)

Recorded prior to running measurements (none of the first-stage files were modified):

| File | SHA-256 Hash |
| --- | --- |
| `C:\temp\krk-quarter-independent-2026-10-19\instructions.md` | `EC7DEBE53851C4613ED3592B943A5A124353EE20F78EC40A8247CC1782497C84` |
| `C:\temp\krk-quarter-independent-2026-10-19\prompt.md` | `A3570FB62EA6F8A2B273ACC24AAA398A9E43A3846E1894F324F9A836B339C54B` |
| `C:\temp\agy-krk-quarter\reading.md` | `7FBFAFBA62FE5C57090F902FFB190DCBBC772960497A45D4E3157CA823B96CD9` |
| `C:\temp\agy-krk-quarter\krk_quarter.py` | `89B377D636FC9EF515226B190C2BF42723752394FD56DA00C2F497DAEF0FCBD4` |
| `C:\temp\agy-krk-quarter\access.md` | `E8ABB57C9EE083AEE3E756A41DFA8EFA080EE1692601597B3AB089C7AEE31A0B` |

---

## 2. Independent Derivation of Legal Starting Positions

A position with White king $K$, White rook $R$, Black king $k$, and White to move (half-move clock $0$, no castling rights, no en-passant square) is legal if and only if:
1. $K, R, k$ occupy three distinct squares of the 64-square board.
2. The kings are not adjacent: $\text{king\_distance}(K, k) > 1$.
3. Black's king $k$ is not in check from $R$: either $R$ does not lie on $k$'s rank or file, or $K$ lies strictly between $R$ and $k$ on their shared rank or file.

Counting by the placement of the two kings $(K, k)$:
- **Total ordered non-adjacent king pairs $(K, k)$:**
  - $k$ on a corner ($4$ squares): $64 - 4 = 60$ non-adjacent $K$ squares $\implies 4 \times 60 = 240$ pairs.
  - $k$ on a non-corner edge ($24$ squares): $64 - 6 = 58$ non-adjacent $K$ squares $\implies 24 \times 58 = 1,392$ pairs.
  - $k$ in the $6 \times 6$ interior ($36$ squares): $64 - 9 = 55$ non-adjacent $K$ squares $\implies 36 \times 55 = 1,980$ pairs.
  - Total valid king pairs: $240 + 1,392 + 1,980 = 3,612$ pairs.
- **Partition of valid king pairs by whether $K$ and $k$ share a rank or file:**
  - **Not sharing a rank or file ($2,940$ pairs):** All $14$ squares on $k$'s rank and file are unoccupied by $K$ and unshielded. Out of the $62$ squares not occupied by $K$ or $k$, $62 - 14 = 48$ squares are legal for $R$:
    $$2,940 \times 48 = 141,120.$$
  - **Sharing a rank or file ($672$ pairs):** $K$ occupies $1$ of the $14$ squares on $k$'s rank/file and shields the $b$ squares strictly behind $K$ away from $k$ along that line. Thus $(13 - b)$ squares give check to $k$, leaving $62 - (13 - b) = 49 + b$ legal squares for $R$. Across all $672$ collinear pairs, $\sum b = 1,120$, yielding:
    $$672 \times 49 + 1,120 = 32,928 + 1,120 = 34,048.$$
- **Total legal starting positions:**
  $$141,120 + 34,048 = 175,168.$$
- Direct board enumeration with `python-chess` (`board.is_valid()`) independently confirms **`175,168`** legal starting positions.

---

## 3. Exhaustive Measurement Results

Across all $175,168$ legal starting positions, the exhaustive transition graph of `(K, R, k, MethodState)` contains **$294,296$ reachable states** ($175,168$ initial states with `mode='START'` and $119,128$ continuation states) and is a **strictly acyclic DAG** ($0$ cycles in `(board, MethodState)`).

We report the summary table under both standard chess draw rules (threefold repetition, fifty-move rule, stalemate, loss of rook, missing/illegal moves, or non-terminating loops) and a strict 2-fold board-occurrence check (treating any second occurrence of the same `(K, R, k, turn)` board position along a line of play as a failure, even when `MethodState` has advanced to a later phase/rule and mates on the next move).

### A. Primary Table (Standard Chess Draw / Threefold Repetition Check)

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` |
| Starts that mate under every choice and reply | `175,168` (`100.0%`) |
| Maximum L(s) across all starts | `36` |
| Mean L(s), weighting each starting position once | `24.956659` (`4,371,608 / 175,168`) |
| Failure types and number of affected starts | `0` (missing/illegal move: `0`; stalemate: `0`; rook lost: `0`; 50-move limit: `0`; cycle/non-termination: `0`; threefold board repetition on either turn: `0`) |
| Exhaustive run and draw checks complete? | `Yes` (all `175,168` starts and all `294,296` reachable `(board, MethodState)` nodes exhaustively verified; repetition checked on actual board history on both White and Black turns; 50-move limit checked) |

### B. Strict Twofold Board-Occurrence Table (Any Second Occurrence of `(K, R, k, turn)` on Either Turn)

If any second occurrence (2-fold repeat) of an identical board position `(K, R, k, turn)` on either White's turn or Black's turn along a branch is classified as a failure (even though it never repeats a third time and terminates in checkmate within 1–2 moves because `MethodState` has changed):

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` |
| Starts that mate under every choice and reply (no 2-fold board repeat) | `8,536` (`4.873%`) |
| Maximum L(s) across all starts | `Undefined` (`15` on the universally non-2-fold-repeating cohort of `8,536 / 175,168` starts) |
| Mean L(s), weighting each starting position once | `Undefined` (`9.068416` = `77,408 / 8,536` on the universally non-2-fold-repeating cohort of `8,536 / 175,168` starts) |
| Failure types and number of affected starts | Twofold board occurrence on White's turn: `166,632`; Twofold board occurrence on Black's turn: `166,248`; Either turn: `166,632` (all other failure types: `0`; threefold repetition: `0`; cycle in `(board, MethodState)`: `0`) |
| Exhaustive run and draw checks complete? | `Yes` |

### Distribution of $L(s)$ Across All $175,168$ Starts

| $L(s)$ | Starts | $L(s)$ | Starts | $L(s)$ | Starts | $L(s)$ | Starts |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 8 | 11 | 1,852 | 20 | 5,144 | 29 | 14,864 |
| 3 | 1,832 | 12 | 2,328 | 21 | 7,740 | 30 | 9,332 |
| 4 | 88 | 13 | 2,572 | 22 | 5,816 | 31 | 7,700 |
| 5 | 328 | 14 | 2,328 | 23 | 8,204 | 32 | 11,616 |
| 6 | 444 | 15 | 3,504 | 24 | 9,800 | 33 | 5,648 |
| 7 | 804 | 16 | 2,648 | 25 | 7,008 | 34 | 7,280 |
| 8 | 896 | 17 | 2,920 | 26 | 11,020 | 35 | 7,328 |
| 9 | 1,436 | 18 | 5,820 | 27 | 10,432 | 36 | 1,096 |
| 10 | 1,596 | 19 | 4,492 | 28 | 9,244 | **Total** | **175,168** |

---

## 4. Longest-Line Example ($L(s) = 36$) and Concrete Twofold Board-Repeat Lines

### A. Longest Permitted Mating Line ($L(s) = 36$ White Moves)

- **Starting FEN:** `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1` (`K=b1, R=d3, k=e1`)
- **Complete PGN with Selecting Rule on Each White Move:**

```pgn
[Event "KRK Quarter-Board Exhaustive Measurement"]
[SetUp "1"]
[FEN "8/8/8/8/8/3R4/8/1K2k3 w - - 0 1"]
[Result "1-0"]

1. Ra3 {C4} Kd2 2. Ra1 {C3} Kc3 3. Ra2 {B2} Kb3 4. Ka1 {R4} Kc4
5. Rb2 {R1} Kd4 6. Ka2 {R5} Kc3 7. Ka3 {R4} Kd3 8. Kb3 {R3} Ke4
9. Rc2 {R2} Kd3 10. Kb2 {R4} Ke4 11. Rc3 {R1} Ke5 12. Kb3 {R5} Kd4
13. Kb4 {R4} Ke4 14. Kc4 {R3} Kf5 15. Rd3 {R2} Ke4 16. Kc3 {R4} Kf5
17. Rd4 {R1} Kf6 18. Kc4 {R5} Ke5 19. Kc5 {R4} Kf5 20. Kd5 {R3} Kg6
21. Re4 {R2} Kf5 22. Kd4 {R4} Kg6 23. Re5 {R1} Kg7 24. Kd5 {R5} Kf6
25. Kd6 {R4} Kg6 26. Ke6 {R3} Kh7 27. Rf5 {R2} Kg6 28. Ke5 {R4} Kh7
29. Rf6 {R1} Kh8 30. Ke6 {R5} Kg7 31. Ke7 {R4} Kh8 32. Rf7 {R1} Kg8
33. Kf6 {FR4} Kh8 34. Kg6 {FR2} Kg8 35. Rf6 {MR2} Kh8 36. Rf8# {MR1} 1-0
```

### B. Concrete Analysis of Twofold Board Occurrences (Without Method-State Cycles)

There are two exact mechanisms by which a board position `(K, R, k, turn)` can occur twice along a line of play while `MethodState` strictly advances and forces checkmate:

#### Mechanism 1: Phase 3/2 to Phase 5 Waiting-Move Transposition (`R3 -> R2 -> MR2 -> MR1` and `B2 -> MR2 -> MR1`)
Notice that in this mechanism, **every White move is the unique candidate supplied by its rule** (no tied choices or Mating Task search involved):
- **Concrete Starting FEN:** `8/8/8/8/1K6/2R5/8/1k6 w - - 0 1` (`K=b4, R=c3, k=b1`)
- **Complete Line to Repeated Board and Mate:**
  1. `1. Kb3 {R3}`: White's king steps onto the shrink target `b3`.
     - **Board after `1. Kb3`:** `8/8/8/8/8/1KR5/8/1k6 b - - 1 1` (`K=b3, R=c3, k=b1`, Black to move).
     - Black's forced reply: `1... Ka1`.
     - **Board before Move 2:** `8/8/8/8/8/1KR5/8/k7 w - - 2 2` (`K=b3, R=c3, k=a1`, White to move).
     - **MethodState before Move 2:** `MethodState(mode='RULE', target_phase=3, target_rule='R2', cage_lost_in_phase3=True)`.
  2. `2. Rc2 {R2}`: White's rook restores the cage on `c2`. Because `B(c2, a1)` is a rank cage, `R2` instructs `"proceed to phase four"`.
     - Black's forced reply: `2... Kb1`.
     - At the start of Move 3, White checks Phase 4's entry condition (`Enter if: there is no final cage`). Since `R=c2` and `K=b3` is already the final cage, Phase 4 is skipped and Phase 5 (`MR1–MR2`) is entered.
  3. `3. Rc3 {MR2}`: Because Black's king is on `b1` (`"the other square of the final cage"`), `MR2` (`Wait for the corner`) moves the rook one square along its file away from the edge (`c2 -> c3`), and instructs `"Then after any Black move, play MR1"`.
     - **Board after `3. Rc3`:** `8/8/8/8/8/1KR5/8/1k6 b - - 5 3` (`K=b3, R=c3, k=b1`, Black to move) — **repeats the exact board after `1. Kb3` (2-fold on Black's turn)**.
     - Black's forced reply: `3... Ka1`.
     - **Board before Move 4:** `8/8/8/8/8/1KR5/8/k7 w - - 6 4` (`K=b3, R=c3, k=a1`, White to move) — **repeats the exact board before Move 2 (2-fold on White's turn)**.
     - **MethodState before Move 4:** `MethodState(mode='RULE', target_phase=5, target_rule='MR1', target_corner=a1, cage_orientation='rank', final_rook_target=c2, final_king_target=b3)`.
  4. `4. Rc1# {MR1} 1-0`: `MR1` immediately delivers checkmate.

Because Black can steer almost any open-board starting position into one of these 16 corner-entry configurations (`R3 -> R2 -> MR2 -> MR1` across the 4 corners and 2 orientations), $166,632$ starting positions can reach this 2-fold board transposition even when all rules are completely deterministic.

#### Mechanism 2: Non-Minimal Mate-in-3 Candidates Inside the Phase 0 Mating Task (`Q1–Q3`, `C1`, `B1`) Under Reading A
- **Concrete Starting FEN:** `8/8/8/8/8/2R5/8/k1K5 w - - 0 1` (`K=c1, R=c3, k=a1`, rule `Q1`)
- **Complete Line:**
  - Initial board: `K=c1, R=c3, k=a1` (White to move), `MethodState(mode='START')`.
  - Under Reading A of the Mating Task (allowing any move that forces checkmate within the remaining 3-move task budget `mating_moves_left = 3`), `1. Rc8` is a permitted candidate alongside `1. Ra3#`:
    1. `1. Rc8 {Q1} Ka2` (`mating_moves_left` decreases to `2`).
    2. `2. Rc3 {Q1} Ka1` (`mating_moves_left` decreases to `1`): returns to board `K=c1, R=c3, k=a1` (White to move) with `MethodState(mode='MATING_TASK', target_rule='Q1', mating_moves_left=1)`.
    3. `3. Ra3# {Q1} 1-0`: with `mating_moves_left = 1`, only immediate checkmate `3. Ra3#` is permitted.

---

## 5. Reproducible Measurement Code and Commands

- **Measurement Harness Source:** [measure_krk.py](file:///C:/temp/agy-krk-quarter/measure_krk.py)
- **Command to Run Exhaustive Measurement:**
  ```powershell
  python -u C:\temp\agy-krk-quarter\measure_krk.py
  ```
