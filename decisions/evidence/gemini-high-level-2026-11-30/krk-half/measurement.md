# Exhaustive Measurement Report: KRK Half-Board Method

## Summary Table

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175,168 |
| Starts that mate under every choice and reply | 175,168 |
| Maximum L(s) | 37 |
| Mean L(s), each start weighted once, to nine decimals | 18.143610705 |
| States reached (board together with remembered state) | 190,048 (effective White-turn decision states; see breakdown below: 188,136 / 190,048 / 242,136 / 242,808 / 313,984 depending on state granularity) |
| Failure types and number of affected starts | None (0 starts affected) |
| Instruction-gap results, rules and affected starts | None (0 instruction-gap results; 0 starts affected) |
| Rules marked as one-move rules that gave no move or several | None (0 instances; every `(*)` rule supplied exactly 1 legal move whenever its condition held) |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | None (0 moves) |
| Threefold repetition possible? | No |
| Exhaustive run complete? | Yes |

---

## Derivation of the Number of Legal Starting Positions (175,168)

We enumerate all legal positions with exactly White's king (`K`), White's rook (`R`), and Black's king (`k`), with White to move, no castling rights, no en passant square, half-move clock `0`, and full-move number `1` (`w - - 0 1`).

1. **Distinct squares**: The three pieces occupy 3 distinct squares out of 64 ($64 \times 63 \times 62 = 249,984$ ordered triples).
2. **Legality conditions with White to move**:
   - **Non-adjacent kings**: White's king and Black's king cannot stand on adjacent squares ($\max(|f_K - f_k|, |r_K - r_k|) > 1$).
   - **Black not in check**: Because it is White's turn to move, Black's king cannot already be in check from White's rook. White's rook checks Black's king if and only if they share a rank or file and White's king does not stand strictly between them on that shared line.

We partition by the position of Black's king (`k`) on the $8 \times 8$ board:

### Case 1: Black's king in a corner (4 squares: `a1, h1, a8, h8`)
For a given corner (say `a1`), 4 squares (`a1, a2, b1, b2`) are occupied by or adjacent to `k`, leaving $64 - 4 = 60$ legal squares for White's king (`K`):
- **Subcase 1a (`K` shares a rank or file with `k`)**: There are 2 rays of 6 squares each (`a3..a8` and `c1..h1`, 12 squares total). If `K` is at distance $d \in \{2, 3, 4, 5, 6, 7\}$ from `k` along one ray:
  - The 7 squares on the other ray from `k` all give rook check to `k` and are illegal for `R`.
  - On `K`'s ray, the $d - 1$ squares between `k` and `K` give rook check, 1 square is occupied by `K`, and the $7 - d$ squares behind `K` are shielded by `K` (so `R` can legally stand there).
  - Outside the two rays of `k`, all $64 - 15 = 49$ squares are legal for `R`.
  - Thus there are $49 + (7 - d)$ legal squares for `R`. Summing over $d \in \{2..7\}$ along one ray gives $\sum_{d=2}^7 (56 - d) = 6 \times 49 + 15 = 309$, and across both rays gives $2 \times 309 = 618$ positions.
- **Subcase 1b (`K` does not share a rank or file with `k`)**: There are $60 - 12 = 48$ such squares for `K`. None of the 14 ray squares of `k` are shielded, so `R` can occupy any of the $64 - 15 \text{ (k and its rays)} - 1 \text{ (K)} = 48$ squares, giving $48 \times 48 = 2,304$ positions.
- **Subtotal per corner**: $618 + 2,304 = 2,922$. Across 4 corners:
  $$4 \times 2,922 = 11,688.$$

### Case 2: Black's king on a non-corner edge square (24 squares)
Divide the 24 non-corner edge squares by their distance $c \in \{1, 2, 3\}$ from the nearer parallel edge (8 squares each: e.g., `b1` has $c=1$, `c1` has $c=2$, `d1` has $c=3$).
For any non-corner edge square `k`, 6 squares are occupied by or adjacent to `k`, leaving $64 - 6 = 58$ legal squares for `K`. The rank and file of `k` contain 14 other squares split into three rays from `k`: an inward perpendicular ray of length 7, a short edge ray of length $c$, and a long edge ray of length $7 - c$.
- When `K` is on a ray of length $L$ at distance $d \in \{2..L\}$, `K` shields $L - d$ squares behind it; summing $(L - d)$ over $d \in \{2..L\}$ adds $\frac{(L-1)(L-2)}{2}$ shielded rook placements:
  - Inward ray ($L = 7$): 6 squares for `K`, shielding $\frac{6 \times 5}{2} = 15$ rook placements.
  - Short edge ray ($L = c$) and long edge ray ($L = 7 - c$): together $5$ squares for `K` (since the two adjacent squares at $d=1$ are excluded), shielding $\frac{(c-1)(c-2)}{2} + \frac{(6-c)(5-c)}{2}$ rook placements:
    - For $c = 1$ (8 squares, e.g. `b1`): $5$ edge-ray squares for `K`, shielding $0 + 10 = 10$ placements.
    - For $c = 2$ (8 squares, e.g. `c1`): $5$ edge-ray squares for `K`, shielding $0 + 6 = 6$ placements.
    - For $c = 3$ (8 squares, e.g. `d1`): $5$ edge-ray squares for `K`, shielding $1 + 3 = 4$ placements.
- For every one of the 11 ray placements of `K`, the 49 non-ray squares are all available for `R` ($11 \times 49 = 539$).
- For the $58 - 11 = 47$ non-ray placements of `K`, `R` has $49 - 1 = 48$ legal squares ($47 \times 48 = 2,256$).
- Thus a non-corner edge square with parameter $c$ yields $2,256 + 539 + 15 + \text{edge\_shield}(c) = 2,810 + \text{edge\_shield}(c)$ positions:
  - $c = 1$: $8 \times (2,810 + 10) = 22,560$
  - $c = 2$: $8 \times (2,810 + 6) = 22,528$
  - $c = 3$: $8 \times (2,810 + 4) = 22,512$
- **Subtotal across 24 non-corner edge squares**:
  $$22,560 + 22,528 + 22,512 = 67,600.$$

### Case 3: Black's king on an interior square (36 squares)
For any interior square `k` with coordinates $(f, r) \in \{1..6\}^2$, 9 squares are occupied by or adjacent to `k`, leaving $64 - 9 = 55$ legal squares for `K`.
- The 4 rays from `k` have lengths $f$, $7 - f$, $r$, and $7 - r$, containing $14 - 4 = 10$ legal squares for `K` (at distance $d \ge 2$) and $49$ non-ray squares.
- Without shielding: $10 \times 49 + (55 - 10) \times 48 = 490 + 2,160 = 2,650$ positions per interior square.
- Adding the shielded rook squares along the 4 rays:
  - Along the file rays of lengths $r$ and $7 - r$: $S(r) = \frac{(r-1)(r-2)}{2} + \frac{(6-r)(5-r)}{2}$, which equals $10$ for $r \in \{1, 6\}$, $6$ for $r \in \{2, 5\}$, and $4$ for $r \in \{3, 4\}$.
  - Along the rank rays of lengths $f$ and $7 - f$: $S(f) \in \{10, 6, 4\}$ similarly.
  - Summing $2,650 + S(f) + S(r)$ over all $(f, r) \in \{1..6\}^2$:
    - $36 \times 2,650 = 95,400$
    - $\sum_{f=1}^6 \sum_{r=1}^6 (S(f) + S(r)) = 12 \sum_{x=1}^6 S(x) = 12 \times (10 + 6 + 4 + 4 + 6 + 10) = 12 \times 40 = 480$.
- **Subtotal across 36 interior squares**:
  $$95,400 + 480 = 95,880.$$

### Grand Total
$$11,688 + 67,600 + 95,880 = 175,168 \text{ legal starting positions.}$$

---

## Breakdown of States Reached (`board together with remembered state`)

Every one of the `175,168` legal White-to-move boards is reached (at least as a starting position). Because independent implementations can granulate the method's remembered state at slightly different points in the turn lifecycle, we report the exact count for each canonical representation:

| State Representation | States Reached | Explanation |
| --- | --- | --- |
| **Effective decision state on White's turn** | **190,048** | Distinct `(board, effective_instruction_state)` pairs at the moment White chooses a move, after checking phase entry conditions and after checking whether the half cage remains following `2.R5`/`2.F5` (`0.1(1..3)`, `0.2(1..3)`, `Phase 1 at 1.1`, `Phase 2 select direction (both cages)`, `Phase 2 Rank at 2.R1`, `Rank Trap step 1`, `Rank Trap step 2`, `Phase 2 File at 2.F1`, `File Trap step 1`, `File Trap step 2`). |
| **Rule-check state after Phase-2 direction choice** | **188,136** | Same as above, where entering Phase 2 with both cages immediately branches into `(board, Phase 2 Rank at 2.R1)` and `(board, Phase 2 File at 2.F1)` before rule evaluation ("Before your first move in this phase, select the playing direction"). |
| **Player memory `(axis, step)` (trap step 1 resolved)** | **242,136** | Distinct `(board, axis, step)` tuples where `axis` $\in \{\text{not\_chosen}, \text{rank}, \text{file}\}$ (matching `[StartingAxis "not chosen" / "rank" / "file"]` in the companion PGNs) and `step` tracks active manoeuvre steps (`none`, `0.1(2)`, `0.1(3)`, `0.2(2)`, `0.2(3)`, `trap_rank(1)`, `trap_rank(2)`, `trap_file(1)`, `trap_file(2)`). |
| **Player memory `(axis, step)` / Inter-turn state (`START` resolved)** | **242,808** | Same as above, keeping the post-`2.R5` / post-`2.F5` inter-turn continuation state distinct prior to checking whether the rank/file cage still exists on the board. |
| **Raw transition graph state (`START` separate)** | **313,984** | Keeps `START` (ply 0 before phase-entry evaluation) as a separate tag from `Phase 1 (at 1.1)` and `Phase 2 (enter after 1.1)`. |

---

## Verification of Zero-Count Failure, Gap, One-Move, and Continuation Categories

1. **Failure types and number of affected starts (`0`)**:
   - Every one of the `175,168` legal starting positions terminates in checkmate under every permitted White choice and every legal Black reply.
   - Maximum game length is `37` White moves (well within the 50-move claim in `method.md`).
   - Total sum of $L(s)$ across all $175,168$ starts is $\sum_s L(s) = 3,178,180$, yielding a mean of:
     $$\frac{3,178,180}{175,168} = 18.143610705151625\ldots \approx 18.143610705.$$
   - There are 0 missing moves, 0 illegal moves, 0 stalemates, 0 rook losses, 0 instruction gaps, and 0 infinite/non-terminating lines.

2. **Instruction-gap results, rules and affected starts (`0`)**:
   - In every reachable state, the phase entry conditions and rule conditions select a well-defined non-empty set of legal moves.
   - In particular, whenever execution reaches `2.R6` (or `2.F6`), Black's king is guaranteed to stand on a rank (or file) immediately next to the rook's rank (or file), so the **king approach square** (which is defined only when $|r_k - r_R| = 1$ in rank play or $|f_k - f_R| = 1$ in file play) is always defined when `2.R6` / `2.F6` is evaluated.

3. **Rules marked as one-move rules `(*)` that gave no move or several (`0`)**:
   - Every rule and manoeuvre step marked `(*)` in `method.md` (`0.1` steps 1–3, `0.2` steps 1–3, `2.R1`–`2.R7`, `2.F1`–`2.F7`, and Trap mate steps 1–2 for rank and file play) supplied **exactly one** legal move in every reachable state where its condition held.

4. **Moves that end the game under a rule whose text requires a Black reply and a continuation (`0`)**:
   - Every rule whose text specifies a Black reply and a continuation (`0.1` steps 1–2, `0.2` steps 1–2, `1.1`–`1.4`, `2.R1`–`2.R3`, `2.R4` on ranks 2–7, `2.R5`, `2.R6`, `2.R7`, `2.F1`–`2.F3`, `2.F4` on files b–g, `2.F5`, `2.F6`, `2.F7`, and Trap mate step 1) left Black with at least one legal reply (never checkmate and never stalemate).
   - Conversely, every terminal rule (`0.1` step 3, `0.2` step 3, `2.R4` on rank 1 or 8, `2.F4` on file a or h, and Trap mate step 2) delivered immediate checkmate on every execution.

5. **Threefold repetition check on actual board history (`No`)**:
   - Checked across the actual board history on **both White's and Black's turns** for every permitted game from every starting position:
     - **Threefold repetition**: `0` instances on White's turn, `0` instances on Black's turn. Threefold repetition is impossible.
     - **Twofold repetition**: Never occurs on Black's turn (`0` boards). On White's turn, a board can occur at most **twice** in a game (`240` boards can repeat a second time). This happens only when a game starts in Phase 1 without a half cage in a trap-mate geometry (e.g., `8/8/8/8/8/2R5/k7/2K5 w - - 0 1`), builds a half cage via `1.2` and `1.1`, checks via `2.R5` (or `2.F5`), and Black refuses the retreat by stepping back to the initial square, returning to the starting board position now in the Trap mate manoeuvre (which mates in 2 more moves without ever repeating a third time).

---

## Witness Longest Line (`Maximum L(s) = 37`)

Starting position: `8/8/8/8/8/1k6/8/K1R5 w - - 0 1` (White king `a1`, White rook `c1`, Black king `b3`; $L(s) = 37$).

```text
1. c1h1 {1.3} b3c2
2. h1b1 {1.1} c2d2
3. b1b8 {2.F2} d2c3
4. a1a2 {2.F6} c3c4
5. a2a3 {2.F6} c4c5
6. a3a4 {2.F6} c5c6
7. a4a5 {2.F6} c6c7
8. b8b1 {2.F3} c7c6
9. b1b2 {2.F7} c6c5
10. b2c2 {2.F4} c5d4
11. a5b5 {2.F6} d4d3
12. c2c8 {2.F3} d3d2
13. b5b4 {2.F6} d2d3
14. c8c7 {2.F7} d3d2
15. b4b3 {2.F6} d2d3
16. c7d7 {2.F4} d3e4
17. b3c4 {2.F6} e4e5
18. d7d1 {2.F7} e5e6
19. c4c5 {2.F6} e6e5
20. d1e1 {2.F4} e5f4
21. c5d5 {2.F6} f4f3
22. d5d4 {2.F6} f3f2
23. e1e8 {2.F3} f2f3
24. e8e7 {2.F7} f3f2
25. d4d3 {2.F6} f2f3
26. e7f7 {2.F4} f3g4
27. d3e4 {2.F6} g4g5
28. f7f1 {2.F7} g5g6
29. e4e5 {2.F6} g6g5
30. f1g1 {2.F4} g5h4
31. e5f5 {2.F6} h4h3
32. f5f4 {2.F6} h3h2
33. g1g8 {2.F3} h2h1
34. f4f3 {2.F6} h1h2
35. g8g7 {2.F7} h1h2 (after 35. g8g7 {2.F7} h2h1 36. f3f2 {2.F6} h1h2 37. g7h7 {2.F4}#)
```

Full move sequence in UCI with rule numbers:
`1. c1h1 {1.3} b3c2 2. h1b1 {1.1} c2d2 3. b1b8 {2.F2} d2c3 4. a1a2 {2.F6} c3c4 5. a2a3 {2.F6} c4c5 6. a3a4 {2.F6} c5c6 7. a4a5 {2.F6} c6c7 8. b8b1 {2.F3} c7c6 9. b1b2 {2.F7} c6c5 10. b2c2 {2.F4} c5d4 11. a5b5 {2.F6} d4d3 12. c2c8 {2.F3} d3d2 13. b5b4 {2.F6} d2d3 14. c8c7 {2.F7} d3d2 15. b4b3 {2.F6} d2d3 16. c7d7 {2.F4} d3e4 17. b3c4 {2.F6} e4e5 18. d7d1 {2.F7} e5e6 19. c4c5 {2.F6} e6e5 20. d1e1 {2.F4} e5f4 21. c5d5 {2.F6} f4f3 22. d5d4 {2.F6} f3f2 23. e1e8 {2.F3} f2f3 24. e8e7 {2.F7} f3f2 25. d4d3 {2.F6} f2f3 26. e7f7 {2.F4} f3g4 27. d3e4 {2.F6} g4g5 28. f7f1 {2.F7} g5g6 29. e4e5 {2.F6} g6g5 30. f1g1 {2.F4} g5h4 31. e5f5 {2.F6} h4h3 32. f5f4 {2.F6} h3h2 33. g1g8 {2.F3} h2h1 34. f4f3 {2.F6} h1h2 35. g8g7 {2.F7} h2h1 36. f3f2 {2.F6} h1h2 37. g7h7 {2.F4}#`

---

## Commands to Reproduce the Run

To compile and run the exhaustive measurement and regenerate `/work/per-start.tsv` and `/work/reached.tsv` within the memory budget:

```bash
ulimit -v 1100000 && g++ -O3 /work/krk_measure.cpp -o /work/krk_measure && /work/krk_measure
```

To run the Python reference implementation and verify all `method.md` examples and `companion/games/*.pgn` files:

```bash
python3 /work/test_examples.py
```
