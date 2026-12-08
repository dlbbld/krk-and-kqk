# Stage-Three Independent Comparison Assessment: KRK Half-Board (`comparison.md`)

## 1. Equivalence Verdict and Supporting Counts

**Verdict:** **Complete behavioural and canonical rule-selection equivalence** is established over the entire legal KRK White-to-move domain between the frozen Stage-1 independent selector ([selector.py](file:///work/selector.py)) and the author's production `KRK half-board` implementation ([half.rs](file:///work/author-source/src/krk/half.rs), runtime build `d3244f69d707d36c` exported via `print_graph` in [author-graph.tsv](file:///work/author-graph.tsv)).

Every conclusion below is grounded directly in the machine-verified counts in [comparison-summary.json](file:///work/comparison-results/comparison-summary.json) (SHA-256 `6350982d7603dabf09f59c3241de802621a8c70d37c0c976b0c2281151b6c3a4`) and the complete `384,936`-record [comparison-states.jsonl](file:///work/comparison-results/comparison-states.jsonl) (SHA-256 `4ea4b377a0e9edb6c8a7b4ff190daba4f868307afa970261beee88ee3329217f`):

| Comparison Dimension | Supporting Fields in `comparison-summary.json` | Observed Counts | Mismatches |
| :--- | :--- | :--- | :---: |
| **Legal starting position set** | `starts.{independent_legal_starts, author_root_starts, common_starts, starts_only_in_independent, starts_only_in_author}` | `175,168` independent, `175,168` author, `175,168` common | **`0`** (`0` only-ind, `0` only-author) |
| **Per-start outcome & longest line $L(s)$** | `starts.{per_start_L_compared, per_start_L_matched, per_start_L_mismatched, per_start_outcome_mismatched, independent_sum_L, author_sum_L, independent_max_L, author_max_L}` | `175,168 / 175,168` matched; $\sum L(s) = 3,178,180$ on both; $\max L(s) = 37$ on both | **`0`** |
| **Reachable paired states (White + Black)** | `paired_states.{total_paired_states, white_paired_states, black_paired_states, paired_states_locally_matched, paired_states_future_behaviour_matched}` | `384,936` total (`313,984` White + `70,952` Black = `70,736` non-terminal + `216` checkmate) | **`0`** local, **`0`** future |
| **Permitted White candidate move sets** | `white_candidate_comparisons.{white_candidate_sets_compared, white_candidate_sets_move_matched, white_candidate_sets_move_mismatched, white_individual_candidates_compared}` | `313,984 / 313,984` candidate sets (`359,936` individual White candidates) | **`0`** |
| **Canonical selecting rule & step IDs** | `white_candidate_comparisons.{white_candidate_sets_canonical_rule_matched, white_candidate_sets_canonical_rule_mismatched}` | `313,984 / 313,984` candidate sets (`26` distinct rules/steps, 1-to-1 bijection) | **`0`** |
| **Legal Black replies & terminal outcomes** | `black_reply_comparisons.{black_reply_sets_compared, black_reply_sets_matched, black_reply_sets_mismatched, black_individual_replies_compared}` | `70,952 / 70,952` Black states (`284,008` individual Black reply edges) | **`0`** |
| **Paired successor memories (by complete future behaviour)** | `successor_memory_comparisons.{white_to_black_successor_memories_compared, black_to_white_successor_memories_compared, total_successor_memory_transitions_compared, *_future_mismatched}` | `643,944 / 643,944` transitions (`359,936` W$\to$B + `284,008` B$\to$W across `32` observed memory-pair couplings) | **`0`** |
| **Internal cross-checks** | `author_export_header.author_internal_dp_value_mismatches`, `frozen_stage2_per_start_cross_checked` | `242,840` author nodes DP-verified; `175,168` Stage-2 `per-start.tsv` rows cross-verified | **`0`** |

---

## 2. Provenance, Hashes, Exact Command, and Retained Records

### 2.1 Coordinator Offline Comparison Run ([receipt.json](file:///work/comparison-receipt/receipt.json) & [run.log](file:///work/comparison-receipt/run.log))
- **Git freeze commit:** `c6cd0af7e9768064b75bac59fbde68165fa3036d`
- **Environment:** Offline WSL, private PID and network namespace, temporary home without reviewer profile.
- **Coordinator command:**
  ```text
  runuser -u kqkreview -- /var/tmp/gemini-three-3323d740/offline review /usr/bin/bash /work/run-compare.sh
  ```
- **Underlying harness command:**
  ```bash
  /usr/bin/python3 /work/compare_harness.py \
    --author-graph /work/author-graph.tsv \
    --all-starts \
    --verify-frozen-per-start /work/blind-results/per-start.tsv \
    --out-dir /work/comparison-results
  ```
- **Start / End (UTC):** `2026-12-01T09:23:24.644325+00:00` to `2026-12-01T09:25:06.854010+00:00` (`102.21s`), `exit_code = 0`, peak RSS `515.15 MiB`.
- **SHA-256 digests:**
  - `instructions.md`: `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c`
  - `03-compare.md`: `9210929e9c7b66358c12e44e3b6153b91eca6a8fbb6341d0e27d39fb2606df1f`
  - `selector.py` (frozen Stage-1 selector): `a3dfb5cda226470862b0e341d2347bf7439a08eed56f55bb9171ac89ee3f0f9c`
  - `measure_harness.py` (frozen Stage-2 harness): `5206401bce79f0e7e79933e1f8f4f16b6f764b48f7c86236111de7ca6422a651`
  - `compare_harness.py` (frozen Stage-3 harness): `ea386af978eb2c7906e44bf9c3747fba1336d3e03017cacf951ffb97dc166770`
  - `run-compare.sh`: `e415fddf32bee4a5676e55f5aa5b1bad899956fee8b4a0915cc41b1bb1ffc999`
  - `author-graph.tsv` (`source=d3244f69d707d36c`, `method=KRK half-board`): `a34dcc8c84ff5c33989a0ec2fa839196ea64a7eb04ae15ec4f8480d519b023a5`
  - `author-source/src/krk/half.rs`: `e207e7d8852b655a3306448bd17a7fabc79ebe50d23f43b1a7b394a95c079217`
  - `author-source/src/bin/support/measurement.rs`: `b212d0db472c94a3cbac709c7ddb3b9a2a9300487bd9287da24032805ffa30a9`
  - `comparison-receipt/run.log` & `comparison-results/run.log`: `1627d597f6c330887b81c506a084541bbcb655037ad7b625a80c5f60bcd17e65`
  - `comparison-results/comparison-summary.json`: `6350982d7603dabf09f59c3241de802621a8c70d37c0c976b0c2281151b6c3a4`
  - `comparison-results/comparison-states.jsonl`: `4ea4b377a0e9edb6c8a7b4ff190daba4f868307afa970261beee88ee3329217f`

### 2.2 Completeness of Retained Machine Records
- [comparison-states.jsonl](file:///work/comparison-results/comparison-states.jsonl) (`389 MB`) retains **all `384,936` reachable paired states** (`states_jsonl_output.mode = "all_reachable_paired_states"`, `313,984` `"w"` records and `70,952` `"b"` records), with `"matched": true` verified across all `384,936` lines. No truncation or mismatches-only filtering was needed.

---

## 3. Concrete Chess and Rule-Selection Differences

**Zero concrete chess, move-set, rule-selection, continuation, or mating-length differences exist anywhere in the reachable state space (`0 / 175,168` starts, `0 / 384,936` paired states, `0 / 643,944` transitions).** All mismatch lists in [comparison-summary.json](file:///work/comparison-results/comparison-summary.json#L432-L439) are empty (`[]`).

---

## 4. Separation of Representation Differences, Prose Wording Points, Code Observations, and Measurement Scope

Per [03-compare.md](file:///work/03-compare.md#L43-L47), non-behavioural differences between the two implementations and harnesses are separated strictly by category:

### 4.1 Representation Differences (Zero Chess Impact)
1. **Rule label formatting (`359,936 / 359,936` candidates in `raw_rule_label_format_only_differences`):**
   - `selector.py` emits dotted rule/step identifiers (`"0.1.1"`, `"1.1"`, `"2.R1"`, `"2.R5.1"`).
   - `half.rs` (`Rule::label`, lines 55–88) emits parenthesized step numbers for manoeuvres and appends the non-instructional bold heading (`"0.1(1) Prepare rook waiting move"`, `"1.1 Half cage now"`, `"2.R1 Tighten the rank cage"`, `"2.R5(1) Rook waiting move"`).
   - `observed_rule_label_correspondence` in `comparison-summary.json` confirms an exact 1-to-1 bijection across all `26` rules and manoeuvre steps.
2. **State-memory layout and start-node coalescing (`313,984` White states in `selector.py` vs. `242,840` White nodes in `author-graph.tsv`, difference `71,144`):**
   - `selector.py` seeds all `175,168` starting positions with `pointer=INITIAL` and evaluates phase entry on move 1, whereas `half.rs` (`Play::new`, lines 118–139) classifies starts immediately into `Phase::Trap` (`56`), `Phase::Build` (`87,312`), `Phase::Reduce { axis: None }` (`12,544`), `Phase::Reduce { axis: Some(Rank) }` (`37,628`), and `Phase::Reduce { axis: Some(File) }` (`37,628`). As a result, `71,144` boards reachable both at ply 0 and at a later ply coalesce into a single node in `author-graph.tsv` while remaining distinct (`INITIAL` vs. `RULE_1_1` / `PHASE_2` / `RULE_2_R1` / `RULE_2_F1`) in `selector.py`.
   - Likewise, in Phase zero steps 2–3, `selector.py` distinguishes `MANOEUVRE_0_1_2` (`28`) from `MANOEUVRE_0_2_2` (`28`) (and `0_1_3` from `0_2_3`), whereas `half.rs` uses a single `Phase::TrapWait` (`Phase::TrapMate`) and re-derives `0.1` vs. `0.2` from `file_of(king) == file_of(corner)` (`half.rs` line 255), which is invariant because White's king never moves in Phase zero.
   - All `32` observed `(side_to_move, independent_memory, author_memory)` couplings in `comparison-summary.json` have `future_mismatched_count = 0`.
3. **Internal cage-depth offset (`half.rs` line 213 vs. `selector.py`):**
   - `board::half_board_cage` (`board.rs` line 191) returns open-side depth `7 - p` (`written_depth - 1`, noted at `half.rs` line 213: *"The written KRK half-board depth includes the rook line and is this value + 1"*), whereas `selector.py` computes written depth `8 - p`. Because adding `1` is strictly order-preserving, minimum-depth selection in `1.1`, `2.R1`, and `2.F1` is identical.
4. **Symmetry frames vs. explicit Rank/File code paths:**
   - `half.rs` maps Rank and File play into a unified north-facing coordinate frame (`north_frame` orientations `0..3`) and Phase zero into an 8-way `corner_frame` (`0..7`), whereas `selector.py` implements the separate Rank and File definitions directly.
5. **Pre-sort move iteration order on tied rules (`1.1`–`1.4`, Phase two direction tie):**
   - `core::white_moves` generates rook rays `(E, W, N, S)`, whereas `python-chess` iterates in square/bitboard order; candidate *sets* and canonical rule assignments match on 100% of states.

### 4.2 Stage-1 Player Wording Points Revisited Against `half.rs`
1. **Scoping of `"such a move"` in `1.1`:** `half.rs` (`prepare`, lines 389–405) filters `safe` rook moves first (`rook_safe`) and minimizes cage depth over `safe`, matching our Stage-1 syntactic reading ([reading.md](file:///work/reading.md) Main Wording Point 1).
2. **Conditional partial definitions (`2.R6`/`2.F6` `King approach square` adjacency and Phase two non-empty-cage premise):** `half.rs` (`follow_cage_base`, line 620) computes `rank_of(rook_in_frame) - 1` without a runtime adjacency check, relying on the invariant that `FR1`/`FR2` already intercepted `rank_of(black) >= rank_of(rook) + 2`. Conversely, `half.rs` (`refusal_moves`, lines 708–713) enforces an explicit geometric guard on `2.R5`/`2.F5` trap-mate steps (`Vec::new()` outside refusal geometry) that `instructions.md` leaves implicit in the manoeuvre prose. On all `384,936` states reachable from legal starts, both invariants hold universally, so neither guard ever fires.

### 4.3 Code Errors vs. Non-Behavioural Source Comment Observation
- **Executable code errors:** **None** in either `selector.py` or `half.rs` (`Method::Half`).
- **Source comment swap in `half.rs` (non-behavioural):** In [half.rs](file:///work/author-source/src/krk/half.rs#L233-L235) (`/// Kings sharing a rank ... that case is rule 0.1, kings sharing a file is 0.2`) and [half.rs](file:///work/author-source/src/krk/half.rs#L253) (`// it shares the corner's file (0.2) or rank (0.1)`), the Rust comments swap `0.1` and `0.2` relative to `instructions.md`. However, the executable Rust code (`file_rule = Rule::TrapStepF => "0.1(1)..."` when `file_of(king) == file_of(corner)`, `rank_rule = Rule::TrapStep => "0.2(1)..."` otherwise) matches `instructions.md` and `selector.py` on all `56` Phase-zero starts and all `160` Phase-zero edges.

### 4.4 Measurement Architecture Differences and Scope Limits
- **Draw/compliance checks in `measurement.rs` vs. `measure_harness.py`:** The author's `Measurement::solve` ([measurement.rs](file:///work/author-source/src/bin/support/measurement.rs#L407-L439)) resolves winning lengths over White `(position, Memory)` nodes (`values[u]`), catching empty/illegal moves, stalemates, rook captures, and `(position, Memory)` cycles, and confirming $\max L(s) = 37 \le 50$. Our Stage-2 `measure_harness.py` additionally audited cross-memory 2nd vs. 3rd board occurrences on both turns (`240` 2nd-only White occurrences across `INITIAL -> RULE_1_1` which `half.rs` already coalesces into `Build`, `0` 3rd occurrences), explicit `halfmove_clock < 100` ply bounds, `DEEP RED` continuation-vs.-outcome compliance, and `(*)` single-move claims, finding `0` violations.
- **Boundaries of retained comparison:**
  1. Covers all `175,168` legal White-to-move KRK starts (`halfmove_clock = 0`, no castling) and all `384,936` paired states reachable from them under `Method::Half` (`optimized = false`).
  2. Unreachable `(board, memory)` pairs not entered from any legal start (where `selector.py` and `half.rs` have slightly different defensive guards, as noted in Section 4.2) are outside reachable play.
  3. Experimental controllers in `/work/author-source/` (`HalfOptimized`, `HalfOneStrip`, `Quarter*`, `Queen`) were out of scope and not compared.
  4. Algorithmic equivalence between `selector.py` and `half.rs` does **not** test human comprehension or over-the-board error rates ([usability.md](file:///work/usability.md)).
