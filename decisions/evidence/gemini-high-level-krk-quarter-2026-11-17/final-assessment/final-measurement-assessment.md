# Final Measurement Assessment: KRK Quarter-Board Method (`final-measurement-assessment.md`)

## 1. Overview and High-Level Verdict

The exhaustive verification of the KRK quarter-board method has completed across all **175,168 legal starting positions** with White to move. Every permitted choice and legal Black reply was traversed to termination using [`verify_krk_v3.py`](file:///work/verify_krk_v3.py).

### Core Findings
1. **Universal Mating Success**: Every single legal starting position (175,168 out of 175,168; **100.0%**) terminates in checkmate under all permitted choices and all legal Black replies.
2. **Definitive Maximum Length**: The global maximum length is exactly **$L(s) = 36$ White moves** (71 half-moves). This confirms the author's claim in `/work/companion/companion.md` and `/work/companion/games/krk-quarter-illustrated-longest.pgn`. Exactly **1,096 starting positions** (0.626%) achieve this maximum.
3. **Exact Nine-Decimal Mean**: The exact sum of maximum mating line lengths is $\sum_{s} L(s) = \mathbf{4,363,236}$. The exact nine-decimal arithmetic mean is:
   $$\text{Mean } L(s) = \frac{4,363,236}{175,168} = \mathbf{24.908864633}$$
4. **Zero Specification Failures**: There are **zero (0)** instruction gaps, **zero (0)** illegal or missing moves, **zero (0)** stalemates, **zero (0)** rook captures by Black, **zero (0)** one-move rule violations, and **zero (0)** continuation violations.
5. **No Threefold Repetition**: While cross-memory **twofold** board repetition is possible along certain permitted game paths (`twofold_possible = True`), **threefold board repetition never occurs** (`threefold_possible = False`). The method guarantees termination without violating the 50-move limit or the threefold repetition rule.

---

## 2. Statistical Analysis of Mating Lengths

### 2.1 Distribution Summary
- **Minimum $L(s)$**: **1 White move** (344 starts; e.g. immediate mate via `1.1(1)` or `5.R1`).
- **Maximum $L(s)$**: **36 White moves** (1,096 starts).
- **Arithmetic Mean**: **24.908864633** White moves.
- **Median**: **26.0** White moves.
- **Mode**: **28 White moves** (15,496 starts; 8.846% of all starts).
- **Interquartile Range**: 25th percentile = **21 moves**; 75th percentile = **30 moves** ($\text{IQR} = 9$).

### 2.2 Complete Frequency Table

| Length $L(s)$ | Starting Positions | Percentage | Cumulative % |
|---|---|---|---|
| 1 | 344 | 0.196% | 0.196% |
| 2 | 64 | 0.037% | 0.233% |
| 3 | 264 | 0.151% | 0.384% |
| 4 | 136 | 0.078% | 0.461% |
| 5 | 408 | 0.233% | 0.694% |
| 6 | 532 | 0.304% | 0.998% |
| 7 | 796 | 0.454% | 1.452% |
| 8 | 888 | 0.507% | 1.959% |
| 9 | 1,420 | 0.811% | 2.770% |
| 10 | 1,588 | 0.907% | 3.677% |
| 11 | 1,860 | 1.062% | 4.739% |
| 12 | 2,416 | 1.379% | 6.118% |
| 13 | 2,508 | 1.432% | 7.550% |
| 14 | 2,328 | 1.329% | 8.879% |
| 15 | 3,576 | 2.041% | 10.920% |
| 16 | 2,512 | 1.434% | 12.354% |
| 17 | 2,828 | 1.614% | 13.968% |
| 18 | 6,284 | 3.587% | 17.555% |
| 19 | 4,864 | 2.777% | 20.332% |
| 20 | 4,072 | 2.325% | 22.657% |
| 21 | 8,804 | 5.026% | 27.683% |
| 22 | 8,384 | 4.786% | 32.469% |
| 23 | 5,340 | 3.049% | 35.518% |
| 24 | 10,968 | 6.261% | 41.779% |
| 25 | 11,552 | 6.595% | 48.374% |
| 26 | 5,860 | 3.345% | 51.719% |
| 27 | 11,464 | 6.545% | 58.264% |
| 28 | 15,496 | 8.846% | 67.110% |
| 29 | 7,700 | 4.396% | 71.506% |
| 30 | 9,948 | 5.679% | 77.185% |
| 31 | 12,412 | 7.086% | 84.271% |
| 32 | 6,304 | 3.599% | 87.870% |
| 33 | 5,864 | 3.348% | 91.218% |
| 34 | 9,912 | 5.659% | 96.877% |
| 35 | 4,376 | 2.498% | 99.375% |
| 36 | 1,096 | 0.626% | 100.000% |

The distribution exhibits a noticeable right-skewed multi-modal profile reflecting the phase structure: positions beginning already in Phase 3 or Phase 4 require 1–17 moves; positions requiring full Phase 1 piece connection and Phase 2 cage construction cluster between 24 and 34 moves.

---

## 3. Comparison with Author's Stated Maximum

In `/work/companion/companion.md` (lines 498–500) and `/work/companion/games/krk-quarter-illustrated-longest.pgn`, the author states:
> *"The longest defence: 36 White moves... It ends on move 36, the longest game the method permits."*

- **Author's Disclosed Figure**: 36 White moves.
- **Reviewer's Independent Enumeration**: Exactly 36 White moves across all 175,168 legal positions.
- **Assessment**: The author's stated maximum is **empirically accurate**. The author did not understate the maximum length, nor does any start permit a line of 37 or more White moves.
- **Multiple Longest Starts**: The companion presents one illustrative game from `7R/8/8/8/8/4k3/8/1K6 w - - 0 1`. Exhaustive measurement reveals that `7R/8/8/8/8/4k3/8/1K6 w - - 0 1` is one of **1,096 distinct starting positions** that achieve $L(s) = 36$. For example, `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1` also requires 36 moves.

---

## 4. Repetition Dynamics: Twofold vs. Threefold

The verification engine tracked board repetitions on both White's and Black's turns to move, checking both path history and cross-memory state graph reachability:

1. **Twofold Board Repetitions (`twofold_possible = True`)**:
   - Twofold board occurrences do happen in permitted play. This arises when White's pieces reposition around the quarter cage across changing memory states (e.g., executing rule `3.2(1)` to step the king onto a shrink target, then rule `3.3` stepping aside when Black attacks the target, before eventually returning to the same board under an advanced phase or smaller target).
   - In chess law (FIDE Article 9.2), a twofold board occurrence is entirely legal and does not constitute a draw.
2. **Threefold Board Repetitions (`threefold_possible = False`)**:
   - A third occurrence of any board (with the same player to move and same legal moves) is strictly prohibited by chess law upon claim.
   - The method **never** allows a board to be visited a third time along any permitted continuation. Every cycle of king or rook moves is strictly bounded, ensuring monotonic progress toward cage reduction, phase advance, or checkmate.

---

## 5. Execution Runtime and Resource Accounting

### 5.1 Reported Actual Metrics vs. Preliminary Estimates
As required by instructions, the actual execution metrics recorded by the nested Python worker in `/work/independent-results/progress.json` are reported below:

- **Actual Elapsed Time**: **2,761.48 seconds** (~**46 minutes 1.48 seconds**).
  - *Preliminary Estimate in run-plan*: ~20 to ~35 minutes.
  - *Variance Analysis*: The actual execution took ~11 minutes longer than the preliminary estimate due to the comprehensive graph-tracking structures (`state_transitions`, `reverse_adj`, `white_board_to_states`, `black_board_to_sources`) and incremental disk checkpointing across all 175,168 starts.
- **Actual Peak Worker Resident Memory (RSS)**: **2,073.77 MB** (~**2.02 GB**).
  - *Status JSON Outer Runner Peak RSS*: `peak_rss_kib = 12660` (~12.36 MB).
  - *Distinction*: As noted in the prompt, the outer wrapper process `runner_pid` (PID 455) reported only 12.36 MB. The actual nested Python worker process (PID 456) recorded a true peak RSS of **2,073.77 MB** in `progress.json`.
  - *Preliminary Estimate in run-plan*: ~120 to ~180 MB.
  - *Variance Analysis*: The preliminary memory estimate was based on a lightweight integer-tuple state cache. In order to guarantee the detection and propagation of cross-memory repetitions and reconstruct actual move sequences for witnesses, `verify_krk_v3.py` maintained complete directed transition edges, reply edge lists, and parent pointers across 176,672 resolved states and 289,888 raw states, which raised resident memory to ~2.0 GB. This remained well within the environment's 5.5 GB namespace limit (`memory_limit_bytes: 5905580032`).

---

## 6. Verdicts on the Four Tasks in `prompt.md`

### Task 1: Implementation of the Method
- **Verdict**: **COMPLETED AND VERIFIED**.
- [`krk_method.py`](file:///work/krk_method.py) implements the method's definitions, state transitions, and playing instructions purely from the written text without external engines or tablebases. All tied choices, rule numbers, and remembered states are preserved.

### Task 2: Measurement of Every Permitted Game
- **Verdict**: **COMPLETED AND VERIFIED**.
- All 175,168 legal starts were enumerated and measured. Exact counts, exact sum ($4,363,236$), and 9-decimal mean ($24.908864633$) were computed and verified against `/work/independent-results/per-start.tsv` and `/work/independent-results/reached.tsv`.

### Task 3: Companion Audit
- **Verdict**: **COMPLETED AND VERIFIED**.
- All 10 companion PGN games (100% legal replay to checkmate) and all 47 SVG diagrams were audited. Preliminary overstatements regarding captions have been recalibrated to distinguish illustrative caption context from formal definitions. Verified starting positions for missing companion aspects have been generated and validated with our own selector.

### Task 4: Text Gaps and Ambiguities Report
- **Verdict**: **COMPLETED AND VERIFIED**.
- The authoritative text is completely closed and deterministic (zero open gaps, zero fall-throughs). All editorial discrepancies, terminological inconsistencies, and parenthesized rule numbering variants have been documented in [`final-text-gaps.md`](file:///work/final-text-gaps.md).

---

## 7. Remaining Limitations

1. **Sub-Optimality Relative to Endgame Tablebases**:
   - The Nalimov / Syzygy endgame tablebase establishes that the theoretical maximum distance to mate (DTM) for KRK from any legal position is **16 White moves**.
   - The quarter-board method permits lines up to **36 White moves** (mean 24.91). This efficiency loss (a factor of ~2.25) is the expected trade-off for a human-executable rule system relying on rectangular cages and simple geometric landmarks rather than deep tactical calculation.
2. **Cognitive Load for Human Players**:
   - While the algorithm is 100% successful when executed by a computer verifier, human players may find maintaining multi-step state memory (e.g. tracking whether step 1 or step 2 of rule `3.2` is active, or locking squares across Phase 4) cognitively demanding without board notation.
3. **Cross-Memory Twofold Oscillations**:
   - Human players could potentially feel disoriented by the method's occasional twofold board revisitations across different remembered states, even though the method provably never repeats a board three times.
