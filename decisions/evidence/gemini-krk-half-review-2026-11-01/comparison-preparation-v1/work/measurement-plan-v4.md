# Independent Measurement Plan v4: KRK Half-Board Method Evaluation

## 1. Executive Summary & Verification Context

This document defines the fourth-generation independent measurement plan (**v4**) for exhaustive domain evaluation of the KRK half-board endgame method described in `instructions.md` and implemented in the frozen `selector.py`.

Following coordinator inspection of the v3 harness (`harness_v3.py`, `controls_v3.py`), several key generic measurement refinements were identified and resolved:
- `selector.py` and all stage-1 deliverables (`reading.md`, `access.md`, `API.md`, `implementation-errata.md`, `implementation-access.md`, `games.md`, `games.json`, `usability.md`, `games-access.md`) remain strictly **frozen and read-only**.
- All previous measurement artifacts (`harness.py`, `controls.py`, `harness_v2.py`, `controls_v2.py`, `harness_v3.py`, `controls_v3.py`, etc.) are retained byte-for-byte as historical records.
- The enhanced v4 measurement engine and verification suite are implemented in `harness_v4.py` and `controls_v4.py`.
- **Preparation Only**: No full traversal, all-start enumeration, or background computation has been launched during this preparation phase (`full_run_started: false`). Full execution remains strictly opt-in (`--full`).

---

## 2. Retention of Coordinator Diagnostic Feedback & Erratum

### Explicit Coordinator Erratum
The coordinator's diagnostic feedback from the previous turn contained an allegation that final v2 undercounted plies. The coordinator explicitly corrected this record:
> **Coordinator Erratum**: "My previous feedback alleged final v2 still undercounted plies. I inspected an in-progress version; your frozen final v2 had already added White's plies. The final v2 first smoke gives L29/P57. My allegation about its FINAL clock count was incorrect. Other v2 failure-witness/resume defects are separate. Preserve original feedback and this correction."

Both the original feedback and this correction are formally preserved. The v4 harness retains the exact mathematical plies invariant established in v2 and verified in v3:
$$P = 2L - 1$$
where $L$ is the number of White moves and $P$ is the total ply length.

---

## 3. Concrete Counterexample & Root-Relative Cache Architecture

### The Coordinator Counterexample
The coordinator provided a concrete generic counterexample script (`/work/coordinator_audit_control.py`) and failing trace (`/work/coordinator-v3-audit-control.json`).

In v3, audit event witnesses stored move paths relative to the original root of the traversal search tree (`witness_path_from_root`). When an evaluated node was memoized into the cache, its audit records retained that root's move prefix. In the counterexample:
1. `warm_root` (`8/k1K5/6R1/8/8/8/8/8 w - - 0 1`) evaluated White's move `g6h6`, Black's reply `a7a8`, reaching descendant board `k7/2K5/7R/8/8/8/8/8 w - - 0 1`.
2. At the descendant board, White played `h6a6` delivering checkmate under synthetic rule `2.R1`.
3. In v3, the cached audit event stored witness path `['g6h6', 'a7a8', 'h6a6']`.
4. When `descendant` was subsequently evaluated as a *new root*, it hit the cache, emitting the old root's witness `['g6h6', 'a7a8', 'h6a6']`.
5. Replaying `g6h6` from `descendant` failed immediately because the rook was already on `h6`, not `g6`.

### Root-Relative Architecture in v4
In `harness_v4.py`, audit records store paths strictly relative to the node that emitted or cached them:
```python
@dataclass
class AuditRecord:
    key: EventKey
    canonical_board_key: str
    quotation: str                    # Literal quotation from instructions.md
    message: str
    relative_witness: List[str]       # Move path from THIS NODE to the event position
```

- **Node-Local Events**: Events generated at the evaluated White node (such as `ONE_MOVE_VIOLATION` or `STATE_ALTERNATIVE`) have `relative_witness = []`.
- **Candidate-Level Events**: Events generated upon White's move (such as direct mate `DEEP_RED` or `CONTINUATION_MISMATCH`) have `relative_witness = [cand.move.uci()]`.
- **Upward Propagation**:
  - In `_eval_black_node`, when receiving events from child White nodes, Black prepends `b_move.uci()` to each event's relative witness: `[b_move.uci()] + rec.relative_witness`.
  - In `_eval_white_node`, when receiving events from Black reply subtrees, White prepends `cand.move.uci()` to each event's relative witness: `[cand.move.uci()] + rec.relative_witness`.
- **Cache Storage & Hits**: Cached nodes store events with `relative_witness` starting from that specific cached board. On a cache hit, events are copied directly without prepending stale ancestor moves.
- **Root Reconstruction**: At the root start position in `evaluate_start()`, `relative_witness` spans exactly from the root to the event. The harness plays `record.relative_witness` on a fresh copy of the start board, reconstructing the exact path FEN and verifying legal replay:
```python
event_b = board.copy()
for uci in record.relative_witness:
    event_b.push(chess.Move.from_uci(uci))
reconstructed_fen = event_b.fen()
```

### Verification Against Coordinator Control
Running `/work/coordinator_audit_control.py` against `MeasurementEngineV4` in `harness_v4.py` results in:
```json
{
  "passed": true,
  "synthetic_control_not_method_finding": true,
  "cache_hits_for_new_root": 1,
  "cached_event_verifications": [
    {
      "legal": true,
      "actual_fen": "k7/2K5/R7/8/8/8/8/8 b - - 1 1",
      "recorded_fen": "k7/2K5/R7/8/8/8/8/8 b - - 1 1",
      "fen_matches": true,
      "ends_in_mate": true
    }
  ]
}
```
Saved to `/work/coordinator-v4-audit-control.json` with exit code 0.

---

## 4. Context-Aware One-Move Claim Auditing (Start 3 Fix)

### Deficiency in v3
In Start 3 (`6k1/8/4R3/8/8/8/2K5/8 w - - 0 1`), White's initial playing direction is `None`. The selector evaluates Phase 2 entry, offering two direction alternatives:
1. `e6e7` under rule `2.R1` with `direction = 'rank'`
2. `e6f6` under rule `2.F1` with `direction = 'file'`

In v3, `candidates[0].rule` (`2.R1`) was evaluated against all distinct moves across the entire candidate set (`distinct_physical_moves = set(c.move for c in candidates)`). Because the set had 2 moves (`e6e7` and `e6f6`), v3 falsely accused rule `2.R1` of having 2 physical moves, recording a false-positive `ONE_MOVE_VIOLATION`.

### Resolution in v4
In `harness_v4.py`, candidates are grouped by their selecting rule:
```python
cand_groups: Dict[str, List[Candidate]] = {}
for c in candidates:
    cand_groups.setdefault(c.rule, []).append(c)

for rule_name, grp_cands in cand_groups.items():
    distinct_physical_moves = set(c.move for c in grp_cands)
    if rule_name in STARRED_RULES:
        if len(distinct_physical_moves) > 1:
            # Multi-move violation of the specific rule
            ...
        elif len(distinct_physical_moves) == 1 and len(grp_cands) > 1:
            # Single physical move with memory state alternatives
            ...
```

- Each rule is evaluated in its own selecting rule context.
- `2.R1` has 1 move (`e6e7`); `2.F1` has 1 move (`e6f6`). Neither violates the one-move claim.
- Both candidates and both physical moves are fully preserved and explored during traversal.
- Start 3 in the smoke test now reports `one_move_violations: 0`.

---

## 5. Nonterminal Continuation & Phase Auditing

The harness explicitly verifies method invariants and prescribed rule continuations on every nonterminal branch using literal quotations from `instructions.md`:

1. **Forward-Only Phases**:
   - Check: `cand.next_state.phase < state.phase` or `(cand.next_state.proceed_to_phase is not None and cand.next_state.proceed_to_phase < state.phase)`.
   - Literal Quotation: `"Phases go forward only. Once you leave or skip a phase, never return to it."`
2. **Phase 1 Exit State**:
   - Check: When leaving Phase 1 (`state.phase == 1` and `cand.next_state.proceed_to_phase == 2`), the resulting board must satisfy `selector.has_half_cage(board)`.
   - Literal Quotation: `"Exit state: a half cage."`
3. **Kept Playing Direction in Phase 2**:
   - Check: If `state.phase == 2 and state.direction is not None`, then `cand.next_state.direction == state.direction`.
   - Literal Quotation: `"Keep the chosen rank or file play."`
4. **Prescribed Rule Continuations**:
   - Rule 1.1 prescribes proceeding to Phase 2 (`"Then after any Black move, proceed to phase two."`).
   - Rules 1.0, 1.2, 1.3, 1.4 prescribe continuing with 1.1 (`"Then after any Black move, continue with 1.1."`).
   - Rules 2.R0, 2.R2, 2.R4 (non-mate), 2.R5, 2.R6 prescribe 2.R1 (`"Then after any Black move, continue with 2.R1."`).
   - Rules 2.F0, 2.F2, 2.F4 (non-mate), 2.F5, 2.F6 prescribe 2.F1 (`"Then after any Black move, continue with 2.F1."`).
5. **Fabricated Fallbacks Removed**:
   - Removed fabricated quotation fallback `DEEP_RED_OBJECTIVE`. Direct mates without explicit authorization cite the literal text of the selecting rule.

Negative unit controls in Control 21 systematically inject violations across all 4 categories, confirming that each mismatch is detected and recorded with its literal quotation and replayable relative witness.

---

## 6. Total Cache Weight Budget & Resource Bounds

To ensure strict memory predictability across all 175,168 starting positions, `MeasurementEngineV4` introduces a total cache weight budget:
- **`max_cache_size`** (default: 50,000 entries): Maximum entries retained in the LRU `OrderedDict`.
- **`max_cache_weight`** (default: 2,000,000 descendant references): Maximum total sum of stored descendant board occurrence dict sizes.
- **`max_entry_weight`** (default: 2,048 occurrences): Overlarge individual subtrees bypass cache storage safely.
- **`total_cache_weight` Counter**: Maintained with exact arithmetic upon every cache insertion, eviction, and clearing.
- **LRU Weight Eviction**: When either `len(cache) >= max_cache_size` or `total_cache_weight + entry_weight > max_cache_weight`, oldest entries are popped and `total_cache_weight` decremented accordingly.
- **Peak RSS Measurement**: Measured using standard Linux `resource.getrusage(resource.RUSAGE_SELF).ru_maxrss` and reported in MB.
- **Projected Memory**: Bounded to approximately **100–250 MB**, well within the coordinator's 5.5 GiB ceiling.

---

## 7. Resumability & Cryptographic Source Identity Validation

The full-run traversal engine implements hardened resumption safety:
1. **Metadata Header**: Upon creating a fresh `measurement_progress.jsonl`, a metadata header line is written:
   ```json
   {
     "type": "METADATA_HEADER",
     "harness_version": "v4",
     "source_hashes": {
       "instructions.md": "...",
       "selector.py": "...",
       "harness_v4.py": "...",
       "controls_v4.py": "..."
     },
     "created_at": "..."
   }
   ```
2. **Cryptographic Validation**: When resuming from an existing progress file, the first line is verified. If the recorded source hashes do not match the current source hashes, resumption is immediately refused with a descriptive `ValueError`.
3. **Control 23**: Explicitly tests this protection using a temporary progress file with tampered source hashes, verifying that resumption safely aborts.

---

## 8. Verification Control Suite (`controls_v4.py`)

All 23 comprehensive unit controls pass cleanly:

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
| **Control 13** | Physical vs State Alternatives Separation | Distinct moves (`ONE_MOVE`) vs state alternatives (`STATE_ALT`) | **PASSED** |
| **Control 14** | Cache Enabled vs Disabled Equality | Semantic and audit equality between cache on and cache off | **PASSED** |
| **Control 15** | Lean LRU Cache Eviction & Overlarge Bypass | Bounded LRU eviction and overlarge entry bypass | **PASSED** |
| **Control 16** | Audit Memory Distinctness | Distinct method memories produce distinct `EventKey` records | **PASSED** |
| **Control 17** | Resumption State Accumulator Integrity | Deserializes previous successes, failures, and sums accurately | **PASSED** |
| **Control 18** | Worst-Case Defense & Longest Witness | Black maximizes White's plies; full 23-ply witness verified | **PASSED** |
| **Control 19** | Root-Relative Audit Cache Hit & Replay | Warmed cache events replay legally from new root without old prefix | **PASSED** |
| **Control 20** | Context-Aware Candidate Grouping (Start 3) | Direction alternatives evaluate without one-move false positive | **PASSED** |
| **Control 21** | Nonterminal Continuation & Phase Mismatches | Negative controls detect reverted phase, broken cage, wrong rule | **PASSED** |
| **Control 22** | Total Cache Weight Budget & Eviction | `total_cache_weight` tracked exactly and bounded under eviction | **PASSED** |
| **Control 23** | Resumption Header Cryptographic Validation | Refuses resumption when existing progress file has mismatched hashes | **PASSED** |

---

## 9. Bounded Smoke Test Results (5 Method Starts)

Executed via `python3 /work/harness_v4.py --smoke`:

| # | Starting FEN | Domain Context | Outcome | $L$ (Moves) | $P$ (Plies) | Deep Red | Continuations | One-Move Violations | Gaps | Witness Verified |
| :- | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 | `8/8/8/4k3/8/8/8/R3K3 w - - 0 1` | Rank 4 cage | **SUCCESS** | 29 | 57 | 0 | 0 | 0 | 0 | **True** |
| 2 | `8/8/8/8/8/8/3R4/k1K5 w - - 0 1` | Rank 2 cage | **SUCCESS** | 11 | 21 | 0 | 0 | 0 | 0 | **True** |
| 3 | `6k1/8/4R3/8/8/8/2K5/8 w - - 0 1` | Rank 6 cage | **SUCCESS** | 16 | 31 | 0 | 0 | **0** | 0 | **True** |
| 4 | `1k6/7R/2K5/8/8/8/8/8 w - - 0 1` | Corner mate | **SUCCESS** | 3 | 5 | 0 | 0 | 0 | 0 | **True** |
| 5 | `8/8/8/8/k5K1/8/8/2R5 w - - 0 1` | File cage | **SUCCESS** | 12 | 23 | 0 | 0 | 0 | 0 | **True** |

All 5 starts legally terminate in checkmate, satisfy $P = 2L - 1$, and pass strict move-by-move replay verification. Start 3 correctly reports 0 one-move claim violations.
