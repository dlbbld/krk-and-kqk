# KRK Half-Board Endgame Independent Measurement Plan (Revised)

**Review Profile:** Isolated Gemini 3.8 Flash HIGH Review  
**Date:** 2026-11-01  
**Status:** Preparation Only (`full_run_started: false`)  
**Target Module:** [`selector_revised.py`](file:///work/selector_revised.py)  
**Harness Module:** [`harness_revised.py`](file:///work/harness_revised.py)  
**Control Suite:** [`controls_revised.py`](file:///work/controls_revised.py)  

---

## 1. Scope, Objectives & Operational Bounds

### 1.1 Full Domain Scope
The domain of interest is the complete set of legal White-to-move KRK starting positions where neither king is in check and no capture is immediately possible on ply 0:
$$\text{Total Legal Starts} = 64 \times 63 \times 62 - \text{illegal checks} = 175,168 \text{ positions}$$

### 1.2 Preparation Stage Isolation
In accordance with coordinator instructions:
- **No full traversal or background enumeration has been initiated.**
- All source files ([`selector_revised.py`](file:///work/selector_revised.py), [`harness_revised.py`](file:///work/harness_revised.py), [`controls_revised.py`](file:///work/controls_revised.py)) were created, audited, and compiled prior to any test execution.
- Execution during this stage is strictly bounded to:
  1. The 24 generic verification controls in `controls_revised.py`.
  2. Bounded smoke evaluation on **at most six explicitly designated positions**:
     - The five canonical method starts from Stage 1 ([`games.json`](file:///work/games.json)).
     - The concrete original failure start (`8/8/8/8/8/8/R7/K2k4 w - - 0 1`).

---

## 2. Methodology & Rigorous Invariants

The measurement harness enforces complete mathematical and chess-theoretic correctness:

### 2.1 Adversarial Minimax with Worst-Case Defense
- **White Turns:** Moves are strictly selected by [`selector_revised.py`](file:///work/selector_revised.py). No heuristics, engine evaluations, or fallbacks are introduced.
- **Black Turns:** Black plays all legal replies and adopts the defense that maximizes White's distance to mate (worst-case defense):
  $$\text{plies}(s) = 1 + \max_{m \in \text{Legal}(s)} \text{plies}(s \cdot m)$$

### 2.2 Exact Ply Invariant
For every White-to-move successful KRK line evaluated at any node:
$$\text{Max Plies} = 2 \times \text{White Moves} - 1$$
Every evaluated node verifies that the witness line is a legal sequence of chess moves terminating in checkmate on Black, with exactly $L$ White moves and $2L - 1$ plies.

### 2.3 Fifty-Move Rule & Draw Precedence
- Tracked strictly via `board.halfmove_clock`, initialized to 0 at root.
- If `board.halfmove_clock >= 100` before checkmate, the line fails (`FIFTY_MOVE_EXCEEDED`).
- Invariant: A checkmate delivered exactly on ply 100 takes legal precedence over the 50-move rule claim.

### 2.4 Threefold Repetition & Cycle Detection
- Evaluated against canonical board keys (`board_canonical_key`) and method state tuples `(b_canon, phase, direction, next_rule, proceed_to_phase)`.
- If any canonical board occurs three times along a path, the line fails (`THREEFOLD_REPETITION`).
- If an exact state tuple recurs along an active path, cycle detection triggers (`CYCLE`).

### 2.5 Overlapping Physical Failure Classification
When an instruction gap or missing candidate occurs because White lost the rook:
- Physical terminal conditions (`ROOK_LOST` and `INSUFFICIENT_MATERIAL`) are derived and recorded in `failure_reasons` alongside `INSTRUCTION_GAP`.
- `selected_failure_reason` is set to `"ROOK_LOST"`, ensuring that the physical chess loss is not masked by method exceptions.
- Replay verification independently validates both the physical loss and the method exception.

### 2.6 Total Cache Weight Budget & Eviction
- Lean LRU cache retains up to 50,000 entries.
- Cache weight is strictly bounded to a total budget of 2,000,000 descendant occurrences.
- Entries exceeding 2,048 descendant occurrences are bypassed rather than cached.

### 2.7 Resumption & Error Safety
- Each completed start is immediately appended to `measurement_revised_progress.jsonl` with an `os.fsync()` guarantee.
- A cryptographic header records source SHA-256 hashes on line 1. Any source tampering or divergence immediately halts resumption.
- `try...finally` guarantees partial markdown and JSON summaries are written even if interrupted.

---

## 3. Generic Controls Verification

The 24 verification controls in [`controls_revised.py`](file:///work/controls_revised.py) were executed against [`harness_revised.py`](file:///work/harness_revised.py) and [`selector_revised.py`](file:///work/selector_revised.py):

| Control ID | Description | Result |
|---|---|---|
| Control 1 | Clean Success & Invariant Check ($2L-1$ plies, White count $L$, legal mate) | **PASSED** |
| Control 2 | Failure Non-Masking & Witness Fidelity | **PASSED** |
| Control 3 | Cycle Detection & Replay Verification | **PASSED** |
| Control 4 | Threefold Repetition on White's Turn | **PASSED** |
| Control 5 | Threefold Repetition on Black's Turn | **PASSED** |
| Control 6 | Harmless Second Occurrence | **PASSED** |
| Control 7 | Repetition Ancestor 1 + Descendant 2 | **PASSED** |
| Control 8 | Repetition Ancestor 2 + Descendant 1 | **PASSED** |
| Control 9 | Fifty-Move Boundary & Mate Precedence | **PASSED** |
| Control 10 | Warmed Cache Under Tighter Clock Forcing Draw | **PASSED** |
| Control 11 | Exact Invariant at Every White Node | **PASSED** |
| Control 12 | Candidate Legality & Rejected Move Recording | **PASSED** |
| Control 13 | Physical vs State Alternatives Separation | **PASSED** |
| Control 14 | Cache Enabled vs Disabled Semantic & Audit Equality | **PASSED** |
| Control 15 | Lean LRU Cache Eviction & Overlarge Entry Bypass | **PASSED** |
| Control 16 | Audit Memory Distinctness | **PASSED** |
| Control 17 | Resumption State Accumulator Integrity | **PASSED** |
| Control 18 | Worst-Case Defense & Longest Witness Replayed | **PASSED** |
| Control 19 | Root-Relative Audit Cache Hit & Legal Replay | **PASSED** |
| Control 20 | Context-Aware Candidate Grouping (Start 3 False Positive Fix) | **PASSED** |
| Control 21 | Nonterminal Continuation & Phase Mismatch Auditing | **PASSED** |
| Control 22 | Total Cache Weight Budget & Eviction Invariance | **PASSED** |
| Control 23 | Resumption Header Cryptographic Verification | **PASSED** |
| Control 24 | Physical Failure Classification & Concrete Fix Verification | **PASSED** |

**Summary:** 24 / 24 CONTROLS PASSED.

---

## 4. Smoke Test Results on 6 Explicit Starts

The harness was executed with `python3 /work/harness_revised.py --smoke`:

| # | Start FEN | Description | Outcome | White Moves ($L$) | Plies ($P$) | Witness Verified |
|---|---|---|---|---|---|---|
| 1 | `8/8/8/4k3/8/8/8/R3K3 w - - 0 1` | Game 1 (rank 4 cage) | **SUCCESS** | 29 | 57 | **True** |
| 2 | `8/8/8/8/8/8/3R4/k1K5 w - - 0 1` | Game 2 (rank 2 cage) | **SUCCESS** | 11 | 21 | **True** |
| 3 | `6k1/8/4R3/8/8/8/2K5/8 w - - 0 1` | Game 3 (rank 6 cage) | **SUCCESS** | 16 | 31 | **True** |
| 4 | `1k6/7R/2K5/8/8/8/8/8 w - - 0 1` | Game 4 (tight corner mate) | **SUCCESS** | 3 | 5 | **True** |
| 5 | `8/8/8/8/k5K1/8/8/2R5 w - - 0 1` | Game 5 (pure file cage) | **SUCCESS** | 12 | 23 | **True** |
| 6 | `8/8/8/8/8/8/R7/K2k4 w - - 0 1` | Concrete original failure | **SUCCESS** | 45 | 89 | **True** |

Every start succeeded, satisfied $P = 2L - 1$, produced zero instruction gaps or continuation mismatches, and had its complete witness path independently verified by python-chess legality replay.

---

## 5. Full Run Readiness & Invocation

When authorized, the exhaustive measurement across all 175,168 legal starts can be initiated via:

```bash
python3 /work/harness_revised.py --full
```

### Planned Output Artifacts:
- **Per-start Progress:** `/work/measurement_revised_progress.jsonl`
- **Machine Summary:** `/work/measurement_revised_summary.json`
- **Publication Markdown Report:** `/work/measurement_revised.md`

All preparation criteria are met, verified, and frozen.
