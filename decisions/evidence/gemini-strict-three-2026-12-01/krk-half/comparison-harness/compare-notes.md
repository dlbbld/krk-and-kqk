# Stage-3 Comparison Harness Notes and Control Coverage (`compare-notes.md`)

## 1. Frozen Identities (SHA-256) Prior to Full Comparison

### Frozen Independent Selector, Stage-2 Harness, and Author Reference Inputs
- [instructions.md](file:///work/instructions.md): `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c`
- [03-compare.md](file:///work/03-compare.md): `9210929e9c7b66358c12e44e3b6153b91eca6a8fbb6341d0e27d39fb2606df1f`
- [selector.py](file:///work/selector.py) (frozen independent selector): `a3dfb5cda226470862b0e341d2347bf7439a08eed56f55bb9171ac89ee3f0f9c`
- [measure_harness.py](file:///work/measure_harness.py) (frozen Stage-2 harness): `5206401bce79f0e7e79933e1f8f4f16b6f764b48f7c86236111de7ca6422a651`
- [author-graph.tsv](file:///work/author-graph.tsv) (`source=d3244f69d707d36c`, `method=KRK half-board`): `a34dcc8c84ff5c33989a0ec2fa839196ea64a7eb04ae15ec4f8480d519b023a5`
- [half.rs](file:///work/author-source/src/krk/half.rs): `e207e7d8852b655a3306448bd17a7fabc79ebe50d23f43b1a7b394a95c079217`
- [measurement.rs](file:///work/author-source/src/bin/support/measurement.rs): `b212d0db472c94a3cbac709c7ddb3b9a2a9300487bd9287da24032805ffa30a9`

### New Stage-3 Comparison Harness Files (Outside `/work/comparison-results/`)
- [compare_harness.py](file:///work/compare_harness.py): `ea386af978eb2c7906e44bf9c3747fba1336d3e03017cacf951ffb97dc166770`
- [test_compare_controls.py](file:///work/test_compare_controls.py): `405b75d2afa146faa433a9d35012d78e074673ef8695666bb4bd581c75b8d7a0`
- [run-compare-controls.sh](file:///work/run-compare-controls.sh): `59d4e648096eab373a36ff7045b44666197310b150e75ac90e1c4ca92590f0f1`
- [run-compare.sh](file:///work/run-compare.sh): `e415fddf32bee4a5676e55f5aa5b1bad899956fee8b4a0915cc41b1bb1ffc999`

---

## 2. Commands (`cwd` `/work`)

- **Bounded comparison controls (executed now, exit status `0`, writes only to `/tmp` and cleans up):**
  ```bash
  /work/run-compare-controls.sh
  ```
- **Full-domain comparison (NOT executed yet; ready to be frozen and run offline):**
  ```bash
  /work/run-compare.sh
  ```
  - By default, `/work/run-compare.sh` emits **all** reachable paired states (both White-to-move and Black-to-move) to `/work/comparison-results/comparison-states.jsonl` alongside `/work/comparison-results/comparison-summary.json`, `/work/comparison-results/frozen-hashes.sha256`, `/work/comparison-results/run.log`, and `/work/comparison-results/exit-status.txt`.
  - If mismatches-only output is ever desired, pass `/work/run-compare.sh --mismatches-only` (which records `"mode": "mismatches_only"` and the exact `regenerate_all_records_command` in `comparison-summary.json`).

---

## 3. Comparison Methodology and Representation Mapping

1. **`print_graph` Layout (`src/bin/support/measurement.rs` lines 495–551):**
   - Header lines: `source\t<build_id>` and `method\t<method_name>`.
   - `node\t<index>\t<is_root>\t<failed>\t<value>\t<fen>\t<memory_debug>`: White-to-move state `(king, piece, black, Memory::Half(play))`. Notice that in `half.rs`, `Play::new` maps starting positions with a unique half cage directly to `Play { axis: Some(Rank|File), optimized: false, phase: Reduce }`, which can merge with post-move `Reduce` states, whereas `selector.py` distinguishes `MethodMemory("INITIAL", None)` from `MethodMemory("RULE_2_R1", "rank")`.
   - `edge\t<node_index>\t<choice_index>\t<white_uci>\t<black_uci_or_dash>\t<target_or_dash>\t<rule_label>`: Edges grouped by `choice_index` represent each permitted White move; `black == "-"` and `target == "-"` denote immediate termination (checkmate when `failed == 0`, stalemate/illegal when `failed == 1`), while `black != "-"` and `target == "-"` denote rook capture by Black.

2. **Co-Inductive Paired-State Product Automaton (Comparing Equivalent States by Future Behaviour):**
   - Seeds the BFS queue with `(WHITE, bkey, MethodMemory("INITIAL", None), author_root_nid)` for every common legal starting position.
   - At each **White-to-move paired state**, compares:
     1. Canonical UCI-sorted permitted White move sets (`white_moves_matched`),
     2. Canonical rule/step identifiers (`rule_codes_matched`, where `"0.1(1) Prepare rook waiting move"` and `"0.1.1"` both normalize to `"0.1.1"`, and `"2.R5(1) Rook waiting move"` and `"2.R5.1"` both normalize to `"2.R5.1"`, while raw label differences are counted separately under `raw_rule_label_format_only_differences` so representation differences are never conflated with rule disagreements),
     3. Transition to a **Black-to-move paired state** `(BLACK, bkey_b, ind_next_mem, auth_after_mem)` for each matched candidate (including fallback pairing by `white_uci` if rule codes ever differed so downstream successor memories are still tested).
   - At each **Black-to-move paired state**, compares UCI-sorted legal Black replies and rook-capture flags (`black_replies_matched`), terminal checkmate vs. non-mate classification on 0-reply boards, and transitions to `(WHITE, next_bkey_w, ind_next_mem, target_auth_nid)` for every non-capturing Black reply.
   - **Future-behaviour equivalence of successor memories:** Reverse BFS over the complete paired product graph from all states with any local mismatch computes `future_behaviour_matched` for every paired state and every paired successor memory transition. Two memories `(ind_next_mem, auth_next_mem)` at a successor board are marked behaviourally equivalent if and only if **no** reachable future paired state from that pair exhibits a move, rule-code, Black-reply, or terminal-outcome mismatch.

3. **Separate Per-Start $L(s)$ Verification:**
   - Recomputes `L_ind(s)` from frozen `selector.py`, cross-checks all `175,168` rows against Stage-2 frozen `/work/blind-results/per-start.tsv`, independently verifies `author-graph.tsv`'s internal `node_value` column via bottom-up DP (`verify_author_graph_values`), and compares `L_ind(s) == L_auth(s)` on every starting position.

---

## 4. Bounded Control Coverage (`test_compare_controls.py` / `./run-compare-controls.sh`)

All 6 bounded controls passed (`COMPARE_CONTROLS_EXIT_STATUS=0`):
- **Control C1:** Exact equivalence on a closed 3-start `print_graph` export (`Phase 0`, `2.R5` trap mate, `2.R4` mate), verifying `0` mismatches, subset guard (`complete_equivalence_established == False` when `exhaustive_domain == False`, `True` when `exhaustive_domain == True`), and both full and `--mismatches-only` JSONL modes.
- **Control C2:** Mutated selector adding an extra White candidate move -> caught (`white_candidate_sets_move_mismatched == 1`).
- **Control C3:** Mutated selector returning identical White move with wrong rule code (`1.2` vs `0.2(1)`) -> caught (`white_candidate_sets_canonical_rule_mismatched == 1`) while still traversing all 3 downstream moves.
- **Control C4:** Mutated selector returning identical move and rule on move 1 (`local_matched == True`) with corrupted `next_memory` (`MANOEUVRE_0_1_2` vs `MANOEUVRE_0_2_2`) -> caught via reverse-BFS future-behaviour propagation (`future_behaviour_matched == False` on root and successor memory transitions).
- **Control C5:** Corrupted `author-graph.tsv` with dropped Black reply, inflated root `L(s)`, and extra root FEN -> all three discrepancies (`black_reply_sets_mismatched`, `per_start_L_mismatched`, `starts_only_in_author`, plus `author_internal_dp_value_mismatches`) detected.
- **Control C6:** Real `/work/author-graph.tsv` 25-line prefix smoke check -> verified `source=d3244f69d707d36c` and `method=KRK half-board` record layout without scanning the full file.
