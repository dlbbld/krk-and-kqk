# Exhaustive Measurement Report (`measurement.md`)

## 1. Summary Table (Task 2)

The exhaustive run over all legal KQK starting positions (White to move, half-move clock zero) was executed by the coordinator using the frozen independent selector **[kqk_method.py](file:///work/kqk_method.py)** and measurement harness (**[measure.py](file:///work/measure.py)** and **[finish_measurement.py](file:///work/finish_measurement.py)**), producing **[measurement-result/summary.json](file:///work/measurement-result/summary.json)**, **[measurement-result/run.log](file:///work/measurement-result/run.log)**, `per-start.tsv`, and `reached.tsv`.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) | 31 |
| Mean L(s), each start weighted once, to nine decimals | 14.382788496 |
| States reached (board together with remembered state) | 285848 |
| Failure types and number of affected starts | None (0 affected starts) |
| Instruction-gap results, rules and affected starts | None (0 instruction-gap results; 0 affected starts) |
| Rules marked as one-move rules that gave no move or several | None (0 violations across rules 0.1, 3.1, 3.2, 3.3, 4.1, 4.2; 0 affected starts) |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | None (0 moves; 0 affected starts) |
| Threefold repetition possible? | No (0 on White's turn, 0 on Black's turn) |
| Exhaustive run complete? | Yes |

---

## 2. Exact Sums, Audit Separation, and Boundary Checks

- **Exact sum of $\mathcal{L}(s)$ over all $144,508$ legal starting positions:**
  $$\sum_{s} L(s) = 2,078,428$$
  $$\text{Mean } L(s) = \frac{2,078,428}{144,508} \approx 14.382788496138622 \longrightarrow \texttt{14.382788496}$$
- **Reachable graph structure:**
  - **Distinct White-to-move boards reached:** `144,508` (every legal KQK White-to-move board).
  - **Distinct `(board, remembered_state)` states reached:** `285,848`.
  - **Directed cycles (strongly connected components):** `0` cyclic SCCs (the reachable state graph is a strict directed acyclic graph).
- **Both-turn actual board-history repetition check (independent of remembered state):**
  - **White's turn (`THREEFOLD_REPETITION_WHITE`):** `0` states and `0` starts can reach a third occurrence of the same White-to-move board across any sequence of remembered states.
  - **Black's turn (`THREEFOLD_REPETITION_BLACK`):** `0` states and `0` starts can reach a third occurrence of the same Black-to-move board across any sequence of White moves and remembered states.
- **Zero-clock fifty-move limit check:**
  - Starting from half-move clock `0`, the maximum game length is $\max_s L(s) = 31$ White moves (at most $61$ half-moves, well below the $100$-half-move / $50$-White-move limit even without resetting the clock on king/queen non-capture moves). `0` starts exceed the $50$-move limit.
- **Separation of chess success from literal instruction/continuation compliance:**
  - Every node and transition in the $285,848$-state graph was audited separately for:
    1. **Chess failures:** missing or illegal moves (`0`), stalemate (`0`), loss of the queen (`0`), cycle/unbounded play (`0`), fifty-move limit (`0`).
    2. **Instruction gaps:** `0` states where phase entry or rule pass failed to select a move.
    3. **One-move (`*`) rule audit:** `0` states where a rule marked `*` (`0.1`, `3.1`, `3.2`, `3.3`, `4.1`, `4.2`) applied and permitted zero moves or more than one move.
    4. **Nonterminal checkmate & phase exit-state / continuation boundary audit (`DEEP RED — INSTRUCTION/CONTINUATION MISMATCH`):** `0` transitions where a nonterminal rule (`1.1`–`4.1`) delivered checkmate when its text required a Black reply, and `0` transitions where leaving a phase violated the phase's stated exit state.
- **Comparison with the companion's stated longest defence:**
  - Under the packet's stated exception (`prompt.md` lines 17–19), `companion/companion.md` (line 274) discloses a longest defence of `31` White moves from `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`. Our independent measurement derived strictly from `method.md` confirms $\max_s L(s) = 31$ White moves.

---

## 3. Witnesses

### 3.1 Failure, Gap, One-Move (`*`), and Continuation-Mismatch Witnesses
Because every failure, instruction-gap, one-move violation, nonterminal checkmate, and continuation-mismatch count is **zero** across all `144,508` legal starts and `285,848` reachable states, there are no non-zero failure or audit witnesses.

### 3.2 Longest Permitted Mating Line Witness ($L(s) = 31$ White moves)
From **[measurement-result/summary.json](file:///work/measurement-result/summary.json#L20-L210)**:
- **Starting FEN:** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` (White `Ka1, Qh3`; Black `kc2`)
- **Length:** `31` White moves (`61` plies, ending in checkmate on move 31)
- **Complete line with selecting rule for each White move (UCI and SAN):**

```text
1. Qh8 {1.3} (h3h8) 1... Kd3 (c2d3)
2. Qh2 {1.1} (h8h2) 2... Ke3 (d3e3)
3. Qg2 {2.1} (h2g2) 3... Kf4 (e3f4)
4. Qh3 {3.4} (g2h3) 4... Ke5 (f4e5)
5. Qf3 {3.4} (h3f3) 5... Kd4 (e5d4)
6. Qe2 {3.4} (f3e2) 6... Kc3 (d4c3)
7. Kb1 {3.5} (a1b1) 7... Kd4 (c3d4)
8. Qf3 {3.4} (e2f3) 8... Ke5 (d4e5)
9. Qg4 {3.4} (f3g4) 9... Kf6 (e5f6)
10. Qh5 {3.4} (g4h5) 10... Ke7 (f6e7)
11. Qf5 {3.4} (h5f5) 11... Kd6 (e7d6)
12. Qe4 {3.4} (f5e4) 12... Kc5 (d6c5)
13. Qd3 {3.4} (e4d3) 13... Kb4 (c5b4)
14. Qc2 {3.4} (d3c2) 14... Ka3 (b4a3)
15. Kc1 {3.5} (b1c1) 15... Kb4 (a3b4)
16. Qd3 {3.4} (c2d3) 16... Kc5 (b4c5)
17. Qe4 {3.4} (d3e4) 17... Kd6 (c5d6)
18. Qf5 {3.4} (e4f5) 18... Ke7 (d6e7)
19. Qg6 {3.4} (f5g6) 19... Kd8 (e7d8)
20. Qe6 {3.4} (g6e6) 20... Kc7 (d8c7)
21. Qd5 {3.4} (e6d5) 21... Kc8 (c7c8)
22. Qd6 {3.4} (d5d6) 22... Kb7 (c8b7)
23. Qc5 {3.4} (d6c5) 23... Kb8 (b7b8)
24. Qc6 {3.4} (c5c6) 24... Ka7 (b8a7)
25. Qb5 {3.4} (c6b5) 25... Ka8 (a7a8)
26. Kc2 {4.1} (c1c2) 26... Ka7 (a8a7)
27. Kc3 {4.1} (c2c3) 27... Ka8 (a7a8)
28. Kc4 {4.1} (c3c4) 28... Ka7 (a8a7)
29. Kc5 {4.1} (c4c5) 29... Ka8 (a7a8)
30. Kc6 {4.1} (c5c6) 30... Ka7 (a8a7)
31. Qb7# {4.2} (b5b7) 1-0
```
*(Note: On move 1 from `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`, rule `1.3` permits both `1. Qh1` and `1. Qh8`, each leading to a 31-move maximum defence; `companion/games/kqk-knight-follow-illustrated-longest.pgn` illustrates the tied `1. Qh1` branch, while the witness above illustrates the tied `1. Qh8` branch.)*

---

## 4. Reproducible Commands and Execution Record

The coordinator executed the frozen measurement sources with:

```bash
python3 /work/finish_measurement.py \
  --limit 0 \
  --per-start /work/per-start.tsv \
  --reached /work/reached.tsv \
  --summary /work/summary.json
```

Execution log ([measurement-result/run.log](file:///work/measurement-result/run.log)):
```text
[1/4] Enumerated 144508 legal starting positions in 0.86s
[2/4] Built reachable graph: 285848 states, 144508 White boards (45.11s)
[3/4] Solved DP, repetition checks, and ancestor propagation (62.21s)
[4/4] Wrote /work/per-start.tsv, /work/reached.tsv, and /work/summary.json (66.332s)
Real seconds: 66.893
```
