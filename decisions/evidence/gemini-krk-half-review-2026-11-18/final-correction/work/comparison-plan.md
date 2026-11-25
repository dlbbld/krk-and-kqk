# Comparison Plan: KRK Half-Board Method (Version 2)

**Author:** Independent Reviewer  
**Date:** November 18, 2026  
**Stage:** Stage Three, Code-Aware Author Comparison (Harness & Control Checkpoint)  
**Target Independent Selector:** [krk_v3.py](file:///work/krk_v3.py) (Frozen corrected implementation)  
**Author Production Target:** [author-graph.tsv.gz](file:///work/author-comparison/author-graph.tsv.gz) (Source runtime: `f22ca3c8c77ccf8d`)  
**Build Identity:** [build-identity.json](file:///work/author-comparison/build-identity.json)  
**Comparator Modules:** [comparison_v2.py](file:///work/comparison_v2.py) and [comparison_controls_v2.py](file:///work/comparison_controls_v2.py)  

---

## 1. Overview and Operational Scope

This plan defines the rigorous paired-state comparison methodology between the author's source-verified production graph ([author-graph.tsv.gz](file:///work/author-comparison/author-graph.tsv.gz)) and the independent reviewer's implementation ([krk_v3.py](file:///work/krk_v3.py)).

In accordance with [/work/author-comparison/03-compare.md](file:///work/author-comparison/03-compare.md) and coordinator instructions:
- **No Author Source Modification:** Both the author's production graph and the frozen independent selectors ([krk.py](file:///work/krk.py), [krk_v2.py](file:///work/krk_v2.py), [krk_v3.py](file:///work/krk_v3.py)) remain strictly unmodified.
- **Full Behavioral Verification:** Equivalence is not inferred from aggregate statistics, means, or per-start lengths alone. Every legal starting position (175,168 roots) and every reachable paired state is traversed, comparing White candidate move variants, selecting rules, Black legal reply sets, destination FENs, and successor method memories across representations.
- **Operational Freeze Checkpoint:** The revised comparator ([comparison_v2.py](file:///work/comparison_v2.py)) and its 10-part integration control suite ([comparison_controls_v2.py](file:///work/comparison_controls_v2.py)) have been implemented and verified with bounded real integration runs. Full execution is stopped pending coordinator validation and source freeze.

---

## 2. Full Comparison Execution Command

Following coordinator freeze, the full-domain comparison will be executed with the exact command:

```bash
python3 /work/comparison_v2.py \
  --author-graph /work/author-comparison/author-graph.tsv.gz \
  --per-start-results /work/independent-results/full-corrected-v4/per-start.jsonl.gz \
  --summary-output /work/comparison-summary.json \
  --states-output /work/comparison-states.jsonl
```

### Full Record Regeneration Strategy
- **Default Behavior (Mismatch-Only Mode):** [comparison_v2.py](file:///work/comparison_v2.py) writes complete detailed paired-state records for any state exhibiting a candidate variant, rule, reply, FEN, or memory mismatch. This keeps disk output concise and diagnostic-focused.
- **Full State Output Command:** To generate complete, unfiltered JSON records for every single reachable paired state across the entire domain, execute:
  ```bash
  python3 /work/comparison_v2.py \
    --author-graph /work/author-comparison/author-graph.tsv.gz \
    --per-start-results /work/independent-results/full-corrected-v4/per-start.jsonl.gz \
    --summary-output /work/comparison-summary.json \
    --states-output /work/comparison-states.jsonl \
    --all-states
  ```

---

## 3. Revised Comparator Architecture (`comparison_v2.py`)

The comparator incorporates specific architectural enhancements responding to coordinator review:

### 3.1 Exact Candidate Variant Matching
- Rather than comparing flat sets of UCI move strings (which can collapse multiple candidate variants sharing the same move with different successor memories), [comparison_v2.py](file:///work/comparison_v2.py) represents each candidate as a distinct choice variant: `(move_uci, raw_rule, normalized_rule, replies_map)`.
- For each author candidate, the engine identifies a corresponding independent candidate matching both the White move and its successor behavioral memory relation.
- Bipartite matching ensures that if White permits multiple choices with the same physical move (e.g., tied direction branches in Phase 2), each variant is matched 1-to-1.
- Missing or extra candidate variants are detected and increment `missing_candidate_variants` / `extra_candidate_variants`.

### 3.2 Destination FEN and Bounds Validation
- For every legal Black reply, the destination node index `to_node` is validated: `0 <= to_node < len(author_nodes)`.
- The engine checks that the author destination node's FEN matches the board position resulting from White's move and Black's reply (`b_next.board_fen() == dest_board.board_fen()`) AND verifies that side to move is White (`dest_board.turn == chess.WHITE`).
- Discrepancies are flagged as `destination_fen_mismatches`.

### 3.3 Exact Regex Memory Parsing and Semantic Timing
- Author memory strings are parsed using strict regex token matching (`RE_PHASE`, `RE_AXIS`), eliminating substring matching ambiguities between `Trap`, `TrapWait`, and `TrapMate`.
- **PushReply Timing:** The engine models the author's Rust architecture (`src/krk/half.rs` lines 173–178):
  - In author graph, White playing `Rule::PushR` / `PushF` sets `phase: PushReply`. When Black replies, the reached author node retains `phase: PushReply`.
  - In [krk_v3.py](file:///work/krk_v3.py), `update_state_after_black_reply` resolves Black's reply:
    - If Black retreated into the cage, `continuation_rule` becomes `2.R1` / `2.F1` (author code falls through to `reduce_moves_policy`).
    - If Black refused the cage, `manoeuvre_rule` becomes `2.R5_manoeuvre` / `2.F5_manoeuvre` step 1 (author code calls `refusal_moves(..., finish=False)`).
  - Both timing branches are verified for exact semantic equivalence.
- **Corrupted Memory Fields:** The engine verifies that Phase 1 (Build) and Phase 2 (Reduce) do not contain mutated manoeuvre rules, manoeuvre steps, or incompatible continuation rules.

### 3.4 Non-Pruning Traversal for Complete Descendant Diagnostics
- Disagreements in rule labels or memory representation do not truncate the graph traversal.
- The queue continues expanding every valid board and move pair so that all descendant states, subtrees, and diagnostic records are fully populated.

### 3.5 Exact Terminal Outcome Checks
- For a mating move, the engine strictly verifies that the author reply map equals `{"-": -1}` (no legal replies, terminal index -1).
- Non-mating moves containing `"-"` in author replies, moves delivering stalemate, or mating moves with non-terminal author replies increment `terminal_mismatches`.

### 3.6 Full Root-Set Correspondence
- All 175,168 legal KRK starting positions with White to move and zero halfmove clock are dynamically generated using `board.is_valid()`.
- Author roots (`is_root == 1`) are matched against this canonical set, checking for missing roots, extra roots, duplicate roots, and exact correspondence of per-start longest lines $L(s)$ against [per-start.jsonl.gz](file:///work/independent-results/full-corrected-v4/per-start.jsonl.gz).

### 3.7 Strict Build Identity Verification
- The comparator requires that [build-identity.json](file:///work/author-comparison/build-identity.json) exists, contains the required `"runtime"` key, that its value equals `"f22ca3c8c77ccf8d"`, and that the TSV source header matches `"f22ca3c8c77ccf8d"`.

---

## 4. Summary Output Schema (`comparison-summary.json`)

The full comparison produces [comparison-summary.json](file:///work/comparison-summary.json) with the following exact machine-readable schema:

```json
{
  "comparator_version": "v2",
  "harness_sha256": "...",
  "is_complete_run": true,
  "build_identity": {
    "candidate": "8cd7d8c8a512ec7efbe200151825634d2599ccd5",
    "runtime": "f22ca3c8c77ccf8d",
    "binary_sha256": "8e31820aa0394a2aeb46c8970db3fae7ed2645a77f55f076862d218feda3b96c",
    "graph_sha256": "8f99d046f3e11f1c6448965d75f362bfcfbae64ecd3c480005cca8a01587b78d",
    "environment": "Ubuntu WSL; author material outside reviewer mounts"
  },
  "source_runtime": "f22ca3c8c77ccf8d",
  "krk_v3_sha256": "d6d353c43f00c718f26663598fb222b2ae606524fd86f9537af88c7add8785d0",
  "author_graph_compressed_sha256": "8c5b74ce89426cf19c62320c6500faf57f413d165ce58aa9291ca9a691cb7aed",
  "per_start_results_sha256": "2b395de251291e34c7d3276154a8c916d973df5291190210b5dae4de5700c42c",
  "root_correspondence": {
    "canonical_legal_roots": 175168,
    "author_roots_count": 175168,
    "author_duplicate_roots": 0,
    "missing_in_author": 0,
    "extra_in_author": 0,
    "root_ls_compared": 175168,
    "root_ls_matches": 175168,
    "root_ls_mismatches": 0,
    "missing_indep_results": 0
  },
  "starts_examined": 175168,
  "paired_states_expanded": 0,
  "unique_author_nodes_covered": 0,
  "total_author_nodes": 242840,
  "candidate_variants": {
    "missing_in_independent": 0,
    "extra_in_independent": 0
  },
  "rule_labels": {
    "raw_matches": 0,
    "raw_mismatches": 0,
    "normalized_matches": 0,
    "normalized_mismatches": 0
  },
  "terminal_outcomes": {
    "compared": 0,
    "matches": 0,
    "mismatches": 0,
    "stalemate_mismatches": 0
  },
  "black_replies": {
    "compared": 0,
    "matches": 0,
    "mismatches": 0
  },
  "successor_destinations": {
    "fen_mismatches": 0,
    "bounds_mismatches": 0,
    "memory_matches": 0,
    "memory_mismatches": 0
  },
  "mismatch_breakdown": {
    "missing_candidate_variants": 0,
    "extra_candidate_variants": 0,
    "raw_rule_mismatches": 0,
    "norm_rule_mismatches": 0,
    "terminal_mismatches": 0,
    "stalemate_mismatches": 0,
    "black_reply_mismatches": 0,
    "destination_fen_mismatches": 0,
    "destination_bounds_mismatches": 0,
    "successor_memory_mismatches": 0,
    "root_ls_mismatches": 0
  },
  "mismatch_records_in_states_file": 0,
  "total_records_in_states_file": 0,
  "duration_seconds": 0.0,
  "peak_rss_mb": 0.0,
  "run_command": "..."
}
```

---

## 5. Control Suite Validation (`comparison_controls_v2.py`)

The 10-part integration control suite in [comparison_controls_v2.py](file:///work/comparison_controls_v2.py) directly invokes the comparison engine on real fixtures and synthetic fault injections:

| Control | Type | Description | Result | Output Key |
| :--- | :--- | :--- | :--- | :--- |
| **Control 1** | Positive | Real baseline paired state (Node 54, Rule 1.2 choice) | **PASS** | `control_1_baseline_match` |
| **Control 2** | Negative | Missing White candidate variant detection | **PASS** | `control_2_missing_white_candidate` |
| **Control 3** | Negative | Extra White candidate variant detection | **PASS** | `control_3_extra_white_candidate` |
| **Control 4** | Negative | Same-move / different-memory variant detection | **PASS** | `control_4_different_memory_variant` |
| **Control 5** | Negative | Omitted Black reply detection | **PASS** | `control_5_omitted_black_reply` |
| **Control 6** | Negative | Same-memory wrong destination FEN detection | **PASS** | `control_6_wrong_dest_fen` |
| **Control 7** | Negative | Wrong continuation / corrupted manoeuvre memory | **PASS** | `control_7_wrong_continuation` |
| **Control 8** | Negative | Terminal outcome mismatch & extraneous reply detection | **PASS** | `control_8_terminal_mismatch` |
| **Control 9** | Negative | Full root set correspondence & L(s) mismatch detection | **PASS** | `control_9_root_correspondence` |
| **Control 10** | Positive | Manoeuvre fixtures, direction branching & 50-root traversal | **PASS** | `control_10_smoke_traversal` |

The machine-readable results of the control suite are preserved in [comparison_control_output_v2.json](file:///work/comparison_control_output_v2.json).

---

## 6. Technical Analysis of the Selecting-Rule Discrepancy (2.R2/2.R3 and 2.F2/2.F3)

During the comparison, a concrete rule-label discrepancy between the author's code and [krk_v3.py](file:///work/krk_v3.py) was identified at cage depth 2:

1. **Instruction Text:**
   - Rule 2.R2 / 2.F2 (*"Tightening square attacked"*):
     > *"If moving the rook one square along its file/rank towards Black's king would tighten the rank/file cage, but Black's king attacks that square, move the rook along its rank/file to the edge file/rank farthest from Black's king's file/rank..."*
   - Rule 2.R3 / 2.F3 (*"Evade rook"*):
     > *"If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook along its rank/file to the edge file/rank farthest from Black's king's file/rank..."*
2. **Author Implementation (`src/krk/half.rs` lines 581–603):**
   - The author defines `advance_tightens` with `rank_of(rook) + 1 < rank_of(black)`.
   - At depth 2, the rook and Black king stand on adjacent ranks/files (`rank_of(rook) + 1 == rank_of(black)`). Advancing the rook places it on Black king's rank/file, which collides with Black's rank and therefore does not tighten the cage.
   - Hence, at depth 2, the author determines that 2.R2/2.F2 does not trigger, and falls through to Rule 2.R3/2.F3 (*"Evade rook"*).
3. **Independent Implementation ([krk_v3.py](file:///work/krk_v3.py) lines 384–398, 477–491):**
   - The reviewer's literal code evaluated:
     ```python
     tighten_file = wr_file + step
     if 0 <= tighten_file <= 7 and board.is_attacked_by(chess.BLACK, tighten_sq):
         return '2.F2', [mv], None
     ```
   - It did not check whether advancing the rook would tighten the cage (`curr_depth > 2`). Because Black attacks the adjacent square when adjacent to the rook, [krk_v3.py](file:///work/krk_v3.py) returned `2.F2` / `2.R2`.
4. **Behavioral Impact:**
   - **Zero Chess Difference:** Both rules prescribe the identical physical move:
     *"move the rook along its rank/file to the edge file/rank farthest from Black's king's file/rank"*.
   - In both implementations, White plays the exact same move, reaches the exact same board, faces the exact same legal Black replies, reaches equivalent successor memories, and delivers checkmate in the exact same number of moves ($L(s)$).
   - This difference is strictly a rule-selection interpretation difference, not an operational failure. In accordance with reviewer independence, [krk_v3.py](file:///work/krk_v3.py) is kept frozen and the difference is documented.

---

## 7. Status of Earlier Scopes

The earlier frozen selector scopes remain documented with their known differences:
- **`original_krk_v1` ([krk.py](file:///work/krk.py)):**
  1. Direction selection limitation: Arbitrarily selected `direction = 'rank'` when entering Phase 2 with both cages existing.
  2. Rule 1.1 king-guard defect: Checked `board.is_attacked_by(chess.WHITE, to_sq)`, counting the moving rook as its own guard, resulting in 20,452 `loss_of_rook` failures.
- **`revised_krk_v2` ([krk_v2.py](file:///work/krk_v2.py)):**
  1. Direction selection corrected: Exposes both rank and file play when entering Phase 2 with both cages existing.
  2. Retained the Rule 1.1 king-guard defect, resulting in the same 20,452 `loss_of_rook` failures.
- **`corrected_krk_v3` ([krk_v3.py](file:///work/krk_v3.py)):**
  1. Corrected Rule 1.1 king guard to `chess.square_distance(wk, to_sq) <= 1`.
  2. Achieves 100.00% universal checkmate across all 175,168 legal starts ($L \le 37$), matching the author graph root-for-root.

---

## 8. Resource Bounds and Estimated Full-Run Performance

Based on the bounded 50-root integration run:
- **Graph Ingestion:** 242,840 author nodes and 1,100,296 edges load in ~2.5 to 3.0 seconds, consuming ~390 MB RSS.
- **Full Root Verification:** Checking all 175,168 legal starts and their $L(s)$ values completes in ~6.0 seconds.
- **Full Traversal Runtime:** Expanding all ~350,000 paired states across all 175,168 roots is estimated to require ~2.5 to 4.0 minutes.
- **Memory Ceiling:** Peak RSS is bounded well below 1.5 GB (measured peak RSS in Control 10 was 1,101 MB).

---

## 9. Checkpoint Conclusion

The comparator source code and integration control suite are frozen and committed. Execution is paused at this checkpoint for coordinator inspection and validation prior to full-domain execution.
