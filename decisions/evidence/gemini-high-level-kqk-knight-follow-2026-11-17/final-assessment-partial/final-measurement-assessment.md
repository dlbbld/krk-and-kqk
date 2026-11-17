# Final Measurement Assessment: KQK Knight Follow

**Date:** 2026-11-17  
**Engine:** [`measure_v4.py`](file:///work/measure_v4.py)  
**Method Selector:** [`kqk_knight_follow.py`](file:///work/kqk_knight_follow.py)  
**Measurement Artifacts:** `/work/independent-results`  

---

## 1. Measurement Verification & Output Inspection

### 1.1 Complete Success Across All Legal Starting Positions
Exhaustive enumeration of all $144,508$ legal KQK starting positions (White King and Queen, Black King, White to move, kings not adjacent, Black king not in check) confirms that the Knight Follow method achieves **100% checkmate success under every permitted White move and every legal Black reply**:
- **Total starts examined:** $144,508$
- **Starts succeeding:** $144,508$ ($100.0\%$)
- **Starts failing:** $0$ ($0.0\%$)
- **Failures, instruction gaps, stalemates, or queen losses:** $0$
- **Threefold repetition:** Proved strictly impossible across all games (maximum occurrence of any board along any path is 2, never reaching the 3rd occurrence).
- **Fifty-move limit:** The maximum length $L(s) = 32$ leaves an $18$-move safety margin below the 50-move draw threshold.

### 1.2 Inspection of Export Tables
1. **`per-start.tsv`:**
   - **Line Count:** Exactly $144,508$ lines.
   - **Format:** `FEN<TAB>L<TAB>moves`.
   - **Integrity:** Zero failed starts (`-`). Every entry has an integer $1 \le L \le 32$ and a non-empty list of permitted initial White moves in UCI notation.
   - **Length Range:** $\min L(s) = 1$, $\max L(s) = 32$.
   - **Exact Sum $\sum L(s)$:** $2,127,892$ White moves.
   - **Exact Mean Length:** $\frac{2,127,892}{144,508} = \frac{531,973}{36,127} \approx 14.725080964376\dots$ White moves, reported to nine decimal places as `14.725080964`.
2. **`reached.tsv`:**
   - **Line Count:** Exactly $144,508$ lines.
   - **Format:** `FEN<TAB>move:rule move:rule ...`.
   - **Unique Board Configurations:** Exactly $144,508$ unique FEN keys. This demonstrates that during the exhaustive enumeration from all starting positions, every single legal KQK board configuration with White to move is reached at least once.
   - **Integrity:** Zero empty-choice boards (`FEN\t`). Every board has at least one permitted move association.
   - **Total Associations:** $462,880$ `move:rule` pairs (average of $3.20$ permitted moves per board across all remembered states).

---

## 2. State Space & Graph Dynamics Analysis

### 2.1 State Graph Vertices and Previous Estimate Reassessment
The exhaustive state graph exploration reached **270,392 unique states** (where a state is a unique pair of `(board_fen, remembered_state)`):
- **Starting States:** There are $144,508$ distinct starting positions, each associated with state `'START'`. Thus, the state graph contains at least $144,508$ vertices from initial positions alone.
- **Reassessment of Earlier Estimates:** In v3, an unsupported preliminary estimate suggested a total state upper bound of 80,000–120,000 states. That estimate was mathematically impossible because the starting positions alone constitute $144,508$ distinct states. In reality, as the forward state machine progresses through Phase 1 (`BUILD_CAGE`, `CONTINUE_1_1`), Phase 2 (`PHASE2`, `PROCEED_PHASE_2`), Phase 3 (`PHASE3`, `PROCEED_PHASE_3`, `CONTINUE_3_1`), and Phase 4 (`CONTINUE_4_1`, `SUPPORT_REACHED`), intermediate cage configurations generate an additional $125,884$ distinct states, bringing the total unique graph vertices to $270,392$.
- **Graph Acyclicity:** The state graph is strictly acyclic across phases:
  $$\text{Phase 1} \longrightarrow \text{Phase 2} \longrightarrow \text{Phase 3} \longrightarrow \text{Phase 4} \longrightarrow \text{MATE}$$
  Within Phase 3 and Phase 4, the Chebyshev distance and cage dimensions strictly decrease or step forward, preventing infinite cycles (0 cycle events recorded).

### 2.2 Threefold Repetition Impossibility
Both White-turn and Black-turn threefold repetition checks were rigorously enforced across all paths and remembered states:
- A board configuration may repeat at most once along a path (twofold repetition) when White or Black takes a non-shrinking step.
- The forward monotonic progress of the cage walls and king approach guarantees that a third occurrence is never reached.

---

## 3. Longest Line Replay & Independent Verification

The longest defence line identified by the exhaustive engine is:
- **Starting FEN:** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`
- **Remembered State:** `START`
- **Length $L(s)$:** $32$ White moves ($63$ plies total)
- **Replay Verification:**
  - The complete 63-ply sequence was replayed move-by-move using [`kqk_knight_follow.py`](file:///work/kqk_knight_follow.py) and `python-chess`.
  - Every White move was confirmed legal and permitted under the active rule.
  - Every Black reply was confirmed legal under chess rules, with transition state resolved *after* pushing the Black reply on the board.
  - Final move `63. b5b7#` delivered checkmate against Black king on `a8`, supported by White king on `c7`.
  - White move count equals exactly 32.

---

## 4. Execution Performance & Resource Profile

Data extracted from [`summary.json`](file:///work/independent-results/summary.json), [`progress.json`](file:///work/independent-results/progress.json), and [`status.json`](file:///work/independent-results/status.json):

| Metric | Measured Value | Notes |
| :--- | :--- | :--- |
| **Total Starts Examined** | 144,508 | Complete domain |
| **Worker Elapsed Time** | 419.66 seconds | ~7.0 minutes |
| **Wall-Clock Duration** | 422.24 seconds | Runner start to exit |
| **Worker Average Throughput** | 344.3 starts/second | Highly efficient DAG memoization |
| **Worker Peak RSS** | **1,281.96 MiB** (~1.25 GiB) | Extracted from worker `getrusage()` |
| **Outer Runner Peak RSS** | 12,636 KiB (~12.3 MiB) | Orchestrator harness only |
| **Address-Space Ceiling** | 5,500.0 MiB (5.5 GiB) | Safe margin > 4.2 GiB |
| **Cache Capacity Threshold** | 20,000 entries | `max_cache_size` |
| **Cache Evictions Completed** | 15 evictions | At completed-root boundaries |
| **Final Cache Size** | 19,872 entries | Strictly within bounds |

### Effectiveness of Completed-Root Cache Bounding
In the failed v3 run, uncapped cache growth accumulated 105,786 subtree entries and crashed at 5,491.6 MiB at start 54,000. In v4, capping `state_cache` at 20,000 entries and clearing only the memoized subtree results at completed-root boundaries restricted the entire run's peak RSS to **1,281.96 MiB**, finishing all 144,508 starts in 419.7 seconds with zero memory pressure.
