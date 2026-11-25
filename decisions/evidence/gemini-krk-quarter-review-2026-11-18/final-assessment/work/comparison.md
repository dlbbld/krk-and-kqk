# Code-Aware Author Comparison Report: KRK Quarter-Board

> **Stage classification:** Code-aware comparison between the unchanged frozen independent selector ([krk_quarter_board.py](file:///work/krk_quarter_board.py)) and the author's source-verified production graph ([author-graph.tsv.gz](file:///work/author-comparison/author-graph.tsv.gz)) built from candidate commit `c9922e39205d9abded8891f7731d46b849c5af11` (runtime source identity `f22ca3c8c77ccf8d`). This is **not** another blind reading and **not** evidence of human usability. All frozen independent sources, measurements, and earlier reports remain unmodified.

---

## 1. Execution Provenance, Artifacts, and Source Identities

The full comparison was executed by the coordinator in a network-disabled, PID/filesystem-isolated Ubuntu WSL (`bwrap`) sandbox with a 6 GiB address-space limit (`6,442,450,944` bytes) from frozen commit `df35465801a91560318fa83c8f826192cf6be6cd` (snapshot `comparison-source-v2`, `source_unchanged = true`, `source_reconstructed_verified = true`).

- **Machine-readable basis:**
  - Summary: [comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json) (`sha256: 726c0bf45fd5e77fb5ec8bec8a1dda4053fed1e4f722c50ce4fb5c483389ec32`, `8,845` bytes)
  - State records (mismatch-only mode): [comparison-states.jsonl](file:///work/comparison-results/work/comparison-states.jsonl) (`sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, `0` bytes, `states_jsonl_records_written: 0`)
  - Logs & metadata: [stdout.log](file:///work/comparison-results/stdout.log), [stderr.log](file:///work/comparison-results/stderr.log) (`0` bytes), [comparison-progress.log](file:///work/comparison-results/work/comparison-progress.log), [manifest.json](file:///work/comparison-results/manifest.json), [status.json](file:///work/comparison-results/status.json)
- **Exact command executed:**
  ```bash
  python3 -u comparison_v2.py \
    --author-graph /work/author-comparison/author-graph.tsv.gz \
    --build-identity /work/author-comparison/build-identity.json \
    --independent-per-start /work/independent-results/full-independent/work/per-start-records.jsonl.gz \
    --summary /work/comparison-summary.json \
    --states-jsonl /work/comparison-states.jsonl \
    --states-mode mismatches \
    --log /work/comparison-progress.log \
    --progress-every 25000
  ```
- **Reproducible command to regenerate the complete (all-states) `comparison-states.jsonl`:**
  ```bash
  python3 /work/comparison_v2.py \
    --author-graph /work/author-comparison/author-graph.tsv.gz \
    --build-identity /work/author-comparison/build-identity.json \
    --independent-per-start /work/independent-results/full-independent/work/per-start-records.jsonl.gz \
    --summary /work/comparison-summary.json \
    --states-jsonl /work/comparison-states.jsonl \
    --states-mode all \
    --log /work/comparison-progress.log \
    --progress-every 25000
  ```
- **Runtime hygiene:** `exit_status = 0`, `stderr = 0` bytes, elapsed `398.2668 s` (`2026-11-18T14:01:15.242670+00:00` to `2026-11-18T14:07:53.509450+00:00`), peak RSS `1,556.14 MiB` (well within the 6 GiB limit).
- **Verified SHA-256 and author build identities (recorded inside [comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json)):**
  - Author candidate commit: `c9922e39205d9abded8891f7731d46b849c5af11`
  - Author runtime source identity: `f22ca3c8c77ccf8d` (`source_identity.verified = true`, `issues = []`, `graph_method_name = "KRK quarter-board"`)
  - Author binary SHA-256 ([build-identity.json](file:///work/author-comparison/build-identity.json)): `8e31820aa0394a2aeb46c8970db3fae7ed2645a77f55f076862d218feda3b96c`
  - Author graph uncompressed SHA-256 (verified on stream): `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523` (exact match to `build-identity.json`)
  - Author graph `.tsv.gz` SHA-256: `9b664e96855ea5687a1ee09d33639a444b458fa6dc547d4eb7ffb2d12ce88bc4`
  - Comparator [comparison_v2.py](file:///work/comparison_v2.py): `0aa9a7a5b63f9738951ead231e9eb9369946d976056cbf4db9d43e9cfb8615eb`
  - Base comparator [comparison.py](file:///work/comparison.py): `dd439e85cf3147664b445a312596286e5f5c8c7aeeffa89420ab8df1e6d90fac`
  - Frozen independent selector [krk_quarter_board.py](file:///work/krk_quarter_board.py): `5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d`
  - Playing instructions [instructions.md](file:///work/instructions.md): `f7ad8b6a63afa682c2b9ea5a4dd536a881d395e58f4de4cccc4f45de618c95ff`
  - Independent per-start records [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz): `68529e27ae2ab835ebaa41bbd31a41310ff2a802575edc388cddb8f07299ab0d`

---

## 2. Separate Verdicts

Behavioral equivalence and the later code-aware supplemental audit of the frozen independent selector are reported **strictly separately**, and neither verdict is inferred from a single boolean flag.

1. **Behavioral Equivalence Verdict (Independent Frozen Selector vs. Author Production Graph): COMPLETE BEHAVIORAL EQUIVALENCE ON FULL LEGAL KRK DOMAIN.**
   - Supported explicitly by every coverage and comparison count in §3 below: all `175,168` independently enumerated legal KRK White-to-move starts paired (`0` missing, `0` extra, `0` duplicate), all `288,928` reachable paired White states examined and matched (`0` mismatches), all `671,760` permitted White candidate variants paired 1-to-1 (`0` unpaired independent, `0` unpaired author), all `552` terminal checkmate variants matched, all `671,208` non-terminal Black states matched, all `3,407,248` legal Black replies paired (`0` unpaired) with all `3,407,248` successor boards and semantic memories matched, all `176,672` author graph nodes visited (`0` unvisited, `0` unreachable), all `175,168` per-start `L(s)` values matched (`0` mismatches; both sides sum to `4,363,236`, max `36`, `175,168` succeeding), and `0` total mismatch events across all mismatch kinds.
2. **Code-Aware Supplemental Independent Instruction Audit Verdict (`comparison_v2` Extension): CLEAN ACROSS ALL `288,928` REACHED INDEPENDENT STATES.**
   - **Attribution boundary:** These supplemental diagnostic, Rule `3.4` cardinality, and per-rule reachability counts were collected during the **later code-aware `comparison_v2.py` traversal** of the unchanged frozen selector [krk_quarter_board.py](file:///work/krk_quarter_board.py). They are **not** retroactively attributed to the original Stage-2 independent sweep ([measurement-summary.json](file:///work/independent-results/full-independent/work/measurement-summary.json)), whose reporting limitation they explicitly close.
   - Across all `288,928` distinct reached `(board, MethodState)` states (`covers_full_independent_reachable_graph = true`, matching Stage 2's `trans_evals = 288,928`): `0` states emitted any selector diagnostic (`states_with_any_diagnostic = 0`), `0` `(*)` violations, `0` instruction gaps, and every single one of the `4,800` reached Rule `3.4` states supplied **both** stated orthogonal king moves (exact cardinality `2` on `4,800 / 4,800` states; `0` states in buckets `0`, `1`, or `>2`).

---

## 3. Explicit Coverage Counts Supporting Behavioral Equivalence

Every figure below is taken directly from [comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json).

### 3.1 Domain, Root Pairing, and Per-Start `L(s)` Comparison

| Metric (`comparison-summary.json` field) | Observed Count / Value | Requirement for Complete Equivalence |
| --- | ---: | --- |
| `domain_and_roots.expected_legal_starts` | `175,168` | Independent enumeration of all legal White-to-move KRK positions (`hmc=0`) |
| `domain_and_roots.roots_paired` | `175,168` | Every legal start paired with an author root |
| `domain_and_roots.missing_author_roots` | `0` | No legal start omitted by author graph |
| `domain_and_roots.extra_author_roots` | `0` | No illegal or non-domain author root |
| `domain_and_roots.duplicate_author_roots` | `0` | Unique root node per starting position |
| `root_L_comparison.roots_compared` | `175,168` | Every root `L(s)` checked individually (not merely aggregate sums) |
| `root_L_comparison.roots_matched` | `175,168` | Exact per-start `L(s)` equality on all `175,168` starts |
| `root_L_comparison.roots_mismatched` | `0` | Zero per-start `L(s)` discrepancies |
| `root_L_comparison.ind_sum_L` / `auth_sum_L` | `4,363,236` / `4,363,236` | Exact integer sum match (reduced mean `1,090,809 / 43,792` ≈ `24.9088646328`) |
| `root_L_comparison.ind_max_L` / `auth_max_L` | `36` / `36` | Exact global maximum match |
| `root_L_comparison.ind_succeeding` / `auth_succeeding` | `175,168` / `175,168` | Full-domain mating cohort match |

### 3.2 Full Paired State-Graph Traversal Coverage

| Metric (`comparison-summary.json` field) | Observed Count | Verification Significance |
| --- | ---: | --- |
| `coverage.paired_white_states_examined` | `288,928` | Matches Stage-2 independent `trans_evals = 288,928` identically |
| `coverage.paired_white_states_matched` | `288,928` | `100%` of paired White states matched on memory, rule, candidates, and outcomes |
| `coverage.white_candidate_sets_compared` | `288,928` | Full candidate-set comparison at every reached paired White state |
| `coverage.ind_white_variants_total` | `671,760` | Every permitted independent `(move, next_memory)` variant enumerated |
| `coverage.auth_white_variants_total` | `671,760` | Every permitted author `(move, next_memory)` edge enumerated |
| `coverage.paired_white_variants_compared` | `671,760` | Exact 1-to-1 variant pairing (preserving any same-UCI/different-memory variants) |
| `coverage.unpaired_ind_variants` / `unpaired_auth_variants` | `0` / `0` | Zero extra or missing White candidate variants on either side |
| `coverage.terminal_variants_compared` | `552` | All `552` checkmate edges matched (`236 + 236 + 24 + 24 + 12 + 4 + 12 + 4`) |
| `coverage.paired_black_states_compared` | `671,208` | Exact match to non-terminal White variants (`671,760 - 552 = 671,208`) |
| `coverage.paired_black_states_matched` | `671,208` | `100%` of post-White Black-to-move positions matched |
| `coverage.paired_black_replies_compared` | `3,407,248` | Every legal Black reply examined across all `671,208` Black states |
| `coverage.unpaired_ind_replies` / `unpaired_auth_replies` | `0` / `0` | Zero extra or missing Black replies on either side |
| `coverage.paired_successors_compared` | `3,407,248` | Every `(board, next_memory)` edge destination validated |
| `coverage.paired_successors_memory_matched` | `3,407,248` | `100%` successor semantic-memory agreement across representations |
| `coverage.distinct_ind_states_interned` | `28` | Matches Stage-2 independent `distinct_states_interned = 28` |
| `coverage.visited_ind_nodes` | `288,928` | Every reachable `(board, ind_state)` node visited |
| `coverage.author_total_nodes` | `176,672` | Total White-turn nodes present in `author-graph.tsv.gz` |
| `coverage.author_visited_nodes` | `176,672` | Every node in the author graph visited by paired traversal from legal roots |
| `coverage.author_unvisited_nodes` | `0` | Zero unvisited author nodes |
| `coverage.author_nodes_reachable_from_author_roots` | `176,672` | Independently checked reachability inside author graph |
| `coverage.author_nodes_unreachable_in_author_graph` | `0` | Zero unreachable dead nodes in author graph |
| `coverage.author_nodes_reachable_but_unvisited` | `0` | Zero author nodes missed by paired traversal |
| `mismatches.total_mismatch_events` | `0` | `counts_by_kind = {}`, `samples_by_kind = {}`, `comparison-states.jsonl` = `0` records |

**Why `visited_ind_nodes = 288,928` while `author_total_nodes = 176,672`:** This ratio is an expected representation consequence, not a discrepancy. The frozen independent selector retains explicit `MethodState` (`proceed_phase` vs. `continue_rule`, plus explicit Phase-4 fixed lock squares `(branch, rook_lock_sq, king_lock_sq)`), interning `28` distinct canonical method states; the same board can be reached under both an initial `proceed_phase(1)` root and a later `continue_rule(1.1)` / `continue_rule(3.1)` / Phase-4 fixed-target memory. By contrast, the author's `Play` struct ([quarter.rs](file:///work/author-comparison/source/src/krk/quarter.rs#L114-L123)) stores only `{quick_task, quick_remaining, r2_rook_pending, finish_pending, quick_from_b1}` and represents all ordinary play (Phases 1–5 without an active multi-move manoeuvre) as `Play::ordinary()`. Paired BFS visits every reachable `(board, ind_state, auth_node_id)` triple, proving that every explicit independent memory state and its collapsed author counterpart select identical moves, rules, replies, terminal outcomes, and semantically equivalent successor memories across all `288,928` pairs and cover all `176,672` author nodes (`0` unvisited).

---

## 4. Agreements, Representation Differences, Formatting Differences, and Discrepancies

### 4.1 Genuine Behavioral or Selecting-Rule Discrepancies
**None (`0` across all `288,928` paired White states, `671,760` White variants, `3,407,248` Black replies, and `175,168` roots).** No mismatching FENs exist (`comparison-states.jsonl` is empty in `--states-mode mismatches`).

### 4.2 Rule-Label Formatting Differences (Distinct from Selecting-Rule Differences)
The two implementations format public rule strings differently, and `comparison.py` (`AUTHOR_LABEL_MAP` lines 125–162, `normalize_ind_rule` lines 169–197) maps **only syntactic formatting** while preserving every semantic rule, sub-step, and Corner Task origin (`1.1` vs. `2.1`) distinction:
- **Descriptive prose titles vs. compact IDs:** Author labels attach descriptive titles (e.g., `"1.2 Build the quarter cage"`, `"3.1 Shrink"`, `"4.R4 Approach the king cage lock square"` in [quarter.rs](file:///work/author-comparison/source/src/krk/quarter.rs#L79-L110)), whereas the frozen independent selector emits compact rule IDs (`"1.2"`, `"3.1"`, `"4.R4"`).
- **Sub-step punctuation:** Author uses parentheses (`"3.2(2) Shrink with rook"`, `"5.R2(2) Rank mate"`, `"1.1(2) Rook waiting move"`, `"2.1(3) File mate"`), whereas the independent selector uses dot/branch notation (`"3.2.2"`, `"5.R2.2"`, `"Corner.A.2"` with `input_state.phase == 1`, `"Corner.B.3"` with `input_state.phase == 2`).
- **Internal `Rule::FR1`/`FR2` and `Rule::FF1`/`FF2` enum split in `quarter.rs`:** In [quarter.rs](file:///work/author-comparison/source/src/krk/quarter.rs#L93-L100), the author internally splits Phase-4 rook locking into reaching the lock square (`FR1`/`FF1`) versus approaching it (`FR2`/`FF2`), but maps both enum variants to the single public label `"4.R1 Approach or reach the rook cage lock square"` (respectively `"4.F1 ..."`), matching `instructions.md` lines 211–215 and 236–240.
- **No actual selecting-rule discrepancies:** After stripping only these formatting differences, `rule_label_mismatch = 0` across all `288,928` paired White states. In particular, `1.1` vs. `2.1` Corner Task origins, `A` (rank mate) vs. `B` (file mate) branches, `4.R` vs. `4.F` tracks, and every sub-step (`3.2(1)`/`3.2(2)`, `5.R2(1)`/`5.R2(2)`, `5.F2(1)`/`5.F2(2)`) matched identically everywhere.

### 4.3 Concrete Representation and Algorithmic Differences (Proved Behaviorally Equivalent on Reachable States)
Inspection of [quarter.rs](file:///work/author-comparison/source/src/krk/quarter.rs) against [krk_quarter_board.py](file:///work/krk_quarter_board.py) revealed six structural differences in how the two implementations compute the method:

1. **Ordinary phase/rule continuation memory vs. stateless re-dispatch (`quarter.rs` lines 3–6, 114–123, 219–260):**
   - *Independent:* Explicitly tracks `proceed_phase(p)` vs. `continue_rule(r)` as specified literally by `instructions.md`, checking phase exit invariants and skipping phase entry checks on `continue_rule`.
   - *Author:* Collapses all ordinary continuations into `Play::ordinary()` and re-dispatches Phases 1–5 from board geometry on every ordinary turn.
   - *Comparison result:* `0` mismatches across all `288,928` paired White states and `3,407,248` successors; board geometry uniquely determines the active ordinary phase and rule on every reachable state.
2. **Phase 4 fixed lock squares vs. geometric recomputation (`quarter.rs` lines 533–553):**
   - *Independent:* Determines `(phase4_branch, rook_lock_sq, king_lock_sq)` once upon entering Phase 4 and holds them fixed without recalculating, obeying `instructions.md` lines 202–204 literally.
   - *Author:* Recomputes `corner`, `final_rook_target`, and `final_king_target` from `(king, rook, black)` on every Phase 4 turn.
   - *Comparison result:* `0` mismatches; the one-line cage corner and axis never change during Phase 4 on any reachable line, matching the non-normative Note at `instructions.md` lines 205–206. (This proves equivalence of the author's code for this fixed method, **not** that telling a human to recalculate targets is an approved prose edit without checking human obligations.)
3. **Rule `3.2(2)` (`Rule::R2Rook`, `quarter.rs` lines 228–243):**
   - *Independent:* Literal directional step — moves the rook 1 square along its file (if WK is on R's rank) or rank (if WK is on R's file) towards Black's king.
   - *Author:* Filters all legal rook moves guarded by WK that keep a valid quarter cage with the same `corner_beyond_black`.
   - *Comparison result:* Identical single candidate on all `1,392 / 1,392` reached `3.2.2` states (`0` mismatches).
4. **Rule `3.4` (`Rule::R4`, `quarter.rs` lines 525–530):**
   - *Independent:* Literal prose — moves WK orthogonally onto the rook's file or the rook's rank.
   - *Author:* Filters all legal king moves guarded by R (adjacent to R) that are orthogonal from `king` (`file_of(next_king) == file_of(king) || rank_of(next_king) == rank_of(king)`).
   - *Comparison result:* Identical 2-move candidate set on all `4,800 / 4,800` reached `3.4` states (`0` mismatches).
5. **Rule `4.R4`/`4.F4` (`Rule::FR5`/`Rule::FF5`, `quarter.rs` lines 661–686):**
   - *Independent:* Literal 3-branch prose rule (step along lock rank/file towards lock square; else if on R's rank/file step diagonally off it outside the cage guarding R; else step onto R's rank/file).
   - *Author:* Minimizes Chebyshev `king_distance(next_king, final_king_target)` among legal adjacent-to-R king moves outside the cage rectangle.
   - *Comparison result:* Identical single candidate on all `876` reached `4.R4` states and `876` reached `4.F4` states (`0` mismatches).
6. **Rule `4.R1`/`4.F1` (`Rule::FR1`/`FR2`, `Rule::FF1`/`FF2`, `quarter.rs` lines 594–629):**
   - *Independent:* Literal prose — selects the rook move to a square guarded by WK keeping a valid quarter cage with the same corner and minimizing cage area.
   - *Author:* First checks direct arrival on `final_rook_target` along the cage's line (`FR1`/`FF1`), otherwise minimizes distance to `final_rook_target` along the cage's line (`FR2`/`FF2`).
   - *Comparison result:* Identical single candidate on all `580` reached `4.R1` states and `580` reached `4.F1` states (`0` mismatches).

### 4.4 Separation of Prose Ambiguity, Code Errors, Measurement Errors, and Representation Differences
- **Code errors (either implementation):** `0` detected.
- **Measurement errors (either harness):** `0` detected; Stage-2 independent per-start `L(s)` values matched the author graph on all `175,168 / 175,168` roots (`4,363,236` exact sum, `36` max).
- **Representation / algorithm differences:** The six items in §4.3 — all proved behaviorally identical across the entire reachable graph.
- **Prose / editorial observations:** Remaining non-functional editorial items (`R-F5` Phase 4 header ordering, `R-F2`/`R-W1` `2.3` invariant phrasing `"Otherwise..."`, minor wording consistency notes from `reading.md` §3) produced **zero** divergence between a literal blind reading and the author's code.

---

## 5. Code-Aware Supplemental Audit of Frozen Independent Selector (`comparison_v2`)

> **Explicit scope and attribution notice:** This audit was added in [comparison_v2.py](file:///work/comparison_v2.py) (`0aa9a7a5...`) during the **code-aware comparison stage** to close the reporting limitation documented in [independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md#L79-L80) (that Stage 2's `measure_krk.py` did not aggregate `step.diagnostics` or per-rule invocation frequencies). It evaluates the **unchanged** frozen selector [krk_quarter_board.py](file:///work/krk_quarter_board.py) (`5d295d08...`) at every distinct reached independent `(board, MethodState)` node during the full paired traversal. These counts are **not** retroactively attributed to the original Stage-2 independent run.

### 5.1 Diagnostics and Rule `3.4` Exact Cardinality Audit

- **Distinct reached independent states audited:** **`288,928`** (`covers_full_independent_reachable_graph = true`, exact match to Stage 2's `trans_evals = 288,928`)
- **States emitting any `step.diagnostics` message (including `3.4_NOTE`):** **`0`** (`diagnostic_counts_by_prefix = {}`, `diagnostic_counts_by_message = {}`, `diagnostic_witnesses = []`)
- **Supplemental `(*)` violations / instruction gaps:** **`0`** / **`0`**
- **Rule `3.4` (`"Either move may be chosen"`) exact cardinality audit:**

| Cardinality Bucket | Reached `3.4` States | Witnesses Retained |
| --- | ---: | --- |
| `0` moves | `0` | none |
| `1` move (single-move degradation) | `0` | none |
| `2` moves (both stated orthogonal moves available) | **`4,800`** | — |
| `>2` moves | `0` | none |
| **Total reached `3.4` states** | **`4,800`** | `cardinality_not_2_count = 0` |

This closes the Stage-2 reporting limitation definitively: on every single one of the `4,800` reachable Rule `3.4` states, the literal text of `3.4` yields **both** stated orthogonal king moves (`cardinality == 2`), substantiating `"Either move may be chosen"` without exception.

### 5.2 Complete Per-Rule Reachability and Candidate-Cardinality Distribution

Every reachable rule and sub-step of `instructions.md` fired across the full domain (`34` active rule/substep labels summing to `288,928` states and `671,760` total White variants):

| Independent Rule Label | `(*)` Single-Move Claimed | Reached States | Cardinality Distribution `{k: count}` | Notes |
| --- | :---: | ---: | --- | --- |
| `1.1->Corner.A.1` | Yes | `64` | `{1: 64}` | 3-move corner task (rank mate branch) from Phase 1 |
| `1.1->Corner.A.mate` | Yes | `236` | `{1: 236}` | Immediate rank mate from `1.1` |
| `1.1->Corner.B.1` | Yes | `64` | `{1: 64}` | 3-move corner task (file mate branch) from Phase 1 |
| `1.1->Corner.B.mate` | Yes | `236` | `{1: 236}` | Immediate file mate from `1.1` |
| `1.2` | No | `120,536` | `{1: 75336, 2: 25168, 3: 20032}` | Tied choices (up to 3) |
| `1.3` | No | `42,800` | `{1: 29224, 2: 2776, 3: 10800}` | Tied choices (up to 3) |
| `1.4` | No | `73,248` | `{1: 8, 2: 2228, 3: 7264, 4: 12420, 5: 26304, 6: 25024}` | Tied choices (up to 6) |
| `2.1->Corner.A.1` | Yes | `32` | `{1: 32}` | `2.1->Corner.A.mate` = `0` (connected rook is always near kings' line) |
| `2.1->Corner.B.1` | Yes | `32` | `{1: 32}` | `2.1->Corner.B.mate` = `0` (matches `quarter.rs` lines 127–128) |
| `2.2` | No | `15,072` | `{1: 13168, 2: 1900, 4: 4}` | Tied choices (up to 4) |
| `2.3` | No | `2,624` | `{1: 464, 2: 2160}` | Tied choices (up to 2) |
| `3.1` | Yes | `18,888` | `{1: 18888}` | Always unique (`R-F4`/`R-W3` refuted) |
| `3.2.1` | Yes | `4,048` | `{1: 4048}` | Always unique |
| `3.2.2` | Yes | `1,392` | `{1: 1392}` | Always unique |
| `3.3` | Yes | `1,592` | `{1: 1592}` | Always unique |
| `3.4` | No | `4,800` | `{2: 4800}` | Always exact cardinality `2` (`0` single-move states) |
| `4.R1` / `4.F1` | Yes / Yes | `580` / `580` | `{1: 580}` / `{1: 580}` | Symmetric; always unique |
| `4.R2` / `4.F2` | Yes / Yes | `32` / `32` | `{1: 32}` / `{1: 32}` | Symmetric; always unique |
| `4.R3` / `4.F3` | Yes / Yes | `60` / `60` | `{1: 60}` / `{1: 60}` | Symmetric; always unique |
| `4.R4` / `4.F4` | Yes / Yes | `876` / `876` | `{1: 876}` / `{1: 876}` | Symmetric; always unique |
| `5.R1` / `5.F1` | Yes / Yes | `12` / `12` | `{1: 12}` / `{1: 12}` | Symmetric immediate target-cage mate |
| `5.R2.1` / `5.F2.1` | Yes / Yes | `16` / `16` | `{1: 16}` / `{1: 16}` | Symmetric waiting move |
| `5.R2.2` / `5.F2.2` | Yes / Yes | `4` / `4` | `{1: 4}` / `{1: 4}` | Symmetric post-wait mate |
| `Corner.A.2` / `Corner.B.2` | Yes / Yes | `28` / `28` | `{1: 28}` / `{1: 28}` | Corner Task step 2 (waiting move) |
| `Corner.A.3` / `Corner.B.3` | Yes / Yes | `24` / `24` | `{1: 24}` / `{1: 24}` | Corner Task step 3 (mate) |
| **Totals** | `29,848` `(*)` / `259,080` non-`(*)` | **`288,928`** | **`671,760` total variants** | **`140,880` (`48.76%`) states have `>1` permitted candidate** |

**Key structural observations from this table:**
- **Exact R/F and A/B symmetry:** Every `4.R*`/`4.F*`, `5.R*`/`5.F*`, and `Corner.A`/`Corner.B` pair has identical counts, reflecting exact board reflection symmetry.
- **Substantial permitted choice (non-deterministic method):** `140,880` of `288,928` reachable White states (`48.76%`) offer `2` to `6` permitted moves (across `1.2`, `1.3`, `1.4`, `2.2`, `2.3`, and `3.4`). Every `(*)`-marked rule (`29,848` states across `28` rule/substep labels) produced exact cardinality `1` on `100%` of reached states.
- **Comparator control corroboration:** Before the coordinator's frozen run, [test_comparison_v2_controls.py](file:///work/test_comparison_v2_controls.py) passed all 10 base positive/negative controls (imported from [test_comparison_controls.py](file:///work/test_comparison_controls.py): full match, missing root, candidate mismatch, Black reply mismatch, successor memory mismatch, rule-label mismatch, source-identity mismatch, unreachable author node, duplicate-UCI/different-memory pairing, and root `L(s)` mismatch) plus v2 Controls 11, 12a, 12b, and 12c (verifying exact `3.4` cardinality counting, detection of a synthetically suppressed `3.4` alternative with `3.4_NOTE` diagnostic & witness retention, detection of `3.4` cardinality `1` even without diagnostics, and strict verdict separation when both sides agree on a suppressed `3.4` move; see [comparison-v2-controls-output.log](file:///work/comparison-v2-controls-output.log)).
