# Measurement Harness Plan, Controls, and Run Specification

> Status: Harness source frozen and verified with 11 passing positive/negative controls under a 6 GiB virtual address-space limit (`ulimit -v 6291456`). **No full-domain run has been launched yet.** Controls verify the measurement harness only and do not establish any claim about the KRK quarter-board method over all starting positions.

---

## 1. Frozen File Identities (SHA-256)

Recorded before any full-domain execution:

| File | Role | SHA-256 |
| --- | --- | --- |
| [instructions.md](file:///work/instructions.md) | Supplied method instructions (unchanged) | `f7ad8b6a63afa682c2b9ea5a4dd536a881d395e58f4de4cccc4f45de618c95ff` |
| [prompt.md](file:///work/prompt.md) | Stage-1 prompt (unchanged) | `6922b10c40bffc8dcaa8bfdae47ef19c3595f88b384ace4ea13166f19551661e` |
| [02-measure.md](file:///work/02-measure.md) | Stage-2 measurement prompt (unchanged) | `c4fd389bb17b552310e4b011b7a906568bccb49c4fedc9c62394c0fb0e225ba5` |
| [reading.md](file:///work/reading.md) | Frozen Stage-1 literal reading (unchanged) | `3493d07600a346365c81c72d1e109b1789b06c7f20bf2481ff645ce18c0ac075` |
| [reading-addendum.md](file:///work/reading-addendum.md) | Frozen Stage-1 addendum (unchanged) | `bee9155d8863bce60f87b9f3381ad5295efee8377a2d6b6b981b6c3ad48fa840` |
| [krk_quarter_board.py](file:///work/krk_quarter_board.py) | Frozen Stage-1 method selector (unchanged) | `5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d` |
| [measure_krk.py](file:///work/measure_krk.py) | Generic exhaustive measurement harness | `70b166f2f7995c99f3d20ae428b14b12b9dc247ecb4d60cda12300c33185f759` |
| [test_measure_controls.py](file:///work/test_measure_controls.py) | Positive & negative control suite | `fb5caa6bc01ba205be9285ccb64ddf35dbe547eb2c3cd2634cc4d630382d4ec7` |

No defect was found in the frozen selector `krk_quarter_board.py`; it is imported and called verbatim without modification.

---

## 2. Independent Legal Starting Position Count Derivation

Domain: every legal chess position with exactly White's king (`WK`), White's rook (`WR`), Black's king (`BK`), White to move, halfmove clock 0, no castling rights, and no en-passant square.

For every ordered pair `(WK, BK)` with `king_distance(WK, BK) >= 2`:
- There are `62` squares not occupied by `WK` or `BK`.
- On White's turn, `BK` cannot be in check, so `WR` cannot attack `BK`:
  - **Case A (`WK` shares neither `BK`'s file nor `BK`'s rank):** All `14` squares on `BK`'s rank and file (excluding `BK`) attack `BK` unblocked. The remaining `49` off-line squares include `WK`, leaving **`48`** legal squares for `WR`.
  - **Case B (`WK` shares `BK`'s file, `wf == bf`):** The `7` squares on `BK`'s rank are illegal; the `49` off-line squares are all legal (since `WK` is on `BK`'s file, not off-line). On the shared file, squares strictly behind `WK` relative to `BK` are shielded by `WK` and therefore legal (`wrk` squares if `wrk < br`, else `7 - wrk` squares). Total: **`49 + shielded`**.
  - **Case C (`WK` shares `BK`'s rank, `wrk == br`):** Symmetrically **`49 + shielded`** (`wf` if `wf < bf`, else `7 - wf`).

Summing over all `64 × 64` pairs `(WK, BK)` with `king_distance >= 2` yields **exact count = `175,168` legal KRK White-to-move starts**.
- Verified by Control 0 in [test_measure_controls.py](file:///work/test_measure_controls.py):
  - Analytical sum: **`175,168`**
  - Direct enumeration (`measure_krk.enumerate_legal_krk_starts()`): **`175,168`**
  - Cross-check against `chess.Board.is_valid()` on 2,000 deterministic triples (both legal and illegal): **2,000 / 2,000 exact matches**.

---

## 3. Single Full-Run Command (Coordinator Execution Under 6 GiB Limit)

```bash
python3 /work/measure_krk.py --mode full --summary /work/measurement-summary.json --per-start-jsonl /work/per-start-records.jsonl --log /work/measurement-progress.log --progress-every 2000 --max-trans-cache 400000 --max-memo-cache 900000
```

Outputs produced by this single command:
1. **Original stdout & preserved progress log:** `/work/measurement-progress.log` (identically echoed to stdout and flushed every 2,000 starts with elapsed time, rate, succeeding/failing counts, current `maxL`, DEEP RED / `(*)` / gap counts, cache sizes/evictions, and peak RSS in MiB).
2. **Incremental per-start JSONL:** `/work/per-start-records.jsonl` — one JSON record per start (`fen`, `succeeds_all_branches`, `L`, `all_mates_authorized`, `failures`, `audits`, `audit_rules`), flushed every 2,000 starts.
3. **Machine-readable summary + complete reproducible witnesses:** `/work/measurement-summary.json` — includes command, start/end UTC timestamps, elapsed seconds, peak RSS, exit status, SHA-256 hashes, exact integer `sum_L`, exact integer denominator, exact rational and decimal means (`all_start_max_L` and `all_start_mean_L_*` forced to `null` whenever any start fails or the run is incomplete), overlapping failure counts by category, separate instruction-audit counts by category/rule/exit-phase, explicit draw-check completeness flags, cache telemetry, and complete witnesses (FEN, PGN with selecting rules, method state, and instruction quotation) for one global longest mating line plus every observed failure category and `(audit_category, rule_id)`.

---

## 4. Harness Architecture and Soundness Guarantees

### Exact Exploration
- **Node identity:** `(wk, wr, bk, canonical_method_state)` packed as a single integer via state interning (`left_phase` stripped after exit-state audit so identical decision states share graph nodes).
- **All White variants & all Black replies:** `get_transitions` iterates over every `CandidateMove` returned by `evaluate_white_turn` without deduplicating by UCI move (so identical UCI moves with distinct continuations/next memories are explored separately) and over every legal move in `board.legal_moves` for Black.
- **No short-circuiting:** Every permitted branch is explored so a failing branch can never be hidden by a succeeding choice, and all audit events across both failing and succeeding branches are preserved.

### Exact Board-History Repetition, Cycles, and 50-Move Rule
- **Board history (`board_depths`):** Tracks actual board keys `(wk, wr, bk, turn)` (exact FIDE repetition key under no castling/en-passant) on **both** White's and Black's turns across arbitrary distinct method states.
  - 2nd occurrence on either turn: **allowed** (not a draw).
  - 3rd occurrence on White's turn (`len(prev) >= 2`): **claimable threefold failure (`threefold_repetition_white`)**.
  - 3rd occurrence on Black's turn (`len(prev) >= 2`): **claimable threefold failure (`threefold_repetition_black`)**.
- **State cycles (`on_stack`):** Revisiting an active `(board, method_state)` on the recursion stack records `state_cycle` without hanging.
- **Fifty-move rule:** Tracks exact `halfmove_clock` (`hmc`). A checkmate delivered on White's 50th move (`hmc == 99`) succeeds; reaching `hmc >= 100` on White's turn (after 50 White moves and 50 Black replies without mate) or on Black's turn without checkmate/stalemate records `fifty_move_draw`.

### Sound Shared-State Caching & Memory-Bounded LRU Eviction
- A node's `SubgraphSummary` is inserted into `_memo_cache` **only if**:
  1. `min_external_ply >= entry_ply` (computed from the earliest stack ply of any board-history overlap or stack cycle encountered inside the subgraph — guaranteeing complete independence from the caller's prefix and stack),
  2. `is_cycle_free == True`, and
  3. `no_50_cutoff == True`.
- A cached `SubgraphSummary` `m` is reused at `(node_key, hmc, board_depths)` **only if**:
  1. `node_key` is not on `on_stack` and its White board has 0 prior occurrences in `board_depths`,
  2. `hmc + m.max_plies_any < fifty_move_ply_limit` (exact to the half-move!), and
  3. `_prefix_disjoint(board_depths, m)` is `True` — verified via separate White-turn piece bitmasks (`w_wk_mask`, `w_wr_mask`, `w_bk_mask`), Black-turn piece bitmasks (`b_wk_mask`, `b_wr_mask`, `b_bk_mask`), and a 4096-bit 3-hash avalanche Bloom filter over exact `(wk, wr, bk, turn)` keys.
- Whenever any of (1)–(3) fails (real overlap, rare Bloom false positive, 50-move boundary, or cache eviction), the harness falls back directly to exact path DFS.
- **Audit propagation:** Every cached `SubgraphSummary` stores `failure_flags`, `audit_flags`, `all_mates_authorized`, `audit_rule_pairs`, and `exit_mismatch_phases`, merging them into every ancestor that reuses the cache entry.
- **Memory budget (6 GiB Ubuntu `RLIMIT_AS`):** Both `_trans_cache` (`max=400,000`) and `_memo_cache` (`max=900,000`) use `OrderedDict` LRU eviction. Measured growth on 26 varied starts was ~4.6 MiB for ~2,340 cached nodes (~2 KiB per node combined); at full cap, projected cache memory is ~1.5–2.0 GiB (well below 6 GiB), and LRU eviction preserves exact results.
- **Witness extraction:** Uses an exact `_dfs`-guided O(depth) walk (no blind exponential backtracking), remaining fast even after aggressive cache eviction.

---

## 5. Passing Positive and Negative Controls (Actual Harness Runs)

Executed via `ulimit -v 6291456 && python3 /work/test_measure_controls.py` (full verbatim log saved in [controls-output.log](file:///work/controls-output.log); exit status `0`; elapsed ~6s; peak RSS ~131 MiB). Every control plugs directly into the real `ExhaustiveHarness` / `run_sweep` engine:

| Control | What It Verifies in `measure_krk.py` | Observed Result | Limitations |
| --- | --- | --- | --- |
| **Control 0** | Independent analytical derivation of legal KRK White-to-move starts vs. `enumerate_legal_krk_starts()` vs. `chess.Board.is_valid()` | Exact match: `175,168` starts; `2,000/2,000` triples match `python-chess` | Random sample of 2,000 triples checks legality equivalence empirically rather than all `64^3` triples via `python-chess` (analytical + code audit covers all triples). |
| **Control 1** | Bounded 5-start sweep of frozen `krk_quarter_board.py`; verifies incomplete run leaves `all_start_max_L` / `all_start_mean_L` as `null` and `instructions_fully_confirmed=False`; compares unbounded cache against aggressive LRU eviction (`max=800` on 5 starts and `max=4` on 3 starts) | `5/5` ok, `sum_L=72`, `max_L=28`, longest witness `L=28`; **100% identical results** despite `2,329` trans / `2,432` memo evictions (`800` cap) and `99/86` evictions (`4` cap) | Tests only 5 starts; does not measure the remaining 175,163 starts. |
| **Control 2** | Successful authorized checkmate choice (`c7c8#`) paired with a failing stalemate choice (`c7b7`) from the same node | Start fails (`0/1`), `stalemate=1`, `deep_red_continuation_stalemate=1`, witness extracted | Synthetic scripted selector; verifies harness non-hiding logic, not the KRK method. |
| **Control 3** | Two `CandidateMove` objects with **identical UCI move** `c7c6` leading to distinct next memories (`GOOD` -> mate vs. `BAD` -> `instruction_gap`) | Both variants explored; start fails with `instruction_gap=1`, witness rule `C3.gap` | Synthetic scripted selector. |
| **Control 4** | Direct `(board, method_state)` cycle (`(b6,c7,b8,"LOOP") -> (b6,c6,a8,"LOOP") -> (b6,c7,b8,"LOOP")`) | Terminates immediately with `state_cycle=1`, witness plies `(0, 4)` | Synthetic scripted selector. |
| **Control 5** | Twofold vs. claimable threefold board repetition on **White's turn** across strictly distinct method memories (`state = 0,1,2,3,4...`, zero state cycles) | Twofold succeeds (`L=4`, 0 failures); threefold fails specifically with `threefold_repetition_white=1` (0 `state_cycle`, 0 `threefold_black`), plies `[0, 4, 8]` | Synthetic scripted selector. |
| **Control 6** | Twofold vs. claimable threefold board repetition on **Black's turn** across strictly distinct method memories (before any White-turn threefold occurs) | Twofold succeeds (`L=5`, 0 failures); threefold fails specifically with `threefold_repetition_black=1` (0 `threefold_white`, 0 `state_cycle`), plies `[1, 5, 9]` | Synthetic scripted selector. |
| **Control 7** | Exact 50-move boundary: mate at `hmc=99` (succeeds) vs. `hmc=100` (fails `fifty_move_draw`), plus `start_hmc=0` with 6-ply limit (mate at ply 5 succeeds vs. ply 6 fails) | Exact boundary confirmed in all 4 sub-cases; witness extracted | Uses `start_hmc=94/96` for 100-ply boundary and 6-ply limit from `start_hmc=0` to avoid constructing a 50-move non-repeating scripted tour. |
| **Control 8** | Two distinct starts converging on a shared cached node containing `exit_state_mismatch(Phase 2)`, unauthorized checkmate (`deep_red_continuation_checkmate`), and `(*)`-multi (`star_violation_multi`) | `memo_hits=8`, `chess_ok=2`, `authorized_mates=0`, `deep_red_starts=2`, `star_viol_starts=2`, `exit_mismatch(Phase2)=2` — all audit events propagated through cache hit | Synthetic scripted selector. |
| **Control 9** | Cross-prefix threefold repetition where start `S2` enters an **already-cached clean node `X0`** whose root board is disjoint from `S2`'s prefix, but whose deep descendant repeats a board from `S2`'s prefix (`1 + 2 = 3`) | `X0` cached cleanly first; `S2` triggers `_prefix_disjoint` fallback (`prefix_overlap_fallbacks=1`) and catches `threefold_repetition_white` with plies `[0, 8, 12]` | Synthetic scripted selector; exercises deep descendant overlap on White's turn. |
| **Control 10** | Remaining failure & audit categories: `rook_captured` (`deep_red_rook_captured`), `mate_claim_failed` (`deep_red_mate_claim_failed`), `star_violation_zero` (`instruction_gap`), and `illegal_move` | All 4 detected accurately with witnesses and exact audit/authorization separation | Synthetic scripted selector. |

### Bounded Opposite-Corner Performance Spot-Check
Under `ulimit -v 6291456`, three worst-case opposite-corner starts with `WK a1` and `BK h8` (`R` on `b2`, `a2`, `g1`, with `L = 29, 30, 32`) completed in `0.703s`, `0.052s`, and `0.050s` respectively (`+fb = 0, 1, 1`), confirming that turn-split piece masks plus the 4096-bit 3-hash Bloom filter eliminate false-positive fallback cascades even on 7×7 quarter cages.
