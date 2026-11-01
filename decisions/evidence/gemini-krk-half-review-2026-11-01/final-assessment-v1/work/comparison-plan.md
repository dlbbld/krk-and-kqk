# KRK Half-Board Endgame Independent Comparison Plan

**Review Profile:** Isolated Gemini 3.8 Flash HIGH Review (Code-Aware Comparison Stage)  
**Date:** 2026-11-01  
**Scope:** Core KRK Half-Board Method ONLY (Excluding Optional Optimization FR0/FF0)  
**Status:** Comparison Preparation Complete (`full_comparison_started: false`)  
**Candidate Git Commit:** `6255fe187a0732a7cf51142f736231f7d09d9383`  
**Expected Author Build-ID:** `c3c95484962c1848`  

---

## 1. Scope, Objectives & Operational Bounds

### 1.1 Comparison Scope
In accordance with `/work/03-compare.md` and coordinator instructions:
- **Core Half-Board Focus:** The review evaluates the core KRK half-board playing rules (Phase 1 rules 1.0–1.4 and Phase 2 rules 2.R1–2.R6 / 2.F1–2.F6). Optional optimization rules (2.R0 / 2.F0 switches) are excluded.
- **Candidate Commit:** `6255fe187a0732a7cf51142f736231f7d09d9383`.
- **Author Runtime Identity:** The compiled production binary [`/work/author-krk-daniel`](file:///work/author-krk-daniel) has been verified to report runtime source identity:
  $$\mathbf{c3c95484962c1848}$$
- **Concurrent Changes Excluded:** Concurrent Knight Follow changes in development repositories are outside this review.
- **Immutability:** All prior independent files ([`instructions.md`](file:///work/instructions.md), [`reading.md`](file:///work/reading.md), [`selector.py`](file:///work/selector.py), [`selector_revised.py`](file:///work/selector_revised.py), measurement harnesses, results, errata) remain strictly read-only and frozen.

### 1.2 Preparation Stage Constraint
- **No full paired-state traversal has been initiated.**
- Execution during this preparation turn is strictly limited to:
  1. The 8 verification controls in [`comparison-controls.py`](file:///work/comparison-controls.py).
  2. Bounded smoke evaluation on **at most six explicit starts**:
     - Start 1: `8/8/8/4k3/8/8/8/R3K3 w - - 0 1` (rank 4 cage)
     - Start 2: `8/8/8/8/8/8/3R4/k1K5 w - - 0 1` (rank 2 cage)
     - Start 3: `6k1/8/4R3/8/8/8/2K5/8 w - - 0 1` (rank 6 cage, dual direction)
     - Start 4: `1k6/7R/2K5/8/8/8/8/8 w - - 0 1` (tight corner mate)
     - Start 5: `8/8/8/8/k5K1/8/8/2R5 w - - 0 1` (pure file cage)
     - Start 6: `8/8/8/8/8/8/R7/K2k4 w - - 0 1` (Ka1/Ra2 vs Kd1)

---

## 2. Comparison Methodology & Architecture

### 2.1 Complete Paired-State Traversal
The comparator evaluates complete equivalence across the full state space:
- **Total Roots:** All $175,168$ legal White-to-move KRK starting positions.
- **Reachable Paired States:** All $260,160$ reachable position-and-method states in the reference graph.
- At every reachable paired state $(S_{\text{author}}, S_{\text{indep}})$:
  1. **White Candidate Moves:** Both sets of permitted moves are extracted and compared for exact equality.
  2. **Selecting Rules:** Every permitted White move is compared for identical selecting rule code (`"1.1"`, `"2.R1"`, etc.) and full human label (`"1.1 Half cage now"`, `"2.R1 Tighten the half cage"`, etc.). A rule/label discrepancy on an identical move is flagged as a `RULE_LABEL_MISMATCH`.
  3. **Black Legal Replies:** Every legal Black response under standard chess legality is compared against the author's reply branches.
  4. **Successor Memory Equivalence:** For every (White move, Black reply) transition, the resulting successor state is compared across both implementations via canonical memory normalization.

### 2.2 Equivalence Invariants
- **No Aggregate Inference:** Equivalence is never inferred from equal per-start lengths or aggregate maxima/means. Complete paired candidate, reply, and memory agreement is mandatory for a `COMPLETE_EQUIVALENCE` verdict.
- **State Discrimination:** Physical moves occurring in distinct direction or phase contexts are treated as distinct choices without pruning.
- **Gap & Illegal Move Tracking:** Any instruction gap, illegal move, or missing candidate is preserved as an explicit divergence, not replaced with an engine fallback.

### 2.3 Memory Model Correspondence & Normalization

| Concept | Author's Rust State (`Play`) | Independent Python State (`MethodState`) | Canonical Normalization |
|---|---|---|---|
| **Phase 1 Initial** | `Phase::Build, axis: None` | `phase=1, next_rule="1.0"` | `Phase1:Rule1.0` |
| **Phase 1 Continuation** | `Phase::BuildFromB1, axis: None` | `phase=1, next_rule="1.1"` | `Phase1:Rule1.1` |
| **Phase 2 Entry / Dual Cage** | `Phase::Reduce, axis: None` | `phase=2, direction=None` | `Phase2:Undecided` |
| **Phase 2 Rank Play** | `Phase::Reduce, axis: Some(Rank)` | `phase=2, direction="rank"` | `Phase2:Rank` |
| **Phase 2 File Play** | `Phase::Reduce, axis: Some(File)` | `phase=2, direction="file"` | `Phase2:File` |

**Zero-Ply Entry Normalization:** At root ($is\_root = \text{True}$), if a starting position has only a rank cage, the author CLI initializes `axis: Some(Rank)` via `sole_axis()`, while the independent selector initializes with `direction: None` (which immediately evaluates `["rank"]` on ply 1, producing identical moves and transitioning to `direction="rank"`). Both are normalized to `Phase2:Rank` (and analogously for `Phase2:File`).

---

## 3. Dual-Mode Comparator Architecture

[`comparison.py`](file:///work/comparison.py) supports both implementations as separate modes:

1. **Revised Mode (`--revised`, Default):**
   - Evaluates [`selector_revised.py`](file:///work/selector_revised.py).
   - Generates [`comparison-states.jsonl`](file:///work/comparison-states.jsonl) and [`comparison-summary.json`](file:///work/comparison-summary.json).
2. **Original Mode (`--original`):**
   - Evaluates original frozen [`selector.py`](file:///work/selector.py).
   - Generates [`comparison-orig-states.jsonl`](file:///work/comparison-orig-states.jsonl) and [`comparison-orig-summary.json`](file:///work/comparison-orig-summary.json).
   - Explicitly records the known Rule 1.1 guard failure (`a2c2` vs `a2b2` on Start 6) as an explicit divergence without masking or crashing.

---

## 4. Verification Controls & Smoke Results

### 4.1 Verification Control Suite (`comparison-controls.py`)
All 8 verification controls passed:

| Control ID | Description | Result |
|---|---|---|
| Control 1 | Smoke Revised Clean Paired Agreement (6 explicit starts) | **PASSED** |
| Control 2 | Detection of Missing White Candidate Move (`e6f6` omission) | **PASSED** |
| Control 3 | Detection of Omitted Black Reply (`e5d5` omission) | **PASSED** |
| Control 4 | Detection of Wrong Successor Memory (`direction="rank"` corruption) | **PASSED** |
| Control 5 | Detection of Wrong Selecting-Rule Label with Identical Moves | **PASSED** |
| Control 6 | Refusal of Equivalence on Equal Lengths with Different Moves | **PASSED** |
| Control 7 | Detection & Isolation of Original Selector Defect (Start 6 divergence) | **PASSED** |
| Control 8 | Author CLI Build-ID (`c3c95484962c1848`) & Binary Integrity | **PASSED** |

### 4.2 Smoke Test Outcomes (6 Explicit Starts)

- **Revised Selector (`selector_revised.py`):**
  - Start 1 (`8/8/8/4k3/8/8/8/R3K3 w - - 0 1`): **MATCHED** (`a1a4` under 1.1)
  - Start 2 (`8/8/8/8/8/8/3R4/k1K5 w - - 0 1`): **MATCHED** (`d2d8` under 1.0)
  - Start 3 (`6k1/8/4R3/8/8/8/2K5/8 w - - 0 1`): **MATCHED** (`e6e7` under 2.R1, `e6f6` under 2.F1)
  - Start 4 (`1k6/7R/2K5/8/8/8/8/8 w - - 0 1`): **MATCHED** (`h7g7` under 2.R6)
  - Start 5 (`8/8/8/8/k5K1/8/8/2R5 w - - 0 1`): **MATCHED** (`c1b1` under 2.F1)
  - Start 6 (`8/8/8/8/8/8/R7/K2k4 w - - 0 1`): **MATCHED** (`a2b2` under 1.1)
  - **Result:** 0 mismatches across all 6 starts.
- **Original Selector (`selector.py`):**
  - Starts 1–5: **MATCHED**
  - Start 6: **DIVERGENT** (Author plays `a2b2`; Original plays `a2c2` due to Rule 1.1 guard bug)
  - **Result:** Correctly flags `MISSING_WHITE_CANDIDATE: a2b2` and `EXTRA_WHITE_CANDIDATE: a2c2`.

---

## 5. Full Run Readiness & Invocation Commands

When authorized, full paired-state comparison across all 175,168 roots can be executed via:

```bash
# Default revised mode (logs all mismatches)
python3 /work/comparison.py --full

# Revised mode with all 260,160 states logged
python3 /work/comparison.py --full --all-states

# Original mode (evaluating original selector divergence)
python3 /work/comparison.py --original --full
```
