# Independent Measurement Plan v3: KRK Half-Board Method Evaluation

## 1. Executive Summary & Verification Context

This document defines the third-generation independent measurement plan (**v3**) for exhaustive domain evaluation of the KRK half-board endgame method described in `instructions.md` and implemented in the frozen `selector.py`.

Following coordinator inspection of the v2 harness (`harness_v2.py`, `controls_v2.py`), several subtle generic measurement deficiencies were identified and thoroughly resolved. In strict accordance with review guidelines:
- `selector.py` and all stage-1 deliverables (`reading.md`, `access.md`, `API.md`, `implementation-errata.md`, `implementation-access.md`, `games.md`, `games.json`, `usability.md`, `games-access.md`) remain strictly **frozen and read-only**.
- All v1 and v2 measurement artifacts (`harness.py`, `controls.py`, `harness_v2.py`, `controls_v2.py`, `measurement-plan-v2.md`, etc.) are retained byte-for-byte as historical versions.
- The enhanced v3 measurement engine and verification suite are implemented independently in `harness_v3.py` and `controls_v3.py`.
- **Preparation Only**: No full traversal, all-start enumeration, or background computation has been launched during this preparation phase. Full execution remains strictly opt-in (`--full`).

---

## 2. Generic Measurement Deficiencies in v2 & Resolutions in v3

Coordinator review provided generic diagnostic feedback across six key areas (A through F):

### A. Exact Plies & Sound Clock Safety
- **Deficiency in v2**: When White prepends its move to Black's witness line, undercounting plies could allow clock checks to bypass the 50-move limit or misstate distance to mate. A White-to-move successful KRK line has an exact mathematical invariant: $P = 2L - 1$ plies, where $L$ is the number of White moves and $L - 1$ is the number of Black replies.
- **Resolution in v3**:
  - `_eval_white_node` enforces the exact invariant at **every evaluated White node**:
    $$\text{len}(\text{witness\_line}) == \text{max\_plies\_to\_mate} == 2 \times \text{longest\_line} - 1$$
  - Asserts that White move count in `witness_line` (even plies 0, 2, 4...) is identically $L$.
  - Exact FIDE `board.halfmove_clock` increments on both White and Black turns.
  - At ply 100 absent checkmate, the branch fails with `FIFTY_MOVE_EXCEEDED`. Checkmate delivered at or before ply 100 takes absolute precedence and succeeds.
  - Warmed cache clock safety is strictly enforced: a node cached with $P$ descendant plies is rejected if $\text{incoming\_halfmove\_clock} + P > 100$. Control 10 explicitly tests an incoming clock that lies between the undercounted length and true length, forcing a draw.

### B. Failure Witness & Verification Contradictions
- **Deficiency in v2**: In branch aggregation, if a successful candidate branch was evaluated first, `selected_witness_line` was set to the mate witness. A subsequent failing branch only set `witness_line` if `not selected_witness_line`, causing the failed root to retain the successful checkmate witness. Furthermore, verification shortcuts accepted contradictions.
- **Resolution in v3**:
  - In `_eval_white_node`: If ANY candidate fails, White fails (`is_success = False`). The root **MUST select the failing candidate's witness** (`selected_failure_res`), completely discarding any successful mate lines.
  - Tracks the selected witness's **own specific failure reason** (`selected_failure_reason`) separately from the union of all branch failure categories (`failure_reasons`).
  - Strict replay verification in `replay_and_verify_witness`: Every emitted witness is independently replayed move-by-move from the root start. Terminal conditions are verified with zero loose shortcuts:
    - `SUCCESS`: Final position must be a legal checkmate delivered by White ($2L - 1$ plies).
    - `STALEMATE`: Terminal board must be `board.is_stalemate() == True`.
    - `FIFTY_MOVE_EXCEEDED`: `board.halfmove_clock >= 100` and `not board.is_checkmate()`.
    - `THREEFOLD_REPETITION`: The final board must have occurred 3 times along this exact path.
    - `CYCLE`: Terminal state must repeat an ancestor state along the active path.
    - `INSTRUCTION_GAP`: Calling `selector.select_candidates` on the terminal board must raise `InstructionGapError`.
    - `ILLEGAL_WHITE_MOVE`: The witness line contains the legal prefix, and the rejected move is recorded in `rejected_move`. Verifier proves `rejected_move not in board.legal_moves`.

### C. Full-Run Implementation Completeness & Invariants
- **Deficiency in v2**: The planned markdown report was not written; source hashes and exact distributions were omitted from the summary JSON; resume logic loaded FENs without accumulating previous successes/failures/sums; and partial run error handling was uncontained.
- **Resolution in v3**:
  - `write_markdown_report()`: Generates a publication-grade [`/work/measurement.md`](file:///work/measurement.md) containing the quantitative indicator table, distributions, audit findings, and PGN.
  - Cryptographic source hashes (`selector.py`, `harness_v3.py`, `controls_v3.py`, `instructions.md`) are embedded directly in [`/work/measurement_summary.json`](file:///work/measurement_summary.json).
  - Exact sum of longest lines (`longest_line_sum`), frequency distribution histogram of line lengths (`longest_line_distribution`), and plies distribution (`plies_distribution`) are tracked.
  - Longest mating line is converted into standard PGN with move numbers, SAN moves, and inline annotations: `{ [%rule 2.R1] [%phase 2] }`.
  - True Resumption: When resuming from [`/work/measurement_progress.jsonl`](file:///work/measurement_progress.jsonl), every record is deserialized and previous sums, counts, and distributions are restored. Corrupted trailing lines are safely handled.
  - `try...finally` Safety: On interrupt (SIGINT) or unexpected exception, the finally block flushes JSONL and writes partial summary/report with `completed: false`, `all_start_max_longest_line: null`, and `all_start_mean_longest_line: null`, exiting with code 1.

### D. Practical Resource Bound (< 5.5 GiB Memory Plan)
- **Deficiency in v2**: Unbounded candidate retention and large descendant occurrence dicts risked exceeding the coordinator's 5.5 GiB memory ceiling.
- **Resolution in v3**:
  - Configurable lean LRU cache (`max_cache_size = 50000`, configurable via `--max-cache-size`).
  - Overlarge entry bypass: subtrees exceeding `max_cached_occurrences` (default: 2,048) safely bypass caching (`cache_bypasses_overlarge`). This prevents storing gigantic dicts while preserving exact outcomes.
  - Incremental branch processing: `_eval_white_node` and `_eval_black_node` process candidates one-by-one, merging stats and discarding child `NodeResult` objects immediately.
  - Semantic and audit results are 100% identical whether cache is enabled or disabled (`--no-cache`).
  - Memory footprint under 50,000 entries is bounded to approximately **250 MB**, well within the 5.5 GiB limit.

### E. Audit Records, Method Memory & Continuations
- **Deficiency in v2**: `EventKey` collapsed distinct method memories by (rule, FEN) alone, and FENs contained path-dependent clock counters.
- **Resolution in v3**:
  - `EventKey` incorporates the complete method memory:
    $$\text{EventKey}(\text{event\_type}, \text{rule}, \text{canonical\_board\_key}, \text{phase}, \text{direction}, \text{next\_rule}, \text{proceed\_to\_phase})$$
  - Distinct method states visiting the same board are never collapsed.
  - Reconstructed path FENs, canonical board keys (`board.epd()`), and exact instruction quotations from `instructions.md` are saved.
  - Every audit event includes a verified root-to-event witness path.
  - Distinct physical moves (`ONE_MOVE_VIOLATION`) are separated from candidate-state alternatives (`STATE_ALTERNATIVE`).

### F. Nonterminal Phase Exits & Continuations Audit
- **Resolution in v3**:
  - DEEP RED mismatches audit every phase result and continuation. If a White move terminates the game without explicit authorization in instructions (`2.R4` on rank 1/8, or `2.F4` on file a/h), a prominent `DEEP_RED` audit record is generated.
  - Nonterminal continuation states are preserved and checked across phase transitions.

---

## 3. Verification Control Suite (`controls_v3.py`)

A comprehensive suite of 18 targeted unit controls in `controls_v3.py` validates every harness invariant:

| Control ID | Description | Verified Property | Status |
| :--- | :--- | :--- | :--- |
| **Control 1** | Clean Success & Invariant Check | $P = 2L - 1$ plies, White count $L$, legal checkmate | **PASSED** |
| **Control 2** | Failure Non-Masking & Witness Fidelity | Failing branch witness selected; mate witness discarded | **PASSED** |
| **Control 3** | Cycle Detection & Replay Verification | Repeated `(canonical_board, state)` detected and verified | **PASSED** |
| **Control 4** | Threefold Repetition on White's Turn | Board repeated 3 times across distinct method states | **PASSED** |
| **Control 5** | Threefold Repetition on Black's Turn | Board repeated 3 times detected on Black's turn | **PASSED** |
| **Control 6** | Harmless Second Occurrence | Path visiting board 2 times delivers mate without reaching 3 | **PASSED** |
| **Control 7** | Repetition Ancestor 1 + Descendant 2 | Cache bypass when path count (1) + descendant count (2) = 3 | **PASSED** |
| **Control 8** | Repetition Ancestor 2 + Descendant 1 | Cache bypass when path count (2) + descendant count (1) = 3 | **PASSED** |
| **Control 9** | Fifty-Move Boundary & Mate Precedence | Mate at ply 100 succeeds; non-mating move at 100 fails | **PASSED** |
| **Control 10** | Warmed Cache Under Tighter Clock | Clock between undercount and true length forces draw | **PASSED** |
| **Control 11** | Exact Invariant at Every White Node | Multi-move node verified ($P = 2L - 1$, len == $P$) | **PASSED** |
| **Control 12** | Candidate Legality & Rejected Move | Illegal candidate intercepted; rejected move labelled | **PASSED** |
| **Control 13** | Physical vs State Alternatives | Distinct moves (`ONE_MOVE`) vs state alternatives (`STATE_ALT`) | **PASSED** |
| **Control 14** | Cache Enabled vs Disabled Equality | Semantic and audit equality between cache on and cache off | **PASSED** |
| **Control 15** | Lean Cache Eviction & Overlarge Bypass | Bounded LRU eviction and overlarge entry bypass | **PASSED** |
| **Control 16** | Audit Memory Distinctness | Distinct method memories produce distinct `EventKey` records | **PASSED** |
| **Control 17** | Resumption State Accumulator Integrity | Deserializing JSONL correctly restores sums and distributions | **PASSED** |
| **Control 18** | Worst-Case Defense & Longest Witness | Evaluates worst-case Black defense; replays to checkmate | **PASSED** |

**Summary**: All 18 controls passed with exit code 0.

---

## 4. Bounded Smoke Verification Results

Executed `python3 harness_v3.py --smoke` on the 5 explicit starting positions:

1. **Start 1** (`8/8/8/4k3/8/8/8/R3K3 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **29 moves (57 plies)** ($2 \times 29 - 1 = 57$)
   - Deep Red: 0 | One-Move Violations: 0 | Gaps: 0
   - Witness Verified: **True** (Replayed 57 legal plies to checkmate)

2. **Start 2** (`8/8/8/8/8/8/3R4/k1K5 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **11 moves (21 plies)** ($2 \times 11 - 1 = 21$)
   - Deep Red: 0 | One-Move Violations: 0 | Gaps: 0
   - Witness Verified: **True** (Replayed 21 legal plies to checkmate)

3. **Start 3** (`6k1/8/4R3/8/8/8/2K5/8 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **16 moves (31 plies)** ($2 \times 16 - 1 = 31$)
   - Deep Red: 0 | One-Move Violations: **1** (Rule 2.R1 marked (*) supplied multiple moves) | Gaps: 0
   - Witness Verified: **True** (Replayed 31 legal plies to checkmate)

4. **Start 4** (`1k6/7R/2K5/8/8/8/8/8 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **3 moves (5 plies)** ($2 \times 3 - 1 = 5$)
   - Deep Red: 0 | One-Move Violations: 0 | Gaps: 0
   - Witness Verified: **True** (Replayed 5 legal plies to checkmate)

5. **Start 5** (`8/8/8/8/k5K1/8/8/2R5 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **12 moves (23 plies)** ($2 \times 12 - 1 = 23$)
   - Deep Red: 0 | One-Move Violations: 0 | Gaps: 0
   - Witness Verified: **True** (Replayed 23 legal plies to checkmate)

---

## 5. Execution Safeguards & Command Specification

- **Full Run Initiated in this Turn**: **NO** (`full_run_started: false`).
- **Default Invocations**: Strictly bounded. Running `python3 /work/harness_v3.py` without arguments prints the usage menu and terminates immediately.
- **Opt-In Full Traversal Command**:
  ```bash
  python3 /work/harness_v3.py --full
  ```
- **Execution Artifacts**:
  - Incremental progress: `/work/measurement_progress.jsonl`
  - Machine-readable summary: `/work/measurement_summary.json`
  - Publication markdown report: `/work/measurement.md`
- **Infrastructure Exit Codes**: Clean completion produces exit code 0; interruption or infrastructure error produces exit code 1.
