# KRK Half-Board Method: Full Measurement Plan (`measurement-plan.md`)

**Date:** 2026-11-01  
**Workspace:** `/work`  
**Review Stage:** Measurement Preparation (Turn 2 — Generic Harness, Controls & Verification)  
**Implementation Basis:** Frozen [`selector.py`](file:///work/selector.py) (SHA-256: `88e995a6332f1c48af22c743712a0e9451f85731ca3b33a7d196cac9ff1a1ea4`)  
**Harness Module:** [`harness.py`](file:///work/harness.py) (SHA-256: `5b97887409b31ffb53f022f257fcf3731d72f7cdb32e01c395f9b263cd80e865`)

> [!IMPORTANT]
> **PREPARATION STAGE ONLY:** Full measurement traversal is explicitly opt-in (`--full`) and has **not** been launched in this turn. Default execution is bounded. Full execution will be launched separately only after coordinator verification.

---

## 1. Domain Derivation and Scope

### 1.1 Exact Legal Starting Position Count
We independently derive the complete domain of legal KRK positions with White to move:
- Board: 64 squares. Exactly three pieces: White King ($WK$), White Rook ($WR$), Black King ($BK$).
- Constraints:
  1. $WK, WR, BK$ occupy distinct squares: $64 \times 63 \times 62 = 249,984$ placements.
  2. Kings cannot touch: Chebyshev distance $D_\infty(WK, BK) \ge 2$.
  3. Side to move is White; therefore, Black cannot already be in check. (If $WR$ attacks $BK$, the attack must be blocked by $WK$).
  4. Half-move clock is 0; no castling rights; no en-passant square.
- **Independent Derivation Total:** Exactly **175,168** legal White-to-move positions.

---

## 2. Mathematical Definitions and Evaluation Metrics

### 2.1 Complete AND/OR Branching Model
For every starting position $s$:
- **White Nodes (Candidate Branches):** White explores **every** candidate move permitted by [`selector.py`](file:///work/selector.py), including all tied choices.
  - Requirement: *"A start fails if any allowed branch fails; never hide an instruction gap or a drawing choice behind a successful mate."*
  - A start $s$ succeeds if and only if **every** permitted candidate branch leads to checkmate.
- **Black Nodes (Adversarial Replies):** Black explores **every** legal chess reply.
  - A candidate branch succeeds if and only if White forces checkmate against **all** legal Black replies.

### 2.2 Longest Line $L(s)$
For each successful start $s$, $L(s)$ represents the length of its longest permitted mating line:
- Counted strictly in White moves (each White move adds 1, including the mating move).
- At White nodes: $L = \max_{c \in \text{candidates}} L(c)$ (worst-case permitted choice).
- At Black nodes: $L = 1 + \max_{b \in \text{replies}} L(b)$ (worst-case defensive reply).
- **Global Aggregation Rule:**
  - If any start in the domain fails, or if the exhaustive run is incomplete, the all-start Maximum $L(s)$ and Mean $L(s)$ **remain undefined**.
  - Any figures reported for successful subsets must explicitly state the cohort definition and its exact denominator.
  - The mean is the arithmetic average of per-start longest lines ($\frac{1}{N} \sum L(s)$), never an average over random games.

### 2.3 Failure Classifications
A start fails if any reachable branch encounters:
1. `STALEMATE`: Black king has no legal moves and is not in check.
2. `THREEFOLD_REPETITION`: Exact board position (piece placement + side to move) occurs for the 3rd time along the path history.
3. `CYCLE`: Search path encounters an identical `(board, method_state)` ancestor without progress.
4. `ROOK_LOST`: White rook is captured by Black king.
5. `FIFTY_MOVE_EXCEEDED`: Line exceeds 50 White moves without delivering checkmate.
6. `INSTRUCTION_GAP`: Selector encounters an undefined term, missing rule, or raises `InstructionGapError`.
7. `NO_CANDIDATE`: Selector produces an empty candidate set in a non-terminal position.

### 2.4 Audit Categories (Separated from Chess Outcomes)
1. **DEEP RED — Instruction/Continuation Mismatch:**
   - Evaluated whenever a White move delivers checkmate.
   - If the selecting rule prescribes a continuation (e.g. `"- Then after any Black move, continue with 2.R1"` or `"proceed to phase two"`), but the move ends the game without explicit authorization in the instructions, flag as `DEEP_RED`.
   - Explicit authorizations: Rule `2.R4` checking on rank 1 or 8, Rule `2.F4` checking on file $a$ or $h$.
2. **One-Move Claim Violations:**
   - Evaluated whenever a rule marked with `(*)` (e.g. `1.0`, `2.R1`–`2.R6`, `2.F1`–`2.F6`) is selected.
   - Flagged if the rule supplies $\ne 1$ candidate move.
3. **Instruction Gaps:**
   - Every labelled gap returned by [`selector.py`](file:///work/selector.py) is recorded with rule, FEN, and witness line.

---

## 3. Generic Harness Controls & Results

The harness correctness was verified against six generic controls implemented in [`controls.py`](file:///work/controls.py):

| # | Control Description | Tested Invariant | Result |
|:---:|:---|:---|:---:|
| **1** | Clean Success (Immediate Mating Line) | Verifies success detection, $L(s)=1$, witness line | **PASSED** |
| **2** | Failed White Choice Among Successes | Verifies start fails if any allowed branch fails | **PASSED** |
| **3** | Cycle Detection | Verifies path-based state cycle detection without hanging | **PASSED** |
| **4** | Threefold Repetition Across Distinct States | Verifies board repetition detection regardless of method state | **PASSED** |
| **5** | Harmless Second Occurrence | Verifies 2nd board occurrence does NOT trigger false draw | **PASSED** |
| **6** | Memoization Audit Event Propagation | Verifies cached vs uncached produce identical audit events/flags | **PASSED** |

**Controls Status:** **ALL 6 CONTROLS PASSED.**

---

## 4. Bounded Smoke Test on 5 Explicit Starts

Executed via `python3 harness.py --smoke`:

| # | Starting Position FEN | Initial State | Traversal Outcome | Longest Line $L(s)$ | Deep Red | One-Move Violations | Instruction Gaps |
|:---:|:---|:---|:---:|:---:|:---:|:---:|:---:|
| **1** | `8/8/8/4k3/8/8/8/R3K3 w - - 0 1` | Phase 1 (next: 1.0) | **SUCCESS** | 29 moves | 0 | 0 | 0 |
| **2** | `8/8/8/8/8/8/3R4/k1K5 w - - 0 1` | Phase 1 (next: 1.0) | **SUCCESS** | 11 moves | 0 | 0 | 0 |
| **3** | `6k1/8/4R3/8/8/8/2K5/8 w - - 0 1` | Phase 2 (dir: None) | **SUCCESS** | 16 moves | 0 | 3 | 0 |
| **4** | `1k6/7R/2K5/8/8/8/8/8 w - - 0 1` | Phase 2 (dir: rank) | **SUCCESS** | 3 moves | 0 | 0 | 0 |
| **5** | `8/8/8/8/k5K1/8/8/2R5 w - - 0 1` | Phase 2 (dir: file) | **SUCCESS** | 12 moves | 0 | 0 | 0 |

*Note on Start 3:* Exercises dual cage choice where both rank and file cages exist initially. The harness successfully traversed all branching paths, discovering 3 one-move claim violations on branches where starred rules allowed multiple choices, while confirming chess checkmate on all paths.

---

## 5. Resource Bounds, Memoization Invariants & Output Paths

### 5.1 Memory & Cache Invariants
- Cache key: `(canonical_board_key, phase, direction, next_rule, proceed_to_phase)`.
- **Inheritance Invariant:** Reusing a cached node returns its exact outcome, longest line, and all descendant audit events (`DEEP_RED`, `ONE_MOVE_VIOLATION`, `INSTRUCTION_GAP`).
- **Repetition Safety Invariant:** A cached node records all board keys in its subtree; if any key appears $\ge 2$ times in current path history, cache reuse is bypassed to perform exact path repetition checking.
- **Move-Stack Safety:** All calls to `selector.select_candidates` receive a decoupled board copy (`board.copy()`), protecting `move_stack` integrity against internal selector piece manipulation.

### 5.2 Planned Output Paths for Full Execution
- **Incremental Progress Log:** `/work/measurement_progress.jsonl` (appends structured result per start every 1,000 starts).
- **Machine-Readable Summary:** `/work/measurement_summary.json` (exact counts, sums, distributions, failure witnesses).
- **Full Report Document:** `/work/measurement.md` (complete indicator table and witness lines).

### 5.3 Exact Reproducible Command for Full Execution
```bash
python3 /work/harness.py --full
```
*(This command is explicitly opt-in and is NOT executed during this preparation turn).*
