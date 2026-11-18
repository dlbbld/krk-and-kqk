# Full-Domain Shared-Graph Measurement Execution Plan (Version 3)

**Document Version:** 3.0 (Shared-Graph Full-Domain Freeze Plan)  
**Date:** 2026-11-18  
**Scope:** Architecture, mathematical derivation, shared-graph resource bounds, exact execution commands, and graph export for full-domain enumeration across both selector implementations.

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

## 2. Selector Scopes and Dual-Run Strategy

Two separate measurement runs are scheduled, maintaining strict scope separation:

### Run A: Original Frozen Selector (`original_krk_v1`)
- **Source Module:** [/work/krk.py](file:///work/krk.py)
- **Scope Definition:** Baseline frozen implementation. When entering Phase 2 with both a rank cage and a file cage existing and direction unset, the selector defaults to `direction = 'rank'`.
- **Measurement Purpose:** Measures the baseline frozen first-stage implementation.

### Run B: Revised Selector (`revised_krk_v2`)
- **Source Module:** [/work/krk_v2.py](file:///work/krk_v2.py)
- **Scope Definition:** Reviewer implementation correction. When entering Phase 2 with both half cages existing and direction unset, the selector explores **both** `direction = 'rank'` and `direction = 'file'`, pairing every candidate move with its specific successor memory.
- **Measurement Purpose:** Measures complete candidate exposure without arbitrary direction suppression.

---

## 3. Exact Execution Commands

Both runs execute the shared-graph runner [/work/measure_full_v3.py](file:///work/measure_full_v3.py):

### Run A (Original Scope)
```bash
python3 /work/measure_full_v3.py \
  --selector original \
  --output-jsonl /work/measurements_original_v3.jsonl \
  --summary-json /work/summary_original_v3.json \
  --graph-export /work/graph_original_v3.json \
  --progress-interval 25000
```

### Run B (Revised Scope)
```bash
python3 /work/measure_full_v3.py \
  --selector revised \
  --output-jsonl /work/measurements_revised_v3.jsonl \
  --summary-json /work/summary_revised_v3.json \
  --graph-export /work/graph_revised_v3.json \
  --progress-interval 25000
```

---

## 4. Shared Graph Architecture & Resource Bounds

### Single Shared Graph per Scope
- **Root Enqueueing:** All 175,168 legal starting positions $(B_0, \text{WHITE}, M_0)$ are interned and enqueued as roots.
- **State Interning:** States are keyed by `(board_fen, turn, memory_tuple)`. Each unique state is assigned a contiguous integer index.
- **Single Expansion:** Permitted White candidate choices and legal Black replies are computed exactly once per unique state.
- **Memory Footprint:** 
  - Estimated unique reachable states across all 175,168 starts: ~300,000–600,000 nodes.
  - Compact node records and integer-indexed edge lists require ~250–400 MB RAM total.
  - Peak resident memory remains bounded below **512 MB RAM**.
- **Execution Time:** Single shared graph expansion and analysis takes approximately 2–4 minutes per selector scope.

### Graph Analysis Algorithms
1. **Cycle Detection:** Tarjan's / 3-color DFS detects any directed loop in $O(V + E)$ time. Loop-reachable branches are flagged as `threefold_repetition` / cycle non-termination.
2. **Both-Turn Repetition Reachability:**
   - Position identity: `(board_fen, turn)` strictly distinguishes turns.
   - For positions appearing across multiple method memories, reachability is evaluated:
     - Chain of 2 reachable nodes sharing `(board_fen, turn)` = 2nd occurrence audit event (play continues).
     - Chain of 3 reachable nodes sharing `(board_fen, turn)` = 3rd occurrence draw failure (`threefold_repetition`).
3. **Universal Outcomes & Longest Lines (DAG Dynamic Programming):**
   - White node succeeds iff **all** permitted White candidate choices succeed.
   - Black node succeeds iff **all** legal Black replies succeed.
   - Longest mating line $L(s)$ in White moves and suffix witnesses computed via bottom-up topological evaluation.
4. **Fifty-Move Limit with Terminal Precedence:**
   - Checkmate delivered on or before move 50 (ply 100) takes terminal precedence.
   - Longest path exceeding 100 halfmoves without checkmate fails with `fifty_move_limit`.
5. **Audit Propagation to Affected Roots:**
   - Local audits (DEEP RED continuation mismatches, one-move violations, instruction gaps, prescribed mate failures) and duplicate repetitions are mapped to all reaching roots with valid replayable witness prefixes.

---

## 5. Statistical Rigor and Completeness

- **Undefined All-Start Metrics:** If any starting position fails, or if a run is limited/interrupted (`--limit`), the overall all-start maximum $L(s)$ and mean $L(s)$ are strictly undefined (`None`).
- **Successful Cohort Metrics:** Statistics for universally successful starts are reported separately with exact integer sums and denominator: $\text{Mean} = \frac{\sum L(s)}{\text{successful starts}}$.
- **Failure Non-Additivity:** Failure categories may overlap and are reported as distinct independent counts.

---

## 6. Output Files and Graph Exports

1. **Streaming JSONL:**
   - [/work/measurements_original_v3.jsonl](file:///work/measurements_original_v3.jsonl)
   - [/work/measurements_revised_v3.jsonl](file:///work/measurements_revised_v3.jsonl)
2. **Machine-Readable Summary JSON:**
   - [/work/summary_original_v3.json](file:///work/summary_original_v3.json)
   - [/work/summary_revised_v3.json](file:///work/summary_revised_v3.json)
3. **Graph Export JSON (for Paired-State Comparison):**
   - [/work/graph_original_v3.json](file:///work/graph_original_v3.json)
   - [/work/graph_revised_v3.json](file:///work/graph_revised_v3.json)
4. **Control Output Record:**
   - [/work/control_output_v3.json](file:///work/control_output_v3.json)
