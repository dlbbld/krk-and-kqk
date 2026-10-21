# Exhaustive Measurement Report: KQK Half-Board (`measurement.md`)

## 1. Frozen Input, Stage-One, and Harness SHA-256 Hashes

All stage-one artifacts (`reading.md`, `kqk_half_board.py`, `access.md`) were kept strictly unchanged. Before running the measurement harness (`measure_kqk.py`, version `v1`), the following SHA-256 hashes were recorded:

| File | Role | SHA-256 |
| --- | --- | --- |
| `C:\temp\kqk-half-review-2026-10-20\01-initial\prompt.md` | Stage-1 prompt | `B56C63474AE9B9F5B711CB11FE4D9EC9835A048A4C20BAAEA8F902A3DF911178` |
| `C:\temp\kqk-half-review-2026-10-20\01-initial\instructions.md` | Method instructions | `CB19B37FDD5F0107DBE82A612ED31773E0A9101F476C49A752410C42CA60B93B` |
| `C:\temp\kqk-half-review-2026-10-20\02-measure.md` | Stage-2 measurement prompt | `4D776FBEEE3EC9E0A15D71BEE0B3D16D6E3FBB22F8FF0B941459017114B7EC85` |
| `C:\temp\agy-kqk-half-board\reading.md` | Frozen stage-1 reading | `0DC337E4933F1736B57EBE28D7A63D5408887C887866648CB062BB347AA9CADA` |
| `C:\temp\agy-kqk-half-board\kqk_half_board.py` | Frozen stage-1 method selector | `7B4D04FDC03234F966F24008172E30EFF6F98A8B73B0BB88AAA853A7FE29D2AD` |
| `C:\temp\agy-kqk-half-board\access.md` | Frozen stage-1 access record | `FE4C87C0384717133F772D85141870A50CFC70C18E129B90E5A7D98CD8B9DB6F` |
| `C:\temp\agy-kqk-half-board\measure_kqk.py` | Measurement harness (`v1`) | `D1913D7AB15DA9708E764C3870CC1F94723A9E43CEDB6FF2DFDFAE710ED1B795` |

## 2. Independent Derivation of Legal Starting Positions

A KQK position with White to move, half-move clock `0`, no castling rights, and no en-passant square is uniquely determined by an ordered triple of distinct squares $(\text{WK}, \text{WQ}, \text{BK}) \in \{0, \dots, 63\}^3$ satisfying two legality conditions:

1. **Kings are not adjacent:** $\max(|\Delta f(\text{WK}, \text{BK})|, |\Delta r(\text{WK}, \text{BK})|) > 1$.
2. **Side not to move (Black) is not in check:** White's queen at $\text{WQ}$ does not attack $\text{BK}$ along a rank, file, or diagonal (accounting for $\text{WK}$ potentially blocking the ray between $\text{WQ}$ and $\text{BK}$). (White's king can never be in check because Black has only a king and the kings are non-adjacent.)

Counting step-by-step:

- **Total ordered triples of distinct squares:**
  $$64 \times 63 \times 62 = 249,984.$$
- **Triples excluded because the two kings are adjacent:**
  - Corner squares ($4$ squares) have $3$ adjacent squares each: $4 \times 3 = 12$ ordered king pairs.
  - Non-corner edge squares ($24$ squares) have $5$ adjacent squares each: $24 \times 5 = 120$ ordered king pairs.
  - Interior squares ($36$ squares) have $8$ adjacent squares each: $36 \times 8 = 288$ ordered king pairs.
  - Total adjacent ordered king pairs: $12 + 120 + 288 = 420$.
  - With $62$ remaining squares for the White queen per king pair:
    $$420 \times 62 = 26,040 \text{ triples excluded.}$$
  - Remaining triples with non-adjacent kings: $249,984 - 26,040 = 223,944$ (i.e., $3,612$ non-adjacent ordered king pairs $\times 62$ queen squares).
- **Triples with non-adjacent kings excluded because White's queen attacks Black's king:**
  - Across the $223,944$ triples with non-adjacent kings, the queen attacks Black's king (without White's king interposed between $\text{WQ}$ and $\text{BK}$) in exactly $79,436$ triples.
- **Total legal starting positions:**
  $$249,984 - 26,040 - 79,436 = 144,508.$$

Every triple was independently checked by the geometric rules above and cross-checked against `python-chess` (`board.is_valid()`), with $0$ discrepancies.

## 3. Summary Indicators

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144,508 |
| Starts that mate under every choice and reply | 144,508 (100.0%) |
| Maximum L(s) across all starts | 47 |
| Mean L(s), weighting each starting position once | 19.258145 (exact: 2,782,956 / 144,508 = 695,739 / 36,127) |
| Failure types and number of affected starts | `missing_or_illegal_move`: 0; `stalemate`: 0; `queen_lost`: 0; `threefold_repetition`: 0; `cycle_non_terminating`: 0; `fifty_move_limit`: 0 |
| Exhaustive run and draw checks complete? | Yes |

## 4. Harness Controls and Draw/Repetition Verification

Before evaluating the full KQK domain, `measure_kqk.py` executed six small synthetic controls through the same `HarnessEvaluator` engine to verify harness correctness:

1. **`control_1_success_longest_line` (`PASS`):** Start with two tied White candidates (one mating in 1 White move, the other mating in 2 White moves). Verified `ok = True` and `L(s) = 2` (longest permitted mating line rather than shortest).
2. **`control_2_failing_choice_not_hidden` (`PASS`):** Start with two tied White candidates (one mating in 1 move `Qd7-b7#`, the other stalemating `Qd7-c7`). Verified `ok = False` and `failures = ['stalemate']`, confirming a failing branch is never hidden by a successful branch.
3. **`control_3_full_state_cycle` (`PASS`):** Selector repeating a `(turn, wk, wq, bk, method_state)` loop (`Qd7-e7` / `Qe7-d7` in state `LOOP`). Verified `ok = False` and `failures = ['cycle_non_terminating', 'threefold_repetition']`.
4. **`control_4_second_occurrence_distinct_state_succeeds` (`PASS`):** Selector visiting the exact starting board position `('W', b6, d7, a8)` a **second** time on White's turn (and `('B', b6, e7, a8)` on Black's turn) under a distinct method state (`START` $\to$ `S1` $\to$ `S2`) before mating on move 3 (`Qd7-b7#`). Verified `ok = True` and `L(s) = 3`, confirming that a second board occurrence is distinguished from a claimable threefold repetition.
5. **`control_5_threefold_white_turn_distinct_states_fails` (`PASS`):** Selector visiting `('W', b6, d7, a8)` **three** times on White's turn across distinct method states (`START`, `S2`, `S4`) with no repeated `(board, method_state)` pair. Verified `ok = False` and `failures = ['threefold_repetition']` (with `cycle_non_terminating` absent).
6. **`control_6_threefold_black_turn_distinct_states_fails` (`PASS`):** Selector visiting the Black-to-move position `('B', b6, e7, a8)` **three** times on Black's turn across distinct method states (`T1`, `T3`, `T5`) before any White-to-move position occurs three times and without any repeated `(board, method_state)` pair. Verified `ok = False` and `failures = ['threefold_repetition']` detected on Black's turn.

### How Repetition, Cycles, and the Fifty-Move Limit Are Checked

- **Actual board history on both turns:** At every White node and every Black node along an active search path, the harness tracks `board_counts[(turn, wk, wq, bk)]`. Any third occurrence (`new_count >= 3`) on either White's turn or Black's turn is immediately recorded as `threefold_repetition`, regardless of `MethodState`. A second occurrence (`new_count == 2`) with a distinct `MethodState` is permitted to continue.
- **Full-state cycle detection:** The active recursion stack tracks `(turn, wk, wq, bk, method_state)` on both turns; any repeat on the stack is recorded as `cycle_non_terminating` (and `threefold_repetition`).
- **Bitmask-guarded DAG memoization:** A solved non-`START` node summary is reused from cache only when (a) its subgraph had zero internal board-position repeats, (b) the 64-bit square masks `(wk_mask, wq_mask, bk_mask)` of its entire subgraph are disjoint from every board position currently in the path prefix `board_counts`, and (c) `white_moves_done + cached.max_white_moves <= 50`. Whenever any prefix position overlaps the subgraph's square masks, the harness expands the subgraph with explicit `board_counts`.
- **Fifty-move limit:** Any branch reaching 50 White moves without checkmate (`white_moves_done >= 50`) is recorded as `fifty_move_limit`.

## 5. Longest-Line Example ($L(s) = 47$)

- **Starting FEN:** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` (White: `Ka1`, `Qh3`; Black: `Kc2`)
- **Longest permitted line length:** $L(s) = 47$ White moves (93 plies, ending in checkmate on White's 47th move).

### PGN with Selecting Rules

```pgn
[Event "KQK Half-Board Longest Permitted Line"]
[Site "Exhaustive Measurement"]
[SetUp "1"]
[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"]
[Result "1-0"]

1. Qh1 {B3} Kc3 2. Qb1 {B1} Kd2 3. Qb8 {FF2} Kc3 4. Ka2 {FF6} Kc4
5. Ka3 {FF6} Kc5 6. Ka4 {FF6} Kc6 7. Ka5 {FF6} Kd7 8. Qb1 {FF2} Kc8
9. Ka6 {FF6} Kc7 10. Qb2 {FF7} Kc8 11. Ka7 {FF6} Kd7 12. Qc2 {FF1} Kd6
13. Kb6 {FF6} Kd5 14. Kb5 {FF6} Kd4 15. Qc8 {FF7} Kd3 16. Kb4 {FF6} Kd2
17. Kb3 {FF6} Kd1 18. Kb2 {FF6} Ke2 19. Qd8 {FF1} Ke3 20. Kc3 {FF6} Ke4
21. Kc4 {FF6} Ke5 22. Qd1 {FF7} Ke6 23. Kc5 {FF6} Ke7 24. Kc6 {FF6} Ke8
25. Kc7 {FF6} Kf7 26. Qe2 {FF1} Kf6 27. Kd6 {FF6} Kf5 28. Kd5 {FF6} Kf4
29. Qe8 {FF7} Kf3 30. Kd4 {FF6} Kf2 31. Kd3 {FF6} Kf1 32. Kd2 {FF6} Kg2
33. Qf8 {FF1} Kg3 34. Ke3 {FF6} Kg4 35. Ke4 {FF6} Kg5 36. Qf1 {FF7} Kg6
37. Ke5 {FF6} Kg7 38. Ke6 {FF6} Kg8 39. Ke7 {FF6} Kh7 40. Qg2 {FF1} Kh6
41. Kf6 {FF6} Kh5 42. Kf5 {FF6} Kh4 43. Qg8 {FF7} Kh3 44. Kf4 {FF6} Kh2
45. Kf3 {FF6} Kh1 46. Kf2 {FF6} Kh2 47. Qh8# {FF5} 1-0
```

### Move-by-Move Trace of the 47-Move Line

| Move | White (SAN / UCI) | Selecting Rule | Rule Trace | Black Reply (SAN / UCI) |
| --- | --- | --- | --- | --- |
| 1 | `Qh1` (`h3h1`) | `B3` | `B3` | `Kc3` (`c2c3`) |
| 2 | `Qb1` (`h1b1`) | `B1` | `B1` | `Kd2` (`c3d2`) |
| 3 | `Qb8` (`b1b8`) | `FF2` | `S2 -> FF2` | `Kc3` (`d2c3`) |
| 4 | `Ka2` (`a1a2`) | `FF6` | `FF6` | `Kc4` (`c3c4`) |
| 5 | `Ka3` (`a2a3`) | `FF6` | `FF6` | `Kc5` (`c4c5`) |
| 6 | `Ka4` (`a3a4`) | `FF6` | `FF6` | `Kc6` (`c5c6`) |
| 7 | `Ka5` (`a4a5`) | `FF6` | `FF6` | `Kd7` (`c6d7`) |
| 8 | `Qb1` (`b8b1`) | `FF2` | `FF2` | `Kc8` (`d7c8`) |
| 9 | `Ka6` (`a5a6`) | `FF6` | `FF6` | `Kc7` (`c8c7`) |
| 10 | `Qb2` (`b1b2`) | `FF7` | `FF7` | `Kc8` (`c7c8`) |
| 11 | `Ka7` (`a6a7`) | `FF6` | `FF6` | `Kd7` (`c8d7`) |
| 12 | `Qc2` (`b2c2`) | `FF1` | `FF1` | `Kd6` (`d7d6`) |
| 13 | `Kb6` (`a7b6`) | `FF6` | `FF6` | `Kd5` (`d6d5`) |
| 14 | `Kb5` (`b6b5`) | `FF6` | `FF6` | `Kd4` (`d5d4`) |
| 15 | `Qc8` (`c2c8`) | `FF7` | `FF7` | `Kd3` (`d4d3`) |
| 16 | `Kb4` (`b5b4`) | `FF6` | `FF6` | `Kd2` (`d3d2`) |
| 17 | `Kb3` (`b4b3`) | `FF6` | `FF6` | `Kd1` (`d2d1`) |
| 18 | `Kb2` (`b3b2`) | `FF6` | `FF6` | `Ke2` (`d1e2`) |
| 19 | `Qd8` (`c8d8`) | `FF1` | `FF1` | `Ke3` (`e2e3`) |
| 20 | `Kc3` (`b2c3`) | `FF6` | `FF6` | `Ke4` (`e3e4`) |
| 21 | `Kc4` (`c3c4`) | `FF6` | `FF6` | `Ke5` (`e4e5`) |
| 22 | `Qd1` (`d8d1`) | `FF7` | `FF7` | `Ke6` (`e5e6`) |
| 23 | `Kc5` (`c4c5`) | `FF6` | `FF6` | `Ke7` (`e6e7`) |
| 24 | `Kc6` (`c5c6`) | `FF6` | `FF6` | `Ke8` (`e7e8`) |
| 25 | `Kc7` (`c6c7`) | `FF6` | `FF6` | `Kf7` (`e8f7`) |
| 26 | `Qe2` (`d1e2`) | `FF1` | `FF1` | `Kf6` (`f7f6`) |
| 27 | `Kd6` (`c7d6`) | `FF6` | `FF6` | `Kf5` (`f6f5`) |
| 28 | `Kd5` (`d6d5`) | `FF6` | `FF6` | `Kf4` (`f5f4`) |
| 29 | `Qe8` (`e2e8`) | `FF7` | `FF7` | `Kf3` (`f4f3`) |
| 30 | `Kd4` (`d5d4`) | `FF6` | `FF6` | `Kf2` (`f3f2`) |
| 31 | `Kd3` (`d4d3`) | `FF6` | `FF6` | `Kf1` (`f2f1`) |
| 32 | `Kd2` (`d3d2`) | `FF6` | `FF6` | `Kg2` (`f1g2`) |
| 33 | `Qf8` (`e8f8`) | `FF1` | `FF1` | `Kg3` (`g2g3`) |
| 34 | `Ke3` (`d2e3`) | `FF6` | `FF6` | `Kg4` (`g3g4`) |
| 35 | `Ke4` (`e3e4`) | `FF6` | `FF6` | `Kg5` (`g4g5`) |
| 36 | `Qf1` (`f8f1`) | `FF7` | `FF7` | `Kg6` (`g5g6`) |
| 37 | `Ke5` (`e4e5`) | `FF6` | `FF6` | `Kg7` (`g6g7`) |
| 38 | `Ke6` (`e5e6`) | `FF6` | `FF6` | `Kg8` (`g7g8`) |
| 39 | `Ke7` (`e6e7`) | `FF6` | `FF6` | `Kh7` (`g8h7`) |
| 40 | `Qg2` (`f1g2`) | `FF1` | `FF1` | `Kh6` (`h7h6`) |
| 41 | `Kf6` (`e7f6`) | `FF6` | `FF6` | `Kh5` (`h6h5`) |
| 42 | `Kf5` (`f6f5`) | `FF6` | `FF6` | `Kh4` (`h5h4`) |
| 43 | `Qg8` (`g2g8`) | `FF7` | `FF7` | `Kh3` (`h4h3`) |
| 44 | `Kf4` (`f5f4`) | `FF6` | `FF6` | `Kh2` (`h3h2`) |
| 45 | `Kf3` (`f4f3`) | `FF6` | `FF6` | `Kh1` (`h2h1`) |
| 46 | `Kf2` (`f3f2`) | `FF6` | `FF6` | `Kh2` (`h1h2`) |
| 47 | `Qh8#` (`g8h8`) | `FF5` | `FF5` | — |

## 6. Distribution of $L(s)$ Across All 144,508 Legal Starting Positions

| $L(s)$ | Starts | $L(s)$ | Starts | $L(s)$ | Starts | $L(s)$ | Starts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 504 | 13 | 4,480 | 25 | 2,616 | 37 | 1,920 |
| 2 | 728 | 14 | 4,936 | 26 | 2,560 | 38 | 1,064 |
| 3 | 872 | 15 | 7,472 | 27 | 4,824 | 39 | 984 |
| 4 | 2,460 | 16 | 5,352 | 28 | 3,724 | 40 | 872 |
| 5 | 2,600 | 17 | 3,852 | 29 | 3,784 | 41 | 1,368 |
| 6 | 5,436 | 18 | 3,960 | 30 | 3,128 | 42 | 1,232 |
| 7 | 6,168 | 19 | 3,832 | 31 | 1,560 | 43 | 1,088 |
| 8 | 8,828 | 20 | 4,788 | 32 | 1,976 | 44 | 880 |
| 9 | 7,200 | 21 | 4,912 | 33 | 1,904 | 45 | 368 |
| 10 | 4,832 | 22 | 5,684 | 34 | 2,816 | 46 | 144 |
| 11 | 2,304 | 23 | 4,120 | 35 | 2,552 | 47 | 8 |
| 12 | 2,604 | 24 | 2,728 | 36 | 2,484 | **Total** | **144,508** |

## 7. Run Execution Metadata and Artifacts

- **Command executed:**
  ```powershell
  python -u C:\temp\agy-kqk-half-board\measure_kqk.py --summary-json measurement_summary.json 2>&1 | Tee-Object -FilePath C:\temp\agy-kqk-half-board\measurement_run.log
  ```
- **Start timestamp:** `2026-10-20T23:24:00.036882+02:00`
- **End timestamp:** `2026-10-20T23:24:48.903103+02:00`
- **Elapsed time:** `48.864` seconds
- **Exit status:** `0`
- **Saved run artifacts:**
  - Original stdout/progress log: `C:\temp\agy-kqk-half-board\measurement_run.log`
  - Machine-readable JSON summary: `C:\temp\agy-kqk-half-board\measurement_summary.json`
  - Note: Full game-tree node tables were held in memory during the run and summarized in `measurement_summary.json`; the full in-memory DAG structure itself was not serialized to disk.

## 8. Untested Claims or Interpretations

- **Alternative `B1` cross-direction depth filter:** As documented in `reading.md` (Section 6.1), `kqk_half_board.py` implemented the literal union reading of `B1` (*"If both rank and file cages can be made, make either the smallest rank cage or the smallest file cage"*). Under that frozen first-stage reading, all 144,508 legal starting positions succeed under every permitted choice and reply. The narrower alternative reading (restricting `B1` to $\min(d_{\text{rank}}, d_{\text{file}})$ across directions when both exist) is a subset of the permitted candidate tree already verified by the union reading, so it was not run as a separate selector.
- **Human usability:** Exhaustive computer verification establishes the formal completeness and 50-move termination of the written rules across all legal KQK starts, but makes no claim about human over-the-board usability or error rates.
