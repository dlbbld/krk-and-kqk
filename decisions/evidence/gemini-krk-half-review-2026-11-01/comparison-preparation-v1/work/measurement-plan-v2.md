# Independent Measurement Plan v2: KRK Half-Board Method Evaluation

## 1. Executive Summary & Context

This document defines the second-generation independent measurement plan (**v2**) for exhaustive evaluation of the KRK half-board endgame method described in `instructions.md` and implemented in the frozen `selector.py`. 

Following coordinator inspection of the initial v1 harness (`harness.py`, `controls.py`, `measurement-plan.md`), several generic measurement defects were identified and resolved. In accordance with instructions:
- `selector.py` and all stage-1 deliverables (`reading.md`, `access.md`, `API.md`, `implementation-errata.md`, `implementation-access.md`, `games.md`, `games.json`, `usability.md`, `games-access.md`) remain strictly **frozen and read-only**.
- All v1 measurement files (`harness.py`, `controls.py`, `measurement-plan.md`, `measurement-access.md`, `measurement-ready.json`) are retained byte-for-byte as historical artifacts.
- The enhanced v2 measurement suite is implemented independently in `harness_v2.py` and `controls_v2.py`.
- **Preparation Only**: No full traversal, all-start enumeration, or background computation has been launched during this preparation phase. Full execution remains strictly opt-in (`--full`).

---

## 2. Generic Measurement Defects in v1 & Resolutions in v2

Coordinator review identified nine generic measurement harness issues. The resolutions implemented in `harness_v2.py` and verified in `controls_v2.py` are detailed below:

### 2.1 Opt-in Execution CLI, Incremental Logging, and Resumability
- **Defect in v1**: The `--full` flag only printed a placeholder notice; progress logging buffered output or only logged periodically; full metric calculation averaged without strict completeness invariants.
- **Resolution in v2**: 
  - `harness_v2.py` implements complete opt-in execution via `--full`. The default invocation (no arguments or `--help`) is strictly bounded, printing usage information and exiting cleanly.
  - Results are written **incrementally per start** directly to an append-only JSONL file (`/work/measurement_progress.jsonl`) with immediate file flushing (`flush()` and `os.fsync()`), ensuring crash safety.
  - Resumability is built-in: upon launch with `--full`, `harness_v2.py` reads existing start FENs from the progress JSONL and seamlessly continues from the first unexamined start without re-computing earlier starts.
  - Final metrics are exported to machine-readable JSON (`/work/measurement_summary.json`) upon completion.

### 2.2 Precise Fifty-Move Rule on Both Turns and Clock-Sound Boundary
- **Defect in v1**: Halfmove counting tracked `white_moves_made > 50`, allowing up to 101-102 total plies, and memoization cache ignored the incoming clock state.
- **Resolution in v2**:
  - The harness tracks the official FIDE `board.halfmove_clock` on **both turns** (White and Black).
  - An initial start begins at halfmove clock 0.
  - In KRK, every move by King or Rook is a non-pawn move without captures; hence `halfmove_clock` increments by 1 on every ply.
  - At the boundary: if a White move delivers checkmate at or before ply 100 (`halfmove_clock <= 100`), checkmate takes absolute precedence and succeeds.
  - If halfmove clock reaches 100 absent checkmate (e.g., Black's turn reaches 100, or White reaches 100 without delivering mate), the branch is flagged with `FIFTY_MOVE_EXCEEDED` and fails.
  - Memoization cache verification strictly enforces remaining clock bounds: a cached node requiring $P$ descendant plies to mate can only be reused if $\text{incoming\_halfmove\_clock} + P \le 100$. If a warmed node is queried under a tighter clock where $\text{clock} + P > 100$, cache hit is bypassed and the node evaluates to failure (`FIFTY_MOVE_EXCEEDED`).

### 2.3 Repetition-Sound & History-Aware Memoization
- **Defect in v1**: Simple set-based ancestor checks failed to detect cycles where a board occurs in path history and subtree descendants, or where subtrees contain multiple occurrences across different method states.
- **Resolution in v2**:
  - Exact board repetitions are tracked using a path dictionary `path_board_counts` mapping canonical board positions (`board.board_fen() + turn`) to occurrence count along the active path.
  - If any board configuration occurs 3 times along an active branch, `THREEFOLD_REPETITION` draw failure is declared immediately on either turn.
  - Exact method state cycles are detected using `path_states` tracking `(board_key, phase, target_file, target_rank, direction)`.
  - Subtree nodes track `max_board_occurrences: Dict[str, int]` representing the maximum count of any board position along any path within that subtree.
  - When querying the cache for state $S$ at board $B$: the cached entry is reusable only if for every board $K$ occurring in the cached subtree, $\text{path\_board\_counts}[K] + \text{max\_occurrences}[K] < 3$. If an ancestor occurrence combined with a descendant occurrence would trigger 3 occurrences, the cache hit is bypassed to ensure path-soundness.
  - LRU bounded eviction (`OrderedDict`, default capacity 200,000 entries) ensures memory scalability while preserving sound results.

### 2.4 Complete White Candidate Exploration & Failure Non-Masking
- **Defect in v1**: If one White candidate succeeded in delivering mate, alternative White candidates permitted by `selector.py` could fail without failing the start.
- **Resolution in v2**:
  - Under universal verification semantics: **A start fails if ANY permitted White choice fails**.
  - If candidate A leads to checkmate in 5 moves, but candidate B encounters an instruction gap, cycle, draw, or stalemate, the start is marked **FAILURE**.
  - A failure witness line is never masked or overwritten by a successful alternative.
  - The start's longest line is evaluated across all allowed choices to determine the true worst-case performance under literal instructions.

### 2.5 Complete Legal Black Reply Exploration
- **Defect in v1**: Incomplete worst-case exploration across all legal Black replies.
- **Resolution in v2**:
  - At every Black turn, **all legal Black replies** (`list(board.legal_moves)`) are exhaustively explored.
  - For White to succeed, White must succeed against **every** legal Black defense.
  - Black's branch selection selects the worst-case line (the defense maximizing plies to mate).

### 2.6 Pre-Push Legality Verification
- **Defect in v1**: Potential risk of pushing moves directly from selector candidates without asserting legality against the board state.
- **Resolution in v2**:
  - Every candidate move emitted by `selector.select_candidates` is validated against `board.legal_moves` before any `board.push()` is performed.
  - Any illegal move emitted immediately fails the node with `ILLEGAL_WHITE_MOVE` and emits the offending move in the witness.

### 2.7 Calling Convention Compliance for `advance_after_move`
- **Defect in v1**: Potential discrepancy in arguments passed to `selector.advance_after_move`.
- **Resolution in v2**:
  - `selector.advance_after_move` requires the exact signature: `advance_after_move(board_before_white, cand_selected, b_move)`.
  - In `harness_v2.py`, `board_before_white` is explicitly preserved prior to `board.push(cand.move)` and passed into `advance_after_move` along with the chosen `Candidate` object and Black's reply move.

### 2.8 Event Identity, Audit Deduplication, and Memoization Propagation
- **Defect in v1**: Audit events (deep-red mismatches, one-move violations, instruction gaps) could be lost during cache hits or duplicated across multiple paths.
- **Resolution in v2**:
  - Events are uniquely identified by `EventKey(event_type, rule, fen)` where `fen` uses canonical board EPD (`board.epd()`), making event identity invariant to extraneous path-dependent clock counters.
  - All audit records accumulate and propagate through memoization: when a cached node is hit, all audit records from the cached subtree are propagated to the caller's audit set.
  - Each audit event includes a relative witness line from the emitting position to the terminal position.

### 2.9 Separation of Physical Moves and Candidate-State Alternatives
- **Defect in v1**: Conflation of multiple candidate objects with distinct physical moves when auditing one-move claims marked `(*)`.
- **Resolution in v2**:
  - Physical moves are extracted as `distinct_physical_moves = set(c.move for c in candidates)`.
  - If a starred rule (`2.R1`, `2.R3`, `2.R4`, `2.F1`, `2.F3`, `2.F4`) produces `len(distinct_physical_moves) > 1`, a `ONE_MOVE_VIOLATION` event is logged.
  - If a starred rule produces `len(distinct_physical_moves) == 1` but `len(candidates) > 1` (multiple next-state alternatives for the same physical move), a separate `STATE_ALTERNATIVE` event is logged.

### 2.10 Witness Path Legality & Terminal Outcome Verification
- **Defect in v1**: Witness lines were constructed but not independently replayed against fresh `chess.Board` instances to verify move legality and terminal outcome.
- **Resolution in v2**:
  - Every emitted witness line is replayed move-by-move from the root FEN in `replay_and_verify_witness()`.
  - For successful starts, the harness asserts that the final position is a legal checkmate and all intermediate moves are strictly legal.
  - For failed starts, the harness asserts that the witness line terminates at the exact declared failure reason (e.g. stalemate, repetition, fifty-move exceedance, illegal move).
  - If verification fails, `witness_verified` is set to `False` and `verification_error` is recorded.

---

## 3. Mathematical Definitions & Completeness Invariants

### 3.1 Domain Cardinality
- Total legal KRK White-to-move positions: **175,168**.
- Generated by placing White King (64 squares), Black King (squares not adjacent to White King), and White Rook (squares unoccupied by either King, Black King not currently in illegal check).

### 3.2 All-Start Metrics Undefined Invariant
As stipulated by the coordinator:
- If **any** starting position fails (`is_success == False`) or the full run is incomplete (`examined < 175,168`), the global domain metrics:
  - `all_start_max_longest_line = None` (Undefined)
  - `all_start_mean_longest_line = None` (Undefined)
- Metrics on the successful subset are separately reported as:
  - `successful_subset_count`
  - `successful_subset_max_longest_line`
  - `successful_subset_mean_longest_line = sum(longest_line) / successful_subset_count`
- The denominator `successful_subset_count` is always explicitly presented alongside any subset figures.

---

## 4. Verification Controls Suite (`controls_v2.py`)

A comprehensive suite of 15 targeted unit controls in `controls_v2.py` validates the correctness of the v2 harness:

| Control ID | Description | Result |
| :--- | :--- | :--- |
| **Control 1** | Clean Success: Full evaluation of a known winning KRK start terminates in checkmate with verified witness. | **PASSED** |
| **Control 2** | Failure Non-Masking: Injecting an instruction gap on one candidate among valid candidates causes the entire start to fail. | **PASSED** |
| **Control 3** | Cycle Detection: Immediate detection of state/board cycle along an active path fails with `CYCLE`. | **PASSED** |
| **Control 4** | Threefold Repetition on White's Turn: Reaching the same board 3 times on White's turn fails with `THREEFOLD_REPETITION`. | **PASSED** |
| **Control 5** | Threefold Repetition on Black's Turn: Reaching the same board 3 times on Black's turn fails with `THREEFOLD_REPETITION`. | **PASSED** |
| **Control 6** | Harmless Second Occurrence: Reaching a board 2 times along a path does NOT fail if mate is subsequently delivered without reaching 3. | **PASSED** |
| **Control 7** | Ancestor 1 + Descendant 2 Repetition: Reusing a cached subtree that has 2 occurrences when path has 1 occurrence triggers repetition check. | **PASSED** |
| **Control 8** | Ancestor 2 + Descendant 1 Repetition: Reusing a cached subtree that has 1 occurrence when path has 2 occurrences triggers repetition check. | **PASSED** |
| **Control 9** | Fifty-Move Boundary & Mate Precedence: Checkmate delivered on or before halfmove 100 succeeds; non-mating move reaching 100 fails. | **PASSED** |
| **Control 10** | Warmed Cache Under Tighter Clock: Node requiring 5 plies cached at clock 0 fails with `FIFTY_MOVE_EXCEEDED` when queried at clock 98. | **PASSED** |
| **Control 11** | Memoization Audit Propagation & Replay: Deep-red and rule audit records propagate across memoized lookups and match uncached evaluations. | **PASSED** |
| **Control 12** | Candidate Legality Verification: Illegal White candidate move is intercepted before `board.push()` and fails with `ILLEGAL_WHITE_MOVE`. | **PASSED** |
| **Control 13** | Physical vs State Alternatives: Differentiates multiple distinct physical moves (`ONE_MOVE_VIOLATION`) from multiple candidate states (`STATE_ALTERNATIVE`). | **PASSED** |
| **Control 14** | Cache Eviction Preserves Correctness: Bounded LRU cache eviction produces identical results to infinite cache. | **PASSED** |
| **Control 15** | All Black Replies & Longest Witness Replayed: Full tree exploration against all legal Black replies; witness line matches longest line and verifies. | **PASSED** |

**Summary**: All 15 controls passed with exit code 0.

---

## 5. Bounded Smoke Test Results

A bounded smoke check of `harness_v2.py --smoke` was executed on the 5 canonical starting positions:

1. **Start 1** (`8/8/8/4k3/8/8/8/R3K3 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **29 moves (57 plies)**
   - Deep Red Mismatches: 0 | One-Move Violations: 0 | Instruction Gaps: 0
   - Witness Verified: **True** (Legal moves replay to checkmate)

2. **Start 2** (`8/8/8/8/8/8/3R4/k1K5 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **11 moves (21 plies)**
   - Deep Red Mismatches: 0 | One-Move Violations: 0 | Instruction Gaps: 0
   - Witness Verified: **True** (Legal moves replay to checkmate)

3. **Start 3** (`6k1/8/4R3/8/8/8/2K5/8 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **16 moves (31 plies)**
   - Deep Red Mismatches: 0 | One-Move Violations: **1** (Rule 2.R1 marked (*) supplied multiple candidate moves) | Instruction Gaps: 0
   - Witness Verified: **True** (Legal moves replay to checkmate)

4. **Start 4** (`1k6/7R/2K5/8/8/8/8/8 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **3 moves (5 plies)**
   - Deep Red Mismatches: 0 | One-Move Violations: 0 | Instruction Gaps: 0
   - Witness Verified: **True** (Legal moves replay to checkmate)

5. **Start 5** (`8/8/8/8/k5K1/8/8/2R5 w - - 0 1`):
   - Outcome: **SUCCESS**
   - Longest Line: **12 moves (23 plies)**
   - Deep Red Mismatches: 0 | One-Move Violations: 0 | Instruction Gaps: 0
   - Witness Verified: **True** (Legal moves replay to checkmate)

---

## 6. Full Execution Readiness & Command Specification

The measurement harness is completely verified and ready for execution.
- **Full Run Initiated in this Turn**: **NO** (`full_run_started: false`).
- **Default Invocations**: Strictly bounded. Running `python3 /work/harness_v2.py` without arguments prints the usage menu and terminates immediately.
- **Opt-In Full Traversal Command**:
  ```bash
  python3 /work/harness_v2.py --full
  ```
- **Execution Artifacts**:
  - Incremental log: `/work/measurement_progress.jsonl`
  - Final summary: `/work/measurement_summary.json`
  - Markdown report: `/work/measurement.md`
