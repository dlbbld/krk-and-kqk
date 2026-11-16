# Offline Measurement Harness Audit (`/review/measurement-audit.md`)

## 1. Traversal & Check Audit

| Check Requirement | Harness Implementation (`survey_graph.py`, `review_paths.py`, `method_bridge.py`) | Audit Verdict |
| --- | --- | --- |
| **Legal starts** | `survey_graph.py:198-203` loads `(wk, wq, bk)` from `legal_starts.placements()` (uninspected external module) with White to move, `halfmove_clock = 0`, no castling/ep, and `MethodState.initial()`. | **Complete if `placements()` is exhaustive** (cannot verify count from code alone without running). |
| **All White candidates & Black replies** | `survey.expand` (`survey_graph.py:98-139`) iterates every candidate in `selection.candidates` (preserving ties and multi-move `*` violations) and every legal Black reply in `after.legal_moves`. White states are keyed by `(board_key, memory)`. | **Checked**, with minor state-splitting by `memory.last_rule_id` (see §2). |
| **Both-turn board repetition** | `boards` (`survey.positions`) stores `(turn, wk, wq, bk)` for both White (`True`) and Black (`False`) nodes. `review_paths.repetition` groups nodes in `order[::-1]` by board key and searches for 3-node chains (`lengths[index] >= 3`), unioning `reaches_cycle`. | **Partial gap in `review_paths.py`** (see §2 Harness Defects & §4 Control): `repetition()` excludes all nodes in `reaches_cycle`. |
| **Fifty-move clock** | In pawnless KQK without captures (queen capture is already a terminal sink), every ply increments `halfmove_clock` by 1 from 0. `clock_distance` (`review_paths.py:141-145`) tracks max plies to a `live` node (`bool(replies)` for Black, `True` for White) and requires `clock_distance[root] < 100`. | **Exact on acyclic roots**, but **`None` on any root in `reaches_cycle`** (masking 50-move failures on sibling acyclic branches). |
| **Stalemate & queen loss** | `survey_graph.py:115-116` flags `stalemate` when `not replies and not mate` (`live=False, mate=False`, so `lengths=None`); lines `126-129` flag `queen_capture` when `key[2] is None` (`live=False`). | **Checked.** |
| **Phase results (exit states)** | `method_bridge.after_reply_audit` checks Phase 1 (`1.1` valid cage), Phase 2 (`2.1` smaller valid cage with same corner), Phase 3 (`3.1` Note final cage after White move; `goes_to_four` final cage after Black reply), and Phase 4 (`4.2` mate). | **Partial gap**: skips Phase 1/3 exit-state checks when Rules `1.2`, `1.3`, or `3.1`–`3.6` deliver checkmate (`method_bridge.py:58`), and `queen_lost` in `goes_to_four` (`line 92`) is dead code (`line 90`). |
| **Starred (`*`) rules** | `local_audit` (`method_bridge.py:24-35`) reports `star_uniqueness_violation` whenever a `*` rule (`3.1`, `3.2`, `3.3`, `3.5`, `4.1`, `4.2`) supplies `>1` moves or when `3.1`, `3.2`, `3.3`, `4.1`, `4.2` has its precondition hold with `0` moves. All candidates are still explored. | **Checked.** |
| **Continuing moves that mate** | `core._build_candidate` sets `continuation_mismatch` whenever `requires_black_move and not has_black_reply`; `method_bridge.py:44-53` also checks `mandatory_reply = rule not in ("1.1", "2.1", "4.2")` and emits `deep_red` with move witness `(uci,)` while still setting `mate=True` for chess-outcome statistics (`02-measure.md:19-38`). | **Checked.** |

---

## 2. Classification of Issues

### A. Playing Failures (Chess-Outcome Failures)
- **`no_candidate` / `instruction_gap`**, **`illegal_candidate`**, **`stalemate`**, and **`queen_capture`**: Leave `lengths[node] = None`, so `result.success(root)` is `False`.
- **Cycles (`reaches_cycle`) and 3-fold board repetitions (`repeated`)**: Put `root in result.repeats`, so `result.success(root)` is `False`.
- **Fifty-move limit (`clock_distance[root] >= 100`)**: Fails `result.success(root)` when a live state is reached at ply $\ge 100$.

### B. Prose Uncertainty in `/review/instructions.md`
1. **Rule 1.2 target safety (`instructions.md:132-135`):** Omits `"a square guarded by our king"` (present in Rules 1.1 and 2.1), allowing only squares `"not attacked by the black king"`.
2. **$2\times 2$ valid quarter cages (`instructions.md:43-61`):** A $2\times 2$ valid cage (e.g. corner `a8`, queen `b7`) has both 2 ranks and 2 files, matching both one-rank and one-file definitions and yielding two cage lock squares (`d7`, `b5`).
3. **Rule 4.2 precondition (`instructions.md:191-202`) & `*` 0-move fallthrough (`instructions.md:106-111`):** Rule 4.2 (`"Move the queen to the mating square. This is mate."`) omits `"If our king is on the support mating square"`. Under `"use the first one that supplies a candidate"`, if Rule 4.1 (`*`) has 0 legal moves, evaluation falls through to Rule 4.2 prematurely.

### C. Independent Code Defects (`/review/core.py`, `/review/phase_three.py`, `/review/selector.py`)
1. **Unconditional fallthrough from Rule 4.1 to Rule 4.2 (`selector.py:145-195, 241-293`):** When `_rule_4_1_precondition(board)` holds (king not on support mating square) but `rule_4_1_candidates(board)` returns `()` (0 legal steps), `select_phase4` records `STAR_UNIQUENESS_VIOLATION` for `4.1` and then evaluates `rule_4_2_candidates(board)`, which does not check `white_king == support_mating_square` and moves the queen to the mating square without king support.
2. **`MethodState.last_rule_id` state-splitting (`core.py:554-612`):** `resolve_continuation_after_black_move` stores `last_rule_id=selecting_rule_id` in `MethodState`, even though `select_move` never reads `last_rule_id`. Because `survey.white` keys White nodes by `(board_key, memory)`, identical `(board, mode, target)` states reached via different rules (e.g. `3.4` vs. `3.6` both continuing at `3.1`) are split into separate White nodes, unrolling the first entry into a loop by one turn before closing the cycle.

### D. Harness Defects (`/review/survey_graph.py`, `/review/review_paths.py`, `/review/method_bridge.py`)
1. **Cycle/DAG partitioning gap in `review_paths.py` (`lines 11-27, 47-94, 130-146`):**
   - `reverse_topological` excludes every node in `reaches_cycle` from `order`.
   - `repetition(children, boards, order[::-1])` runs **only** on `order`. Consequently:
     - **No cyclic repetition witness:** Any repetition occurring on a cycle has `repetition_witness = None` and is omitted from `eligible_board_repetition_groups`.
     - **Missed cross-boundary 3-fold repetitions:** If a board $B$ repeats 3 times along $u_1 \to \dots \to u_2 \to \dots \to u_3$ where $u_1 \in \text{reaches\_cycle}$ (via another branch) and $u_2, u_3 \in \text{order}$, `u_1` is omitted from `groups[B]`, so `repetition()` sees only 2 nodes (`[u_2, u_3]`) and misses the 3-fold repetition of $B$.
     - **2nd-occurrence cycles vs. 3-fold repetition:** `repeats = backwards(parents, repeated) | reaches_cycle` flags any cycle in `(board, memory)` at its 2nd occurrence without unrolling to verify or witness the 3rd board occurrence (`02-measure.md:76, 89-90`).
   - **Masked 50-move failures (`lines 135-145`):** `clock_distance` is computed only `for node in order:`. Any root $r \in \text{reaches\_cycle}$ gets `clock_distance[r] = None`, hiding 50-move failures (`clock_distance >= 100`) on acyclic branches from $r$ in `per-root.jsonl` and `possible_fifty_move_roots_in_acyclic_play`.
2. **Unreachable `queen_lost` check in `method_bridge.py` (`lines 90-93`) vs. `survey_graph.py` (`line 128`):**
   - When Black captures the queen (`key[2] is None`), `survey_graph.py:128` sets `successor_memory = None`. In `method_bridge.py:90`, `goes_to_four` requires `successor_memory is not None`, making `queen_lost` in `if goes_to_four and (queen_lost or not has_final_cage(reached)):` (`line 92`) unreachable dead code.
3. **Early return before Phase 1/3 exit-state audit on mating continuations (`method_bridge.py:58-59`):**
   - `if rule not in ("1.1", "2.1") or not after.is_checkmate(): return` skips checking whether Phase 1 (`a valid quarter cage`) or Phase 3 (`the final cage`) achieved its stated exit state `"at mate"` (`instructions.md:113-114`) when a move in `1.2`, `1.3`, or `3.1`–`3.6` mates.
4. **Missing loop/repetition/clock findings in `findings.jsonl` and unconditional `longest-success.pgn` (`survey_graph.py:231-242`):**
   - `findings.jsonl` writes only `survey.issues` (omitting `repeats`, `reaches_cycle`, and 50-move failures), and `longest-success.pgn` is written whenever any root succeeds instead of prioritizing a failure witness line and repeated `(board, memory)` state when failures exist (`02-measure.md:74-77`).

---

## 3. Claims Not Justified by `/review/instructions.md`

1. **Universal mate within 50 White moves and non-empty phase pass (`instructions.md:117-121`):** Not justified by the prose rules (e.g., Rule 3.6 permits arbitrary king moves outside the valid quarter cage, allowing cycles, threefold repetitions, and $>50$-move lines; Phase 1 can stall when the queen is on an empty edge line or corner and neither 1.1 nor 1.3 has a safe move).
2. **Starred (`*`) one-move uniqueness claims (`instructions.md:109-111, 160, 165, 168, 176, 191, 202`):**
   - **Rule 3.1 (`*`) & Note (`instructions.md:160-164`):** Claims that when Black is in a corner, *"the queen can reach exactly one of the two cage lock squares, and this move creates the final cage."* Unjustified: from `k7/8/8/5Q2/8/8/8/7K w - - 0 1` at `3.1`, `Qf5` can legally reach **both** `d7` and `b5` (2 moves); from `k7/2K5/8/5Q2/8/8/8/8 w - - 0 1` at `3.1`, `Qf5-d7` leaves White's king on `c7` inside `rect(a8, d7)`, failing to create a final cage.
   - **Rules 3.2 (`*`) & 3.3 (`*`):** A queen on an edge rank/file at knight distance from an interior Black king can have **2** knight-distance squares along its file/rank (e.g. `WQ` on `d8`, `BK` on `e6` $\to$ `d7` and `d4`), or **0** if blocked by White's king.
   - **Rule 3.5 (`*`):** An interior queen at knight distance can have multiple legal queen moves to another knight-distance square keeping a valid quarter cage with the same corner.
   - **Rule 4.1 (`*`):** Can supply **0** moves if the required king step is illegal (adjacent to Black's king) or blocked.
3. **Mandatory Black-reply continuations (`instructions.md:135, 139, 161, 167, 170, 173, 178, 181, 201`):** Rules `1.2`, `1.3`, `3.1`–`3.6`, and `4.1` state `"after [any] Black move, continue with ..."` without a mate-termination clause, which fails whenever a prescribed move delivers checkmate or stalemate.
4. **Unique cage lock square of a one-line quarter cage (`instructions.md:56-61`):** Unjustified for $2\times 2$ valid quarter cages, which are simultaneously one-rank and one-file.

---

## 4. Concrete Controls for the Traversal Gaps

### Control A: `review_paths.analyze` Traversal Gap Control (Both-Turn Repetition, 2nd vs. 3rd Occurrence, Cross-Boundary Repetition & Masked 50-Move Clock)
```python
from review_paths import analyze

# 1. Cross-boundary 3-fold board repetition + 100-ply clock branch masked by a sibling cycle:
# Node 0 (White, board "B0") branches to:
#   - Cycle: 1 ("C_B") <-> 2 ("C_W")
#   - Acyclic 3-fold repetition of "B0" across distinct memories: 0 -> 3 -> 4 ("B0") -> 5 -> 6 ("B0") -> 7 (mate)
#   - Acyclic 100-ply live path ending in mate at node 108
children = [[1, 3, 8], [2], [1], [4], [5], [6], [7], []] + [[i + 1] for i in range(8, 108)] + [[]]
boards = ["B0", "C_B", "C_W", "B1", "B0", "B1", "B0", "MATE"] + [f"P{i}" for i in range(8, 109)]
white = [True, False, True, False, True, False, True, False] + [i % 2 == 0 for i in range(8, 109)]
mate = [False] * 7 + [True] + [False] * 100 + [True]
live = [True] * 7 + [False] + [True] * 100 + [False]

res = analyze(children, boards, white, mate, live)
assert res.repetition_witness is None          # GAP: 0 -> 4 -> 6 3-fold repetition of "B0" has no witness
assert res.repetition_eligible_boards == 0     # GAP: "B0" omitted because node 0 is in reaches_cycle
assert res.clock_distance[0] is None           # GAP: 100-ply 50-move failure on branch 8..108 is masked
```

### Control B: Selector / `survey_graph.py --fen` Controls
- **Starred Rule `3.1` 2-move violation + Note final-cage failure + Phase 4 continuation mismatch:**
  - `k7/2K5/8/5Q2/8/8/8/8 w - - 0 1` (at `3.1`: `Qf5-d7` leaves `WK` on `c7` inside `rect(a8, d7)` so no final cage is formed; at start: `WK` on `c7` is inside `rect(a8, f5)` so Phase 1 enters).
- **Direct Phase 4 entry (`has_final_cage` at start) testing Rule `4.1` cage-avoidance fallback:**
  - `8/k7/8/1Q6/K7/8/8/8 w - - 0 1` (final cage `rect(a8, b5)` with `BK` on `a7`, `WQ` on `b5`, `WK` on `a4`; skips Phases 1–3, enters `4.1`, diagonal step `a4-b5` would enter the cage so `WK` takes straight rank step `a4-b4`).

---

## 5. Stage-Two Access List Addendum

- **Date:** 2026-11-12
- **Model / Provider:** Gemini 4 Argon (High) / Google
- **Tools / Libraries Used:** `read_file`, `write_file` (static inspection only; no code execution or selector modification)
- **Files Read in This Stage:**
  1. `/review/02-measure.md`
  2. `/review/implementation.md`
  3. `/review/survey_graph.py`
  4. `/review/review_paths.py`
  5. `/review/method_bridge.py`
  6. `/review/core.py`
  7. `/review/phase_three.py`
  8. `/review/selector.py`
  9. `/review/instructions.md`
- **Automatically Loaded Environment Documents / Additional Inputs:** System prompt and user prompt only; no author material or run outputs accessed; conversation/tool trace is held by the host harness.
