# Full-Domain Measurement Execution Plan (Version 2): KRK Half-Board Method

**Document Version:** 2.0 (Revised Harness Preparation Plan)  
**Date:** 2026-11-18  
**Scope:** Architecture, mathematical derivation, resource bounds, finite state graph strategy, and exact commands for full-domain enumeration across both selector implementations.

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
The exact count of legal positions is derived dynamically by algorithmic verification across all 249,984 permutations:
- Permutations satisfying piece separation and non-adjacent kings: 206,128.
- Permutations where Black king is already under attack by White rook: 30,960.
- **Total Legal Starting Positions Examined:** **175,168**.

---

## 2. Selector Scopes and Dual-Run Strategy

Two separate measurement runs are scheduled, maintaining strict scope separation:

### Run A: Original Frozen Selector (`original_krk_v1`)
- **Source Module:** [/work/krk.py](file:///work/krk.py)
- **Scope Definition:** The baseline frozen first-stage implementation. When entering Phase 2 with both a rank cage and a file cage existing and direction unset, the selector defaults to `direction = 'rank'`.
- **Measurement Purpose:** Measures the baseline frozen first-stage implementation.

### Run B: Revised Selector (`revised_krk_v2`)
- **Source Module:** [/work/krk_v2.py](file:///work/krk_v2.py)
- **Scope Definition:** The reviewer implementation correction. When entering Phase 2 with both half cages existing and direction unset, the selector explores **both** `direction = 'rank'` and `direction = 'file'`, pairing every candidate move with its specific successor memory.
- **Measurement Purpose:** Measures complete candidate exposure without arbitrary direction suppression.

---

## 3. Exact Execution Commands

Both runs execute the revised measurement runner [/work/measure_full_v2.py](file:///work/measure_full_v2.py):

### Run A (Original Scope)
```bash
python3 /work/measure_full_v2.py \
  --selector original \
  --output-jsonl /work/measurements_original_v2.jsonl \
  --summary-json /work/summary_original_v2.json \
  --progress-interval 1000
```

### Run B (Revised Scope)
```bash
python3 /work/measure_full_v2.py \
  --selector revised \
  --output-jsonl /work/measurements_revised_v2.jsonl \
  --summary-json /work/summary_revised_v2.json \
  --progress-interval 1000
```

---

## 4. Finite State Graph Architecture and Bounded Resource Strategy

### Per-Start Finite Graph Construction
- **Isolation Guarantee:** Each starting position builds its own independent reachable state graph $G = (V, E)$, where each node is identified by `(board_fen, turn, memory_tuple)`. No state, cache, or witness prefix is shared across starting positions, completely eliminating cross-start cache leakage.
- **Full Branch Exploration:** The harness traverses **all** permitted White candidate choices and **all** legal Black replies. Sibling branches are never pruned upon encountering a failure, ensuring that all audit categories (DEEP RED continuation mismatches, one-move claim violations, instruction gaps, prescribed mate failures, and board repetitions) across the entire start are captured.
- **Legality Verification:** White move legality is verified before converting to Standard Algebraic Notation (`b.san`), preventing exceptions on illegal moves.
- **Immediate Capture Auditing:** Loss of White's rook is explicitly evaluated immediately following Black's move.

### Exact Cycle Detection & Both-Turn Board Repetition
1. **Both-Turn Position Identity:** Position identity is strictly defined as `(board_fen, turn)`. Identical piece placements with opposite turns have distinct identities and are not conflated.
2. **Cycle Detection:** A 3-color DFS on the explicit graph detects any directed loop in $O(V + E)$ time. If a cycle exists, the exact loop witness is extracted, and the start fails with `threefold_repetition` / cycle non-termination.
3. **DAG Path Repetition Analysis:** In an acyclic graph, duplicate `(board_fen, turn)` occurrences across distinct method memories are detected via reachability analysis among duplicate nodes:
   - 1st occurrence on path: normal progression (not self-counted).
   - 2nd occurrence on path: audited in `both_turn_repetitions`.
   - 3rd occurrence on path: triggers `threefold_repetition` draw failure.

### Universal Outcome & Longest Line Dynamic Programming
- Bottom-up topological evaluation computes exact outcomes:
  - White node succeeds iff **all** permitted White choices succeed.
  - Black node succeeds iff **all** legal Black replies succeed.
  - Longest mating line $L(s)$ in White moves and exact replayable suffix witnesses are constructed along the longest branch.
- **Fifty-Move Limit with Terminal Precedence:** 
  - Checkmate delivered on or before halfmove 100 takes terminal precedence.
  - If the longest mating path exceeds 100 halfmoves without checkmate, the start fails with `fifty_move_limit`.

### Resource and Memory Bounds
- **Reachable Graph Size:** At most 1,000–5,000 nodes per start (Phase 0 starts have $\sim 5$ nodes; deep open-board starts have $\sim 1,674$ nodes).
- **Execution Time:** Single start evaluation runs in 0.001s to 1.5s.
- **Memory Consumption:** Resident memory footprint remains strictly bounded below **150 MB RAM** throughout the 175,168-start execution, as graphs are discarded after emitting each JSONL line.

---

## 5. Completeness and Statistical Rules

- **Undefined All-Start Metrics:** If any starting position fails, or if a run is limited/interrupted (`--limit`), the overall all-start maximum $L(s)$ and mean $L(s)$ are strictly undefined (`None`).
- **Successful Cohort Metrics:** Statistics for universally successful starts are reported separately with exact integer sums and denominator: $\text{Mean} = \frac{\sum L(s)}{\text{successful starts}}$.
- **Failure Non-Additivity:** Failure categories may overlap and are reported as distinct independent counts.

---

## 6. Output Files and Artifacts

1. **Streaming JSONL:**
   - [/work/measurements_original_v2.jsonl](file:///work/measurements_original_v2.jsonl)
   - [/work/measurements_revised_v2.jsonl](file:///work/measurements_revised_v2.jsonl)
2. **Machine-Readable Summary JSON:**
   - [/work/summary_original_v2.json](file:///work/summary_original_v2.json)
   - [/work/summary_revised_v2.json](file:///work/summary_revised_v2.json)
3. **Control Output Record:**
   - [/work/control_output_v2.json](file:///work/control_output_v2.json)
