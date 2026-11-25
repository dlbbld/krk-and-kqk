# Verification Plan and Full-Run Command (`run-plan.md`)

## 1. Bounded-Memory Full-Run Command

After the coordinator freezes `/work/krk_method.py` and `/work/verify_krk.py` with hashes in Git, run the exhaustive verification and export generation with:

```bash
python3 /work/verify_krk.py --full-run
```

To re-run the pre-freeze verification controls, companion PGN/SVG checks, and bounded smoke check at any time:

```bash
python3 /work/verify_krk.py --self-test --check-companion --smoke 25
```

---

## 2. Derivation of the Legal Starting Position Count ($175,168$)

We enumerate every legal position with exactly White's king ($WK$), White's rook ($WR$), and Black's king ($BK$) on distinct squares, with White to move and half-move clock zero (`w - - 0 1`):
1. **Non-adjacent king placements $(WK, BK)$:**
   - $WK$ on 4 corner squares: $4 \times (64 - 4) = 240$ pairs.
   - $WK$ on 24 non-corner edge squares: $24 \times (64 - 6) = 1,392$ pairs.
   - $WK$ on 36 interior squares: $36 \times (64 - 9) = 1,980$ pairs.
   - Total legal king pairs: $240 + 1,392 + 1,980 = 3,612$.
2. **White rook placements $WR$ not already giving check to $BK$:**
   - Out of $3,612 \times 62 = 223,944$ distinct 3-piece placements with non-adjacent kings, a position with White to move is legal if and only if $BK$ is not already in check from $WR$ (i.e., $WR$ does not share a rank or file with $BK$ unless $WK$ stands strictly between $WR$ and $BK$ on that rank or file).
   - Removing the $48,776$ placements where $WR$ checks $BK$ yields exactly **$175,168$** legal starting positions (verified both combinatorially in `derive_and_enumerate_legal_starts()` and against `python-chess` `Board.is_valid()`).

---

## 3. Verification Architecture and Explicit Accounting Requirements

### 3.1 Explicit Accounting for Every Failed Choice
- At every reachable White turn $(B, M)$, `choose_white_moves(B, M)` returns all permitted move choices `dec.choices` together with any `gap_rule` and `one_move_violation_rule`.
- `VerificationEngine.evaluate_state` iterates through **every** choice `c` in `dec.choices` and **every** legal Black reply `bm` to `c.move`. It never samples or short-circuits on a winning choice.
- A state succeeds (`StateEval.success == True`) if and only if `len(dec.choices) > 0`, `dec.gap_rule is None`, and **every** permitted White move choice and **every** legal Black reply succeeds.
- Recognized failure types:
  - `instruction_gap`: a rule condition, phase entry, or continuation is undetermined.
  - `missing_move`: the applicable rule/phase supplies 0 candidate moves.
  - `illegal_move`: an unconditional rule prescribes a geometric move not in `board.legal_moves`.
  - `stalemate`: White's move leaves Black with no legal move and not in check.
  - `rook_lost`: Black's legal reply captures White's rook (`bm.to_square == wr_after`).
  - `non_mating_terminal_move`: a rule whose text states *"That is mate"* / *"This is mate"* (`1.1(1/3)`, `2.1(1/3)`, `5.R1`, `5.R2(2)`, `5.F1`, `5.F2(2)`) fails to deliver checkmate.
  - `non_terminating_cycle`: play reaches a state `(bt, resolved_state)` already on the active recursion stack (`self.in_progress`).
  - `threefold_repetition`: any White-to-move or Black-to-move board occurs a 3rd time along a single game history.
  - `fifty_move_limit`: any permitted line from the start exceeds 50 White moves (100 half-moves) before checkmate.

### 3.2 Actual Board Repetition on Both Sides to Move
- **Path-level tracking:** `evaluate_state` maintains active multisets `path_w_boards` (White-to-move boards) and `path_b_boards` (Black-to-move boards) along the current game trajectory. If any White-to-move board (`w_count >= 3`) or Black-to-move board (`b_count >= 3`) occurs a third time, `threefold_repetition` is recorded immediately with a full line witness.
- **Cycle detection:** If `(bt, resolved_state)` is encountered while in `self.in_progress`, a state cycle exists, immediately recording `non_terminating_cycle`, `threefold_repetition`, and `fifty_move_limit`.
- **Global cross-memory-state DAG verification (`check_global_board_repetitions`):** Because a board could theoretically occur under multiple `MemoryState`s across cached subtrees, `VerificationEngine` records every `MemoryState` with which each White board `bt` occurs (`white_board_to_states[bt]`) and every transition `(skey, move_uci)` producing each Black board `bt_b` (`black_board_to_sources[bt_b]`). In a cycle-free state DAG, a board can occur 2 times (or 3 times) on a single game path if and only if 2 (or 3) distinct states/transitions for that board form a directed chain $u \leadsto v$ (or $u \leadsto v \leadsto w$) in the state transition graph. `check_global_board_repetitions()` tests this reachability explicitly across the entire graph for both White-to-move and Black-to-move boards.

### 3.3 Fifty-Move Limit Enforcement
- Every starting position begins with half-move clock $0$.
- Each cached `StateEval` stores the intrinsic maximum remaining White moves `max_white_moves` from `skey` to checkmate.
- At any depth `white_moves_so_far` from a start (including `white_moves_so_far == 0` at the root), if `white_moves_so_far + max_white_moves > 50` (or if an uncached recursion reaches move depth $> 50$), `evaluate_state` marks the evaluation as failed with `fifty_move_limit` and records a witness.

### 3.4 Audit Flags and Failures Beneath Cached Ancestors
- Every cached `StateEval` on a state `skey` stores the complete union of:
  - `failure_types: FrozenSet[str]`
  - `gap_rules: FrozenSet[str]`
  - `one_move_violations: FrozenSet[Tuple[str, int]]` (rules marked `*` that returned $\ne 1$ move)
  - `continuation_violations: FrozenSet[str]` (moves that delivered checkmate under a rule whose text requires a Black reply and continuation)
- Whenever an ancestor state (or starting position $s$) transitions to a cached state `skey`, it unions `skey`'s sets into its own. Thus every starting position $s$ that can reach an audit flag or failure anywhere in its game tree is counted in `failure_start_counts`, `gap_start_counts`, `one_move_start_counts`, and `continuation_start_counts`, even when the descendant state was evaluated and cached during an earlier start.

### 3.5 Undefined Maximum and Mean on Any Failure or Incomplete Run
- In `run_full_enumeration()`, if `failed_starts > 0` or the run is incomplete, `max_L` and `mean_L` are left empty (`""` / `None`), and failed starts are written with `-` as the second field in `per-start.tsv`.
- When all $175,168$ starts succeed, `exact_sum_L` is accumulated as an exact Python arbitrary-precision integer $\sum_{s} L(s)$, and `mean_L` is computed via `decimal.Decimal(exact_sum_L) / decimal.Decimal(total_starts)` quantized to 9 decimal places with `ROUND_HALF_UP`.

### 3.6 Incremental Progress, Exact Sums, and Bounded Memory
- `per-start.tsv` is streamed directly to disk line-by-line during enumeration (`per-start.tsv.tmp` $\to$ atomic rename to `per-start.tsv`).
- Every $10,000$ starts (and at completion), `progress.json` is atomically updated with `starts_processed`, `successful_starts`, `failed_starts`, `exact_sum_L`, `max_L_so_far`, `resolved_states_reached`, `raw_states_reached`, `white_boards_reached`, elapsed time, and peak RSS in MB.
- Memory is bounded because the state cache stores only compact `StateEval` tuples keyed by `((wk, wr, bk), resolved_state)` across the finite reachable KRK state space (~250k states; $< 150$ MB RSS).

---

## 4. Positive and Negative Controls (`--self-test`)

`python3 /work/verify_krk.py --self-test` executes 7 automated controls before any full run:
1. **Combinatorial start count & FEN control:** Verifies $175,168$ legal starts and checks `tuple_to_fen(bt) == tuple_to_board(bt).fen()` and `board.is_valid()`.
2. **Failed tied-choice control (negative):** Injects a tied second choice that stalemates Black alongside a 1-move mating choice; verifies that the start fails (`success == False`, `stalemate` recorded).
3. **Actual board repetition on both White and Black turns (negative):**
   - *White-to-move:* Oscillates the rook while incrementing `MemoryState` so `(board, state)` never repeats; verifies `threefold_repetition` is caught on the 3rd occurrence of the White-to-move board.
   - *Black-to-move:* Visits a sequence of moves where a Black-to-move board occurs 3 times before any White-to-move board occurs 3 times (again with distinct `MemoryState`s); verifies `threefold_repetition` is caught specifically on the Black-to-move board.
4. **Fifty-move limit control (negative & positive):** Verifies that a 6-move start (`8/8/8/8/8/8/8/1k1KR3 w - - 0 1`) fails with `fifty_move_limit` when `fifty_move_limit_white=5` and succeeds with `L(s) = 6` when `fifty_move_limit_white=50`.
5. **Cached-ancestor audit propagation control (negative):** Evaluates two distinct starts $s_1, s_2$ that transition into a shared cached state whose subtree contains an `instruction_gap`, a 2-move violation on a `*`-marked rule, and a mating move on a rule requiring continuation; verifies that both $s_1$ and $s_2$ inherit all four flags from the cached state.
6. **Illegal move & rook capture control (negative):** Verifies that an illegal instructed move triggers `illegal_move` and an unguarded rook move adjacent to Black's king triggers `rook_lost`.
7. **Export & multi-rule board control (positive):** Verifies that board `8/8/8/2R5/8/K7/8/k7 w - - 0 1` reached under both `1.1` (start `1.1(1)`) and `2.1` (step 3 of `2.1` from `WR=b4`) records both `c5c1:1.1` and `c5c1:2.1` for `reached.tsv`.
