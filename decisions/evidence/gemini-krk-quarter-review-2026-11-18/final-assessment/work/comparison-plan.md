# Code-Aware Author Comparison Plan, Controls, and Run Specification

> Status: Code-aware comparison stage (Stage 3). The independent reading, frozen selector ([krk_quarter_board.py](file:///work/krk_quarter_board.py)), exhaustive measurement harness, full independent results, and independent assessment remain frozen and unchanged. The comparator ([comparison.py](file:///work/comparison.py)) and its 10 positive/negative controls ([test_comparison_controls.py](file:///work/test_comparison_controls.py)) are saved and passing under a 6 GiB address-space limit (`ulimit -v 6291456`). **No full-domain comparison run has been launched yet.**

---

## 1. Frozen Provenance and Source Identities (SHA-256)

| File / Artifact | Role | SHA-256 / Identity |
| --- | --- | --- |
| [instructions.md](file:///work/instructions.md) | Supplied method prose (unchanged) | `f7ad8b6a63afa682c2b9ea5a4dd536a881d395e58f4de4cccc4f45de618c95ff` |
| [krk_quarter_board.py](file:///work/krk_quarter_board.py) | Frozen independent selector (unchanged) | `5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d` |
| [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz) | Independent full-run per-start `L(s)` | `68529e27ae2ab835ebaa41bbd31a41310ff2a802575edc388cddb8f07299ab0d` (stored `.gz`) |
| [author-graph.tsv.gz](file:///work/author-comparison/author-graph.tsv.gz) | Author production graph (compressed) | `9b664e96855ea5687a1ee09d33639a444b458fa6dc547d4eb7ffb2d12ce88bc4` |
| `author-graph.tsv` (uncompressed stream) | Verified against `build-identity.json["graph_sha256"]` | `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523` (exact match) |
| [build-identity.json](file:///work/author-comparison/build-identity.json) | Author WSL build identity | `0cf148d163d66b57c57697282ee84240938ebcdd0e68c94019e19daff758ec37` (`candidate=c9922e39205d9abded8891f7731d46b849c5af11`, `runtime=f22ca3c8c77ccf8d`) |
| [quarter.rs](file:///work/author-comparison/source/src/krk/quarter.rs) | Author Rust controller inspected | `ebf2b22b578e2f91ee722b7d05c0e2796098d1d55b857e4be4b95e57b3b9a16e` |
| [measurement.rs](file:///work/author-comparison/source/src/bin/support/measurement.rs) | Author graph dumper inspected | `963bdfecb0a03502cfa1b5cb043988ac3f380ca0d9c1e64a36ae79e07b7f4034` |
| [comparison.py](file:///work/comparison.py) | Complete paired state-graph comparator | `dd439e85cf3147664b445a312596286e5f5c8c7aeeffa89420ab8df1e6d90fac` |
| [test_comparison_controls.py](file:///work/test_comparison_controls.py) | 10-control verification suite | `7790c65f89b6f6600ea80dc1774000db3697da20167fffcfaa4b1e2c8c42a0a7` |

Rust was **not** rebuilt and the independent exhaustive measurement was **not** re-run; `comparison.py` consumes the supplied `author-graph.tsv.gz`, `build-identity.json`, `per-start-records.jsonl.gz`, and frozen `krk_quarter_board.py` directly.

---

## 2. Single Full-Run Comparison Command (Coordinator Execution Under 6 GiB Limit)

Default practical run (writes `comparison-summary.json`, `comparison-progress.log`, and **all mismatching records** to `comparison-states.jsonl`, while recording the exact full-records regeneration command inside `comparison-summary.json`):

```bash
python3 /work/comparison.py --author-graph /work/author-comparison/author-graph.tsv.gz --build-identity /work/author-comparison/build-identity.json --independent-per-start /work/independent-results/full-independent/work/per-start-records.jsonl.gz --summary /work/comparison-summary.json --states-jsonl /work/comparison-states.jsonl --states-mode mismatches --log /work/comparison-progress.log --progress-every 25000
```

Exact command to regenerate **every** paired White and Black state record (both matching and mismatching) into `comparison-states.jsonl`:

```bash
python3 /work/comparison.py --author-graph /work/author-comparison/author-graph.tsv.gz --build-identity /work/author-comparison/build-identity.json --independent-per-start /work/independent-results/full-independent/work/per-start-records.jsonl.gz --summary /work/comparison-summary.json --states-jsonl /work/comparison-states.jsonl --states-mode all --log /work/comparison-progress.log --progress-every 25000
```

Memory budget: `author-graph.tsv.gz` is loaded into compact `__slots__` objects with interned strings and integer square indices; `ind_eval_cache` stores lightweight integer triples (no retained `chess.Board` instances) under a bounded 50,000-entry LRU cap, keeping peak RSS well below 1 GiB under the coordinator's 6 GiB limit.

---

## 3. Cross-Representation Semantic Comparison Design

### Representation Differences Identified From Reading `src/krk/quarter.rs`
1. **State / memory representation:**
   - Author (`quarter::Play`): stores `{ quick_task, quick_remaining, r2_rook_pending, finish_pending, quick_from_b1 }`. Ordinary play (`all false, 0`) re-dispatches Phases 1–5 and Phase 4 lock squares (`final_rook_target`, `final_king_target`) directly from the board position; only the three multi-move manoeuvres (`Corner` task, `3.2` step 2, `5.R2/5.F2` step 2) carry explicit state.
   - Independent (`MethodState` in `krk_quarter_board.py`): explicitly preserves control pointers (`proceed_phase`, `continue_rule`), Phase 4 fixed lock squares `(phase4_branch, rook_lock_sq, king_lock_sq)` (initialized upon entering Phase 4 and retained across Phase 4 turns), and manoeuvre state (`3.2#2`, `5.R2#2`, `5.F2#2`, `Corner.A/B#2..3`).
2. **How `comparison.py` compares semantics without false positives or blind spots (`compare_semantic_memory`):**
   - Validates mutual exclusivity and domain validity of author flags (`quick_task`, `r2_rook_pending`, `finish_pending`, `quick_remaining in {1,2}`, no stale quick fields).
   - Matches manoeuvre states semantically:
     - `Corner.A/B` `(branch, origin_phase in {1,2}, step in {2,3})` ↔ `(on_file ? Corner.A : Corner.B, quick_from_b1 ? 2 : 1, 4 - quick_remaining)`.
     - `3.2#2` ↔ `r2_rook_pending=true`.
     - `5.R2#2` / `5.F2#2` ↔ `finish_pending=true` with board post-wait orientation (`R` vs `F`).
   - Matches ordinary states semantically:
     - Computes independent's effective ordinary phase (resolving `proceed_phase` skips or reading `continue_rule` phase) and verifies exact equality with the board-implied ordinary phase (`1..5`) used by `quarter.rs`.
     - Whenever independent holds persisted Phase 4 lock squares `(phase4_branch, rook_lock_sq, king_lock_sq)`, verifies exact equality with the board's one-line quarter-cage lock squares and branch (`phase4_fixed_target_mismatch` on any discrepancy).
     - Whenever independent continues directly to `5.R1` / `5.F1`, verifies `R` vs `F` agrees with the board's target-cage orientation.
3. **Rule label normalization:** Maps both `quarter.rs` labels (`Rule::label` and `task_label`) and `krk_quarter_board.py` selecting rule IDs to canonical `instructions.md` codes (`1.1(1) Prepare`, `1.1(1) Rank mate`, ..., `5.F2(2)`). Any unmapped label surfaces as a `rule_label_mismatch`.
4. **Identical-move / different-memory variants (`pair_variants_for_move`):** Never selects `matching[0]`. Groups independent `CandidateMove` variants and author `(choice_idx)` variants by `white_uci`, then performs 1-to-1 scored matching (exact semantic match over rule + terminal + per-reply successor board/memory first, greedy best-match for remaining pairs, reporting any excess as `unmatched_duplicate_uci_variant_ind` / `unmatched_duplicate_uci_variant_auth`).
5. **Coverage vs. mismatch separation:** Paired BFS keys visited states by `(board_key, ind_state_id, auth_node_id)` starting from all `175,168` independently enumerated legal starts. Even when a paired state has a `memory_mismatch` or `rule_label_mismatch`, traversal **continues** along all common corresponding `(white_move, black_reply)` successors. Unpaired variants, unpaired replies, unvisited author nodes, and author-unreachable orphan nodes are counted separately and never silently treated as covered.
6. **Code-aware areas to watch in the full run (hypotheses, not claims):**
   - `quarter.rs` implements `4.R4`/`4.F4` (`Rule::FR5`/`FF5`) by minimizing `king_distance(next_king, final_king_target)` among adjacent outside-cage king moves, whereas `krk_quarter_board.py` implements the 3-branch prose rule from `instructions.md`.
   - `quarter.rs` implements `3.2(2)` (`Rule::R2Rook`) via guarded rook moves preserving the corner and a valid quarter cage, whereas `krk_quarter_board.py` implements the 1-square directional rook step.
   - `quarter.rs` implements `3.4` (`Rule::R4`) via guarded orthogonal king moves, whereas `krk_quarter_board.py` moves onto the rook's file or rank.
   - The full comparison run will empirically determine whether these code-level differences are behaviorally identical or diverge on any reachable state.

### Complete Equivalence Criteria (`complete_equivalence == True`)
Requires **every** condition simultaneously (root `L(s)` agreement alone is never sufficient):
1. `is_full_domain == True` (`175,168` legal starts),
2. `source_identity.verified == True` (runtime header + uncompressed graph SHA-256 match `build-identity.json`, method == `"KRK quarter-board"`),
3. `legal_domain_complete == True` (0 missing/extra/duplicate/non-ordinary author roots),
4. `root_L_all_matched == True` (all `175,168` root `L(s)` values match `per-start-records.jsonl.gz`),
5. `author_unvisited_nodes == 0` and `author_nodes_unreachable_in_author_graph == 0`,
6. `unpaired_ind_variants == 0`, `unpaired_auth_variants == 0`, `unpaired_ind_replies == 0`, `unpaired_auth_replies == 0`,
7. `total_mismatch_events == 0` across all structural, board, memory, candidate, label, terminal, Black reply, and successor checks.

---

## 4. Passing Positive and Negative Controls (Actual Comparator Runs)

Executed via `ulimit -v 6291456 && python3 /work/test_comparison_controls.py` (verbatim log saved in [comparison-controls-output.log](file:///work/comparison-controls-output.log); exit status `0`, elapsed ~3s). Every control invokes the real `comparison.run_comparison` engine:

| Control | What It Verifies in `comparison.py` | Observed Result | Limitations |
| --- | --- | --- | --- |
| **Control 1** | Positive clean match on 5 real starts exercising Corner `1.1`/`2.1` manoeuvres (`quick_from_b1=false/true`), `3.2` manoeuvre (`r2_rook_pending`), Phase 4.R/4.F fixed lock squares, `5.R2`/`5.F2` manoeuvre (`finish_pending`), and `2.3` ties; verifies `is_full_domain=False` prevents `complete_equivalence=True` and tests both `--states-mode all` and `--states-mode mismatches` | `paired_w=37`, `paired_b=32`, `auth_nodes=37`, `ind_states=14`, `0` mismatches; `all` wrote >40 records, `mismatches` wrote `0` | Tests a 5-start fixture built from `krk_quarter_board.py`, not the author's production graph. |
| **Control 2** | Missing White choice (`2.3` drops one tied move) and extra legal White choice (`d7d5` added); verifies surviving common branch still traversed | `missing_white_choice_in_author=1` (`unpaired_ind_variants=1`, `20` states still walked); `extra_white_choice_in_author=1` (`unpaired_auth_variants=1`) | Synthetic mutation on 1-start fixture. |
| **Control 3** | Omitted legal Black reply and extra/illegal Black reply on a 2-reply node; verifies remaining common replies still traversed | `missing_black_reply_in_author=1` (`unpaired_ind_replies=1`); `extra_black_reply_in_author=1` (`unpaired_auth_replies=1`) | Synthetic mutation on 1-start fixture. |
| **Control 4** | Wrong successor board (edge redirected to another node's board) and dangling target node (`target=999999`) | `successor_board_mismatch >= 1`; `graph_structure_dangling_edge_target >= 1` and `author_missing_or_dangling_successor >= 1` | Synthetic mutation on 1-start fixture. |
| **Control 5** | Wrong successor memory across **4 distinct memory mechanisms**: `r2_rook_pending` (`3.2`), `quick_from_b1` (`2.1` Corner), `finish_pending` (`5.R2`), and Phase 4 fixed lock square (`king_lock_sq` corrupted `b6 -> c6`) | All 4 caught (`successor_memory_mismatch >= 1`, `memory_mismatch >= 1`) | Synthetic mutations / control wrapper selector. |
| **Control 6** | Domain & root correspondence + unreachable orphan node + root `L(s)` mismatch | Caught `missing_author_root=1`, `extra_author_root=1`, `root_L_mismatch=1`, `author_unreachable_node=3`, `author_unvisited_nodes >= 2` | Synthetic mutation on 2-start fixture. |
| **Control 7** | Source identity failures: wrong `runtime`, wrong `graph_sha256`, missing `source` header line | All 3 set `source_identity.verified=False` and `complete_equivalence=False` | Synthetic mutations on 1-start fixture. |
| **Control 8** | Terminal inconsistencies: checkmate replaced by non-terminal edge, `failed=1` on valid mating node, and non-null target on a rook-capture reply | Caught `terminal_mismatch=1`, `node_failed_flag_mismatch=1`, `author_terminal_inconsistency=1`, `successor_terminal_mismatch=1` | Synthetic mutations / control selector. |
| **Control 9** | Identical White UCI move (`c7c6`) with TWO distinct next memories (`5.R2#2` vs. ordinary `2.1`): (9a) both match 1-to-1, (9b) second variant has wrong memory `r2_rook_pending=true`, (9c) second variant omitted in author | 9a: `complete_equivalence=True` (`paired_white_variants_compared=4`); 9b: catches `successor_memory_mismatch=1` (proves no collapse to `matching[0]`); 9c: catches `unmatched_duplicate_uci_variant_ind=1` | Synthetic control selector and mini graph. |
| **Control 10** | Rule-label mismatch on root node while moves/successors remain valid | Caught `rule_label_mismatch=1` while still traversing 100% of descendants (`author_unvisited_nodes=0`, `5/5` nodes visited) | Synthetic mutation on 1-start fixture. |
