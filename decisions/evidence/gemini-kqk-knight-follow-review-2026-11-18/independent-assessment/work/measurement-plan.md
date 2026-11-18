# Measurement Plan and Pre-Freeze Verification (`measurement.py`)

> **Checkpoint status:** Controls and bounded smoke checks are complete and passing. Full-domain enumeration (`--full`) has **NOT** been executed yet; stopping here so the coordinator can freeze the exact source files in Git before full execution.

---

## 1. Frozen File & Harness SHA-256 Hashes

| File | Role | SHA-256 |
| --- | --- | --- |
| `/work/instructions.md` | Frozen method instructions | `2ea62c89c2d09ba20f6d9a97261889f044f5a9f5a0dd2e3fe361b2f9a6e978d9` |
| `/work/reading.md` | Frozen initial reading | `f9300a1d60868250daa4e6deaf44da0ea92d4d517b113f62c03141ac497f9009` |
| `/work/knight_follow.py` | Frozen independent selector (unchanged) | `eb56339d54f60cba8792f724d44cbbdf5fb64ec864bf34b31ea7a4660897c483` |
| `/work/measurement.py` | Measurement harness | `dda73b1d7ea5176948275e50218c036ba990e7ca4a77755428f2bb2b1ed1e0f1` |
| `/work/test_measurement_controls.py` | Harness control suite | `bab18a6e2afb15329c044619e5f900684861041051c4a6e740d54150f0262722` |
| `/work/check_games.py` | First-stage game checker (unchanged) | `736b9361a24701fd5820f6d94950a237e670b02ebcf1d71f42c4966d2e15670fc` |

---

## 2. Independent Derivation of the Legal Starting Domain

Every legal KQK position with White to move, halfmove clock 0, no castling rights, and no en-passant square consists of an ordered triple of distinct squares `(WK, WQ, BK)` such that:
1. `WK` and `BK` are not adjacent (`max(|Δf|, |Δr|) > 1`).
2. `BK` is not attacked by `WQ` along an unobstructed rank, file, or diagonal (accounting for `WK` blocking rays between `WQ` and `BK`).

Exact count (verified independently by `count_legal_kqk_starts_formula()` in `/work/measurement.py`):
- Ordered triples of distinct squares: `64 × 63 × 62 = 249,984`
- Adjacent `(WK, BK)` pairs: `4×3 (corners) + 24×5 (edges) + 36×8 (interior) = 12 + 120 + 288 = 420` pairs → `420 × 62 = 26,040` excluded triples.
- Non-adjacent `(WK, BK)` pairs: `64 × 63 - 420 = 3,612`.
- Excluded `(WK, WQ, BK)` triples where `WQ` gives check to `BK` (excluding squares screened by `WK`): `79,436`.
- **Exact legal KQK White-to-move starts:** `249,984 - 26,040 - 79,436 = 144,508`.

---

## 3. Graph Algorithm Correctness and Completeness

`/work/measurement.py` calls the frozen `knight_follow.select_moves` and `knight_follow.next_memory_after_black` directly on an explicit bipartite state graph `G = (V_W ∪ V_B, E)`:

1. **Full branch & memory fidelity:**
   - White-to-move nodes `V_W` are keyed by `(WHITE, board_key, MethodMemory)` and expand **every** legal candidate returned by `select_moves` (never pruning tied choices or starred rules).
   - Black-to-move nodes `V_B` are keyed by `(BLACK, board_key, candidate.successor_memory)` and expand **every** legal Black reply, calling `next_memory_after_black` for each reply (handling Rule `1.2`'s post-Black-reply branch `phase:2` vs. `rule:1.1`).
   - Terminal outcomes (`mate`, `stalemate`, `queen_loss`, `non_mate_4_2`, `error_terminal`) are stored directly as terminal edge markers (`dst_nid = -1`).

2. **Exact cycle & non-termination detection (`O(|V| + |E|)`):**
   - Iterative Tarjan SCC over `G` identifies every node belonging to a cycle (SCC size `> 1` or self-loop), regardless of turn.
   - Reverse BFS over `rev_adj` marks every node that can reach a cycle as `cycle_non_terminating`, `threefold_repetition`, and `fifty_move_draw`, and retains shortest-prefix witness pointers.

3. **Exact threefold board-history repetition across BOTH turns and distinct method memories:**
   - Let `G_dag` be the induced acyclic subgraph on nodes that cannot reach a cycle in `G`.
   - Because every node `v ∈ G_dag` can be visited at most once on any path, a board position `(board_key, turn)` occurs 3 times on a path in `G_dag` **if and only if** there exist 3 distinct non-terminal nodes `v_1, v_2, v_3 ∈ G_dag` sharing `(board_key, turn)` (hence 3 distinct method memories) with directed paths `v_1 ->+ v_2` and `v_2 ->+ v_3` in `G_dag`.
   - Using bottom-up `max_plies_to_end` on `G_dag`, any path `v_a ->+ v_b` between same-turn nodes satisfies `max_plies_to_end[v_a] >= max_plies_to_end[v_b] + 2` and `topo_idx[v_a] < topo_idx[v_b]`. This exact pruning eliminates impossible chains in `O(k)` per board group and verifies every surviving pair via pruned reachability.
   - A second occurrence (twofold repeat) or branching into two unreachable occurrences (`v_1 ->+ v_2` and `v_1 ->+ v_3` with no `v_2 ->+ v_3`) is **not** flagged.
   - Every triggering `v_1` is propagated backward over full `rev_adj` to every affected root start, with a full `python-chess`-replayed witness verifying `board.is_repetition(3) == True`.

4. **Exact 50-move accounting on both turns:**
   - In KQK without queen loss (and no pawns), every edge in `G_dag` increments `halfmove_clock` by 1.
   - Bottom-up DP computes exact `max_plies_to_end[u]` (maximum plies from `u` to any non-terminal position in `G_dag`; terminal mate/stalemate moves add 0 non-terminal plies).
   - Start `s` with initial `halfmove_clock = h0` triggers `fifty_move_draw` iff `s` can reach a cycle OR `h0 + max_plies_to_end[s] >= 100`. Thus checkmate on White's 50th move from `h0 = 0` (`max_nonterminal_halfmove = 98`, mate at ply 99) succeeds, whereas a 51-White-move line reaches non-terminal `halfmove = 100` after Black's 50th reply and fails.

5. **Complete audit-flag propagation through shared/cached subgraphs:**
   - Every local failure (`instruction_gap`, `stalemate`, `queen_loss`, `non_mate_on_4_2`, `error_terminal_other`) and every audit diagnostic (`deep_red_terminal_mismatch`, `deep_red_non_mate_on_4_2`, `deep_red_exit_state_mismatch`, `uniqueness_claim_violation`, `note_claim_violation`, `instruction_gap_audit`, `invariant_anomaly`) is propagated backward via reverse BFS over the **full** graph `G`, guaranteeing every ancestor root that reaches a cached flagged node is counted and receives a replayable witness.
   - Chess-outcome statistics and DEEP RED / `(*)` / instruction-gap audit counts are tracked and reported separately.
   - If any start fails or `exhaustive_domain` is False, `all_start_max_L` and `all_start_mean_L` are explicitly left `None` (`undefined`), while the universally successful cohort reports exact `max_L`, integer `sum_L`, and exact rational `sum_L / count`.

---

## 4. Controls and Bounded Smoke Verification (Executed)

### Control Suite (`/work/test_measurement_controls.py` → `/work/controls.log`)
- **Command:** `python3 /work/test_measurement_controls.py > /work/controls.log`
- **Exit status:** `0` — **10/10 controls passed**:
  1. `control_01_success_real_selector`: real `knight_follow.select_moves`, exact `L(s)`, undefined all-start stats on incomplete run.
  2. `control_02_failing_choice_not_hidden_by_mate`: tied mate + stalemate; verifies failure is not hidden and witness ends in stalemate.
  3. `control_03_queen_loss_and_instruction_gap`: queen capture + real `rule:3.1` `INSTRUCTION_GAP`.
  4. `control_04_cycle_in_memory_state`: 2-ply cycle in `(board, memory)` triggers cycle + threefold + 50-move with replayable 3-fold witness.
  5. `control_05_twofold_vs_threefold_white_turn_distinct_memories`: acyclic DAG; White-turn 2-fold succeeds (`L=3`), White-turn 3-fold across 3 distinct memories fails with `cycle=0`, `threefold=1`, `repeated_turn=White`, `is_repetition(3)=True`.
  6. `control_06_twofold_vs_threefold_black_turn_distinct_memories`: acyclic DAG with zero White-turn 3-folds; Black-turn 2-fold succeeds, Black-turn 3-fold across 3 distinct memories fails with `cycle=0`, `threefold=1`, `repeated_turn=Black`, `is_repetition(3)=True`.
  7. `control_07_branching_twofold_not_false_threefold`: 3 DAG nodes on same board (`v1->v2`, `v1->v3`, no `v2->v3`) is NOT falsely flagged as threefold.
  8. `control_08_cached_ancestor_audit_propagation`: 2 distinct starts converging on 1 cached node propagate `DEEP_RED_TERMINAL_MISMATCH` (separated from chess success) and real `3.1 (*)` `UNIQUENESS_CLAIM_VIOLATION` to both starts (`audit_start_counts=2`, `audit_position_counts=1`).
  9. `control_09_boundary_halfmove_counts`: verifies exact boundaries `h0=99` mate-in-1 (pass), `h0=99` non-mate move 1 -> Black turn `100` (fail), `h0=98` mate-in-1 (pass) vs. mate-in-2 -> White turn `100` (fail), `h0=0` 50-White-move chain (pass, `L=50`) vs. 51-White-move chain (fail at `halfmove=100`).
  10. `control_10_all_start_undefined_when_failing_even_if_exhaustive`: verifies `all_start_max_L=None` and `all_start_mean_L=None` when any start fails even with `exhaustive_domain=True`.

### Bounded Smoke Run (`/work/smoke.log`, `/work/smoke-summary.json`, `/work/smoke-per-start.csv`)
- **Command:** `python3 /work/measurement.py --limit 100 --stride 1500 --progress-every 2000 --output-json /work/smoke-summary.json --per-start-csv /work/smoke-per-start.csv > /work/smoke.log`
- **Exit status:** `0` (`97` spread starts examined; `exhaustive=False`, `all_max_L=None`).
- **Observed graph & timing:** `V = 18,065` (`W = 12,113`, `B = 5,952`), `E = 27,161`, built in `5.84s` (`~2,070` White nodes/sec); SCC/DP/repetition finished in `< 0.1s`; `97/97` succeeded (`cohort_max_L = 30`, `cohort_sum_L = 1420`, `0` failures, `0` audits).

---

## 5. Runtime and Memory Estimate for Full Exhaustive Run

- **Domain size:** `144,508` legal KQK White-to-move starts.
- **Estimated reachable graph size:**
  - Every start creates a `(board, phase:1)` node (`144,508` White nodes), plus reachable post-move memories (`rule:1.1`, `phase:2`, `phase:3`, `rule:3.1`, `rule:4.1`), yielding an estimated `250,000–450,000` White nodes, `150,000–350,000` Black nodes (`V ≈ 400k–800k`), and `E ≈ 1.0M–2.5M` edges.
- **Estimated wall-clock time:** At the observed `~2,070` White nodes/sec (calling frozen `knight_follow.select_moves` directly), full graph construction is estimated at **~2 to 4 minutes**; SCC + DP + exact repetition + CSV/JSON/MD output is estimated at **< 15 seconds**.
- **Estimated peak RAM:** Roughly **0.5–1.5 GB** in Python 3.14 (compact integer board keys, integer node IDs, and flat adjacency lists).

---

## 6. Exact Commands for Post-Freeze Execution

1. **Re-verify harness controls:**
   ```bash
   python3 /work/test_measurement_controls.py > /work/controls.log
   ```
2. **Run the complete exhaustive measurement (after source freeze):**
   ```bash
   python3 /work/measurement.py --full --progress-every 10000 \
     --output-json /work/measurement-summary.json \
     --per-start-csv /work/measurement-per-start.csv \
     --output-md /work/measurement.md \
     2>&1 | tee /work/measurement.log
   ```
