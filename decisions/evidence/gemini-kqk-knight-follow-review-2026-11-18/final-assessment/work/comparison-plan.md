# Comparison Plan: KQK Knight Follow Author-Source Comparison

## 1. Executive Summary & Purpose

This plan documents the verification architecture, memory mapping, completeness criteria, resource budgets, and operational commands for comparing the frozen independent implementation (`knight_follow.py`) against the author's production source and complete state graph (`author-graph.tsv.gz`).

The comparator is implemented in `/work/comparison.py` and validated by 13 positive and negative fault-injection controls in `/work/test_comparison_controls.py`. As required by the coordinator instructions, **all source code and bounded controls are frozen before executing the full 144,508-start comparison**.

---

## 2. Completeness Criteria

To establish a code-aware complete equivalence verdict, the comparison must achieve:
1. **Source Identity Verification:**
   - Author runtime identity string from graph header matches `build-identity.json` (`runtime: "f22ca3c8c77ccf8d"`).
   - Author graph file SHA-256 (`78b00743cd162a0a4e49e768118865909367bde8444067e94d1c7d61700b5b1c`) matches `input-hashes.json`.
   - Author uncompressed graph content SHA-256 (`76c3d29cbe07da6cfd450b88560014a037326e6ce84ef1d3e96a05f91bc00753`) matches `build-identity.json`.
2. **Exact Starting Domain Completeness:**
   - Exactly 144,508 legal White-to-move starting positions enumerated independently in canonical square order.
   - Exact one-to-one correspondence between enumerated starts and author graph root nodes (`is_root == 1`).
   - Root longest-line values $L(s)$ in White moves from `/work/independent-results/full-independent/work/measurement-per-start.csv.gz` match author root node values for all 144,508 roots.
3. **Paired Reachable State Traversal:**
   - Traversal from every legal start exploring all White candidate choices and all legal Black replies.
   - Comparison of White candidate move sets (as UCI strings).
   - Comparison of normalized selecting rule labels (e.g., `3.2` matching `3.2 Invert from edge rank`).
   - Comparison of legal Black reply sets against full chess legality.
   - Verification of destination boards against exact chess board placement and turn.
   - Verification of terminal checkmate outcomes (immediate checkmate marked `-` in author edges vs `MethodMemory(kind="finished", target="mate")`).
   - Verification of successor method memories under semantic normalization.
   - Preservation of every candidate variant (same-move/different-memory candidates compared without arbitrary `matching[0]` truncation).
4. **Complete Author-Node Coverage:**
   - Ensure all 176,756 author nodes in `author-graph.tsv.gz` are visited from the 144,508 legal starts.
   - Guarantee that no unreachable or unexamined author nodes are counted as coverage (`unexamined_author_nodes == 0` on full run).

---

## 3. Semantic Memory Mapping & Dispatch Timing

### 3.1 Representation Differences
- **Independent Selector (`knight_follow.py`):**
  Uses explicit instruction continuation tokens:
  - `MethodMemory(kind="phase", target="1"|"2"|"3"|"4")`: check phase entry conditions forward.
  - `MethodMemory(kind="rule", target="1.1"|"3.1"|"4.1")`: continue at rule without rechecking phase entry.
  - `MethodMemory(kind="after_black_1.2", target="1.2")`: post-White marker for Rule 1.2 evaluated by `next_memory_after_black`.
  - `MethodMemory(kind="finished", target="mate")`: authorized terminal checkmate.
- **Author Production Graph (`author-graph.tsv.gz`):**
  Uses `Queen(Play { phase: Phase })` where `Phase` $\in$ `{BuildCage, ShrinkCage, ReachFinalCage, Mate}`.

### 3.2 Dispatch and Initialization Timing
The two implementations differ in when certain continuation conditions are resolved, but produce identical semantic phase behavior on White's turn:

1. **Root Position Dispatch:**
   - Independent starts with `phase: 1`. On White turn entry, `select_moves` evaluates phase entry conditions forward: if valid quarter cage exists and can shrink, it falls forward to Phase 2; if it cannot shrink, it falls forward to Phase 3; if target cage reached, to Phase 4.
   - Author assigns initial memory via `starting_phase(king, queen, black)`: dynamically evaluates cage and assigns `BuildCage`, `ShrinkCage`, `ReachFinalCage`, or `Mate` at node creation.
   - *Semantic Mapping:* Both evaluate to the identical effective phase on the board, selecting identical rules and candidate moves.

2. **Rule 1.2 Reply-Dependent Continuation:**
   - Independent assigns candidate successor memory `after_black_1.2`. When Black makes a move, `next_memory_after_black` immediately evaluates the board: if a valid quarter cage was created, it returns `phase: 2`; otherwise `rule: 1.1`.
   - Author assigns `next_phase = Phase::BuildCage` to the White move action. The target White node stores `Queen(Play { phase: BuildCage })`. On White turn entry from that target node, author evaluates `starting_phase(king, queen, black)`: if Black's move created a cage, it resolves dynamically to `ShrinkCage` (or `ReachFinalCage`/`Mate`); if not, it remains `BuildCage` and evaluates `1.1`.
   - *Semantic Mapping:* The comparator maps `raw_author_mem` on the destination board to its operational phase (`can_shrink_cage` -> `PHASE_2`, else `PHASE_1`) and asserts that `indep_succ_mem` matches this exact operational phase.

3. **Phase 2 Skip:**
   - When a valid quarter cage exists but cannot be shrunk, independent falls forward from Phase 2 entry to Phase 3. Author `moves()` checks `shrink_cage().is_empty()` and reassigns `phase = Phase::ReachFinalCage`. Both operate in Phase 3.

4. **Phase 3 Target-Cage Transition:**
   - When Rule 3.1, 3.4, or 3.5 creates the target cage, independent assigns `phase: 4` or `rule: 4.1`. Author checks `final_squares(...).is_some()` and sets `next_phase = Phase::Mate`. Both transition to Phase 4.

5. **Terminal Checkmate:**
   - When a move delivers checkmate, independent assigns `kind="finished", target="mate"`. Author marks edge Black reply as `-` and target node as `-`. Both terminate play immediately.

---

## 4. Resource and Memory Budget

- **Environment Limit:** 6 GiB address space.
- **Author Graph In-Memory Size:**
  - 176,756 nodes and 1,669,328 edges loaded into Python dataclasses.
  - Measured RAM consumption: ~380 MiB.
- **Independent Results In-Memory Size:**
  - 144,508 root values loaded into dictionary: ~15 MiB.
- **Traversal Queue & Visited Sets:**
  - Paired state set `(author_nid, repr(mem))`: ~20 MiB.
  - Total process peak memory during traversal: < 750 MiB (12.5% of 6 GiB limit).
- **Runtime Budget:**
  - Graph parsing: ~7.7s.
  - 200-root smoke test: 1.64s.
  - 13 comparison controls: ~9.8s.
  - Full 144,508-start traversal estimated duration: ~3.5 to 4.5 minutes.

---

## 5. Pre-Freeze Control Verification

All 13 positive and negative fault-injection controls in `test_comparison_controls.py` were executed against the actual Comparator engine and passed:

| Control ID | Description | Type | Result |
| :--- | :--- | :--- | :--- |
| `test_01` | Missing White choice injected into selector | Negative | PASSED (detected choice mismatch) |
| `test_02` | Extra White choice injected into selector | Negative | PASSED (detected choice mismatch) |
| `test_03` | Omitted Black reply in author choice | Negative | PASSED (detected reply mismatch) |
| `test_04` | Corrupted successor board FEN | Negative | PASSED (detected board mismatch) |
| `test_05` | Corrupted successor memory | Negative | PASSED (detected memory mismatch) |
| `test_06` | Dropped start in legal domain enumeration | Negative | PASSED (detected domain error) |
| `test_07` | Corrupted source identity / graph SHA-256 | Negative | PASSED (rejected with ValueError) |
| `test_08` | Non-mate move claiming terminal checkmate | Negative | PASSED (detected terminal mismatch) |
| `test_09` | Phase 1 Rule 1.2 continuation (cage vs non-cage) | Positive | PASSED (branching verified) |
| `test_10` | Phase 2 skip (cage cannot shrink -> Phase 3) | Positive | PASSED (semantic Phase 3 match) |
| `test_11` | Phase 3 target-cage transition (3.1/3.4/3.5 -> Phase 4) | Positive | PASSED (semantic Phase 4 match) |
| `test_12` | Phase 4 king detour (Rule 4.1 blocked diagonal step) | Positive | PASSED (orthogonal detour verified) |
| `test_13` | Identical-move / different-memory preservation | Control | PASSED (multi-variant preserved) |

---

## 6. Execution Commands

### 6.1 Unit Controls Test
```bash
python3 /work/test_comparison_controls.py
```

### 6.2 Bounded Smoke Traversal (200 Starts)
```bash
python3 /work/comparison.py --roots-limit 200 --output-summary /work/comparison-summary.json --output-states /work/comparison-states.jsonl
```

### 6.3 Full-Domain Comparison (To be run by coordinator)
```bash
python3 /work/comparison.py --output-summary /work/comparison-summary.json --output-states /work/comparison-states.jsonl --require-full-author-coverage
```

### 6.4 Full Records Regeneration Command
```bash
python3 /work/comparison.py --emit-states all --output-states /work/comparison-states.jsonl
```
