# Exhaustive Measurement Run Plan

## 1. Overview
The measurement harness is factored into two modules that leave the independent move selector (`/work/kqk_method.py`) untouched:
1. **[measure.py](file:///work/measure.py)** — Enumerates legal KQK starting positions (`144,508` total with White to move and half-move clock `0`), discovers the reachable directed graph over `(board, remembered_state)` across all permitted White moves and all legal Black replies, records intrinsic failure and audit flags (instruction gaps, one-move `*` violations, nonterminal checkmates, phase exit-state/continuation mismatches labeled `DEEP RED — INSTRUCTION/CONTINUATION MISMATCH`), and solves universal mating success and longest distance `L(s)` via fixpoint dynamic programming.
2. **[finish_measurement.py](file:///work/finish_measurement.py)** — Runs Tarjan's SCC algorithm and topological ordering on the state graph, checks actual board-history third occurrence on both White's and Black's turns across remembered states (`THREEFOLD_REPETITION_WHITE` and `THREEFOLD_REPETITION_BLACK`), propagates every failure and audit flag up to all ancestor states and starting positions, extracts replayable witnesses (with FEN, remembered state, rule, quoted instruction, prefix/suffix, and longest mating line), and writes `per-start.tsv`, `reached.tsv`, and a JSON summary with exact sums.

## 2. Reproducible Commands

### Bounded Smoke Run (500 starts)
```bash
python3 /work/finish_measurement.py \
  --limit 500 \
  --per-start /work/per-start.sample.tsv \
  --reached /work/reached.sample.tsv \
  --summary /work/summary.sample.json
```

### Full Exhaustive Run (all 144,508 legal starts)
```bash
python3 /work/finish_measurement.py \
  --limit 0 \
  --per-start /work/per-start.tsv \
  --reached /work/reached.tsv \
  --summary /work/summary.json
```

## 3. Expected Resources
- **Starting positions:** `144,508` legal KQK placements (White to move, half-move clock `0`).
- **Reachable state space (`(wk, wq, bk, remembered_state)`):** ~`200,000`–`350,000` states (bounded because non-starting states only occur with a valid quarter cage or after Phase 1 edge/corner preparation).
- **Expected wall-clock time:** ~`15`–`45` seconds on 1 CPU core in Python 3.14.
- **Expected peak memory (RSS):** ~`150`–`350` MiB (well within the 7.4 GiB system RAM).
- **Expected disk output:**
  - `/work/per-start.tsv`: `144,508` lines (~`7`–`9` MiB).
  - `/work/reached.tsv`: ~`150,000`–`200,000` lines (~`8`–`12` MiB).
  - `/work/summary.json`: `< 100` KiB.
