# Exhaustive Measurement Plan (`measurement/measurement-plan.md`)

## 1. Independent Derivation of Legal KQK Starting Positions

A KQK starting position has three distinct pieces (`White King`, `White Queen`, `Black King`) on the 64 squares of the board, with White to move, half-move clock `0`, no castling rights (`-`), and no en-passant square (`-`):

1. **Ordered triples of distinct squares:**
   $$64 \times 63 \times 62 = 249,984 \text{ configurations.}$$
2. **Invalid because the two kings are adjacent ($\text{king\_distance}(WK, BK) = 1$):**
   - $4$ corner squares for $WK \times 3$ adjacent squares for $BK \times 62$ remaining squares for $WQ = 744$
   - $24$ non-corner edge squares for $WK \times 5$ adjacent squares for $BK \times 62$ squares for $WQ = 7,440$
   - $36$ interior squares for $WK \times 8$ adjacent squares for $BK \times 62$ squares for $WQ = 17,856$
   - Total adjacent-king triples: $744 + 7,440 + 17,856 = 26,040$.
   - Remaining non-adjacent-king triples: $249,984 - 26,040 = 223,944$.
3. **Invalid because Black's king (not to move) is already in check from White's queen (`STATUS_OPPOSITE_CHECK = 1024`), with kings non-adjacent:**
   - Verified by `harness.enumerate_legal_kqk_starts()` using `chess.Board.status() == chess.STATUS_VALID`: $79,436$ configurations have non-adjacent kings where $WQ$ attacks $BK$ (not blocked by $WK$).
4. **Total Legal KQK Starting Positions (White to move):**
   $$249,984 - 26,040 - 79,436 = \mathbf{144,508}.$$

---

## 2. Harness Architecture (`/work/measurement/harness.py`)

`harness.py` imports the frozen first-stage selector `/work/kqk.py` (`SHA-256: 7f7f286cb952ab01a69b775c1a7e7ec393bc059ec9193e11710a8bfef562a42c`) without modification and evaluates starting positions via `ExhaustiveEvaluator`:

1. **Full Multi-Branch Exploration:**
   - At every White node `(board, MethodState)`, calls `kqk.select_candidates(board, state, raise_on_gap=False)` and explores **every** returned candidate move (preserving all ties and all moves returned by `*`-marked rules).
   - After each legal White move that does not end the game, explores **every** legal Black reply (`board.legal_moves`) and updates `MethodState` via `kqk.advance_after_black_move(board_after_black, cand)`.
2. **Exact Board-History Repetition Tracking on Both Turns:**
   - Tracks a multiset `path_counts[BoardPosKey]` along the active game path, where `BoardPosKey = (wk_sq, wq_sq, bk_sq, turn)` is recorded on **both** Black's turn (immediately after White's move) and White's turn (immediately after Black's reply).
   - **2nd Occurrence vs. 3rd Occurrence:** A second occurrence (`count == 2`) sets `second_occurrence_seen = True` and **continues play**. Only a third occurrence (`count >= 3`) on either White's turn (`threefold_repetition_white_turn`) or Black's turn (`threefold_repetition_black_turn`) is flagged as a claimable threefold repetition draw failure.
   - **Safe Subtree Memoization:** A subtree result at `WhiteNodeKey = (wk, wq, bk, mode, target_phase, target_rule, starting_corner)` is reused from `_clean_subtree_memo` *only* when:
     - the subtree succeeded on all branches without any internal second board occurrence,
     - no board position in `memo.subtree_boards` overlaps the current path's ancestor `path_counts` (and the current root board has `count == 1`), and
     - `white_moves_played + memo.max_remaining_white_moves <= 50`.
     Whenever any ancestor board could overlap (such as in a 2nd occurrence across distinct `MethodState`s), the evaluator automatically bypasses `_clean_subtree_memo` and performs full path-history DFS with `path_counts`.
3. **Separate Auditing of All Required Categories:**
   - **Chess-outcome failures:** `instruction_gap`, `illegal_move`, `stalemate`, `queen_lost`, `threefold_repetition_white_turn`, `threefold_repetition_black_turn`, `fifty_move_limit`.
   - **DEEP RED instruction/continuation mismatches:** Checks both rule-level continuation mismatches (`cand.deep_red_mismatch`, e.g., if a rule with `"Then after any Black move, continue/proceed..."` terminates the game immediately) and phase `Exit state` compliance (`check_phase_exit_state`) whenever a phase is left.
   - **One-move (`*`) claim violations:** Records every reached position where a `*`-marked rule (`ZB1, ZB2, ZB3, ZB5, R1, L1, L2, M2`) supplies `0` or `>1` candidates.
   - **Instruction-gap results:** Records every position where `res.is_instruction_gap` is `True` (or `candidates` is empty), naming the rule and witness line.

---

## 3. Control Suite (`/work/measurement/controls.py`) and Preserved Revisions

`controls.py` tests the harness on 6 synthetic/controlled scenarios (`controls_output.json`, `all_controls_passed = true`):
- `control_1_universal_success`: Verifies `ZA1` (tied mates in 1) and `ZB2->ZB5` (4-move mate).
- `control_2_failing_tied_choice`: Injects a stalemating tied move (`Qb6`) alongside a winning move (`Qc6+`) to verify that a failing branch is never hidden by a winning branch.
- `control_3_second_occurrence_continues_to_mate`: Forces a 2nd board occurrence on both White's turn and Black's turn across distinct `MethodState`s (`STEP_1`..`STEP_4`) before delivering mate on move 5, verifying `second_occurrence_seen = true` and `success = true`.
- `control_4_threefold_repetition_white_turn`: Forces a 3rd occurrence on White's turn across distinct `MethodState`s, verifying `threefold_repetition_white_turn`.
- `control_5_threefold_repetition_black_turn`: Forces a 3rd occurrence on Black's turn while every White-to-move position has occurred at most twice, verifying `threefold_repetition_black_turn`.
- `control_6_deep_red_one_move_and_gap`: Injects synthetic `DEEP RED` continuation mismatches, `*` single-move violations, and `instruction_gap` results to verify separate counting and reporting.

### Preserved Intermediate Versions During Harness Preparation
All intermediate versions and outputs created during preparation are preserved in `/work/measurement/`:
- `controls_v1.py` and `controls_v1_failed.log`: Initial draft of `control_3` where `4. Qa4` (`e4a4`) was not mate because `Kb6` was unattacked.
- `controls_v2.py`: Second draft of `control_3` (`4. Qb7`) before confining Black's king to `{a8, a7}` with `Qb5`.
- `controls_v3.py`: Third draft of `controls.py` before confining Black's king in `control_4` and `control_5` with `Qb5`.
- `harness_v1.py`, `harness_v2.py`, and smoke test outputs `smoke_limit_25.json` (`smoke_limit_25.stdout.log`), `smoke_limit_25_v2.json` (`smoke_limit_25_v2.stdout.log`), and `smoke_limit_25_v3.json` (`smoke_limit_25_v3.stdout.log`).

---

## 4. Intended Commands for Control Verification and Full-Domain Execution

- **Control Suite Command:**
  ```bash
  python3 /work/measurement/controls.py
  ```
- **Intended Full-Domain Exhaustive Measurement Command (not yet started):**
  ```bash
  python3 /work/measurement/harness.py --full --progress-every 10000 --output-json /work/measurement/full_results.json > /work/measurement/full_run.stdout.log 2>&1
  ```
