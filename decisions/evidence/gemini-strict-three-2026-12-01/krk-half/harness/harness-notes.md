# Measurement Harness Design, Assumptions, and Control Coverage (`harness-notes.md`)

## 1. Frozen Identities (SHA-256) Prior to Full Measurement

### Supplied Inputs and Frozen Stage-1 Artifacts
- `instructions.md`: `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c`
- `prompt.md`: `bcd74f9c65a077d5638b3132658fa28583a3c8ae4d845ef2567855de775e84c7`
- `02-measure.md`: `58c8c97fb696ebdc00577b4ab8bc744f2dd6c9eaf51994b1150164a59764f1df`
- `reading.md`: `815b4092ce727dd7c3262b104bae4115c13e8d323d3c4d56dc004070611e7f01`
- `selector.py`: `a3dfb5cda226470862b0e341d2347bf7439a08eed56f55bb9171ac89ee3f0f9c`
- `games.md`: `067260af528bc9c27978004c3912fb242543f7b91c1ccc13f12dd20fadd56c0c`
- `usability.md`: `679a05e17090eea9ef04dde37445190bb9da961326889859e8ec1093fcc1888c`
- `access.md`: `947f9ed92b7d82e85c9c9e225ded63bedc117d3c4984636a7bbd6a52457b46d9`

### Stage-2 Measurement Harness Files (Outside `/work/blind-results/`)
- [measure_harness.py](file:///work/measure_harness.py): `5206401bce79f0e7e79933e1f8f4f16b6f764b48f7c86236111de7ca6422a651`
- [test_controls.py](file:///work/test_controls.py): `5be74c8a82a3739c6aef5f3d72861535929f00ab64c7386d125185a1021d51ba`
- [run-controls.sh](file:///work/run-controls.sh): `81347301b6c59e3ced329ccbef386c23cebd4d699ee42666465d552356409c48`
- [run-measure.sh](file:///work/run-measure.sh): `a7d2556434e50dadf06886cdf81babff3eb8d450162e7d909b9bee230af87a5a`

---

## 2. Commands and Output Layout

- **Bounded controls (already executed, exit status `0`, writes only to a temporary `/tmp` directory and cleans up):**
  ```bash
  cd /work && ./run-controls.sh
  ```
- **Full-domain measurement (NOT executed yet; ready for offline execution after Git freeze):**
  ```bash
  cd /work && ./run-measure.sh
  ```
- **Artifacts produced by `./run-measure.sh`:**
  - `/work/blind-results/frozen-hashes.sha256` — Pre-run SHA-256 manifest of inputs, frozen selector, and harness scripts.
  - `/work/blind-results/run.log` — Timestamped stdout/stderr progress log.
  - `/work/blind-results/exit-status.txt` — Start UTC, completion UTC, and integer exit status.
  - `/work/blind-results/checkpoint-white-evals.pkl` — Atomic periodic checkpoint (`--checkpoint-every 50000`, resumable via `--resume`).
  - `/work/blind-results/measurement-summary.json` — Exact counts, sums, denominators, cohort statistics, failure category counts, 2nd/3rd occurrence diagnostics, `DEEP RED` / `(*)` / `InstructionGap` counts, rule-edge usage counts, and SHA-256 hashes.
  - `/work/blind-results/per-start.tsv` — Per-start row (`start_idx`, `fen`, `initial_rules`, `chess_success`, `L_white_moves`, `max_noncapture_plies`, `failure_types`, `deep_red`, `one_move_violation`, `instruction_gap`, `second_board_occurrence`).
  - `/work/blind-results/witnesses.json` and `/work/blind-results/longest-witness.pgn` — Rule-annotated PGN and step-by-step witness lines (longest mating line, plus priority failure/loop/mismatch witnesses with verbatim quotations from `instructions.md` whenever present).
  - `/work/blind-results/graph-memories.tsv`, `/work/blind-results/graph-nodes.tsv.gz`, `/work/blind-results/graph-edges.tsv.gz` — Complete reachable state-memory graph export sufficient to reconstruct or independently audit every reachable node, `MethodMemory`, rule label, and move transition.
  - `/work/measurement.md` — Formatted Markdown summary report following [02-measure.md](file:///work/02-measure.md#L55-L77).

---

## 3. Algorithmic Design, Memory Bound, and Assumptions

1. **Bounded RAM via Compact CSR Encoding (`< 7 GiB` host budget):**
   - No `chess.Board` instances or path histories are retained in the graph.
   - Each KRK board `(turn, wk, wr, bk)` is packed into a single 20-bit integer (`wr = 64` for rook-captured sink): `(turn << 19) | (wk << 13) | (wr << 6) | bk`.
   - Each graph node `(bkey, mem_id)` and directed edge `(dst_node_id, move_u16, rule_id, eflags)` is stored in C-backed `array('I'/'H'/'B')` Compressed Sparse Row (CSR) arrays. Temporary evaluation caches are cleared immediately once BFS graph expansion finishes. Even at ~1.5M nodes and ~5M edges, CSR storage is `< 100 MiB`.

2. **Independent Start Enumeration:**
   - Iterates over all $64 \times 63 \times 62 = 249,984$ ordered triples of distinct squares `(wk, wr, bk)` with White to move, no castling rights, no en-passant square, and `halfmove_clock = 0`, retaining every position where `python-chess` `board.is_valid()` holds (non-adjacent kings and Black's king not already in check).

3. **Cycle Detection vs. Cross-Memory Board Repetition (2nd vs. 3rd Occurrence on Both Turns):**
   - **Cycles (`FAIL_CYCLE`):** Iterative Tarjan SCC (`find_cycle_sccs`) identifies all vertices in non-trivial SCCs (`|SCC| >= 2` or self-loop). Reverse BFS marks every ancestor `can_reach_cycle[u] = 1`. Any start reaching a cycle has non-terminating play, threefold repetition, and 50-move failure.
   - **Cross-Memory Board Repetition on Acyclic Subgraph (`G_DAG`):** Removing cycle-reaching nodes yields a strict DAG `G_DAG` in which every edge corresponds to a permitted White move or legal Black reply. Grouping `G_DAG` vertices by packed `(turn, wk, wr, bk)` (`node_bkey`, which separates White-to-move from Black-to-move) identifies boards reachable under multiple `MethodMemory` values.
     - Necessary filter: $v_i \leadsto v_j$ ($v_i \ne v_j$) in `G_DAG` requires `topo_rank[v_i] < topo_rank[v_j]` and `max_noncapture_plies[v_i] > max_noncapture_plies[v_j]` (because only the terminal sink `ROOK_LOST` has 0 non-capture ply increment).
     - Exact reachability: Batched 2048-bit reverse-topological bitmask propagation computes exact reachability $v_i \Rightarrow v_j$ for all surviving multi-memory pairs on **both** turns.
     - **2nd occurrence (`v_i => v_j`):** Tracked diagnostically (`second_board_occurrence_audit`), **not** treated as a chess failure when no 3rd occurrence or other failure occurs.
     - **3rd occurrence (`v_i => v_j => v_k`):** Treated as a **claimable threefold repetition draw (`FAIL_THREEFOLD_REP`)**, failing every ancestor start. Note: Because every legal Black reply is in `G`, if Black on turn could claim threefold repetition by intending a legal move reaching a 3rd White-turn board occurrence, that move is itself an edge in `G` reaching that 3rd White-turn occurrence; and if a Black-turn board occurs 3 times, `G` directly contains the 3 Black-turn nodes. (Assumption noted: White does not voluntarily claim a threefold draw via an *uninstructed* chess move outside `selector.py`'s permitted candidates; Black is the draw-seeking opponent.)

4. **Exact Fifty-Move Rule (`halfmove_clock` and 50-White-Move Bound):**
   - In KRK there are no pawns, and the only possible capture is Black capturing White's rook (`TERM_ROOK_LOST`, already an immediate failure). Every other move increments `halfmove_clock` by `+1`.
   - Bottom-up DP on `G_DAG` computes `max_noncapture_plies[u]` (`+0` on `TERM_ROOK_LOST` capture edges, `+1` on all other edges).
   - Checkmate in $W \le 50$ White moves takes $2W - 1 \le 99$ plies (`halfmove_clock <= 99 < 100`), satisfying both FIDE's 50-move rule and `instructions.md`'s `"within 50 White moves"` claim. Any non-mating continuation through Black's 50th move reaches `100` non-capture plies (`halfmove_clock == 100`), triggering `FAIL_FIFTY_MOVE`.

5. **Ancestor Propagation Across Shared/Cached Subgraphs:**
   - Every failure type (`FAIL_GAP`, `FAIL_ILLEGAL_MOVE`, `FAIL_STALEMATE`, `FAIL_ROOK_LOST`, `FAIL_CYCLE`, `FAIL_THREEFOLD_REP`), every `DEEP RED` continuation/termination mismatch edge, every `(*)` one-move claim violation (0 moves or $>1$ moves), and every `InstructionGap` node is propagated via exact reverse BFS (`reverse_bfs` over `ReverseCSR`) to **every** ancestor start node, even when shared subgraphs were evaluated only once.
   - `all_starts_max_L` and `all_starts_mean_L` are populated **only** when `exhaustive_domain == True` and `failed_starts_union == 0`; otherwise they are left `None` (`Undefined`), with `universally_successful_starts` reported separately with its explicit denominator.

---

## 4. Control Suite Coverage (`test_controls.py` / `./run-controls.sh`)

All 6 bounded controls passed (`CONTROLS_EXIT_STATUS=0`):

| Control | Scenario Tested | Key Assertions Verified |
| :--- | :--- | :--- |
| **Control 1** | Real frozen `selector.py` on 3 diverse starts (`Phase 0`, `Phase 1 -> 2`, `Phase 2` tied direction), CLI `--checkpoint-every 10` + `--resume`, graph/PGN/TSV export | `3/3` cohort wins, `0` gaps/red/`(*)` violations, `all_starts_max_L is None` (since non-exhaustive), checkpoint reload logged, gzipped graph files valid. |
| **Control 2** | Tied White choice (`Rc8#` mate vs. `Rb7` stalemate) and rook-losing check (`Ra7+` -> `Kxa7`) | Winning branch does **not** hide failing branch (`0/2` successes, `stalemate` = 1, `loss_of_rook` = 1, `DEEP RED` stalemate mismatch = 1). |
| **Control 3** | Exact `(turn, board, MethodMemory)` cycle (`Rh1 <-> Rh2` with `Ke8 <-> Kd8`) | Iterative Tarjan SCC terminates, flags `cycle`, `threefold_repetition`, and `fifty_move`, and emits concrete loop witness with repeated FEN + memory. |
| **Control 4a** | Exact **2nd** board occurrence on both White & Black turns across distinct memories (`INITIAL -> M2`, `M1 -> M3`), followed by checkmate | Distinguished from threefold repetition: `chess_success == 1`, `claimable_threefold_repetition == 0`, `starts_with_second_occurrence_only_and_winning == 1`. |
| **Control 4b** | Exact **3rd** board occurrence on **White's** turn across 3 distinct memories (`INITIAL -> M2 -> M4`) in a cycle-free DAG ending in checkmate | `state_memory_cycle == 0`, `dag_rep3_seed_nodes_white == 1`, `claimable_threefold_repetition == 1`, `chess_success == 0`. |
| **Control 4c** | Exact **3rd** board occurrence on **Black's** turn (`M1 -> M3 -> M5`) in a cycle-free DAG where **no** White-turn board occurs $> 2$ times | Catches Black-turn-only threefold repetition (`dag_rep3_seed_nodes_white == 0`, `dag_rep3_seed_nodes_black == 1`, `claimable_threefold_repetition == 1`). |
| **Control 5** | Exact fifty-move boundary on forced 1-branch non-repeating games: `L = 50` (`99` plies) vs. `L = 51` (`101` plies) | `L = 50` passes (`max_L = 50`, `fifty_move = 0`); `L = 51` fails (`fifty_move = 1`, `threefold = 0`, `all_starts_max_L is None`). |
| **Control 6** | Two distinct starts `S1` and `S2` converging on a single cached node `U` (evaluated once) containing `(*)` 2-move violation + `DEEP RED` unexpected mate (6a) or `InstructionGap("2.R6")` (6b) | `U` evaluated once (`u_calls == 1`), yet findings propagate to **both** `S1` and `S2` (`affected_starts == 2` for `DEEP RED`, `(*)`, and `InstructionGap`). |
