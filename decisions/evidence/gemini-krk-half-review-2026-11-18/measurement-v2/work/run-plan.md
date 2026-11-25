# Full-Domain Measurement Execution Plan: KRK Half-Board Method

**Document Version:** 1.0 (Frozen Preparation Plan)  
**Date:** 2026-11-17  
**Scope:** Architecture, mathematical derivation, resource bounds, caching strategy, and exact commands for full-domain enumeration across both selector implementations.

---

## 1. Domain Definition and Independent Derivation of Starts

### Specifications
- **Pieces:** Exactly White King, White Rook, Black King.
- **Turn:** White to move.
- **Clock & State:** Halfmove clock = 0; no castling rights; no en-passant square.
- **Legality Constraints:**
  1. All three pieces occupy distinct squares on the 64-square board ($64 \times 63 \times 62 = 249,984$ square permutations).
  2. The kings must not stand on adjacent squares ($\text{Chebyshev distance} > 1$).
  3. Because it is White to move, Black's king cannot already be in check. This means White's rook cannot attack Black's king along any unobstructed rank or file.

### Mathematical Derivation of Start Count
The exact count of legal positions was derived independently by algorithmic verification across all 249,984 permutations using `python-chess`:
- Permutations satisfying piece separation and non-adjacent kings: 206,128.
- Permutations where Black king is already under attack by White rook: 30,960.
- **Total Legal Starting Positions Examined:** **175,168**.

---

## 2. Selector Scopes and Dual-Run Strategy

Two separate measurement runs are scheduled, maintaining strict scope separation:

### Run A: Original Frozen Selector (`original_krk_v1`)
- **Source Module:** `/work/krk.py`
- **Scope Definition:** The original implementation. When entering Phase 2 with both a rank cage and a file cage existing and direction unset, the selector defaults to `direction = 'rank'`.
- **Measurement Purpose:** Measures the baseline frozen first-stage implementation.

### Run B: Revised Selector (`revised_krk_v2`)
- **Source Module:** `/work/krk_v2.py`
- **Scope Definition:** The reviewer implementation correction. When entering Phase 2 with both half cages existing and direction unset, the selector explores **both** `direction = 'rank'` and `direction = 'file'`, pairing every candidate move with its specific successor memory.
- **Measurement Purpose:** Measures complete candidate exposure without arbitrary direction suppression.

---

## 3. Exact Execution Commands

Both runs execute the frozen measurement runner `/work/measure_full.py`:

### Run A (Original Scope)
```bash
python3 /work/measure_full.py \
  --selector original \
  --output-jsonl /work/measurements_original.jsonl \
  --summary-json /work/summary_original.json \
  --progress-interval 1000
```

### Run B (Revised Scope)
```bash
python3 /work/measure_full.py \
  --selector revised \
  --output-jsonl /work/measurements_revised.jsonl \
  --summary-json /work/summary_revised.json \
  --progress-interval 1000
```

---

## 4. Bounded Resource and Cache Strategy

### Per-Start Bounded Memoization
- **Isolation Guarantee:** To ensure that audit events, failures, or path prefixes cannot leak across starts, the transposition memoization table (`memo`) is strictly scoped to each individual start and cleared before the start begins.
- **Memory Footprint:** 
  - Each individual KRK game tree contains at most 1,000–5,000 unique `(board_fen, state)` pairs.
  - The maximum memory per start is under 5 MB.
  - Total process resident memory is bounded below **150 MB RAM** throughout the entire 175,168-start run.

### Cycle Detection & Both-Turn Board Repetition
- Every recursive branch maintains `path_boards`, tracking board states along the current ancestor path.
- **Both-Turn Auditing:** Repetition is checked both after White's move and after Black's move.
- **Thresholds:**
  - 1st occurrence on path: standard progression.
  - 2nd occurrence on path: recorded in `both_turn_repetitions` audit log; play continues (not yet a claimable draw).
  - 3rd occurrence on path: triggers `threefold_repetition` failure, terminating the branch immediately.
- **Fifty-Move Limit:** Halfmove clock $\ge 100$ plies (50 White moves) without mate triggers `fifty_move_limit` failure.

### Failure Propagation & Audit Completeness
- **AND-Tree Semantics:** A starting position succeeds if and only if **every** permitted White candidate choice and **every** legal Black reply reaches checkmate.
- **Failure Propagation:** If any White choice or any Black reply encounters an illegal move, missing move, instruction gap, stalemate, loss of rook, repetition draw, or 50-move draw, the entire starting position is flagged as `is_success = False`.
- **Undefined Maximum and Mean:** If any start fails or if the full run is incomplete, the all-start maximum $L(s)$ and mean $L(s)$ remain strictly **undefined (`None`)**.
- **Successful Cohort Reporting:** Statistics for universally successful starts are reported separately with exact integer sums and denominator: $\text{Mean} = \frac{\sum L(s)}{\text{successful starts}}$.

---

## 5. Output Paths and Formats

1. **Streaming Incremental JSONL:**
   - Files: `/work/measurements_original.jsonl` and `/work/measurements_revised.jsonl`
   - Format: One JSON object per starting position containing FEN, success boolean, $L(s)$, failure reason, witness lines, DEEP RED mismatches, one-move claim violations, and instruction gaps.
2. **Machine-Readable Summary JSON:**
   - Files: `/work/summary_original.json` and `/work/summary_revised.json`
   - Format: Complete totals, exact integer sums, cohort denominators, failure breakdowns, DEEP RED affected start counts, one-move violation counts, and full longest-line/failure witness records.
3. **Progress Logging:**
   - Emits timestamp, elapsed seconds, completed count, success count, failure count, and throughput rate every 1,000 starts to stdout.
