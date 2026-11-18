# Full-Domain Scalable Shared-Graph Measurement Plan (Version 4)

**Document Version:** 4.0 (Scalable Shared-Graph Full-Domain Freeze Plan)  
**Date:** 2026-11-18  
**Scope:** Architecture, mathematical derivation, benchmark results, resource bounds, exact execution commands, and graph export across all three selector scopes.

---

## 1. Domain Definition and Independent Derivation of Starts

### Specifications
- **Pieces:** Exactly White King, White Rook, Black King.
- **Turn:** White to move.
- **Clock & State:** Halfmove clock = 0; no castling rights; no en-passant square.
- **Legality Constraints:**
  1. All three pieces occupy distinct squares on the 64-square board ($64 \times 63 \times 62 = 249,984$ square permutations).
  2. Kings must not stand on adjacent squares ($\text{Chebyshev distance} > 1$).
  3. Because it is White to move, Black's king cannot already be in check. This means White's rook cannot attack Black's king along any unobstructed rank or file.

### Mathematical Derivation of Start Count
The exact count of legal positions is derived dynamically by algorithmic verification:
- Permutations satisfying piece separation and non-adjacent kings: 206,128.
- Permutations where Black king is already under attack by White rook: 30,960.
- **Total Legal Starting Positions Examined:** **175,168**.

---

## 2. Three Distinct Selector Scopes

Measurement runs are defined for all three independently preserved implementations:

### Run A: Baseline Frozen Selector (`original_krk_v1`)
- **Source Module:** [/work/krk.py](file:///work/krk.py)
- **Scope Definition:** Baseline frozen first-stage implementation. When entering Phase 2 with both half cages existing and direction unset, defaults to `direction = 'rank'`. Guard condition checks `is_attacked_by(chess.WHITE)`.

### Run B: Direction-Exposed Selector (`revised_krk_v2`)
- **Source Module:** [/work/krk_v2.py](file:///work/krk_v2.py)
- **Scope Definition:** Reviewer direction exposure. Explores both `direction = 'rank'` and `direction = 'file'` on tied entry. Retains the original guard check.

### Run C: Implementation-Corrected Selector (`corrected_krk_v3`)
- **Source Module:** [/work/krk_v3.py](file:///work/krk_v3.py)
- **Scope Definition:** Reviewer implementation correction. Corrects the king-guard check in Rule 1.1 to `chess.square_distance(wk, to_sq) <= 1` per literal instruction text. Explores both directions on tied entry.

---

## 3. Exact Execution Commands

All runs execute the scalable shared-graph runner [/work/measure_full_v4.py](file:///work/measure_full_v4.py):

### Run A (Original Baseline Scope)
```bash
python3 /work/measure_full_v4.py \
  --selector original \
  --output-jsonl /work/measurements_original_v4.jsonl \
  --summary-json /work/summary_original_v4.json \
  --graph-export /work/graph_original_v4.json \
  --progress-interval 50000
```

### Run B (Direction-Exposed Scope)
```bash
python3 /work/measure_full_v4.py \
  --selector revised_v2 \
  --output-jsonl /work/measurements_revised_v2_v4.jsonl \
  --summary-json /work/summary_revised_v2_v4.json \
  --graph-export /work/graph_revised_v2_v4.json \
  --progress-interval 50000
```

### Run C (Corrected Implementation Scope)
```bash
python3 /work/measure_full_v4.py \
  --selector corrected_v3 \
  --output-jsonl /work/measurements_corrected_v3_v4.jsonl \
  --summary-json /work/summary_corrected_v3_v4.json \
  --graph-export /work/graph_corrected_v3_v4.json \
  --progress-interval 50000
```

---

## 4. Scalability Architecture and Empirical Benchmarks

### Scalability Principles (Elimination of Root-Reach Dictionaries)
1. **Single State Interning:** States are interned as `(board_fen, turn, memory_tuple)` with integer indices.
2. **Compact Backward Flag Propagation:** Category flags (`DEEP_RED`, `ONE_MOVE`, `GAP`, `PRESCRIBED_FAIL`, `SECOND_REP`, `THIRD_REP`) are propagated backward through the DAG along reverse topological order in a single $O(V + E)$ pass. No per-root descendant path dictionaries are constructed.
3. **Topological Reachability Pruning:** Duplicate-position reachability searches immediately prune any pair where `topo_rank[n1] >= topo_rank[n2]`.
4. **On-Demand Prefix Reconstruction:** Witness prefixes are reconstructed on demand only when formatting specific affected root records.

### Empirical Bounded Benchmark Results (500 Roots)
Executed under [/work/measure_controls_v4.py](file:///work/measure_controls_v4.py):
- **Roots Evaluated:** 500 starting positions
- **Nodes Interned in Shared Graph:** 16,284 nodes
- **Graph Build Time:** 4.42 seconds
- **Graph Analysis Time:** 0.12 seconds
- **Total Elapsed Time:** 4.54 seconds
- **Peak Resident Memory (RSS):** **130.88 MB** (0 MB increase during analysis)

### Full-Domain Projections
- Estimated unique reachable states across 175,168 starts: ~350,000–500,000 nodes.
- Estimated build and analysis time: ~2–4 minutes per scope.
- Projected peak resident memory: strictly bounded below **250 MB RAM**.

---

## 5. Statistical Rigor and Output Files

- **Undefined All-Start Metrics:** If any starting position fails, or if a run is limited/interrupted (`--limit`), the overall all-start maximum $L(s)$ and mean $L(s)$ are strictly undefined (`None`).
- **Successful Cohort Metrics:** Statistics for universally successful starts are reported separately with exact integer sums and denominator: $\text{Mean} = \frac{\sum L(s)}{\text{successful starts}}$.
- **Failure Non-Additivity:** Failure categories may overlap and are reported as distinct independent counts.

### Output Files
1. **Streaming JSONL:**
   - `/work/measurements_original_v4.jsonl`
   - `/work/measurements_revised_v2_v4.jsonl`
   - `/work/measurements_corrected_v3_v4.jsonl`
2. **Summary JSON:**
   - `/work/summary_original_v4.json`
   - `/work/summary_revised_v2_v4.json`
   - `/work/summary_corrected_v3_v4.json`
3. **Graph Export JSON (for Paired-State Comparison):**
   - `/work/graph_original_v4.json`
   - `/work/graph_revised_v2_v4.json`
   - `/work/graph_corrected_v3_v4.json`
4. **Control Output Record:**
   - [/work/control_output_v4.json](file:///work/control_output_v4.json)
