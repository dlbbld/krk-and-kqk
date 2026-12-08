# Full-Domain Exhaustive Measurement of Frozen Implementation: `KQK knight follow` (`measurement.md`)

## 1. Frozen Artifact Identity and Provenance (SHA-256 Hashes)

Before full-domain execution, the original instruction input, first-stage reading, literal method selector, and measurement harness were frozen. No changes were made to the first-stage files or to `selector.py`.

| Artifact | Path | SHA-256 Hash |
| --- | --- | --- |
| Supplied instructions | [instructions.md](file:///work/instructions.md) | `0348b3252e395c003f20e20c2711f47d8d7652415f76bcec24d640c10a79e77b` |
| Independent first-stage reading | [reading.md](file:///work/reading.md) | `c402e178e9fea66918143a4ecf31937cc4c01c76596ceba4b613b450ead57778` |
| Frozen literal method selector | [selector.py](file:///work/selector.py) | `f185061ea51fb677ab5a44fbc80015cb6b58f41e3222290c89a5f381e2b6118e` |
| Frozen reviewer measurement harness | [measure_harness.py](file:///work/measure_harness.py) | `8e105815b6e572c3b081c0061964e520d8e35cca7cb4a41c234bb727adcdc33a` |

### Harness Revision & Cross-Check Provenance
- **Reviewer harness revision history:**
  1. *Initial core checkpoint (`measure_harness.py` v1):* Generic `(board, MethodState)` graph builder and 3-color DFS longest-line solver; verified on a 250-start bounded sample.
  2. *Intermediate history-tracking edit (unfrozen):* Added path-history dictionaries `w_hist` and `b_hist` for any board appearing in multiple states; on a 300-start sample, non-empty `w_hist` suppressed memoization storage in `self.evals`, causing a `KeyError` during `reconstruct_longest_witness`.
  3. *Frozen finalizer (`measure_harness.py` SHA-256 `8e105815b6e572c3b081c0061964e520d8e35cca7cb4a41c234bb727adcdc33a`, Git commit `95e2756d8f8e281cb1b2b0d7319209116497bd63`):* Repaired the witness-export error without changing `selector.py` by using a two-stage solver (Stage 1: linear-time 3-color DFS populating `self.evals` for every reachable node; Stage 2: checking for any White or Black board occurring across $\ge 3$ distinct $L$ values and re-evaluating with explicit path-history counters if present).
- **Offline full-domain executions (both blind to the author):**
  1. **Reviewer harness full run** ([/work/reviewer-measurement/summary.json](file:///work/reviewer-measurement/summary.json), [run.log](file:///work/reviewer-measurement/run.log), [witness.md](file:///work/reviewer-measurement/witness.md), [cross-check.json](file:///work/reviewer-measurement/cross-check.json)):
     - **Command:**
       ```bash
       python3 /work/measure_harness.py --run-controls --full --tsv /work/per-start.tsv --summary /work/summary.json --witness /work/witness.md
       ```
     - **Start time (UTC):** `2026-11-26T16:30:33.252103+00:00`
     - **End time (UTC):** `2026-11-26T16:32:44.654853+00:00`
     - **Elapsed time:** `131.403` seconds
     - **Exit status:** `0`
     - **Exported `per-start.tsv` SHA-256:** `27f89e272caeb30dbf181bfc727118167043eb71c6bb5493042f3f303df125e9`
  2. **Coordinator's separate strict cross-check** ([/work/measurement-run/summary.json](file:///work/measurement-run/summary.json), [provenance.json](file:///work/measurement-run/provenance.json)):
     - **Commit:** `f71689d52f1599da490687bcf2af834065c556ba` (helper commit `a9ccdb84779222d86f982b91f2cdb988f308e7df`)
     - **Harness hashes:** `coordinator-strict-measure.py` (`bd244d8e333fad54fa8ea8c3284bd80181cae05ace97b943e1b1cc4023754a90`), `acyclic_board_history.py` (`31abe7866036713645dc8133af324bd1c0f0db71089faa59cf116db1cab28f38`)
     - **Command:** `python3 /work/coordinator-strict-measure.py --output /work/full`
     - **Elapsed time:** `82.918` seconds
     - **Exported `per-start.tsv` SHA-256:** `bec3102349d95ef24a9b4463985d027caf3ccdb3ffa71656543e97d2e060aa09` (`reached.tsv` SHA-256: `5c4b04891f8d143da3a599679e958a0782735a713c9cd2d37086264f2496eb48`)
     - **Agreement:** `"longest_values_and_initial_move_sets_agree_with_coordinator": true` across all `144,508` legal starts.

---

## 2. Independent Derivation of the Number of Legal Starting Positions (`144,508`)

We enumerate every legal chess position with exactly White's king ($K_W$), White's queen ($Q_W$), and Black's king ($K_B$), with White to move, half-move clock `0`, no castling rights, and no en-passant square:

1. **Ordered triples of distinct squares $(K_W, Q_W, K_B)$:**
   $$64 \times 63 \times 62 = 249,984$$
2. **King non-adjacency ($K_W$ and $K_B$ cannot stand on adjacent squares):**
   - $K_W$ on 4 corners (`4` squares): $K_B$ has $64 - 4 = 60$ non-adjacent squares $\implies 4 \times 60 \times 62 = 14,880$ triples.
   - $K_W$ on 24 non-corner edge squares (`24` squares): $K_B$ has $64 - 6 = 58$ non-adjacent squares $\implies 24 \times 58 \times 62 = 86,304$ triples.
   - $K_W$ on 36 interior squares (`36` squares): $K_B$ has $64 - 9 = 55$ non-adjacent squares $\implies 36 \times 55 \times 62 = 122,760$ triples.
   - Total triples with non-adjacent kings:
     $$14,880 + 86,304 + 122,760 = 223,944$$
3. **Legality with White to move ($K_B$ cannot already be in check from $Q_W$):**
   - Subtract all non-adjacent-king configurations where $Q_W$ attacks $K_B$ along a rank, file, or diagonal without $K_W$ standing strictly between $Q_W$ and $K_B$ (`79,436` configurations).
   - **Exact number of legal KQK starting positions with White to move:**
     $$223,944 - 79,436 = 144,508$$

Both `measure_harness.py` and `coordinator-strict-measure.py` independently enumerated and verified exactly **`144,508`** legal starting positions.

---

## 3. Summary Indicator Table

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | **144,508** |
| Starts that mate under every choice and reply | **144,508** (100.0%) |
| Maximum $L(s)$ across all starts | **31** White moves |
| Mean $L(s)$, weighting each starting position once | **14.382788** White moves (exact: `2,078,428 / 144,508` = `519,607 / 36,127` $\approx 14.382788496138621$) |
| Failure types and number of affected starts | **0** (`{}` across all categories: `0` missing/instruction-gap moves, `0` illegal moves, `0` stalemates, `0` queen losses, `0` state cycles, `0` White-turn or Black-turn threefold repetitions, `0` 50-move limit violations) |
| DEEP RED instruction/continuation mismatches and affected starts | **0** (`{}`) |
| One-move claim violations, rules and affected starts | **0** (`{}`) |
| Instruction-gap results, rules and affected starts | **0** (`{}`) |
| Exhaustive run and draw checks complete? | **Yes** (`true`: all `144,508` legal starts and all permitted White choices and legal Black replies explored to checkmate; zero-clock 50-move limit and actual-history repetitions on both White and Black turns checked completely) |

*(Additional aggregate metric: Exact sum of per-start longest mating lines $\sum_{s} L(s) = \mathbf{2,078,428}$ White moves.)*

---

## 4. Detailed Audit Outcomes and Method Distinctions

### 4.1 Distinction Between Reviewer Harness (`measure_harness.py`) and Coordinator Cross-Check (`coordinator-strict-measure.py`)

Both measurement runs evaluated the exact same frozen `selector.py` (`f185061ea51fb677ab5a44fbc80015cb6b58f41e3222290c89a5f381e2b6118e`) over all `144,508` legal starts and produced identical per-start longest mating lengths $L(s)$ and initial permitted move sets (`exact_sum_L = 2,078,428`, `max_L = 31`), while differing in two architectural respects:

1. **Graph representation and explicit post-Black phase-exit auditing:**
   - **Reviewer harness (`measure_harness.py`):** Represents each White-to-move node as `(wk_sq, q_sq, bk_sq, state_mode, state_target)` (`288,744` reachable White-turn nodes), bundling Black's legal replies inside each White candidate's `BranchTransition`. It audits:
     - **DEEP RED continuation mismatches** on every permitted White move (verifying that no rule prescribing a post-Black continuation ends the game immediately on White's move, and that terminal rules `0.1` and `4.2` always deliver immediate checkmate);
     - **Starred (`*`) one-move claims** (`0.1, 3.1, 3.2, 3.3, 4.1, 4.2`) at every reached node across all rules checked up to and including the selecting rule, testing both `0`-move fallthrough when an explicit state condition holds and `>1`-move ambiguity independently of which rule `select_moves` returned; and
     - **Instruction gaps** (`InstructionGapError` or empty candidate sets).
   - **Coordinator strict cross-check (`coordinator-strict-measure.py`):** Expands the full state graph to `415,180` states (with `32` canonical terminal checkmate configurations) and, in addition to the rule-level continuation, one-move (`*`), and instruction-gap audits, **also explicitly audits every phase's stated `Exit state:` condition after Black's reply** whenever a phase is exited (e.g., verifying that exiting Phase 1 leaves a valid quarter cage after Black's move, exiting Phase 2 leaves a valid quarter cage in which the queen is at knight distance after Black's move or whose last queen move went to knight distance, and exiting Phase 3 leaves a target cage). Both harnesses found **`0` violations** (`audit_flags_by_root: {}`, `local_audit_examples: {}`).

2. **Both-turn actual-history repetition verification across distinct method memories:**
   - **Reviewer harness (`measure_harness.py`):** First verifies via 3-color DFS that the `(board, MethodState)` graph is acyclic (`0` state cycles). Second, using the strict decrease of $L(u)$ (and $L_{\text{black}}(tr)$) along every move in an acyclic universal mating graph, it checks whether any raw White board `(wk, q, bk)` or raw Black board `(wk2, q2, bk)` occurs across $\ge 3$ distinct remaining-length values (`multi_state_white_boards = 0`, `multi_state_black_boards = 0`), proving that no path can visit any White or Black board 3 times (and in fact no path can even visit the same White or Black board at two different $L$ values).
   - **Coordinator strict cross-check (`acyclic_board_history.py`):** Independently groups all states in the acyclic graph by raw White board and raw Black board and computes the longest directed chain of same-board visits along any path:
     - On White's turn: `40,096` raw boards appear in $\ge 3$ distinct `(board, MethodState)` nodes across the global graph, but the **maximum chain of visits to the same White board along any single directed path is `1`** (`maximum_chain_within_those_groups: 1`, `groups_with_a_third_visit_on_one_path: 0`).
     - On Black's turn: `10,288` raw boards appear in $\ge 3$ transitions across the global graph, but the **maximum chain of visits to the same Black board along any single directed path is `1`** (`maximum_chain_within_those_groups: 1`, `groups_with_a_third_visit_on_one_path: 0`).
   - Thus, across all `144,508` starts and all permitted branches, **no White board and no Black board is ever visited even a second time along any single game history** (let alone a third time for threefold repetition).

### 4.2 Zero-Clock 50-Move Threshold Check
- Starting with `halfmove_clock = 0` at every root start $s$, no pawn moves exist and no captures occur on any permitted branch (`loss_of_queen = 0`).
- Therefore, a game of $k$ White moves ends on White's $k$-th move at `halfmove_clock = 2k - 1`.
- Since $\max_{s} L(s) = \mathbf{31}$ White moves (which delivers checkmate at `halfmove_clock = 61`, strictly below the 50-move threshold of 50 White moves / `halfmove_clock = 100`), **every permitted line from every legal start reaches checkmate well within the 50-move limit** (`0` 50-move failures).

### 4.3 Synthetic Harness Controls (`--run-controls`)
Before executing the full-domain measurement, `measure_harness.py` executed and passed 9 synthetic controls testing the harness (logged in [run.log](file:///work/reviewer-measurement/run.log)):
1. **Control 1:** Universal mating success ($L = 1$).
2. **Control 2:** Failing tied choice (a stalemate branch is not hidden by a mating branch).
3. **Control 3:** Direct `(board, MethodState)` cycle detection.
4. **Control 4:** Second board occurrence across distinct `MethodState`s distinguished from threefold repetition (succeeds with $L = 3$).
5. **Control 5:** Claimable third visit (threefold repetition) on White's turn across 3 distinct `MethodState`s without a state cycle (`threefold_repetition_white`).
6. **Control 6:** Claimable third visit (threefold repetition) on Black's turn across 3 distinct `MethodState`s while all White boards on the path have $< 3$ visits (`threefold_repetition_black`).
7. **Control 7:** Starred (`*`) one-move claim audit catching both `0`-move fallthrough when an explicit state condition holds and `2`-move violations, tracked separately from chess success.
8. **Control 8:** DEEP RED continuation mismatch when a non-terminal rule delivers immediate checkmate, tracked separately from chess success.
9. **Control 9:** Zero-clock 50-move threshold enforcement ($L \le 50$ passes; $L > 50$ fails with `fifty_move_limit`).

---

## 5. Longest-Line Witness ($L(s) = 31$ White Moves)

- **Root Start FEN:** `QK6/3k4/8/8/8/8/8/8 w - - 0 1`
- **Longest Permitted Mating Line Length $L(s)$:** `31` White moves (`61` plies)
- **Rule-Labelled PGN:**
  ```pgn
  1. Qh1 {1.3} Kd6 2. Qh7 {1.1} Ke6 3. Qg7 {2.1} Kf5 4. Qh6 {3.4} Ke4 5. Qf6 {3.4} Kd5 6. Qe7 {3.4} Kc6 7. Ka8 {3.5} Kd5 8. Qf6 {3.4} Ke4 9. Qg5 {3.4} Kf3 10. Qh4 {3.4} Ke2 11. Qf4 {3.4} Kd3 12. Qe5 {3.4} Kc4 13. Qd6 {3.4} Kb5 14. Qc7 {3.4} Ka6 15. Kb8 {3.5} Kb5 16. Qd6 {3.4} Kc4 17. Qe5 {3.4} Kd3 18. Qf4 {3.4} Ke2 19. Qg3 {3.4} Kd1 20. Qe3 {3.4} Kc2 21. Qd4 {3.4} Kb3 22. Qc5 {3.4} Ka4 23. Qb6 {3.4} Ka3 24. Qb5 {3.4} Ka2 25. Qb4 {3.4} Ka1 26. Kc7 {4.1} Ka2 27. Kc6 {4.1} Ka1 28. Kc5 {4.1} Ka2 29. Kc4 {4.1} Ka1 30. Kc3 {4.1} Ka2 31. Qb2# {4.2} 1-0
  ```

### Ply-by-Ply Witness Trace
| Move # | FEN before White move | Method memory before move | Selecting rule | White move | Black reply |
| --- | --- | --- | --- | --- | --- |
| 1 | `QK6/3k4/8/8/8/8/8/8 w - - 0 1` | `proceed_to_phase(0)` | **1.3** | `a8h1` (`Qh1`) | `d7d6` (`Kd6`) |
| 2 | `1K6/8/3k4/8/8/8/8/7Q w - - 0 1` | `continue_with(1.1)` | **1.1** | `h1h7` (`Qh7`) | `d6e6` (`Ke6`) |
| 3 | `1K6/7Q/4k3/8/8/8/8/8 w - - 0 1` | `proceed_to_phase(2)` | **2.1** | `h7g7` (`Qg7`) | `e6f5` (`Kf5`) |
| 4 | `1K6/6Q1/8/5k2/8/8/8/8 w - - 0 1` | `proceed_to_phase(3)` | **3.4** | `g7h6` (`Qh6`) | `f5e4` (`Ke4`) |
| 5 | `1K6/8/7Q/8/4k3/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `h6f6` (`Qf6`) | `e4d5` (`Kd5`) |
| 6 | `1K6/8/5Q2/3k4/8/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `f6e7` (`Qe7`) | `d5c6` (`Kc6`) |
| 7 | `1K6/4Q3/2k5/8/8/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.5** | `b8a8` (`Ka8`) | `c6d5` (`Kd5`) |
| 8 | `K7/4Q3/8/3k4/8/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `e7f6` (`Qf6`) | `d5e4` (`Ke4`) |
| 9 | `K7/8/5Q2/8/4k3/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `f6g5` (`Qg5`) | `e4f3` (`Kf3`) |
| 10 | `K7/8/8/6Q1/8/5k2/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `g5h4` (`Qh4`) | `f3e2` (`Ke2`) |
| 11 | `K7/8/8/8/7Q/8/4k3/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `h4f4` (`Qf4`) | `e2d3` (`Kd3`) |
| 12 | `K7/8/8/8/5Q2/3k4/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `f4e5` (`Qe5`) | `d3c4` (`Kc4`) |
| 13 | `K7/8/8/4Q3/2k5/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `e5d6` (`Qd6`) | `c4b5` (`Kb5`) |
| 14 | `K7/8/3Q4/1k6/8/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `d6c7` (`Qc7`) | `b5a6` (`Ka6`) |
| 15 | `K7/2Q5/k7/8/8/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.5** | `a8b8` (`Kb8`) | `a6b5` (`Kb5`) |
| 16 | `1K6/2Q5/8/1k6/8/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `c7d6` (`Qd6`) | `b5c4` (`Kc4`) |
| 17 | `1K6/8/3Q4/8/2k5/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `d6e5` (`Qe5`) | `c4d3` (`Kd3`) |
| 18 | `1K6/8/8/4Q3/8/3k4/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `e5f4` (`Qf4`) | `d3e2` (`Ke2`) |
| 19 | `1K6/8/8/8/5Q2/8/4k3/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `f4g3` (`Qg3`) | `e2d1` (`Kd1`) |
| 20 | `1K6/8/8/8/8/6Q1/8/3k4 w - - 0 1` | `continue_with(3.1)` | **3.4** | `g3e3` (`Qe3`) | `d1c2` (`Kc2`) |
| 21 | `1K6/8/8/8/8/4Q3/2k5/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `e3d4` (`Qd4`) | `c2b3` (`Kb3`) |
| 22 | `1K6/8/8/8/3Q4/1k6/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `d4c5` (`Qc5`) | `b3a4` (`Ka4`) |
| 23 | `1K6/8/8/2Q5/k7/8/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `c5b6` (`Qb6`) | `a4a3` (`Ka3`) |
| 24 | `1K6/8/1Q6/8/8/k7/8/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `b6b5` (`Qb5`) | `a3a2` (`Ka2`) |
| 25 | `1K6/8/8/1Q6/8/8/k7/8 w - - 0 1` | `continue_with(3.1)` | **3.4** | `b5b4` (`Qb4`) | `a2a1` (`Ka1`) |
| 26 | `1K6/8/8/8/1Q6/8/8/k7 w - - 0 1` | `continue_with(4.1)` | **4.1** | `b8c7` (`Kc7`) | `a1a2` (`Ka2`) |
| 27 | `8/2K5/8/8/1Q6/8/k7/8 w - - 0 1` | `continue_with(4.1)` | **4.1** | `c7c6` (`Kc6`) | `a2a1` (`Ka1`) |
| 28 | `8/8/2K5/8/1Q6/8/8/k7 w - - 0 1` | `continue_with(4.1)` | **4.1** | `c6c5` (`Kc5`) | `a1a2` (`Ka2`) |
| 29 | `8/8/8/2K5/1Q6/8/k7/8 w - - 0 1` | `continue_with(4.1)` | **4.1** | `c5c4` (`Kc4`) | `a2a1` (`Ka1`) |
| 30 | `8/8/8/8/1QK5/8/8/k7 w - - 0 1` | `continue_with(4.1)` | **4.1** | `c4c3` (`Kc3`) | `a1a2` (`Ka2`) |
| 31 | `8/8/8/8/1Q6/2K5/k7/8 w - - 0 1` | `continue_with(4.1)` | **4.2** | `b4b2` (`Qb2#`) | *(Checkmate)* |

---

## 6. Untested Claims or Interpretations Needed

- **Full-domain reachable play:** No untested claim remains on the `144,508` legal starting positions under our frozen literal selector (`selector.py`). Every reachable state, permitted White move, and legal Black reply was exhaustively explored, and every audit check (one-move `*` claims including `0`-move fallthrough, DEEP RED continuation mismatches, instruction gaps, explicit phase exit states after Black's reply in the coordinator cross-check, zero-clock 50-move limit, and both-turn actual-history repetitions across distinct method states) completed with zero violations.
- **Relationship to first-stage reading findings ([reading.md](file:///work/reading.md)):**
  - The exhaustive run confirms that on all positions *actually reached from the 144,508 legal starting positions by following the method*, the unstated reachability invariants noted in [reading.md](file:///work/reading.md) (e.g., that at Rule `3.1` the queen only stands on `d6`/`c5` for corner `a8` and never on `c6, f5, d3, h6`, and that at Rule `4.1` the diagonal-step cage-avoidance fallback only triggers from `e8`/`a4` for `a8` where a unique straight step remains outside the target cage) hold universally across the entire reachable graph (`288,744` White-turn nodes / `415,180` total states).
  - The structural and pedagogical observations in [reading.md](file:///work/reading.md) (such as Phase 2 entering with Black's king in a corner where `2.1` supplies 0 moves and `2.2`/`2.1` builds the target cage directly and skips Phase 3, or `4.1` stepping to the support mating square `c6` when `b6`/`c7` already guards `b7`) do not cause any chess failure, one-move violation, instruction gap, or continuation/exit-state mismatch.
